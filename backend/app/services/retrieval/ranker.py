"""Ranking Pipeline Architecture for ConstructionLens.

Defines base scoring structures and coordinates executing sequential ranking stages.
Currently implements a VectorSimilarityRanker, with hooks to extend other rankers.
"""

from abc import ABC, abstractmethod
from typing import List

from app.core.logging import logger
from app.services.retrieval.models import RetrievalCandidate


class BaseRanker(ABC):
    """Abstract Base Class specifying operations for ranking candidates."""

    @abstractmethod
    def rank(self, candidates: List[RetrievalCandidate], query: str) -> List[RetrievalCandidate]:
        """Calculates ranks and re-orders candidate lists.

        Args:
            candidates: Collection of retrieved candidate elements.
            query: Normalized query string.

        Returns:
            Ordered list of candidates.
        """
        pass


class VectorSimilarityRanker(BaseRanker):
    """Orders candidates by vector similarity score descending, applying demotion penalties to Table of Contents chunks."""

    def rank(self, candidates: List[RetrievalCandidate], query: str) -> List[RetrievalCandidate]:
        logger.info(f"Executing VectorSimilarityRanker for {len(candidates)} items.")
        
        adjusted_candidates = []
        for c in candidates:
            adjusted_score = c.score
            is_toc = c.metadata.get("is_toc", False)
            if is_toc:
                adjusted_score *= 0.70
                logger.info(
                    f"Demoted Table of Contents chunk {c.chunk_uuid} "
                    f"(Original score: {c.score:.4f} -> Adjusted: {adjusted_score:.4f})"
                )
            adjusted_candidates.append((c, adjusted_score))

        # Sort by adjusted score descending
        adjusted_candidates.sort(key=lambda item: item[1], reverse=True)
        return [item[0] for item in adjusted_candidates]


class RankingPipeline:
    """Coordinates execution of sequential ranking and scoring phases."""

    def __init__(self, rankers: List[BaseRanker] | None = None):
        """Initializes pipeline.

        Args:
            rankers: Optional list of rankers to register at startup.
        """
        self.rankers: List[BaseRanker] = rankers or []

    def add_ranker(self, ranker: BaseRanker) -> None:
        """Appends a ranking stage to the pipeline."""
        self.rankers.append(ranker)

    def rank(self, candidates: List[RetrievalCandidate], query: str) -> List[RetrievalCandidate]:
        if not candidates:
            return []

        logger.info(f"Starting ranking pipeline (stages: {len(self.rankers)}).")
        
        ranked_list = list(candidates)
        for stage_index, ranker in enumerate(self.rankers):
            logger.info(f"Running ranking stage {stage_index + 1}: {ranker.__class__.__name__}")
            ranked_list = ranker.rank(ranked_list, query)
            
        return ranked_list
