"""Abstract LLM service port."""

from abc import ABC, abstractmethod
from typing import TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class LlmService(ABC):
    """Port for structured LLM generation."""

    @abstractmethod
    async def generate_structured(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
        temperature: float = 0.4,
    ) -> T:
        """Generate a typed response from an LLM."""

        raise NotImplementedError
