"""Tests for the MiniMax music adapter."""

from __future__ import annotations

import json

import httpx
import pytest
from pydantic import SecretStr

from poem2song.config.settings import Settings
from poem2song.domain.exceptions import ConfigurationError, MusicGenerationError
from poem2song.domain.models import MusicGenerationRequest
from poem2song.infrastructure.minimax import MiniMaxMusicService


def make_settings() -> Settings:
    """Build test settings with provider credentials."""

    return Settings(
        minimax_api_key=SecretStr("test-minimax-key"),
        provider_max_retries=1,
        provider_retry_backoff_seconds=0.0,
    )


@pytest.mark.asyncio
async def test_minimax_maps_successful_response() -> None:
    """Successful responses should normalize into the domain result model."""

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/music_generation"
        payload = json.loads(request.content)
        assert payload["output_format"] == "url"
        return httpx.Response(
            200,
            json={
                "data": {"audio": "https://cdn.example/song.mp3", "status": 2},
                "base_resp": {"status_code": 0, "status_msg": "success"},
            },
        )

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url="https://api.minimax.io",
    )
    service = MiniMaxMusicService(make_settings(), client=client)

    result = await service.generate_music(
        MusicGenerationRequest(prompt="melancholic indie", lyrics="[VERSE]\nhello world")
    )

    assert result.audio_url == "https://cdn.example/song.mp3"
    assert result.task_id is None
    await client.aclose()


@pytest.mark.asyncio
async def test_minimax_retries_retryable_http_status() -> None:
    """Transient HTTP failures should retry."""

    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(503, json={"message": "try later"})
        return httpx.Response(
            200,
            json={
                "data": {"audio": "https://cdn.example/song.mp3"},
                "base_resp": {"status_code": 0, "status_msg": "success"},
            },
        )

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url="https://api.minimax.io",
    )
    service = MiniMaxMusicService(make_settings(), client=client)

    result = await service.generate_music(
        MusicGenerationRequest(prompt="melancholic indie", lyrics="[VERSE]\nhello world")
    )

    assert result.audio_url == "https://cdn.example/song.mp3"
    assert calls == 2
    await client.aclose()


@pytest.mark.asyncio
async def test_minimax_raises_for_provider_error_body() -> None:
    """Provider-level error bodies should map to a domain exception."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "data": {},
                "base_resp": {"status_code": 1008, "status_msg": "invalid quota"},
            },
        )

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url="https://api.minimax.io",
    )
    service = MiniMaxMusicService(make_settings(), client=client)

    with pytest.raises(MusicGenerationError):
        await service.generate_music(
            MusicGenerationRequest(prompt="melancholic indie", lyrics="[VERSE]\nhello world")
        )

    await client.aclose()


def test_minimax_requires_api_key() -> None:
    """Missing API key should fail fast at construction time."""

    with pytest.raises(ConfigurationError):
        MiniMaxMusicService(Settings(minimax_api_key=None))
