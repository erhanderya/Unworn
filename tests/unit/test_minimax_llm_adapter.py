"""Tests for the MiniMax LLM adapter."""

from __future__ import annotations

import json

import httpx
import pytest
from pydantic import BaseModel, SecretStr

from poem2song.config.settings import Settings
from poem2song.domain.exceptions import ConfigurationError, ProviderError, StructuredOutputError
from poem2song.infrastructure.minimax import MiniMaxLlmService


class ExampleResponse(BaseModel):
    """Simple response model for adapter tests."""

    message: str


def make_settings() -> Settings:
    """Build test settings with provider credentials."""

    return Settings(
        minimax_api_key=SecretStr("test-minimax-key"),
        provider_max_retries=1,
        provider_retry_backoff_seconds=0.0,
    )


@pytest.mark.asyncio
async def test_minimax_llm_returns_structured_model() -> None:
    """Structured output should be parsed into the requested model."""

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/chat/completions"
        payload = json.loads(request.content)
        assert payload["model"] == "MiniMax-M2.7"
        assert "JSON Schema" in payload["messages"][1]["content"]
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": json.dumps({"message": "Merhaba dunya"})
                        }
                    }
                ]
            },
        )

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url="https://api.minimax.io",
    )
    service = MiniMaxLlmService(make_settings(), client=client)

    result = await service.generate_structured(
        model="MiniMax-M2.7",
        system_prompt="system",
        user_prompt="user",
        response_model=ExampleResponse,
    )

    assert result == ExampleResponse(message="Merhaba dunya")
    await client.aclose()


@pytest.mark.asyncio
async def test_minimax_llm_strips_think_blocks_before_parsing() -> None:
    """Reasoning tags should not break structured parsing."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": (
                                "<think>internal reasoning</think>\n"
                                '{"message":"Temiz cevap"}'
                            )
                        }
                    }
                ]
            },
        )

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url="https://api.minimax.io",
    )
    service = MiniMaxLlmService(make_settings(), client=client)

    result = await service.generate_structured(
        model="MiniMax-M2.7",
        system_prompt="system",
        user_prompt="user",
        response_model=ExampleResponse,
    )

    assert result.message == "Temiz cevap"
    await client.aclose()


@pytest.mark.asyncio
async def test_minimax_llm_retries_invalid_structured_payload() -> None:
    """Validation failures should trigger a retry before surfacing."""

    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        content = "{not-json" if calls == 1 else json.dumps({"message": "fixed"})
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": content}}]},
        )

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url="https://api.minimax.io",
    )
    service = MiniMaxLlmService(make_settings(), client=client)

    result = await service.generate_structured(
        model="MiniMax-M2.7",
        system_prompt="system",
        user_prompt="user",
        response_model=ExampleResponse,
    )

    assert result.message == "fixed"
    assert calls == 2
    await client.aclose()


@pytest.mark.asyncio
async def test_minimax_llm_retries_when_schema_like_json_fails_validation() -> None:
    """Schema-shaped JSON should trigger validation retry instead of crashing."""

    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        content = (
            json.dumps(
                {
                    "type": "object",
                    "properties": {"message": {"type": "string"}},
                    "description": "This is the schema itself.",
                }
            )
            if calls == 1
            else json.dumps({"message": "fixed"})
        )
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": content}}]},
        )

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url="https://api.minimax.io",
    )
    service = MiniMaxLlmService(make_settings(), client=client)

    result = await service.generate_structured(
        model="MiniMax-M2.7",
        system_prompt="system",
        user_prompt="user",
        response_model=ExampleResponse,
    )

    assert result.message == "fixed"
    assert calls == 2
    await client.aclose()


@pytest.mark.asyncio
async def test_minimax_llm_raises_after_invalid_payload_exhausts_retries() -> None:
    """Repeated invalid JSON should surface as a structured output error."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "{still-bad"}}]},
        )

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url="https://api.minimax.io",
    )
    service = MiniMaxLlmService(make_settings(), client=client)

    with pytest.raises(StructuredOutputError):
        await service.generate_structured(
            model="MiniMax-M2.7",
            system_prompt="system",
            user_prompt="user",
            response_model=ExampleResponse,
        )

    await client.aclose()


def test_minimax_llm_requires_api_key() -> None:
    """Missing API key should fail fast at construction time."""

    with pytest.raises(ConfigurationError):
        MiniMaxLlmService(Settings(minimax_api_key=None))


@pytest.mark.asyncio
async def test_minimax_llm_surfaces_last_transport_error_after_retries() -> None:
    """Transport failures should include the final low-level error detail."""

    async def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=request)

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url="https://api.minimax.io",
    )
    service = MiniMaxLlmService(make_settings(), client=client)

    with pytest.raises(ProviderError, match="ConnectError: connection refused"):
        await service.generate_structured(
            model="MiniMax-M2.7",
            system_prompt="system",
            user_prompt="user",
            response_model=ExampleResponse,
        )

    await client.aclose()


@pytest.mark.asyncio
async def test_minimax_llm_surfaces_http_error_detail() -> None:
    """HTTP error bodies should be reflected in the raised exception message."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            400,
            json={"base_resp": {"status_code": 1004, "status_msg": "invalid model"}},
        )

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url="https://api.minimax.io",
    )
    service = MiniMaxLlmService(make_settings(), client=client)

    with pytest.raises(ProviderError, match="invalid model"):
        await service.generate_structured(
            model="MiniMax-M2.7",
            system_prompt="system",
            user_prompt="user",
            response_model=ExampleResponse,
        )

    await client.aclose()
