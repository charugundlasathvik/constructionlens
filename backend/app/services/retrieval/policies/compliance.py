"""Regulatory Compliance Search Policy.

Configured for strict auditing and code verification. Features high similarity thresholds
and a larger context token budget to capture detailed legal or technical text clauses.
"""

from typing import Dict, Any
from app.services.retrieval.policies.base import RetrievalPolicy


class CompliancePolicy(RetrievalPolicy):
    """Retrieval policy optimized for legal, code, or engineering compliance checks."""

    @property
    def top_k(self) -> int:
        return 12

    @property
    def max_context_tokens(self) -> int:
        return 3000

    @property
    def minimum_similarity(self) -> float:
        # High similarity threshold to guarantee relevance and limit false positives
        return 0.6

    @property
    def enable_deduplication(self) -> bool:
        return True

    @property
    def enable_reranking(self) -> bool:
        return True

    @property
    def default_filters(self) -> Dict[str, Any]:
        # Targets technical or official document classifications by default if needed
        return {}
