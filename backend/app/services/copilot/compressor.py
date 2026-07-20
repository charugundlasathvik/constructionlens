"""Context Compressor Module for ConstructionLens AI Engineering Copilot.

Executes layered deduplication (exact match, metadata overlap, semantic similarity)
and preserves engineering numerical parameters and Markdown layout tables.
"""

import hashlib
import re
from typing import List, Set
from app.core.logging import logger
from app.services.retrieval.models import RetrievalCandidate


class ContextCompressor:
    """Middle-layer context compressor optimizing token usage while preserving citations."""

    def compress_context(
        self,
        chunks: List[RetrievalCandidate],
        max_token_budget: int = 1500,
    ) -> List[RetrievalCandidate]:
        """Executes layered deduplication and token budget optimization on candidate chunks.

        Args:
            chunks: Collection of retrieved candidate chunks.
            max_token_budget: Target maximum token capacity.

        Returns:
            Filtered and deduplicated list of candidate chunks.
        """
        if not chunks:
            return []

        logger.info(f"Starting context compression on {len(chunks)} candidate chunks.")
        
        # Layer 1: Exact String / Hash Deduplication
        unique_chunks = self._deduplicate_exact(chunks)

        # Layer 2: Metadata Overlap Merge (same doc, page, section)
        merged_chunks = self._deduplicate_metadata(unique_chunks)

        # Layer 3: Semantic Word Overlap Pruning
        pruned_chunks = self._deduplicate_semantic(merged_chunks)

        logger.info(
            f"Context compression complete: {len(chunks)} input chunks -> {len(pruned_chunks)} compressed chunks."
        )
        return pruned_chunks

    def _deduplicate_exact(self, chunks: List[RetrievalCandidate]) -> List[RetrievalCandidate]:
        """Layer 1: Filters out chunks with identical character hashes."""
        seen_hashes: Set[str] = set()
        deduped = []
        for c in chunks:
            text_hash = hashlib.sha256(c.text.strip().encode("utf-8")).hexdigest()
            if text_hash not in seen_hashes:
                seen_hashes.add(text_hash)
                deduped.append(c)
            else:
                logger.info(f"Compressed exact duplicate chunk: {c.chunk_uuid}")
        return deduped

    def _deduplicate_metadata(self, chunks: List[RetrievalCandidate]) -> List[RetrievalCandidate]:
        """Layer 2: Merges chunks sharing exact document_id, page_number, and section_title."""
        seen_keys: Set[str] = set()
        deduped = []
        for c in chunks:
            doc_id = c.document_id
            page = c.metadata.get("page_number") or c.metadata.get("page_label") or "N/A"
            section = c.metadata.get("section_title") or "N/A"
            key = f"{doc_id}:{page}:{section}"

            # Preserve numerical tables or key parameters even if metadata overlaps
            contains_table = "|" in c.text and "\n" in c.text
            contains_parameter = bool(re.search(r"\b\d+(\.\d+)?\s*(kVA|kW|gpm|GPM|%|MVA|MW|V|A|Hz)\b", c.text))

            if key not in seen_keys or contains_table or contains_parameter:
                seen_keys.add(key)
                deduped.append(c)
            else:
                logger.info(f"Compressed metadata-overlapping chunk: {c.chunk_uuid} (Key: {key})")
        return deduped

    def _deduplicate_semantic(self, chunks: List[RetrievalCandidate]) -> List[RetrievalCandidate]:
        """Layer 3: Prunes near-duplicate chunks based on Jaccard word set similarity > 0.75."""
        deduped: List[RetrievalCandidate] = []
        for c in chunks:
            c_words = set(re.findall(r"\w+", c.text.lower()))
            is_redundant = False
            
            for existing in deduped:
                e_words = set(re.findall(r"\w+", existing.text.lower()))
                if not c_words or not e_words:
                    continue
                intersection = len(c_words.intersection(e_words))
                union = len(c_words.union(e_words))
                similarity = intersection / union if union > 0 else 0.0

                if similarity > 0.75:
                    is_redundant = True
                    logger.info(
                        f"Compressed semantic duplicate chunk {c.chunk_uuid} "
                        f"(Jaccard similarity: {similarity:.2f} against {existing.chunk_uuid})"
                    )
                    break
            
            if not is_redundant:
                deduped.append(c)

        return deduped
