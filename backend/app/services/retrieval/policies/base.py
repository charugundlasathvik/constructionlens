"""Base Retrieval Policy Contract.

Defines the interface that configures search parameters, scoring models,
and context allocation budgets based on query intents.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class RetrievalPolicy(ABC):
    """Abstract Base Class specifying search execution configurations."""

    @property
    @abstractmethod
    def top_k(self) -> int:
        """Maximum number of vectors to fetch from database search."""
        pass

    @property
    @abstractmethod
    def max_context_tokens(self) -> int:
        """Target maximum token budget allocated for LLM context injection."""
        pass

    @property
    @abstractmethod
    def minimum_similarity(self) -> float:
        """Similarity score threshold below which candidate chunks are ignored."""
        pass

    @property
    @abstractmethod
    def enable_deduplication(self) -> bool:
        """If True, filters out near-duplicate chunks."""
        pass

    @property
    @abstractmethod
    def enable_reranking(self) -> bool:
        """If True, executes reranking pipeline steps."""
        pass

    @property
    @abstractmethod
    def default_filters(self) -> Dict[str, Any]:
        """Returns standard metadata filters specific to this policy."""
        pass
