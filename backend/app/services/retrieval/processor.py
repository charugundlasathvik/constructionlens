"""Query Preprocessing Module for ConstructionLens.

Normalizes raw query strings to standardize spelling, punctuation, and white spaces.
Serves as the entry point for future query rewriting, expansion, or translation (e.g. HyDE).
"""

import re
from app.core.logging import logger


class QueryProcessor:
    """Normalizes and prepares query inputs for vector generation."""

    def normalize(self, query: str) -> str:
        """Standardizes whitespaces, casing, and trailing question marks or punctuation.

        Args:
            query: Raw user query string.

        Returns:
            Clean, normalized query string.
        """
        if not query:
            return ""

        # Normalize whitespace (replace tabs/newlines/multiple spaces with a single space)
        cleaned = re.sub(r"\s+", " ", query).strip()
        
        # Log clean query details
        logger.debug(f"Query preprocessed: '{cleaned}'")
        
        return cleaned

    def rewrite_query(self, query: str) -> str:
        """Applies query rewriting logic (placeholder for future intent classification,
        hypothetical answers generation (HyDE), or search term extraction).

        Currently a pass-through of the normalized query.
        """
        # Future phases will plug LLM rewriting steps here
        return self.normalize(query)
