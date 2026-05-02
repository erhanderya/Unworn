"""Base agent abstractions."""

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

InputT = TypeVar("InputT")
OutputT = TypeVar("OutputT")


class Agent(ABC, Generic[InputT, OutputT]):
    """Base contract for an async agent."""

    @abstractmethod
    async def run(self, input_data: InputT) -> OutputT:
        """Execute the agent."""

        raise NotImplementedError
