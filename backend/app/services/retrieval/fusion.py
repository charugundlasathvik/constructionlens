"""Reciprocal Rank Fusion (RRF) Module for ConstructionLens.

Combines sparse BM25 keyword search ranks with dense vector similarity ranks.
"""

from typing import List, Dict, Tuple
from app.core.logging import logger
from app.services.retrieval.models import RetrievalCandidate


class ReciprocalRankFusion:
    """Combines candidate rankings from multiple search providers using RRF."""

    def fuse_rankings(
        self,
        dense_candidates: List[RetrievalCandidate],
        bm25_candidates: List[Tuple[str, float]],
        rrf_k: int = 60,
    ) -> List[RetrievalCandidate]:
        """Fuses dense vector candidates with BM25 matches using RRF scoring.

        Args:
            dense_candidates: Candidates returned from dense vector similarity search.
            bm25_candidates: Matches (chunk_uuid, bm25_score) returned from BM25 sparse search.
            rrf_k: Smoothing constant parameter (default 60).

        Returns:
            Re-ordered list of RetrievalCandidate elements with updated RRF scores.
        """
        if not bm25_candidates:
            return dense_candidates

        logger.info(
            f"Executing Reciprocal Rank Fusion across {len(dense_candidates)} dense "
            f"and {len(bm25_candidates)} BM25 candidates (k={rrf_k})."
        )
        
        rrf_scores: Dict[str, float] = {}
        candidate_map: Dict[str, RetrievalCandidate] = {}

        # 1. Rank position scoring for dense vector candidates
        for rank, candidate in enumerate(dense_candidates):
            cid = candidate.chunk_uuid
            candidate_map[cid] = candidate
            rrf_scores[cid] = rrf_scores.get(cid, 0.0) + (1.0 / (rrf_k + (rank + 1)))

        # 2. Rank position scoring for sparse BM25 candidates
        for rank, (cid, bm25_score) in enumerate(bm25_candidates):
            rrf_scores[cid] = rrf_scores.get(cid, 0.0) + (1.0 / (rrf_k + (rank + 1)))

        # Update candidate scores with fused RRF scores
        fused_candidates = []
        for cid, candidate in candidate_map.items():
            candidate.score = rrf_scores.get(cid, candidate.score)
            fused_candidates.append(candidate)

        # Sort by fused score descending
        fused_candidates.sort(key=lambda c: c.score, reverse=True)
        return fused_candidates
