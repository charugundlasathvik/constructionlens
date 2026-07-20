"""Base LLM Provider Contract.

Defines the interface that all language model providers must implement.
Allows switching models or cloud APIs (Groq, OpenAI, Claude) without affecting
higher-level agent orchestration layers.
"""

from abc import ABC, abstractmethod
from typing import List, Iterator

from app.services.prompts.models import PromptMessage, ExpectedResponseFormat
from app.services.generation.models import LLMResponse


class LLMProvider(ABC):
    """Abstract Base Class specifying the operations for LLM providers."""

    @abstractmethod
    def generate(
        self,
        messages: List[PromptMessage],
        response_format: ExpectedResponseFormat,
        temperature: float = 0.2,
        max_tokens: int = 1024,
    ) -> LLMResponse:
        """Executes a complete chat completion request.

        Args:
            messages: List of structured PromptMessages (system, user, assistant).
            response_format: ExpectedResponseFormat detailing constraints (TEXT, JSON).
            temperature: Sampling temperature for creativity.
            max_tokens: Maximum tokens to generate.

        Returns:
            The LLMResponse envelope.
        """
        pass

    def generate_stream(
        self,
        messages: List[PromptMessage],
        response_format: ExpectedResponseFormat,
        temperature: float = 0.2,
        max_tokens: int = 1024,
    ) -> Iterator[str]:
        """Executes a streaming chat completion, yielding text fragments.

        Raises:
            NotImplementedError: For stubs that do not support streaming.
        """
        raise NotImplementedError("Streaming is not implemented for this provider.")

    @abstractmethod
    def health_check(self) -> bool:
        """Tests API availability and credentials check. Returns True if healthy."""
        pass

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Returns the configured model version identifier."""
        pass
