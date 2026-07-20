"""Context Expansion Module for ConstructionLens.

Provides tools to pull neighboring segments (previous/next paragraphs in source files)
to rebuild context when specific similarity candidates are short.
The initial version serves as a pass-through returning the original candidates.
"""

from typing import List
from app.core.logging import logger
from app.services.retrieval.models import RetrievalCandidate


class ContextExpander:
    """Expands candidate text fragments with neighboring segments for context."""

    def expand_context(self, candidates: List[RetrievalCandidate]) -> List[RetrievalCandidate]:
        """Resolves neighboring chunks and joins them if appropriate.

        Currently a pass-through returning the input list unchanged.
        """
        logger.info(f"ContextExpander executed for {len(candidates)} candidates (pass-through).")
        # In the future, this will query Supabase to fetch chunk_index - 1 and chunk_index + 1
        # to expand context for very short chunks.
        return candidates
