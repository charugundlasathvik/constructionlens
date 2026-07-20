"""Tokenizer-Agnostic Recursive Token Chunker for ConstructionLens.

Splits text into chunks of optimal token length using a recursive algorithm.
Maintains context via overlapping windows, preserves section headings, 
and avoids splitting inside markdown tables.
"""

from abc import ABC, abstractmethod
from typing import List, Tuple
import re

from app.core.logging import logger
from app.core.exceptions import ChunkingError
from app.services.document.models import DocumentProcessingConfig


class TokenCounter(ABC):
    """Abstract interface for token counters."""

    @abstractmethod
    def count_tokens(self, text: str) -> int:
        """Returns the number of tokens in the given text string."""
        pass


class TiktokenCounter(TokenCounter):
    """Token counter implementation wrapping tiktoken."""

    def __init__(self, encoding_name: str = "cl100k_base"):
        """Initializes tiktoken encoder.

        Args:
            encoding_name: Name of the tiktoken encoding to load (default cl100k_base).
        """
        try:
            import tiktoken
            self.encoding = tiktoken.get_encoding(encoding_name)
        except ImportError:
            logger.warning("tiktoken library not found. Falling back to word approximation.")
            self.encoding = None
        except Exception as e:
            logger.error(f"Failed to load tiktoken encoding '{encoding_name}': {e}")
            self.encoding = None

    def count_tokens(self, text: str) -> int:
        if not text:
            return 0
        if self.encoding:
            return len(self.encoding.encode(text))
        # Fallback word-based tokenizer approximation (~1.3 words per token)
        words = text.split()
        return int(len(words) * 1.3)


class RecursiveTokenChunker:
    """Recursively splits text using separators while keeping chunks below token limits."""

    def __init__(self, token_counter: TokenCounter):
        """Initializes chunker with a token counter.

        Args:
            token_counter: Implementation of TokenCounter used to measure chunk sizes.
        """
        self.token_counter = token_counter
        # Hierarchical separators from largest to smallest
        self.separators = ["\n\n", "\n", " ", ""]
        self.clean_text = ""

    def chunk_text(self, text: str, config: DocumentProcessingConfig) -> List[str]:
        """Splits the text into chunks based on the provided configuration.

        Args:
            text: Normalized document text.
            config: Centralized pipeline configuration settings.

        Returns:
            List of chunked text strings.

        Raises:
            ChunkingError: If splitting fails.
        """
        if not text or not text.strip():
            return []

        try:
            self.clean_text = text
            # Step 1: Split into atomic parts that fit or cannot be split further
            atomic_parts = self._split_to_atomic_parts(text, 0, config)
            
            # Step 2: Merge atomic parts into chunks
            raw_chunks = self._merge_parts(atomic_parts, config)
            
            # Filter empty or whitespace-only chunks
            cleaned_chunks = [c.strip() for c in raw_chunks if c.strip()]
            
            # Filter by minimum token size, unless it's the only chunk
            if len(cleaned_chunks) > 1:
                filtered_chunks = []
                for chunk in cleaned_chunks:
                    tokens = self.token_counter.count_tokens(chunk)
                    if tokens >= config.min_chunk_size:
                        filtered_chunks.append(chunk)
                
                # If everything got filtered out, return the original raw chunks to prevent data loss
                return filtered_chunks if filtered_chunks else cleaned_chunks
                
            return cleaned_chunks
        except Exception as e:
            logger.error(f"Error during recursive token chunking: {e}")
            raise ChunkingError(
                message="Failed to segment text into token chunks.",
                details={"error": str(e)}
            ) from e

    def _split_to_atomic_parts(self, text: str, separator_index: int, config: DocumentProcessingConfig) -> List[str]:
        """Internal helper to split text recursively into flat atomic segments."""
        total_tokens = self.token_counter.count_tokens(text)
        if total_tokens <= config.chunk_size:
            return [text]

        # Edge case: ran out of separators to split on, must hard-slice
        if separator_index >= len(self.separators):
            return self._force_slice(text, config.chunk_size)

        separator = self.separators[separator_index]

        # Table preservation rule: if we are at space/character splits and it is a table, do not split it
        if config.preserve_tables and self._is_table(text) and separator in (" ", ""):
            return [text]

        # Split text into elements using the separator
        parts = self._split_by_separator(text, separator, config.preserve_tables)

        atomic_parts = []
        for part in parts:
            if not part:
                continue
            part_tokens = self.token_counter.count_tokens(part)
            if part_tokens > config.chunk_size:
                # Recursively split this large part using the next separator
                sub_parts = self._split_to_atomic_parts(part, separator_index + 1, config)
                atomic_parts.extend(sub_parts)
            else:
                atomic_parts.append(part)

        return atomic_parts

    def _split_by_separator(self, text: str, separator: str, preserve_tables: bool) -> List[str]:
        """Splits text on separator, with optional heuristics to preserve tables."""
        if not separator:
            # Character-level split
            return list(text)

        if separator == "\n" and preserve_tables:
            return self._split_by_newlines_preserving_tables(text)

        # Standard split
        if separator == "\n\n":
            return text.split("\n\n")
        elif separator == "\n":
            return text.split("\n")
        elif separator == " ":
            return text.split(" ")
        
        return text.split(separator)

    def _split_by_newlines_preserving_tables(self, text: str) -> List[str]:
        """Splits a block of text by newlines, but groups table rows together."""
        lines = text.split("\n")
        split_parts = []
        current_table = []

        for line in lines:
            # Simple markdown table row heuristic (contains '|' and is not a header underline)
            if "|" in line:
                current_table.append(line)
            else:
                if current_table:
                    # Flush accumulated table lines
                    split_parts.append("\n".join(current_table))
                    current_table = []
                split_parts.append(line)

        if current_table:
            split_parts.append("\n".join(current_table))

        return split_parts

    def _is_heading(self, text: str) -> bool:
        """Determines if a text fragment represents a section header/heading."""
        stripped = text.strip()
        if not stripped:
            return False
        # Markdown heading syntax
        if stripped.startswith("#"):
            return True
        # Short fully-uppercase lines (often used as PDF headings)
        if len(stripped) < 80 and stripped.isupper() and any(c.isalpha() for c in stripped):
            return True
        return False

    def _is_table(self, text: str) -> bool:
        """Checks if the text contains a markdown table structure."""
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        if len(lines) < 2:
            return False
        # Check if at least 50% of non-empty lines contain '|'
        table_lines = sum(1 for l in lines if "|" in l)
        return table_lines / len(lines) >= 0.5

    def _merge_parts(self, parts: List[str], config: DocumentProcessingConfig) -> List[str]:
        """Combines atomic parts into chunks, respecting max tokens and overlap."""
        merged_chunks = []
        current_chunk_parts = []
        current_tokens = 0

        for part in parts:
            if not part:
                continue
            
            part_tokens = self.token_counter.count_tokens(part)

            # Check if we need to flush because of heading preservation or size limit
            heading_flush = config.preserve_headings and self._is_heading(part) and current_chunk_parts
            size_flush = current_tokens + part_tokens > config.chunk_size
            
            if heading_flush or size_flush:
                if current_chunk_parts:
                    merged_chunks.append(self._join_parts(current_chunk_parts))
                # Reset to overlap
                current_chunk_parts = self._get_overlap_parts(current_chunk_parts, config.chunk_overlap)
                current_tokens = sum(self.token_counter.count_tokens(p) for p in current_chunk_parts)
                
                # If adding the part to overlap still exceeds the size, discard the overlap
                if current_tokens + part_tokens > config.chunk_size:
                    current_chunk_parts = []
                    current_tokens = 0

            current_chunk_parts.append(part)
            current_tokens += part_tokens

        # Flush final chunk
        if current_chunk_parts:
            merged_chunks.append(self._join_parts(current_chunk_parts))

        return merged_chunks

    def _join_parts(self, parts: List[str]) -> str:
        """Reconstructs the joined text using the original spacing in clean_text."""
        if not parts:
            return ""
        if len(parts) == 1:
            return parts[0]
            
        joined = parts[0]
        for part in parts[1:]:
            # Find the transition in the original clean text to extract the exact separators
            idx1 = self.clean_text.find(joined)
            if idx1 != -1:
                idx2 = self.clean_text.find(part, idx1 + len(joined))
                if idx2 != -1:
                    separator = self.clean_text[idx1 + len(joined):idx2]
                    joined += separator + part
                    continue
            # Fallback joiner
            joined += "\n" + part
        return joined

    def _get_overlap_parts(self, previous_parts: List[str], target_overlap_tokens: int) -> List[str]:
        """Selects the last N parts from the previous chunk to serve as overlap."""
        if target_overlap_tokens <= 0 or not previous_parts:
            return []

        overlap_parts = []
        overlap_tokens = 0
        
        # Backtrack from the end of the previous parts
        for part in reversed(previous_parts):
            tokens = self.token_counter.count_tokens(part)
            if overlap_tokens + tokens <= target_overlap_tokens:
                overlap_parts.insert(0, part)
                overlap_tokens += tokens
            else:
                # Guarantee some overlap context if the single last part exceeds overlap budget
                if not overlap_parts:
                    overlap_parts.append(part)
                break
                
        return overlap_parts

    def _force_slice(self, text: str, chunk_size: int) -> List[str]:
        """Fallback slicing mechanism when no separators can segment the string."""
        chunks = []
        char_idx = 0
        approx_char_limit = chunk_size * 4 # ~4 chars per token
        
        while char_idx < len(text):
            chunks.append(text[char_idx:char_idx + approx_char_limit])
            char_idx += approx_char_limit
            
        return chunks
