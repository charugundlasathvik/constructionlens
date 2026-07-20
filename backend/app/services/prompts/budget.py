"""Token Budget Management Module for ConstructionLens.

Manages token counting, estimation, and budget threshold warnings across prompt packages.
"""

from typing import List, Optional
from app.core.logging import logger
from app.services.document.chunker import TokenCounter, TiktokenCounter
from app.services.prompts.models import PromptMessage


class TokenBudgetManager:
    """Calculates prompt token size and issues warnings on threshold overflows."""

    def __init__(self, token_counter: Optional[TokenCounter] = None):
        """Initializes budget manager.

        Args:
            token_counter: Optional TokenCounter backend. Defaults to TiktokenCounter.
        """
        self.token_counter = token_counter or TiktokenCounter()

    def estimate_message_tokens(self, message: PromptMessage) -> int:
        """Estimates token length of a single message including metadata or roles."""
        # Simple estimation: count text content + ~4 tokens overhead for role tag
        content_tokens = self.token_counter.count_tokens(message.content)
        role_tokens = self.token_counter.count_tokens(message.role)
        return content_tokens + role_tokens + 4

    def estimate_package_tokens(self, messages: List[PromptMessage]) -> int:
        """Calculates total token count for a collection of PromptMessages."""
        if not messages:
            return 0
            
        total = sum(self.estimate_message_tokens(m) for m in messages)
        # Add ~3 tokens overhead for the final assistant response start hook
        return total + 3

    def validate_budget(self, messages: List[PromptMessage], max_tokens: int) -> int:
        """Validates that a message collection fits within token boundaries.

        Logs a warning if the estimated count exceeds the threshold budget.

        Args:
            messages: List of PromptMessages.
            max_tokens: Target token boundary budget limit.

        Returns:
            The total estimated token count.
        """
        estimated = self.estimate_package_tokens(messages)
        if estimated > max_tokens:
            logger.warning(
                f"TOKEN LIMIT EXCEEDED: Proposed prompt message sequence is estimated "
                f"at {estimated} tokens, exceeding target budget limit of {max_tokens} tokens!"
            )
        else:
            logger.info(f"Token budget validated. Estimated prompt size: {estimated}/{max_tokens} tokens.")
            
        return estimated
