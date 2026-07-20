"""Generation Orchestrator Service.

Coordinates prompt packaging, propagates source citations, and executes JSON output 
validations with automatic single-retry self-correction.
"""

import json
from typing import Optional

from app.core.logging import logger
from app.core.exceptions import GenerationError
from app.services.prompts.models import PromptPackage, ExpectedResponseFormat
from app.services.generation.models import LLMResponse
from app.services.generation.providers.base import LLMProvider


class GenerationService:
    """Orchestrates structured LLM prompt executions and response validations."""

    def __init__(self, provider: LLMProvider):
        """Initializes service.

        Args:
            provider: Concrete implementation of LLMProvider (e.g. GroqProvider).
        """
        self.provider = provider

    def generate(
        self,
        package: PromptPackage,
        temperature: float = 0.2,
        max_tokens: int = 1024,
    ) -> LLMResponse:
        """Dispatches prompt packages to LLM providers and validates outputs.

        If the expected format is JSON, it checks syntax and retries once if invalid.

        Args:
            package: The PromptPackage carrying messages and expected format.
            temperature: Sampling temperature.
            max_tokens: Maximum tokens count boundary.

        Returns:
            The valid LLMResponse.
        """
        logger.info(f"Generating LLM response. Format: {package.response_format}.")
        
        # 1. Dispatch execution
        response = self.provider.generate(
            messages=package.messages,
            response_format=package.response_format,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        # 2. Propagate citations from the PromptPackage metadata
        citations = package.metadata.get("citations") or []
        response.citations = citations

        # 3. Response Validation
        if package.response_format == ExpectedResponseFormat.JSON:
            try:
                # Attempt to parse raw answer as valid JSON
                json.loads(response.answer)
                logger.info("JSON output validated successfully.")
            except json.JSONDecodeError as err:
                logger.warning(
                    f"JSON validation check failed on first attempt. "
                    f"Retrying execution once. Error details: {err}"
                )
                
                # Perform a single retry
                response = self.provider.generate(
                    messages=package.messages,
                    response_format=package.response_format,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                response.citations = citations
                
                try:
                    # Validate the retried answer
                    json.loads(response.answer)
                    logger.info("JSON output validated successfully on retry attempt.")
                except json.JSONDecodeError as retry_err:
                    logger.error(
                        f"JSON validation check failed on retry attempt. "
                        f"Raising GenerationError. Raw answer: {response.answer}"
                    )
                    raise GenerationError(
                        message="LLM output failed structured JSON compliance parsing checks.",
                        details={"original_error": str(retry_err), "raw_answer": response.answer},
                    ) from retry_err

        return response
