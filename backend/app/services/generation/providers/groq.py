"""Groq LLM Provider Implementation.

Wraps the Groq API SDK. Provides lazy client initialization, transient error retries,
execution timeouts, and response conversions.
"""

import time
from typing import List, Dict, Any, Optional

from app.core.config import settings
from app.core.logging import logger
from app.core.exceptions import GenerationError, ProviderUnavailableError, TimeoutError
from app.services.prompts.models import PromptMessage, ExpectedResponseFormat
from app.services.generation.models import LLMResponse
from app.services.generation.providers.base import LLMProvider


class GroqProvider(LLMProvider):
    """Groq API provider utilizing standard Llama and Mixtral models."""

    def __init__(self):
        """Initializes provider configs."""
        self._client = None
        self._model_name = settings.LLM_MODEL
        self._api_key = settings.GROQ_API_KEY

    @property
    def client(self):
        """Lazily instantiates the Groq SDK client."""
        if self._client is None:
            if not self._api_key:
                raise ProviderUnavailableError("Groq API Key is missing or empty in configuration settings.")
            try:
                import groq
                self._client = groq.Groq(api_key=self._api_key)
            except Exception as e:
                logger.error(f"Failed to initialize Groq API client: {e}")
                raise ProviderUnavailableError(
                    message="Failed to initialize Groq client connection.",
                    details={"original_error": str(e)},
                ) from e
        return self._client

    def generate(
        self,
        messages: List[PromptMessage],
        response_format: ExpectedResponseFormat,
        temperature: float = 0.2,
        max_tokens: int = 1024,
    ) -> LLMResponse:
        # Prepare message list for Groq client
        groq_messages = [{"role": m.role, "content": m.content} for m in messages]

        # Log details without outputting actual content for security/privacy
        logger.info(
            f"Dispatching completion to Groq (model: {self._model_name}, "
            f"messages: {len(messages)}, temp: {temperature})."
        )

        max_retries = 3
        backoff = 1.0
        
        # Import exceptions from groq SDK inside the method to support lazy-loading
        from groq import APIStatusError, APITimeoutError, APIConnectionError

        for attempt in range(max_retries):
            try:
                start_time = time.perf_counter()
                
                # Execute completion call
                completion = self.client.chat.completions.create(
                    model=self._model_name,
                    messages=groq_messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    response_format={"type": "json_object"} if response_format == ExpectedResponseFormat.JSON else None,
                    timeout=30.0,
                )
                
                latency = time.perf_counter() - start_time
                
                logger.info(
                    f"Groq execution success in {latency:.4f} seconds. "
                    f"Prompt tokens: {completion.usage.prompt_tokens}, "
                    f"Completion tokens: {completion.usage.completion_tokens}."
                )

                # Reconstruct LLMResponse
                usage_dict = {
                    "prompt_tokens": completion.usage.prompt_tokens,
                    "completion_tokens": completion.usage.completion_tokens,
                    "total_tokens": completion.usage.total_tokens,
                }
                
                return LLMResponse(
                    answer=completion.choices[0].message.content,
                    citations=[],  # Citations will be merged by the orchestrator service
                    usage=usage_dict,
                    latency=latency,
                    model=self._model_name,
                    finish_reason=completion.choices[0].finish_reason or "stop",
                    raw_response=completion.model_dump(),
                )

            except APITimeoutError as e:
                logger.warning(f"Groq API timeout (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt == max_retries - 1:
                    raise TimeoutError(
                        message="Groq API request timed out.",
                        details={"original_error": str(e)},
                    ) from e
                time.sleep(backoff)
                backoff *= 2

            except (APIStatusError, APIConnectionError) as e:
                is_transient = True
                status_code = getattr(e, "status_code", None)
                
                if isinstance(e, APIStatusError):
                    # Retrying only transient status codes (e.g. rate limits 429, server errors 5xx)
                    if status_code not in [429, 500, 502, 503, 504]:
                        is_transient = False

                if not is_transient:
                    logger.error(f"Groq API client error ({status_code}): {e}")
                    raise GenerationError(
                        message=f"Groq API returned client error: {e}",
                        details={"status_code": status_code},
                    ) from e

                logger.warning(f"Groq API transient connection failure (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt == max_retries - 1:
                    raise ProviderUnavailableError(
                        message="Groq API is temporarily unavailable.",
                        details={"original_error": str(e), "status_code": status_code},
                    ) from e
                
                time.sleep(backoff)
                backoff *= 2

        raise GenerationError("Failed to generate response after all retry attempts.")

    def health_check(self) -> bool:
        try:
            self.client.models.list()
            return True
        except Exception as e:
            logger.warning(f"Groq provider health check failed: {e}")
            return False

    @property
    def model_name(self) -> str:
        return self._model_name
