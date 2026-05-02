"""Custom application exceptions."""


class Poem2SongError(Exception):
    """Base application error."""


class ConfigurationError(Poem2SongError):
    """Raised when required application configuration is missing or invalid."""


class ProviderError(Poem2SongError):
    """Raised when an upstream provider call fails."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class StructuredOutputError(Poem2SongError):
    """Raised when a provider returns invalid structured output."""


class MusicGenerationError(Poem2SongError):
    """Raised when music generation cannot be completed."""


class RetryableProviderError(ProviderError):
    """Raised when a provider call may succeed on retry."""
