"""Citation Formatter for Project Knowledge Copilot.

Deduplicates and groups source references. Organizes citation data into structured formats
detailing Document, Page, Section, and Chunk IDs.
"""

from typing import List, Dict, Any, Tuple

from app.core.logging import logger


class CitationFormatter:
    """Format and group source citations retrieved from the database context."""

    def format_citations(self, raw_citations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Deduplicates list of citation lookups by matching document, page, and chunk IDs.

        Args:
            raw_citations: Collection of citation lookups (e.g. from prompt packages or LLM outputs).

        Returns:
            Filtered list of unique formatted citation dictionaries.
        """
        if not raw_citations:
            return []

        logger.info(f"Formatting and grouping {len(raw_citations)} raw citations.")
        
        seen_keys = set()
        formatted_list: List[Dict[str, Any]] = []

        for cite in raw_citations:
            # Resolve fields supporting multiple key variations
            doc = cite.get("document_id") or cite.get("document") or "Unknown Document"
            page = cite.get("page") or cite.get("page_number") or "N/A"
            section = cite.get("section") or "General"
            chunk = cite.get("chunk_uuid") or cite.get("chunk") or "N/A"

            # Create a hashable unique key to identify duplicates
            unique_key = (doc, page, section, chunk)
            
            if unique_key not in seen_keys:
                seen_keys.add(unique_key)
                formatted_list.append({
                    "document": doc,
                    "page": page,
                    "section": section,
                    "chunk": chunk,
                })
                
        logger.info(f"Grouped duplicate citations: {len(raw_citations)} -> {len(formatted_list)} unique citations.")
        return formatted_list
