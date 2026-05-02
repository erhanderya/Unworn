"""Domain package."""

from poem2song.domain.enums import Emotion, SongSectionType
from poem2song.domain.exceptions import (
    ConfigurationError,
    MusicGenerationError,
    Poem2SongError,
    ProviderError,
    StructuredOutputError,
)
from poem2song.domain.models import (
    ArrangementInput,
    ArrangementOutput,
    BurdenConfessionInput,
    ConfessionPoem,
    ConfessionVerse,
    MusicDirection,
    MusicGenerationRequest,
    MusicGenerationResult,
    StructuredLyricSection,
)

__all__ = [
    "ArrangementInput",
    "ArrangementOutput",
    "BurdenConfessionInput",
    "ConfessionPoem",
    "ConfessionVerse",
    "ConfigurationError",
    "Emotion",
    "MusicDirection",
    "MusicGenerationError",
    "MusicGenerationRequest",
    "MusicGenerationResult",
    "Poem2SongError",
    "ProviderError",
    "SongSectionType",
    "StructuredLyricSection",
    "StructuredOutputError",
]
