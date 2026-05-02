"""Confessor agent."""

from poem2song.agents.base import Agent
from poem2song.agents.prompts import (
    CONFESSOR_SYSTEM_PROMPT,
    build_confessor_user_prompt,
)
from poem2song.domain.models import BurdenConfessionInput, ConfessionPoem
from poem2song.ports.llm_service import LlmService


class ConfessorAgent(Agent[BurdenConfessionInput, ConfessionPoem]):
    """Agent that turns a burden confession into two English folk verses."""

    def __init__(self, llm_service: LlmService, model: str) -> None:
        self._llm_service = llm_service
        self._model = model

    async def run(self, input_data: BurdenConfessionInput) -> ConfessionPoem:
        """Transform the confession into a structured lyric poem."""

        return await self._llm_service.generate_structured(
            model=self._model,
            system_prompt=CONFESSOR_SYSTEM_PROMPT,
            user_prompt=build_confessor_user_prompt(input_data),
            response_model=ConfessionPoem,
            temperature=0.40,
        )
