"""Unit tests for the DocumentProcessingService class.
"""

import pytest
from app.services.document.service import DocumentProcessingService
from app.services.document.models import RawDocument, DocumentProcessingConfig


def test_document_processing_pipeline():
    service = DocumentProcessingService()
    config = DocumentProcessingConfig(chunk_size=15, chunk_overlap=2, min_chunk_size=5)
    
    raw_content = (
        "Project document initialization.\n"
        "Page 1\n"
        "# Project Overview\n"
        "The ConstructionLens platform is a cloud-based project management intelligence system.\n"
        "\x0c"  # Form feed to trigger page 2
        "This is secondary page details.\n"
        "CONFIDENTIAL"
    )
    
    metadata = {
        "source_document": "overview.txt",
        "document_id": "test-doc-123"
    }
    
    raw_doc = RawDocument(content=raw_content, metadata=metadata)
    chunks = service.process_document(raw_doc, config=config)
    
    assert len(chunks) > 0
    
    # 1. Check metadata alignment
    for idx, chunk in enumerate(chunks):
        assert chunk.metadata.document_id == "test-doc-123"
        assert chunk.metadata.source_document == "overview.txt"
        assert chunk.metadata.chunk_index == idx
        
        # Check start/end offsets are clean and sliceable
        extracted_content = service.cleaner.clean(raw_content)[
            chunk.metadata.character_start:chunk.metadata.character_end
        ]
        assert extracted_content == chunk.content
        
        # Verify tokens count calculation matches
        assert chunk.metadata.token_count == service.token_counter.count_tokens(chunk.content)
        
    # 2. Check header removal & page lookup
    # "CONFIDENTIAL" and "Page 1" should be removed by cleaner
    # Let's inspect final chunks content
    combined_clean_content = " ".join([c.content for c in chunks])
    assert "CONFIDENTIAL" not in combined_clean_content
    assert "Page 1" not in combined_clean_content
    
    # Check page tracking
    # Any chunks representing the content after form-feed (\x0c) should be mapped to page 2
    page_two_found = False
    for chunk in chunks:
        if "secondary page" in chunk.content:
            assert chunk.metadata.page_number == 2
            page_two_found = True
    assert page_two_found
    
    # Check section title tracking
    # Chunks containing "cloud-based project management" should be associated with "Project Overview" heading
    section_found = False
    for chunk in chunks:
        if "ConstructionLens" in chunk.content:
            assert chunk.metadata.section_title == "Project Overview"
            section_found = True
    assert section_found
