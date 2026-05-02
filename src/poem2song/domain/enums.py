"""Domain enums."""

from enum import Enum


class Emotion(str, Enum):
    """Supported emotional labels for confession transformation."""

    MELANCHOLIC = "melancholic"
    REBELLIOUS = "rebellious"
    ROMANTIC = "romantic"
    HOPEFUL = "hopeful"
    AGGRESSIVE = "aggressive"
    MYSTICAL = "mystical"


class SongSectionType(str, Enum):
    """Supported song section types."""

    INTRO = "intro"
    VERSE = "verse"
    CHORUS = "chorus"
    BRIDGE = "bridge"
    OUTRO = "outro"
