"""Unit tests for the RecursiveTokenChunker class.
"""

import pytest
from app.services.document.chunker import RecursiveTokenChunker, TiktokenCounter
from app.services.document.models import DocumentProcessingConfig


# Helper to instantiate standard config and chunker
@pytest.fixture
def test_setup():
    counter = TiktokenCounter("cl100k_base")
    chunker = RecursiveTokenChunker(counter)
    return chunker, counter


def test_chunk_size_adherence(test_setup):
    chunker, counter = test_setup
    config = DocumentProcessingConfig(chunk_size=10, chunk_overlap=0, min_chunk_size=0)
    
    # A text block which contains more tokens than the chunk limit
    text = "This is a long sentence that should definitely be split into multiple smaller chunks."
    chunks = chunker.chunk_text(text, config)
    
    assert len(chunks) > 1
    for chunk in chunks:
        tokens = counter.count_tokens(chunk)
        assert tokens <= config.chunk_size


def test_chunk_overlap(test_setup):
    chunker, counter = test_setup
    config = DocumentProcessingConfig(chunk_size=15, chunk_overlap=5, min_chunk_size=0)
    
    text = (
        "Paragraph number one contains a set of text.\n\n"
        "Paragraph number two contains another set of text."
    )
    chunks = chunker.chunk_text(text, config)
    
    # Since size is 15 tokens, and paragraph one is around 9 tokens, paragraph two is 9 tokens,
    # they won't fit together (9+9 = 18 > 15). So they split.
    # The second chunk should carry over some words from chunk one as overlap.
    assert len(chunks) == 2
    # Check that some text from the end of chunk 1 is in chunk 2
    assert "one" in chunks[1] or "contains" in chunks[1]


def test_preserve_headings(test_setup):
    chunker, counter = test_setup
    config = DocumentProcessingConfig(chunk_size=20, chunk_overlap=0, preserve_headings=True)
    
    text = (
        "This is brief preceding text in paragraph one.\n\n"
        "# Section Two Title\n\n"
        "This is the detailed information corresponding to section two."
    )
    chunks = chunker.chunk_text(text, config)
    
    assert len(chunks) >= 2
    # The heading "# Section Two Title" should be at the start of its chunk
    # instead of appended at the end of the first chunk.
    # So we find the chunk containing the heading and check if it starts with it.
    heading_found = False
    for chunk in chunks:
        if "# Section Two" in chunk:
            heading_found = True
            assert chunk.startswith("# Section Two Title")
    assert heading_found


def test_preserve_tables(test_setup):
    chunker, counter = test_setup
    # Set chunk size small to force splits, but table should stay intact
    config = DocumentProcessingConfig(chunk_size=25, chunk_overlap=0, preserve_tables=True)
    
    table_text = (
        "Here is a table:\n"
        "| Header 1 | Header 2 |\n"
        "|---|---|\n"
        "| Data A | Data B |\n"
        "| Data C | Data D |"
    )
    chunks = chunker.chunk_text(table_text, config)
    
    # Check that the table lines are kept in a single chunk
    table_in_single_chunk = False
    for chunk in chunks:
        if "| Header 1 |" in chunk:
            table_in_single_chunk = True
            assert "| Data C |" in chunk
    assert table_in_single_chunk
