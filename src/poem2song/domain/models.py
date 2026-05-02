"""Domain models."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from poem2song.domain.enums import Emotion, SongSectionType


class BurdenConfessionInput(BaseModel):
    """A burden, badge, or regret the user wants to lay down."""

    model_config = ConfigDict(str_strip_whitespace=True)

    text: str = Field(min_length=10)
    language: str = Field(default="tr", min_length=2, max_length=8)


class ConfessionVerse(BaseModel):
    """A folk lyric verse distilled from the user's confession."""

    model_config = ConfigDict(str_strip_whitespace=True)

    order: int = Field(ge=1)
    lyrics: str = Field(min_length=1)
    rationale: str = Field(min_length=1)


class ConfessionPoem(BaseModel):
    """Structured output from the confessor agent."""

    model_config = ConfigDict(str_strip_whitespace=True)

    dominant_emotion: Emotion
    secondary_emotions: list[Emotion] = Field(default_factory=list)
    theme_summary: str = Field(min_length=1)
    burden_metaphor: str = Field(min_length=1)
    verses: list[ConfessionVerse] = Field(min_length=2, max_length=2)


class MusicDirection(BaseModel):
    """Musical direction derived from the confession poem."""

    model_config = ConfigDict(str_strip_whitespace=True)

    genre: str = Field(min_length=1)
    subgenre: str | None = None
    bpm: int = Field(ge=40, le=220)
    mood_tags: list[str] = Field(min_length=1)
    instrumentation: list[str] = Field(min_length=1)
    vocal_style: str = Field(min_length=1)
    rationale: str = Field(min_length=1)

    @field_validator("mood_tags", "instrumentation")
    @classmethod
    def validate_non_empty_strings(cls, values: list[str]) -> list[str]:
        """Disallow blank entries in repeated text fields."""

        cleaned = [value.strip() for value in values if value.strip()]
        if len(cleaned) != len(values):
            msg = "list items must not be blank"
            raise ValueError(msg)
        return cleaned


class StructuredLyricSection(BaseModel):
    """A single song section with finalized lyrics."""

    model_config = ConfigDict(str_strip_whitespace=True)

    section_type: SongSectionType
    lyrics: str = Field(min_length=1)


class ArrangementInput(BaseModel):
    """Combined input for arrangement and prompt generation."""

    confession_poem: ConfessionPoem
    music_direction: MusicDirection


class ArrangementOutput(BaseModel):
    """Prompt package ready for the music generation provider."""

    model_config = ConfigDict(str_strip_whitespace=True)

    minimax_prompt: str = Field(min_length=1)
    structured_lyrics: list[StructuredLyricSection] = Field(min_length=1)
    negative_prompt: str | None = None

    @model_validator(mode="after")
    def validate_required_sections(self) -> "ArrangementOutput":
        """Require the core verse and chorus structure for the homage format."""

        verse_count = sum(
            section.section_type == SongSectionType.VERSE
            for section in self.structured_lyrics
        )
        has_chorus = any(
            section.section_type == SongSectionType.CHORUS
            for section in self.structured_lyrics
        )
        if verse_count < 2:
            msg = "structured_lyrics must include at least two verse sections"
            raise ValueError(msg)
        if not has_chorus:
            msg = "structured_lyrics must include at least one chorus section"
            raise ValueError(msg)
        return self


class MusicGenerationRequest(BaseModel):
    """Provider-facing music generation request."""

    model_config = ConfigDict(str_strip_whitespace=True)

    prompt: str = Field(min_length=1)
    lyrics: str = Field(min_length=1)
    duration_seconds: int | None = Field(default=None, ge=10, le=900)


class MusicGenerationResult(BaseModel):
    """Normalized result from the music generation provider."""

    audio_url: str | None = None
    task_id: str | None = None
    provider_response: dict[str, Any] = Field(default_factory=dict)
