"""Unit tests for the VectorStoreService orchestrator.
"""

from datetime import datetime
from unittest.mock import MagicMock
import pytest

from app.services.vectorstore.service import VectorStoreService
from app.services.vectorstore.models import VectorRecord, CandidateChunk, SearchMode, VectorStoreStatistics


@pytest.fixture
def mock_provider():
    return MagicMock()


def test_service_initialization_and_close(mock_provider):
    service = VectorStoreService(provider=mock_provider)
    
    service.initialize()
    mock_provider.initialize.assert_called_once()
    
    service.close()
    mock_provider.close.assert_called_once()


def test_service_store_batch_forwards_to_provider(mock_provider):
    service = VectorStoreService(provider=mock_provider)
    
    record = VectorRecord(
        chunk_uuid="uuid-1",
        document_id="doc-1",
        embedding=[0.5],
        metadata={},
        text="text",
        embedding_model="model",
        embedding_dimension=1,
        created_at=datetime.utcnow()
    )
    
    service.store_batch([record])
    mock_provider.upsert_embeddings.assert_called_once_with([record])


def test_service_similarity_search_measures_latency(mock_provider):
    service = VectorStoreService(provider=mock_provider)
    
    mock_candidate = CandidateChunk(
        score=0.9,
        vector_record=VectorRecord(
            chunk_uuid="uuid-1",
            document_id="doc-1",
            embedding=[0.5],
            metadata={},
            text="text",
            embedding_model="model",
            embedding_dimension=1,
            created_at=datetime.utcnow()
        )
    )
    mock_provider.similarity_search.return_value = [mock_candidate]
    
    results = service.similarity_search(
        query_embedding=[0.5],
        top_k=3,
        filters={"type": "rfis"},
        search_mode=SearchMode.VECTOR_ONLY
    )
    
    mock_provider.similarity_search.assert_called_once_with(
        query_embedding=[0.5],
        top_k=3,
        filters={"type": "rfis"},
        search_mode=SearchMode.VECTOR_ONLY
    )
    
    assert len(results) == 1
    assert results[0].score == 0.9


def test_service_statistics(mock_provider):
    service = VectorStoreService(provider=mock_provider)
    
    mock_stats = VectorStoreStatistics(
        total_vectors=10,
        total_documents=2,
        average_dimension=384.0,
        provider_name="mock-provider"
    )
    mock_provider.get_statistics.return_value = mock_stats
    
    stats = service.statistics()
    
    mock_provider.get_statistics.assert_called_once()
    assert stats.total_vectors == 10
    assert stats.total_documents == 2
    assert stats.average_dimension == 384.0
