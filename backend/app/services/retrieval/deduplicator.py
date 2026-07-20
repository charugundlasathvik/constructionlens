"""Pluggable Deduplication Module for ConstructionLens.

Defines the contract for similarity strategies and implements Jaccard text overlap
comparisons to drop redundant candidate chunks.
"""

from abc import ABC, abstractmethod
from typing import List, Set
from app.core.logging import logger
from app.services.retrieval.models import RetrievalCandidate


class SimilarityStrategy(ABC):
    """Abstract Base Class specifying algorithms to compute text similarity."""

    @abstractmethod
    def similarity(self, text1: str, text2: str) -> float:
        """Calculates similarity coefficient between two strings.

        Returns:
            Float value representing similarity in range [0.0, 1.0].
        """
        pass


class JaccardSimilarityStrategy(SimilarityStrategy):
    """Computes Jaccard index (intersection over union) of word tokens."""

    def similarity(self, text1: str, text2: str) -> float:
        if not text1 or not text2:
            return 0.0

        # Tokenize by splitting words, lowercasing, and stripping non-alphanumeric chars
        words1 = self._tokenize(text1)
        words2 = self._tokenize(text2)

        if not words1 and not words2:
            return 0.0

        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union)

    def _tokenize(self, text: str) -> Set[str]:
        # Simple word tokenization
        words = text.lower().split()
        return {w.strip(".,;:?!()[]{}'\"`*-_|") for w in words if w.strip()}


class Deduplicator:
    """Consumes similarity strategies to filter redundant candidates."""

    def __init__(self, strategy: SimilarityStrategy, threshold: float = 0.7):
        """Initializes deduplicator.

        Args:
            strategy: Pluggable SimilarityStrategy (e.g. JaccardSimilarityStrategy).
            threshold: Similarity threshold above which a candidate is dropped.
        """
        self.strategy = strategy
        self.threshold = threshold

    def deduplicate(self, candidates: List[RetrievalCandidate]) -> List[RetrievalCandidate]:
        """Prunes candidates having high similarity to already selected candidates.

        Args:
            candidates: Ranked candidate list.

        Returns:
            Filtered list of diverse candidates.
        """
        if not candidates:
            return []

        unique_candidates: List[RetrievalCandidate] = []

        for candidate in candidates:
            is_redundant = False
            for selected in unique_candidates:
                score = self.strategy.similarity(candidate.text, selected.text)
                if score > self.threshold:
                    logger.info(
                        f"Pruning redundant candidate: {candidate.chunk_uuid} "
                        f"(Jaccard score: {score:.4f} against selected: {selected.chunk_uuid})"
                    )
                    is_redundant = True
                    break
            
            if not is_redundant:
                unique_candidates.append(candidate)

        return unique_candidates
