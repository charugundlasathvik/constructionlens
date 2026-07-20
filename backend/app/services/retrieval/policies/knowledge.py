"""Knowledge Search Policy.

Configured for general Q&A query intents. Focuses on high recall and diverse content coverage.
"""

from typing import Dict, Any
from app.services.retrieval.policies.base import RetrievalPolicy


class KnowledgePolicy(RetrievalPolicy):
    """Retrieval policy optimized for generic project Q&A search queries."""

    @property
    def top_k(self) -> int:
        return 8

    @property
    def max_context_tokens(self) -> int:
        return 2000

    @property
    def minimum_similarity(self) -> float:
        # Lower threshold to capture broader semantic matches
        return 0.4

    @property
    def enable_deduplication(self) -> bool:
        return True

    @property
    def enable_reranking(self) -> bool:
        return True

    @property
    def default_filters(self) -> Dict[str, Any]:
        return {}
