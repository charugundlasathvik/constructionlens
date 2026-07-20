"""Metadata Extraction and Mapping module for ConstructionLens.

Analyzes clean text to map document pages, extract section headings,
and compute accurate start/end coordinates of text chunks.
"""

import re
from typing import List, Tuple, Optional, Dict, Any
from app.services.document.models import ChunkMetadata, CleanDocument
from app.services.document.chunker import TokenCounter


class MetadataExtractor:
    """Helper class to extract and lookup layout metadata (pages, headings) from text."""

    def __init__(self, text: str):
        """Pre-scans the text to compile page and heading offset indices.

        Args:
            text: The full clean document string.
        """
        self.text = text
        self.headings_map = self._build_headings_map(text)
        self.page_map = self._build_page_map(text)

    def extract_metadata(
        self,
        chunk_text: str,
        chunk_index: int,
        start_search_offset: int,
        token_counter: TokenCounter,
        document_id: str,
        source_document: str,
    ) -> Tuple[ChunkMetadata, int]:
        """Generates rich ChunkMetadata for a text chunk.

        Locates the substring within the document starting from start_search_offset,
        resolves the page, section title, and token count.

        Returns:
            Tuple of (ChunkMetadata, next_search_offset).
        """
        # Find exact character boundaries in full clean text
        char_start = self.text.find(chunk_text, start_search_offset)
        if char_start == -1:
            # Fallback if there's a whitespace anomaly due to join characters
            char_start = start_search_offset
            char_end = char_start + len(chunk_text)
        else:
            char_end = char_start + len(chunk_text)

        # Lookup page and section heading for char_start
        page_number = self._lookup_page_number(char_start)
        section_title = self._lookup_section_title(char_start)
        
        # Calculate tokens
        tokens = token_counter.count_tokens(chunk_text)

        # Detect Table of Contents (TOC) pattern
        is_toc = self._detect_is_toc(chunk_text, page_number, section_title)

        # Resolve rich EPC taxonomy fields
        doc_type, discipline = self._resolve_taxonomy(source_document)

        metadata = ChunkMetadata(
            document_id=document_id,
            chunk_index=chunk_index,
            page_number=page_number,
            section_title=section_title,
            character_start=char_start,
            character_end=char_end,
            token_count=tokens,
            source_document=source_document,
            is_toc=is_toc,
            document_type=doc_type,
            discipline=discipline,
        )

        # Return metadata and updated offset to progress search forward (uses char_start to support overlaps)
        return metadata, char_start

    def _build_headings_map(self, text: str) -> List[Tuple[int, str]]:
        """Maps character offsets to section titles line-by-line."""
        headings = []
        offset = 0
        for line in text.split("\n"):
            stripped = line.strip()
            # Rule 1: Markdown headings (e.g. "# Heading 1")
            if stripped.startswith("#"):
                title = stripped.lstrip("#").strip()
                headings.append((offset, title))
            # Rule 2: Short uppercase lines indicating structural chapters
            elif len(stripped) > 3 and len(stripped) < 80 and stripped.isupper() and any(c.isalpha() for c in stripped):
                headings.append((offset, stripped))
            offset += len(line) + 1 # +1 for newline character
        return headings

    def _build_page_map(self, text: str) -> List[Tuple[int, int]]:
        """Maps character offsets to page numbers."""
        page_map = []
        offset = 0
        
        # Method A: Form-feed breaks (\x0c)
        if "\x0c" in text:
            pages = text.split("\x0c")
            for idx, page_content in enumerate(pages):
                page_map.append((offset, idx + 1))
                offset += len(page_content) + 1
            return page_map

        # Method B: Regex page identifiers (e.g. "--- Page 5 ---", "[Page 12]", "Page 3")
        pattern = re.compile(
            r"(?i)(?:---\s*Page\s+(\d+)\s*---|\[Page\s+(\d+)\]|\bPage\s+(\d+)\b)"
        )
        for match in pattern.finditer(text):
            p_str = match.group(1) or match.group(2) or match.group(3)
            try:
                p_num = int(p_str)
                page_map.append((match.start(), p_num))
            except ValueError:
                continue

        # Ensure sorted list
        page_map.sort(key=lambda x: x[0])
        return page_map

    def _lookup_page_number(self, char_idx: int) -> Optional[int]:
        """Returns the page number containing the given character index."""
        if not self.page_map:
            return None
            
        current_page = 1
        for start_offset, page_num in self.page_map:
            if char_idx >= start_offset:
                current_page = page_num
            else:
                break
        return current_page

    def _lookup_section_title(self, char_idx: int) -> Optional[str]:
        """Returns the title of the heading preceding the given character index."""
        if not self.headings_map:
            return None
            
        current_heading = None
        for start_offset, title in self.headings_map:
            if char_idx >= start_offset:
                current_heading = title
            else:
                break
        return current_heading

    def _detect_is_toc(
        self,
        chunk_text: str,
        page_number: Optional[int],
        section_title: Optional[str],
    ) -> bool:
        """Detects whether chunk text represents a Table of Contents page or outline index."""
        # Rule 1: Explicit Table of Contents text or section title
        if section_title and re.search(r"(?i)table of contents|contents", section_title):
            return True

        if re.search(r"(?i)table of contents", chunk_text[:300]):
            return True

        # Rule 2: Page 3/4 with dot-leaders or section number listings
        if page_number in (3, 4):
            dot_leader_count = len(re.findall(r"\.{3,}\s*\d+", chunk_text))
            section_list_count = len(re.findall(r"\b\d+\.0\b", chunk_text))
            if dot_leader_count >= 2 or section_list_count >= 3:
                return True

        return False

    def _resolve_taxonomy(self, source_document: str) -> Tuple[Optional[str], Optional[str]]:
        """Resolves (document_type, discipline) from source document filename."""
        doc_lower = source_document.lower()
        if "el-2026" in doc_lower or "electrical" in doc_lower:
            return "Specification", "Electrical"
        elif "mc-2026" in doc_lower or "mechanical" in doc_lower or "cooling" in doc_lower:
            return "Specification", "Mechanical"
        elif "ps-2026" in doc_lower or "schedule" in doc_lower or "procurement" in doc_lower:
            return "Procurement Register", "Project Controls"
        elif "submittal" in doc_lower:
            return "Submittal", "Vendor"
        return "Specification", "Engineering"
