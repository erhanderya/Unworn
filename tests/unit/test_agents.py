"""Tests for the agent layer."""

from __future__ import annotations

from typing import Any

import pytest

from poem2song.agents import ArrangerAgent, ConfessorAgent, MusicDirectorAgent
from poem2song.domain.enums import Emotion, SongSectionType
from poem2song.domain.models import (
    ArrangementInput,
    ArrangementOutput,
    BurdenConfessionInput,
    ConfessionPoem,
    ConfessionVerse,
    MusicDirection,
    StructuredLyricSection,
)
from poem2song.ports.llm_service import LlmService


class FakeLlmService(LlmService):
    """Test double for the LLM service."""

    def __init__(self, response: Any) -> None:
        self.response = response
        self.calls: list[dict[str, Any]] = []

    async def generate_structured(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        response_model: type[Any],
        temperature: float = 0.4,
    ) -> Any:
        self.calls.append(
            {
                "model": model,
                "system_prompt": system_prompt,
                "user_prompt": user_prompt,
                "response_model": response_model,
                "temperature": temperature,
            }
        )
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
    """Build a valid arrangement result for tests."""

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
async def test_confessor_agent_calls_llm_with_expected_shape() -> None:
    """Confessor should delegate with the correct response model and prompt."""

    expected = make_confession_poem()
    llm = FakeLlmService(expected)
    agent = ConfessorAgent(llm, model="MiniMax-M2.7")

    confession = BurdenConfessionInput(
        text="Omzumdaki basarisiz lider rozetini artik tasimak istemiyorum.",
        language="tr",
    )
    result = await agent.run(confession)

    assert result == expected
    assert len(llm.calls) == 1
    call = llm.calls[0]
    assert call["model"] == "MiniMax-M2.7"
    assert call["response_model"] is ConfessionPoem
    assert call["temperature"] == 0.40
    assert "Original confession language: tr" in call["user_prompt"]
    assert confession.text in call["user_prompt"]


@pytest.mark.asyncio
async def test_music_director_agent_serializes_confession_poem_for_llm() -> None:
    """Music director should send the serialized confession poem to the LLM."""

    expected = make_direction()
    llm = FakeLlmService(expected)
    agent = MusicDirectorAgent(llm, model="MiniMax-M2.7")

    confession_poem = make_confession_poem()
    result = await agent.run(confession_poem)

    assert result == expected
    call = llm.calls[0]
    assert call["response_model"] is MusicDirection
    assert call["temperature"] == 0.45
    assert confession_poem.theme_summary in call["user_prompt"]


@pytest.mark.asyncio
async def test_arranger_agent_serializes_combined_input_for_llm() -> None:
    """Arranger should pass both confession poem and music direction into the prompt."""

    expected = make_arrangement()
    llm = FakeLlmService(expected)
    agent = ArrangerAgent(llm, model="MiniMax-M2.7")

    arrangement_input = ArrangementInput(
        confession_poem=make_confession_poem(),
        music_direction=make_direction(),
    )
    result = await agent.run(arrangement_input)

    assert result == expected
    call = llm.calls[0]
    assert call["response_model"] is ArrangementOutput
    assert call["temperature"] == 0.3
    assert arrangement_input.confession_poem.theme_summary in call["user_prompt"]
    assert arrangement_input.music_direction.genre in call["user_prompt"]
