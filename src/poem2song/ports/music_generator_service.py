"""Abstract music generator service port."""

from abc import ABC, abstractmethod

from poem2song.domain.models import MusicGenerationRequest, MusicGenerationResult


class MusicGeneratorService(ABC):
    """Port for music generation providers."""

    @abstractmethod
    async def generate_music(
        self,
        request: MusicGenerationRequest,
    ) -> MusicGenerationResult:
        """Generate music from a normalized request."""

        raise NotImplementedError
