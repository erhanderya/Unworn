"""Tests for the application orchestrator."""

from __future__ import annotations

from typing import Any

import pytest

from poem2song.application.orchestrator import ConfessionToSongOrchestrator
from poem2song.domain.enums import Emotion, SongSectionType
from poem2song.domain.models import (
    ArrangementOutput,
    BurdenConfessionInput,
    ConfessionPoem,
    ConfessionVerse,
    MusicDirection,
    MusicGenerationRequest,
    MusicGenerationResult,
    StructuredLyricSection,
)


class FakeConfessor:
    """Test double for the confessor agent."""

    def __init__(self, response: ConfessionPoem) -> None:
        self.response = response
        self.inputs: list[BurdenConfessionInput] = []

    async def run(self, input_data: BurdenConfessionInput) -> ConfessionPoem:
        self.inputs.append(input_data)
        return self.response


class FakeMusicDirector:
    """Test double for the music director agent."""

    def __init__(self, response: MusicDirection) -> None:
        self.response = response
        self.inputs: list[ConfessionPoem] = []

    async def run(self, input_data: ConfessionPoem) -> MusicDirection:
        self.inputs.append(input_data)
        return self.response


class FakeArranger:
    """Test double for the arranger agent."""

    def __init__(self, response: ArrangementOutput) -> None:
        self.response = response
        self.inputs: list[Any] = []

    async def run(self, input_data: Any) -> ArrangementOutput:
        self.inputs.append(input_data)
        return self.response


class FakeMusicGenerator:
    """Test double for the music generator service."""

    def __init__(self, response: MusicGenerationResult) -> None:
        self.response = response
        self.requests: list[MusicGenerationRequest] = []

    async def generate_music(
        self,
        request: MusicGenerationRequest,
    ) -> MusicGenerationResult:
        self.requests.append(request)
        return self.response


def make_confession_poem() -> ConfessionPoem:
    """Build a valid confession poem for tests."""

    return ConfessionPoem(
        dominant_emotion=Emotion.MELANCHOLIC,
        secondary_emotions=[Emotion.HOPEFUL],
        theme_summary="A worn title being surrendered at the edge of mercy.",
        burden_metaphor="a tarnished badge",
        verses=[
            ConfessionVerse(
                order=1,
                lyrics="I wore the town's old thunder like a badge against my chest.",
                rationale="Introduces the burden as a public title.",
            ),
            ConfessionVerse(
                order=2,
                lyrics="Now the road is thin and silver, and I am asking for my rest.",
                rationale="Turns the confession toward release.",
            ),
        ],
    )


def make_direction() -> MusicDirection:
    """Build a valid music direction for tests."""

    return MusicDirection(
        genre="folk",
        subgenre="1970s acoustic blues rock",
        bpm=78,
        mood_tags=["melancholic", "weary", "redemptive"],
        instrumentation=["acoustic guitar", "harmonica", "organ", "restrained drums"],
        vocal_style="intimate male folk vocal",
        rationale="The confession needs a sparse, analog road-song treatment.",
    )


def make_arrangement() -> ArrangementOutput:
    """Build a valid arrangement for tests."""

    return ArrangementOutput(
        minimax_prompt=(
            "1970s acoustic folk blues, 78 BPM, warm tape, harmonica, restrained drums."
        ),
        structured_lyrics=[
            StructuredLyricSection(
                section_type=SongSectionType.VERSE,
                lyrics="I wore the town's old thunder like a badge against my chest.",
            ),
            StructuredLyricSection(
                section_type=SongSectionType.CHORUS,
                lyrics="Knock at the mercy door, let this burden go.",
            ),
            StructuredLyricSection(
                section_type=SongSectionType.VERSE,
                lyrics="Now the road is thin and silver, and I am asking for my rest.",
            ),
            StructuredLyricSection(
                section_type=SongSectionType.CHORUS,
                lyrics="Knock at the mercy door, let this burden go.",
            ),
        ],
    )


@pytest.mark.asyncio
async def test_orchestrator_runs_agents_in_sequence_and_builds_music_request() -> None:
    """The orchestrator should chain agents and build the provider request correctly."""

    confession = BurdenConfessionInput(
        text="Artik omzumdaki basarisiz lider rozetini tasimak istemiyorum.",
        language="tr",
    )
    confession_poem = make_confession_poem()
    direction = make_direction()
    arrangement = make_arrangement()
    result = MusicGenerationResult(
        audio_url="https://cdn.example/song.mp3",
        provider_response={"ok": True},
    )

    confessor = FakeConfessor(confession_poem)
    music_director = FakeMusicDirector(direction)
    arranger = FakeArranger(arrangement)
    music_generator = FakeMusicGenerator(result)

    orchestrator = ConfessionToSongOrchestrator(
        confessor=confessor,
        music_director=music_director,
        arranger=arranger,
        music_generator=music_generator,
    )

    generated = await orchestrator.generate_song(confession)

    assert generated == result
    assert confessor.inputs == [confession]
    assert music_director.inputs == [confession_poem]
    assert len(arranger.inputs) == 1
    assert arranger.inputs[0].confession_poem == confession_poem
    assert arranger.inputs[0].music_direction == direction

    assert len(music_generator.requests) == 1
    request = music_generator.requests[0]
    assert request.prompt == arrangement.minimax_prompt
    assert request.lyrics == (
        "[VERSE]\nI wore the town's old thunder like a badge against my chest.\n\n"
        "[CHORUS]\nKnock at the mercy door, let this burden go.\n\n"
        "[VERSE]\nNow the road is thin and silver, and I am asking for my rest.\n\n"
        "[CHORUS]\nKnock at the mercy door, let this burden go."
    )


@pytest.mark.asyncio
async def test_orchestrator_reports_progress_events() -> None:
    """The orchestrator should emit progress events for each stage."""

    confession = BurdenConfessionInput(
        text="Artik omzumdaki basarisiz lider rozetini tasimak istemiyorum.",
        language="tr",
    )
    confession_poem = make_confession_poem()
    direction = make_direction()
    arrangement = make_arrangement()
    result = MusicGenerationResult(task_id="task-1", provider_response={"ok": True})
    events: list[tuple[str, str, str | None]] = []

    def reporter(stage: str, status: str, payload: Any) -> None:
        payload_type = type(payload).__name__ if payload is not None else None
        events.append((stage, status, payload_type))

    orchestrator = ConfessionToSongOrchestrator(
        confessor=FakeConfessor(confession_poem),
        music_director=FakeMusicDirector(direction),
        arranger=FakeArranger(arrangement),
        music_generator=FakeMusicGenerator(result),
        progress_reporter=reporter,
    )

    await orchestrator.generate_song(confession)

    assert events == [
        ("confessor", "started", "BurdenConfessionInput"),
        ("confessor", "completed", "ConfessionPoem"),
        ("director", "started", "ConfessionPoem"),
        ("director", "completed", "MusicDirection"),
        ("arranger", "started", "ArrangementInput"),
        ("arranger", "completed", "ArrangementOutput"),
        ("music_generator", "started", "MusicGenerationRequest"),
        ("music_generator", "completed", "MusicGenerationResult"),
    ]
