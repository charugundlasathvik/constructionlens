"""Unit tests for the Seed Document Ingestion Loader of ConstructionLens.

Verifies scanning backend/data/seed_documents/, logging on empty directory,
submitting files to the ingestion pipeline, and preventing duplicate processing.
"""

from pathlib import Path
import pytest
from app.services.document.seed import ingest_seed_documents, get_seed_documents_directory
from app.api.v1.routes.documents import _in_memory_docs


def test_get_seed_documents_directory_creation():
    seed_dir = get_seed_documents_directory()
    assert seed_dir is not None
    assert seed_dir.exists()
    assert seed_dir.is_dir()


def test_ingest_seed_documents_empty_directory(tmp_path):
    empty_dir = tmp_path / "seed_documents"
    empty_dir.mkdir()
    
    records = ingest_seed_documents(seed_dir=empty_dir)
    assert records == []


from unittest.mock import MagicMock, patch
from app.services.embedding.models import EmbeddingRecord, EmbeddingStatistics


def test_ingest_seed_documents_processing_file(tmp_path):
    seed_dir = tmp_path / "seed_documents"
    seed_dir.mkdir()
    
    sample_file = seed_dir / "sample_seed_spec.txt"
    sample_file.write_text(
        "Project Specification: Main Electrical Transformer\n"
        "The primary transformer capacity shall be rated at 2500 kVA minimum with 11kV step-down."
    )
    
    mock_embed_service = MagicMock()
    mock_record = EmbeddingRecord(
        chunk_uuid="chunk-seed-1",
        document_id="doc-seed-sample",
        embedding=[0.1] * 384,
        embedding_model="all-MiniLM-L6-v2",
        embedding_dimension=384,
        metadata={},
        text="Project Specification text"
    )
    mock_stats = MagicMock()
    mock_embed_service.generate_embeddings_batch.return_value = ([mock_record], mock_stats)
    
    with patch("app.services.document.seed.get_embedding_service", return_value=mock_embed_service):
        records = ingest_seed_documents(seed_dir=seed_dir)
        assert len(records) == 1
        assert records[0]["filename"] == "sample_seed_spec.txt"
        assert records[0]["status"] == "Indexed"
        assert records[0]["chunk_count"] > 0
        
        # Re-running on the same directory should skip already indexed files
        second_run = ingest_seed_documents(seed_dir=seed_dir)
        assert second_run == []
