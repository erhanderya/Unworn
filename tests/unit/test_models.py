"""Validation tests for domain models."""

import pytest
from pydantic import ValidationError

from poem2song.domain.enums import Emotion, SongSectionType
from poem2song.domain.models import (
    ArrangementOutput,
    BurdenConfessionInput,
    ConfessionPoem,
    ConfessionVerse,
    MusicDirection,
    StructuredLyricSection,
)


def make_verse(order: int = 1) -> ConfessionVerse:
    """Build a valid confession verse for tests."""

    return ConfessionVerse(
        order=order,
        lyrics="I pinned my name to a rusted coat and walked against the rain.",
        rationale="The image turns the confession into a burden the singer can lay down.",
    )


def test_short_confession_is_rejected() -> None:
    """Short confessions should fail validation."""

    with pytest.raises(ValidationError):
        BurdenConfessionInput(text="too short")


def test_confession_poem_requires_exactly_two_verses() -> None:
    """The confessor output must contain the planned two-verse structure."""

    with pytest.raises(ValidationError):
        ConfessionPoem(
            dominant_emotion=Emotion.MELANCHOLIC,
            theme_summary="A badge of guilt becoming a prayer for release.",
            burden_metaphor="a tarnished deputy badge",
            verses=[make_verse()],
        )

    with pytest.raises(ValidationError):
        ConfessionPoem(
            dominant_emotion=Emotion.MELANCHOLIC,
            theme_summary="A badge of guilt becoming a prayer for release.",
            burden_metaphor="a tarnished deputy badge",
            verses=[make_verse(1), make_verse(2), make_verse(3)],
        )


def test_music_direction_rejects_out_of_range_bpm() -> None:
    """BPM must remain within the accepted range."""

    with pytest.raises(ValidationError):
        MusicDirection(
            genre="folk",
            bpm=300,
            mood_tags=["weary"],
            instrumentation=["acoustic guitar"],
            vocal_style="plainspoken",
            rationale="Fits the tone.",
        )


def test_arrangement_requires_two_verses_and_chorus() -> None:
    """Structured lyrics should contain the core verse/chorus arrangement."""

    with pytest.raises(ValidationError):
        ArrangementOutput(
            minimax_prompt="1970s acoustic folk elegy with harmonica.",
            structured_lyrics=[
                StructuredLyricSection(
                    section_type=SongSectionType.VERSE,
                    lyrics="I laid my badge by the river stones.",
                ),
                StructuredLyricSection(
                    section_type=SongSectionType.VERSE,
                    lyrics="The dawn came thin through the chapel door.",
                ),
            ],
        )

    with pytest.raises(ValidationError):
        ArrangementOutput(
            minimax_prompt="1970s acoustic folk elegy with harmonica.",
            structured_lyrics=[
                StructuredLyricSection(
                    section_type=SongSectionType.VERSE,
                    lyrics="I laid my badge by the river stones.",
                ),
                StructuredLyricSection(
                    section_type=SongSectionType.CHORUS,
                    lyrics="Knock at the mercy door, let this burden go.",
                ),
            ],
        )
