"""Arranger agent."""

from poem2song.agents.base import Agent
from poem2song.agents.prompts import ARRANGER_SYSTEM_PROMPT, build_arranger_user_prompt
from poem2song.domain.models import ArrangementInput, ArrangementOutput
from poem2song.ports.llm_service import LlmService


class ArrangerAgent(Agent[ArrangementInput, ArrangementOutput]):
    """Agent that prepares safe-homage lyrics and a provider-ready music prompt."""

    def __init__(self, llm_service: LlmService, model: str) -> None:
        self._llm_service = llm_service
        self._model = model

    async def run(self, input_data: ArrangementInput) -> ArrangementOutput:
        """Produce arrangement details for downstream music generation."""

        return await self._llm_service.generate_structured(
            model=self._model,
            system_prompt=ARRANGER_SYSTEM_PROMPT,
            user_prompt=build_arranger_user_prompt(input_data),
            response_model=ArrangementOutput,
            temperature=0.30,
        )
