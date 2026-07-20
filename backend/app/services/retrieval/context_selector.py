"""Diverse Token-Budget Context Selector.

Aggregates similarity search candidates, runs round-robin document diversity selection,
verifies token limits, and sorts final selected chunks to restore reading order.
"""

from typing import List, Dict, Tuple
from app.core.logging import logger
from app.services.document.chunker import TokenCounter
from app.services.retrieval.models import RetrievalCandidate


class ContextSelector:
    """Selects and compiles final context blocks within token budgets."""

    def __init__(self, token_counter: TokenCounter):
        """Initializes selector with a token counter.

        Args:
            token_counter: Implementation of TokenCounter (e.g., TiktokenCounter).
        """
        self.token_counter = token_counter

    def select_context(
        self, candidates: List[RetrievalCandidate], max_tokens: int
    ) -> Tuple[List[RetrievalCandidate], int]:
        """Runs round-robin selection over distinct documents to maximize context diversity.

        Sorts final chosen blocks by document ID and chunk index to keep layout flow.

        Args:
            candidates: Ranked list of unique candidates.
            max_tokens: Maximum token budget allowed.

        Returns:
            Tuple of (List[RetrievalCandidate], total_estimated_tokens).
        """
        if not candidates:
            return [], 0

        # Group candidates by document_id to implement document diversity
        groups: Dict[str, List[RetrievalCandidate]] = {}
        for c in candidates:
            groups.setdefault(c.document_id, []).append(c)

        # Sort document groups by the highest score of their best candidate
        sorted_doc_ids = sorted(groups.keys(), key=lambda d: groups[d][0].score, reverse=True)
        
        selected: List[RetrievalCandidate] = []
        current_tokens = 0
        
        # Round-robin trackers
        indices = {doc_id: 0 for doc_id in sorted_doc_ids}
        active_docs = list(sorted_doc_ids)

        logger.info(f"Selecting context from {len(sorted_doc_ids)} distinct documents.")

        while active_docs:
            for doc_id in list(active_docs):
                idx = indices[doc_id]
                doc_candidates = groups[doc_id]
                
                if idx >= len(doc_candidates):
                    active_docs.remove(doc_id)
                    continue

                candidate = doc_candidates[idx]
                candidate_tokens = self.token_counter.count_tokens(candidate.text)

                if current_tokens + candidate_tokens <= max_tokens:
                    selected.append(candidate)
                    current_tokens += candidate_tokens
                    indices[doc_id] += 1
                else:
                    # Skip remaining candidates for this document as they won't fit
                    active_docs.remove(doc_id)

        # Sort the final selected list by document_id and chunk_index (from metadata)
        # to restore natural reading order and keep section flow
        selected.sort(key=lambda c: (c.document_id, c.metadata.get("chunk_index", 0)))
        
        logger.info(
            f"Selected {len(selected)} chunks representing {len(set(c.document_id for c in selected))} "
            f"documents. Estimated context size: {current_tokens}/{max_tokens} tokens."
        )
        return selected, current_tokens
