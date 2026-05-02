"""MiniMax implementation of the music generator service port."""

from __future__ import annotations

import asyncio
from typing import Any

import httpx

from poem2song.config.settings import Settings
from poem2song.domain.exceptions import ConfigurationError, MusicGenerationError, ProviderError
from poem2song.domain.models import MusicGenerationRequest, MusicGenerationResult
from poem2song.ports.music_generator_service import MusicGeneratorService


class MiniMaxMusicService(MusicGeneratorService):
    """Music generation adapter backed by MiniMax."""

    def __init__(
        self,
        settings: Settings,
        *,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        if settings.minimax_api_key is None:
            msg = "MINIMAX_API_KEY is required to use MiniMax."
            raise ConfigurationError(msg)

        self._settings = settings
        self._client = client or httpx.AsyncClient(
            base_url=settings.minimax_base_url.rstrip("/"),
            timeout=settings.minimax_music_timeout_seconds,
        )
        self._owns_client = client is None

    async def aclose(self) -> None:
        """Close the owned HTTP client."""

        if self._owns_client:
            await self._client.aclose()

    async def generate_music(
        self,
        request: MusicGenerationRequest,
    ) -> MusicGenerationResult:
        """Generate music through the MiniMax music generation endpoint."""

        payload = {
            "model": self._settings.minimax_music_model,
            "prompt": request.prompt,
            "lyrics": request.lyrics,
            "output_format": "url",
            "audio_setting": {
                "sample_rate": 44100,
                "bitrate": 256000,
                "format": "mp3",
            },
        }

        max_attempts = self._settings.provider_max_retries + 1
        last_error: Exception | None = None

        for attempt in range(1, max_attempts + 1):
            try:
                response = await self._client.post(
                    "/v1/music_generation",
                    headers=self._build_headers(),
                    json=payload,
                )
                self._raise_for_http_error(response)
                body = response.json()
                self._raise_for_provider_error(body)
                return self._to_result(body)
            except (httpx.TimeoutException, httpx.NetworkError) as exc:
                last_error = exc
                if attempt == max_attempts:
                    break
            except ProviderError as exc:
                last_error = exc
                if attempt == max_attempts or not _should_retry_status(exc):
                    break

            await asyncio.sleep(self._settings.provider_retry_backoff_seconds * attempt)

        if isinstance(last_error, ProviderError):
            raise last_error

        msg = "MiniMax request failed after retries."
        if last_error is not None:
            msg = f"{msg} Last error: {_format_transport_error(last_error)}"
        raise MusicGenerationError(msg) from last_error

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

        msg = f"MiniMax request failed with status {response.status_code}."
        raise ProviderError(msg, status_code=response.status_code)

    def _raise_for_provider_error(self, payload: dict[str, Any]) -> None:
        base_resp = payload.get("base_resp")
        if not isinstance(base_resp, dict):
            return

        status_code = base_resp.get("status_code")
        if status_code in (None, 0):
            return

        msg = f"MiniMax returned provider error code {status_code}."
        raise MusicGenerationError(msg)

    def _to_result(self, payload: dict[str, Any]) -> MusicGenerationResult:
        data = payload.get("data")
        if not isinstance(data, dict):
            msg = "MiniMax response did not include a data object."
            raise MusicGenerationError(msg)

        audio_value = data.get("audio")
        task_id = data.get("task_id")
        audio_url = (
            audio_value
            if isinstance(audio_value, str) and audio_value.startswith("http")
            else None
        )
        normalized_task_id = task_id if isinstance(task_id, str) else None

        if audio_url is None and normalized_task_id is None:
            msg = "MiniMax response did not include an audio URL or task ID."
            raise MusicGenerationError(msg)

        return MusicGenerationResult(
            audio_url=audio_url,
            task_id=normalized_task_id,
            provider_response=payload,
        )


def _should_retry_status(error: ProviderError) -> bool:
    """Return whether an HTTP error should be retried."""

    if error.status_code is None:
        return False
    return error.status_code in {408, 409, 429} or error.status_code >= 500


def _format_transport_error(error: Exception) -> str:
    """Render a concise transport-level error message."""

    detail = str(error).strip()
    if detail:
        return f"{type(error).__name__}: {detail}"
    return type(error).__name__
