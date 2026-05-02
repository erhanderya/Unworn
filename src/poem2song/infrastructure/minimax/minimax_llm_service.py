"""MiniMax implementation of the LLM service port."""

from __future__ import annotations

import asyncio
import json
import re
from collections.abc import Mapping
from typing import Any

import httpx
from pydantic import ValidationError

from poem2song.config.settings import Settings
from poem2song.domain.exceptions import ConfigurationError, ProviderError, StructuredOutputError
from poem2song.ports.llm_service import LlmService, T

_THINK_BLOCK_PATTERN = re.compile(r"<think>.*?</think>\s*", re.DOTALL)


class MiniMaxLlmService(LlmService):
    """Structured LLM adapter backed by MiniMax text chat completions."""

    def __init__(
        self,
        settings: Settings,
        *,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        if settings.minimax_api_key is None:
            msg = "MINIMAX_API_KEY is required to use MiniMax text models."
            raise ConfigurationError(msg)

        self._settings = settings
        self._client = client or httpx.AsyncClient(
            base_url=settings.minimax_base_url.rstrip("/"),
            timeout=settings.minimax_text_timeout_seconds,
        )
        self._owns_client = client is None

    async def aclose(self) -> None:
        """Close the owned HTTP client."""

        if self._owns_client:
            await self._client.aclose()

    async def generate_structured(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
        temperature: float = 0.4,
    ) -> T:
        """Generate a typed structured response from MiniMax."""

        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": _build_structured_user_prompt(
                        user_prompt=user_prompt,
                        response_model=response_model,
                    ),
                },
            ],
            "temperature": temperature,
        }

        max_attempts = self._settings.provider_max_retries + 1
        last_error: Exception | None = None

        for attempt in range(1, max_attempts + 1):
            try:
                response = await self._client.post(
                    "/v1/chat/completions",
                    headers=self._build_headers(),
                    json=payload,
                )
                self._raise_for_http_error(response)
                body = response.json()
                self._raise_for_provider_error(body)
                content = self._extract_content(body)
                try:
                    parsed = json.loads(content)
                except json.JSONDecodeError as exc:
                    msg = "MiniMax text response was not valid JSON."
                    raise StructuredOutputError(msg) from exc
                try:
                    return response_model.model_validate(parsed)
                except ValidationError as exc:
                    msg = "MiniMax text response did not match the expected schema."
                    raise StructuredOutputError(msg) from exc
            except StructuredOutputError as exc:
                last_error = exc
                if attempt == max_attempts:
                    break
            except (httpx.TimeoutException, httpx.NetworkError) as exc:
                last_error = exc
                if attempt == max_attempts:
                    break
            except ProviderError as exc:
                last_error = exc
                if attempt == max_attempts or not _should_retry_status(exc):
                    break

            await asyncio.sleep(self._settings.provider_retry_backoff_seconds * attempt)

        if isinstance(last_error, StructuredOutputError):
            raise last_error
        if isinstance(last_error, ProviderError):
            raise last_error

        msg = "MiniMax text request failed after retries."
        if last_error is not None:
            msg = f"{msg} Last error: {_format_transport_error(last_error)}"
        raise ProviderError(msg) from last_error

    def _build_headers(self) -> dict[str, str]:
        api_key = self._settings.minimax_api_key
        assert api_key is not None
        return {
            "Authorization": f"Bearer {api_key.get_secret_value()}",
            "Content-Type": "application/json",
        }

    def _raise_for_http_error(self, response: httpx.Response) -> None:
        if response.is_success:
            return

        detail = _extract_error_detail(response)
        message = f"MiniMax text request failed with status {response.status_code}."
        if detail:
            message = f"{message} Detail: {detail}"
        raise ProviderError(message, status_code=response.status_code)

    def _raise_for_provider_error(self, payload: dict[str, Any]) -> None:
        base_resp = payload.get("base_resp")
        if not isinstance(base_resp, dict):
            return

        status_code = base_resp.get("status_code")
        if status_code in (None, 0):
            return

        normalized_status = status_code if isinstance(status_code, int) else None
        msg = f"MiniMax text provider error code {status_code}."
        raise ProviderError(msg, status_code=normalized_status)

    def _extract_content(self, payload: dict[str, Any]) -> str:
        try:
            message = payload["choices"][0]["message"]
        except (KeyError, IndexError, TypeError) as exc:
            msg = "MiniMax text response did not include a completion message."
            raise StructuredOutputError(msg) from exc

        direct_content = message.get("content")
        text = _normalize_message_content(direct_content)
        cleaned = _THINK_BLOCK_PATTERN.sub("", text).strip()
        if cleaned:
            return cleaned

        msg = "MiniMax text response content could not be parsed as structured JSON text."
        raise StructuredOutputError(msg)


def _normalize_message_content(content: Any) -> str:
    """Normalize MiniMax message content into a text string."""

    if isinstance(content, str):
        return content
    if isinstance(content, list):
        text_parts: list[str] = []
        for part in content:
            if isinstance(part, Mapping):
                text = part.get("text")
                if isinstance(text, str):
                    text_parts.append(text)
        return "".join(text_parts)
    return ""


def _build_structured_user_prompt(*, user_prompt: str, response_model: type[T]) -> str:
    """Augment the user prompt with a JSON-only schema contract."""

    schema = json.dumps(response_model.model_json_schema(), ensure_ascii=False, indent=2)
    properties = response_model.model_json_schema().get("properties", {})
    top_level_keys = ", ".join(properties.keys()) if isinstance(properties, dict) else ""
    return (
        f"{user_prompt}\n\n"
        "Return only one JSON data object that matches this JSON Schema exactly.\n"
        "Do not return the schema itself.\n"
        "Do not wrap the JSON in markdown. Do not add explanations.\n"
        f"Required top-level keys: {top_level_keys}\n"
        f"{schema}"
    )


def _should_retry_status(error: ProviderError) -> bool:
    """Return whether an HTTP or provider error should be retried."""

    if error.status_code is None:
        return False
    return error.status_code in {408, 409, 429} or error.status_code >= 500


def _extract_error_detail(response: httpx.Response) -> str | None:
    """Best-effort extraction of provider error details from an HTTP response."""

    try:
        payload = response.json()
    except ValueError:
        text = response.text.strip()
        return text or None

    if isinstance(payload, dict):
        base_resp = payload.get("base_resp")
        if isinstance(base_resp, dict):
            status_msg = base_resp.get("status_msg")
            if isinstance(status_msg, str) and status_msg.strip():
                return status_msg.strip()

        error = payload.get("error")
        if isinstance(error, dict):
            message = error.get("message")
            if isinstance(message, str) and message.strip():
                return message.strip()

        message = payload.get("message")
        if isinstance(message, str) and message.strip():
            return message.strip()

    return None


def _format_transport_error(error: Exception) -> str:
    """Render a concise transport-level error message."""

    detail = str(error).strip()
    if detail:
        return f"{type(error).__name__}: {detail}"
    return type(error).__name__
