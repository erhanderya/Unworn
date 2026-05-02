"""Application orchestration for the confession-to-song workflow."""

from collections.abc import Callable

from pydantic import BaseModel

from poem2song.agents.arranger import ArrangerAgent
from poem2song.agents.confessor import ConfessorAgent
from poem2song.agents.music_director import MusicDirectorAgent
from poem2song.domain.models import (
    ArrangementInput,
    ArrangementOutput,
    BurdenConfessionInput,
    MusicGenerationRequest,
    MusicGenerationResult,
)
from poem2song.ports.music_generator_service import MusicGeneratorService

ProgressReporter = Callable[[str, str, BaseModel | None], None]


class ConfessionToSongOrchestrator:
    """Run the sequential burden-confession-to-song workflow across all agents."""

    def __init__(
        self,
        confessor: ConfessorAgent,
        music_director: MusicDirectorAgent,
        arranger: ArrangerAgent,
        music_generator: MusicGeneratorService,
        progress_reporter: ProgressReporter | None = None,
    ) -> None:
        self._confessor = confessor
        self._music_director = music_director
        self._arranger = arranger
        self._music_generator = music_generator
        self._progress_reporter = progress_reporter

    async def generate_song(
        self,
        confession: BurdenConfessionInput,
    ) -> MusicGenerationResult:
        """Generate a music request result from a burden confession."""

        self._report("confessor", "started", confession)
        confession_poem = await self._confessor.run(confession)
        self._report("confessor", "completed", confession_poem)

        self._report("director", "started", confession_poem)
        music_direction = await self._music_director.run(confession_poem)
        self._report("director", "completed", music_direction)

        arrangement_input = ArrangementInput(
            confession_poem=confession_poem,
            music_direction=music_direction,
        )
        self._report("arranger", "started", arrangement_input)
        arrangement = await self._arranger.run(arrangement_input)
        self._report("arranger", "completed", arrangement)

        request = MusicGenerationRequest(
            prompt=arrangement.minimax_prompt,
            lyrics=_render_structured_lyrics(arrangement),
        )
        self._report("music_generator", "started", request)
        result = await self._music_generator.generate_music(request)
        self._report("music_generator", "completed", result)
        return result

    def _report(self, stage: str, status: str, payload: BaseModel | None) -> None:
        """Emit a progress event when a reporter is configured."""

        if self._progress_reporter is not None:
            self._progress_reporter(stage, status, payload)


def _render_structured_lyrics(arrangement: ArrangementOutput) -> str:
    """Render lyric sections into the provider's tagged lyric format."""

    return "\n\n".join(
        f"[{section.section_type.value.upper()}]\n{section.lyrics}"
        for section in arrangement.structured_lyrics
    )
