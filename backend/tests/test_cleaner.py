"""Unit tests for the TextCleaner class.
"""

import pytest
from app.services.document.cleaner import TextCleaner
from app.core.exceptions import CleaningError


def test_normalize_unicode():
    # Test NFKC normalization of ligatures (e.g., '\ufb01' -> 'fi')
    dirty = "The ﬁle is here."
    clean = TextCleaner.normalize_unicode(dirty)
    assert clean == "The file is here."


def test_normalize_whitespace():
    # Test multiple line breaks restricted to max 2, and double spaces resolved
    dirty = "Hello    World\n\n\n\nNew   Paragraph"
    clean = TextCleaner.normalize_whitespace(dirty)
    assert clean == "Hello World\n\nNew Paragraph"


def test_remove_headers_footers():
    # Test removing page numbers and confidentiality labels
    text = (
        "Project Design Document\n"
        "Page 1 of 5\n"
        "This is details about construction.\n"
        "CONFIDENTIAL\n"
        "Footer note."
    )
    clean = TextCleaner.remove_headers_footers(text)
    assert "Page 1 of 5" not in clean
    assert "CONFIDENTIAL" not in clean
    assert "Project Design Document" in clean
    assert "Footer note." in clean


def test_remove_repeated_lines():
    # Test frequency analysis filters out lines appearing > 3 times
    repeated_boilerplate = "Copyright ConstructionLens Inc."
    text = (
        f"Page 1 text content\n{repeated_boilerplate}\n"
        f"Page 2 text content\n{repeated_boilerplate}\n"
        f"Page 3 text content\n{repeated_boilerplate}\n"
        f"Page 4 text content\n{repeated_boilerplate}\n"
        "Standard concluding text."
    )
    clean = TextCleaner.remove_repeated_lines(text)
    assert repeated_boilerplate not in clean
    assert "Page 1 text content" in clean
    assert "Standard concluding text." in clean


def test_pipeline_clean():
    # Test complete sequence
    cleaner = TextCleaner()
    raw = "ﬁrst page\n\n\n\nCONFIDENTIAL\n\n  some   text  "
    result = cleaner.clean(raw)
    assert "first" in result
    assert "CONFIDENTIAL" not in result
    assert "some text" in result
