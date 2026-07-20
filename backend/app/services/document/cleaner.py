"""Text Sanitization and Cleaning utilities for ConstructionLens.

Provides modular cleaning steps for normalized parsing of raw extracted text.
Allows assembling pipelines with custom steps (e.g., removing boilerplate,
footers, headers, duplicate metadata lines).
"""

import re
import unicodedata
from typing import List, Callable, Set
from app.core.logging import logger
from app.core.exceptions import CleaningError


class TextCleaner:
    """Configurable pipeline for sanitizing raw text from documents."""

    def __init__(self, steps: List[Callable[[str], str]] | None = None):
        """Initializes cleaner with a sequence of processing steps.

        Args:
            steps: List of callable string transformers. Defaults to a standard
                   production cleaning sequence if None.
        """
        if steps is not None:
            self.steps = steps
        else:
            # Default production pipeline
            self.steps = [
                self.normalize_unicode,
                self.remove_headers_footers,
                self.remove_repeated_lines,
                self.normalize_whitespace,
            ]

    def clean(self, text: str) -> str:
        """Executes the cleaning pipeline sequentially on the input text.

        Args:
            text: Raw string to clean.

        Returns:
            Sanitized, normalized string.

        Raises:
            CleaningError: If any pipeline step fails or returns invalid output.
        """
        if not text:
            return ""

        cleaned = text
        for step in self.steps:
            try:
                cleaned = step(cleaned)
            except Exception as e:
                logger.error(f"Text cleaning failed at step {step.__name__}: {e}")
                raise CleaningError(
                    message=f"Error sanitizing document text at step {step.__name__}",
                    details={"error": str(e)},
                ) from e
        return cleaned

    @staticmethod
    def normalize_unicode(text: str) -> str:
        """Normalizes unicode characters to standard compatibility form (NFKC)."""
        return unicodedata.normalize("NFKC", text)

    @staticmethod
    def normalize_whitespace(text: str) -> str:
        """Standardizes whitespaces and prevents redundant line breaks.
        
        Reduces multiple horizontal spaces to single spaces, and limits vertical
        line breaks to a maximum of two (preserving paragraph breaks).
        """
        # Replace carriage returns and vertical tabs first
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        
        # Replace 3 or more line breaks with exactly 2 (preserving paragraph spacing)
        text = re.sub(r"\n{3,}", "\n\n", text)
        
        # Normalize multiple horizontal spaces (but preserve double line breaks)
        lines = []
        for line in text.split("\n"):
            # Strip spaces at start and end of line, normalize intermediate spaces
            cleaned_line = re.sub(r"[ \t]+", " ", line).strip(" \t\r")
            lines.append(cleaned_line)
            
        return "\n".join(lines).strip(" \t\r\n")

    @staticmethod
    def remove_headers_footers(text: str) -> str:
        """Removes common structural page headers and footers using regex heuristics.
        
        Matches strings like 'Page X of Y', confidential notices, and layout dates.
        """
        # Patterns for common headers/footers
        patterns = [
            # Page references: e.g. "Page 12 of 100", "Page 5"
            r"(?i)^\s*page\s+\d+\s+of\s+\d+\s*$",
            r"(?i)^\s*page\s+\d+\s*$",
            r"^\s*\d+\s+of\s+\d+\s*$",
            # Confidentiality labels
            r"(?i)^\s*confidential\s*$",
            r"(?i)^\s*constructionlens\s+internal\s+use\s+only\s*$",
            r"(?i)^\s*draft\s+-\s+do\s+not\s+distribute\s*$",
            # Document metadata dates/timestamps: e.g., "2026-07-15 23:25:00"
            r"^\s*\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}(:\d{2})?\s*$",
        ]
        
        compiled_patterns = [re.compile(p) for p in patterns]
        
        lines = text.split("\n")
        filtered_lines = []
        
        for line in lines:
            stripped = line.strip()
            # If the line matches any header/footer patterns, skip it
            if any(pattern.match(stripped) for pattern in compiled_patterns):
                continue
            filtered_lines.append(line)
            
        return "\n".join(filtered_lines)

    @staticmethod
    def remove_repeated_lines(text: str) -> str:
        """Detects and removes repeating boilerplate lines across the document.
        
        Analyzes line frequencies and filters out short repeating strings
        (e.g., repeating logos or copyright notices) appearing more than 3 times,
        while preserving paragraphs and common headings.
        """
        lines = text.split("\n")
        if len(lines) < 5:  # Do not run frequency analysis on very small snippets
            return text

        # Count frequencies of non-empty lines
        frequencies = {}
        for line in lines:
            stripped = line.strip()
            if len(stripped) > 3:  # Only analyze lines with substance
                frequencies[stripped] = frequencies.get(stripped, 0) + 1

        # Boilerplate threshold: appears more than 3 times and is not too long
        # (Very long lines might be standard definitions, which we want to keep)
        boilerplate_lines: Set[str] = {
            line for line, count in frequencies.items() 
            if count > 3 and len(line) < 100
        }

        if not boilerplate_lines:
            return text

        filtered_lines = []
        for line in lines:
            if line.strip() in boilerplate_lines:
                # Log only the first time we skip a boilerplate line
                logger.debug(f"Removing boilerplate line: {line.strip()}")
                continue
            filtered_lines.append(line)

        return "\n".join(filtered_lines)
