"""Sparse BM25 Keyword Search Provider for ConstructionLens.

Provides exact keyword indexing and Okapi BM25 score calculation to complement
dense vector similarity search.
"""

import math
import re
from typing import List, Tuple, Dict, Set
from app.core.logging import logger


class BM25SearchProvider:
    """Okapi BM25 keyword search provider."""

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        """Initializes BM25 parameters.

        Args:
            k1: Term frequency saturation constant.
            b: Length normalization parameter.
        """
        self.k1 = k1
        self.b = b
        self.corpus_chunks: List[Dict[str, Any]] = []
        self.doc_lengths: List[int] = []
        self.avg_doc_len: float = 0.0
        self.idf: Dict[str, float] = {}

    def index_chunks(self, chunks: List[Dict[str, Any]]) -> None:
        """Indexes text chunks for BM25 keyword retrieval.

        Args:
            chunks: Collection of chunk dictionaries containing 'uuid' and 'text'.
        """
        if not chunks:
            return

        logger.info(f"Indexing {len(chunks)} text chunks into BM25 sparse keyword provider.")
        self.corpus_chunks = chunks
        self.doc_lengths = []
        doc_freqs: Dict[str, int] = {}
        num_docs = len(chunks)

        for chunk in chunks:
            text = chunk.get("text", "")
            words = set(re.findall(r"\w+", text.lower()))
            self.doc_lengths.append(len(words))
            
            for w in words:
                doc_freqs[w] = doc_freqs.get(w, 0) + 1

        self.avg_doc_len = sum(self.doc_lengths) / num_docs if num_docs > 0 else 0.0

        # Compute Inverse Document Frequency (IDF)
        self.idf = {}
        for word, freq in doc_freqs.items():
            self.idf[word] = math.log((num_docs - freq + 0.5) / (freq + 0.5) + 1.0)

    def search(self, query: str, top_k: int = 10) -> List[Tuple[str, float]]:
        """Executes BM25 keyword search for query string.

        Args:
            query: Query string text.
            top_k: Maximum number of matches to return.

        Returns:
            List of (chunk_uuid, bm25_score) tuples sorted by score descending.
        """
        if not self.corpus_chunks or not query:
            return []

        query_terms = re.findall(r"\w+", query.lower())
        scores: Dict[str, float] = {}

        for idx, chunk in enumerate(self.corpus_chunks):
            chunk_id = chunk.get("uuid") or f"chunk-{idx}"
            text_words = re.findall(r"\w+", chunk.get("text", "").lower())
            doc_len = self.doc_lengths[idx] if idx < len(self.doc_lengths) else len(text_words)

            score = 0.0
            for term in query_terms:
                if term not in self.idf:
                    continue
                tf = text_words.count(term)
                if tf == 0:
                    continue

                idf_val = self.idf[term]
                numerator = tf * (self.k1 + 1)
                denominator = tf + self.k1 * (1 - self.b + self.b * (doc_len / (self.avg_doc_len or 1.0)))
                score += idf_val * (numerator / denominator)

            if score > 0.0:
                scores[chunk_id] = score

        sorted_matches = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return sorted_matches[:top_k]
