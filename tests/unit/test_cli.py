"""Tests for the CLI orchestration surface."""

from __future__ import annotations

import json

import pytest

from poem2song.domain.models import BurdenConfessionInput, MusicGenerationResult
from poem2song.presentation import cli


class FakeOrchestrator:
    """Minimal orchestrator test double."""

    def __init__(self, result: MusicGenerationResult) -> None:
        self.result = result
        self.inputs: list[BurdenConfessionInput] = []

    async def generate_song(
        self,
        confession: BurdenConfessionInput,
    ) -> MusicGenerationResult:
        self.inputs.append(confession)
        return self.result


class ClosableStub:
    """Simple async-close resource."""

    def __init__(self) -> None:
        self.closed = False

    async def aclose(self) -> None:
        self.closed = True


@pytest.mark.asyncio
async def test_run_cli_prints_orchestrator_result_and_closes_resources(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """CLI runner should print the generated result and close resources."""

    payload = BurdenConfessionInput(
        text="Omzumdaki eski basarisizlik rozetini artik tasimak istemiyorum.",
        language="tr",
    )
    settings = cli.Settings(
        minimax_api_key="test-minimax-key",
    )
    result = MusicGenerationResult(
        task_id="task-123",
        provider_response={"status": "queued"},
    )
    orchestrator = FakeOrchestrator(result)
    llm_service = ClosableStub()
    music_service = ClosableStub()

    monkeypatch.setattr(cli, "get_settings", lambda: settings)
    monkeypatch.setattr(cli, "MiniMaxLlmService", lambda _settings: llm_service)
    monkeypatch.setattr(cli, "MiniMaxMusicService", lambda _settings: music_service)
    monkeypatch.setattr(
        cli,
        "build_orchestrator",
        lambda _settings, *, llm_service, music_service, progress_reporter: orchestrator,
    )

    exit_code = await cli.run_cli(payload, pretty=True)

    assert exit_code == 0
    assert orchestrator.inputs == [payload]
    assert llm_service.closed is True
    assert music_service.closed is True

    printed = capsys.readouterr().out
    assert json.loads(printed) == result.model_dump()
