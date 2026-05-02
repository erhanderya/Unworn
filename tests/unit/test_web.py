"""Tests for the FastAPI streaming surface."""

from __future__ import annotations

import json
from collections.abc import Iterable
from typing import Any

from fastapi.testclient import TestClient

from poem2song.application.orchestrator import ProgressReporter
from poem2song.domain.enums import Emotion, SongSectionType
from poem2song.domain.exceptions import MusicGenerationError
from poem2song.domain.models import (
    ArrangementOutput,
    BurdenConfessionInput,
    ConfessionPoem,
    ConfessionVerse,
    MusicGenerationResult,
    StructuredLyricSection,
)
from poem2song.presentation.web import create_app, get_workflow_runner


def test_stream_rejects_short_confession() -> None:
    """FastAPI validation should reject a confession that is too short."""

    app = create_app()
    client = TestClient(app)

    response = client.post(
        "/api/confessions/stream",
        json={"text": "short", "language": "tr"},
    )

    assert response.status_code == 422


def test_stream_emits_progress_lyrics_and_completed_events() -> None:
    """The streaming endpoint should expose orchestration progress as SSE."""

    app = create_app()

    async def runner(
        confession: BurdenConfessionInput,
        progress_reporter: ProgressReporter,
    ) -> MusicGenerationResult:
        progress_reporter("confessor", "started", confession)
        progress_reporter("confessor", "completed", _make_poem())
        arrangement = _make_arrangement()
        progress_reporter("arranger", "completed", arrangement)
        progress_reporter(
            "music_generator",
            "started",
            None,
        )
        return MusicGenerationResult(
            audio_url="https://cdn.example/song.mp3",
            provider_response={"ok": True},
        )

    app.dependency_overrides[get_workflow_runner] = lambda: runner
    client = TestClient(app)

    with client.stream(
        "POST",
        "/api/confessions/stream",
        json={
            "text": "Artik omzumdaki agir rozeti birakmak ve eve donmek istiyorum.",
            "language": "tr",
        },
    ) as response:
        assert response.status_code == 200
        events = _parse_sse(response.iter_text())

    assert [event["event"] for event in events] == [
        "stage_started",
        "stage_completed",
        "stage_completed",
        "lyric_line",
        "lyric_line",
        "lyric_line",
        "stage_started",
        "music_started",
        "completed",
    ]
    assert events[3]["data"]["line"] == "Lay the badge by the door."
    assert events[4]["data"]["section_type"] == "chorus"
    assert events[-1]["data"]["audio_url"] == "https://cdn.example/song.mp3"


def test_stream_turns_provider_errors_into_error_events() -> None:
    """Domain errors should be streamed as safe error events."""

    app = create_app()

    async def runner(
        confession: BurdenConfessionInput,
        progress_reporter: ProgressReporter,
    ) -> MusicGenerationResult:
        raise MusicGenerationError("MiniMax request failed after retries.")

    app.dependency_overrides[get_workflow_runner] = lambda: runner
    client = TestClient(app)

    with client.stream(
        "POST",
        "/api/confessions/stream",
        json={
            "text": "Bu rozeti artik tasimak istemiyorum, agirligi icime cokuyor.",
            "language": "tr",
        },
    ) as response:
        assert response.status_code == 200
        events = _parse_sse(response.iter_text())

    assert events == [
        {
            "event": "error",
            "data": {
                "message": "MiniMax request failed after retries.",
                "kind": "MusicGenerationError",
            },
        }
    ]


def _make_poem() -> ConfessionPoem:
    return ConfessionPoem(
        dominant_emotion=Emotion.MELANCHOLIC,
        theme_summary="A burden is being left at the threshold.",
        burden_metaphor="a tarnished badge",
        verses=[
            ConfessionVerse(
                order=1,
                lyrics="Lay the badge by the door.",
                rationale="The burden becomes an object.",
            ),
            ConfessionVerse(
                order=2,
                lyrics="Let the old road close behind.",
                rationale="The confession turns toward release.",
            ),
        ],
    )


def _make_arrangement() -> ArrangementOutput:
    return ArrangementOutput(
        minimax_prompt="1970s acoustic folk, tape warmth.",
        structured_lyrics=[
            StructuredLyricSection(
                section_type=SongSectionType.VERSE,
                lyrics="Lay the badge by the door.",
            ),
            StructuredLyricSection(
                section_type=SongSectionType.CHORUS,
                lyrics="Knock softly, mercy knows your name.",
            ),
            StructuredLyricSection(
                section_type=SongSectionType.VERSE,
                lyrics="Let the old road close behind.",
            ),
        ],
    )


def _parse_sse(chunks: Iterable[str]) -> list[dict[str, Any]]:
    text = "".join(chunks)
    events: list[dict[str, Any]] = []
    for block in text.strip().split("\n\n"):
        event_type = ""
        data = ""
        for line in block.splitlines():
            if line.startswith("event: "):
                event_type = line.removeprefix("event: ")
            if line.startswith("data: "):
                data = line.removeprefix("data: ")
        events.append({"event": event_type, "data": json.loads(data)})
    return events
