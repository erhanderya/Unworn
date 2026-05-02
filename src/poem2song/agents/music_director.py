"""Music director agent."""

from poem2song.agents.base import Agent
from poem2song.agents.prompts import (
    MUSIC_DIRECTOR_SYSTEM_PROMPT,
    build_music_director_user_prompt,
)
from poem2song.domain.models import ConfessionPoem, MusicDirection
from poem2song.ports.llm_service import LlmService


class MusicDirectorAgent(Agent[ConfessionPoem, MusicDirection]):
    """Agent that maps a confession poem to music direction."""

    def __init__(self, llm_service: LlmService, model: str) -> None:
        self._llm_service = llm_service
        self._model = model

    async def run(self, input_data: ConfessionPoem) -> MusicDirection:
        """Produce musical direction from a structured confession poem."""

        return await self._llm_service.generate_structured(
            model=self._model,
            system_prompt=MUSIC_DIRECTOR_SYSTEM_PROMPT,
            user_prompt=build_music_director_user_prompt(input_data),
            response_model=MusicDirection,
            temperature=0.45,
        )
