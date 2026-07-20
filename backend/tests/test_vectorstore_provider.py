"""Unit tests for the SupabasePgVectorProvider.

Mocks the Supabase client connection responses to verify database logic without live I/O.
"""

from datetime import datetime
from unittest.mock import MagicMock
import pytest

from app.services.vectorstore.providers.supabase_pgvector import SupabasePgVectorProvider
from app.services.vectorstore.models import VectorRecord, CandidateChunk, SearchMode
from app.core.exceptions import VectorInsertError, VectorSearchError, VectorStoreError


@pytest.fixture
def mock_supabase(monkeypatch):
    mock_client = MagicMock()
    # Replace the supabase singleton in the provider module with the mock client
    monkeypatch.setattr("app.services.vectorstore.providers.supabase_pgvector.supabase", mock_client)
    return mock_client


def test_provider_initialization_health(mock_supabase):
    provider = SupabasePgVectorProvider()
    
    # Mock health check chain: client.table().select().limit().execute()
    mock_table = mock_supabase.table.return_value
    mock_select = mock_table.select.return_value
    mock_limit = mock_select.limit.return_value
    mock_limit.execute.return_value = MagicMock()
    
    provider.initialize()
    
    mock_supabase.table.assert_called_with("chunks")
    mock_table.select.assert_called_with("id")


def test_batch_upsert_embeddings(mock_supabase):
    provider = SupabasePgVectorProvider()
    
    mock_table = mock_supabase.table.return_value
    mock_upsert = mock_table.upsert.return_value
    mock_execute = mock_upsert.execute.return_value
    mock_execute.data = []
    
    record = VectorRecord(
        chunk_uuid="chunk-uuid-123",
        document_id="doc-uuid-456",
        embedding=[0.1, -0.2, 0.3],
        metadata={"page": 1},
        text="Sample chunk content.",
        embedding_model="mock-model",
        embedding_dimension=3,
        created_at=datetime.utcnow()
    )
    
    provider.upsert_embeddings([record])
    
    mock_supabase.table.assert_called_with("chunks")
    mock_table.upsert.assert_called_once()
    upsert_arg = mock_table.upsert.call_args[0][0]
    assert len(upsert_arg) == 1
    assert upsert_arg[0]["id"] == "chunk-uuid-123"
    assert upsert_arg[0]["embedding"] == [0.1, -0.2, 0.3]


def test_upsert_database_error_mapping(mock_supabase):
    provider = SupabasePgVectorProvider()
    
    mock_table = mock_supabase.table.return_value
    mock_upsert = mock_table.upsert.return_value
    # Simulate DB write exception
    mock_upsert.execute.side_effect = Exception("Write transaction aborted.")
    
    record = VectorRecord(
        chunk_uuid="chunk-1",
        document_id="doc-1",
        embedding=[0.1],
        metadata={},
        text="text",
        embedding_model="model",
        embedding_dimension=1,
        created_at=datetime.utcnow()
    )
    
    with pytest.raises(VectorInsertError):
        provider.upsert_embeddings([record])


def test_document_deletion(mock_supabase):
    provider = SupabasePgVectorProvider()
    
    mock_table = mock_supabase.table.return_value
    mock_delete = mock_table.delete.return_value
    mock_eq = mock_delete.eq.return_value
    mock_eq.execute.return_value = MagicMock()
    
    provider.delete_document("doc-123")
    
    mock_table.delete.assert_called_once()
    mock_delete.eq.assert_called_with("document_id", "doc-123")


def test_similarity_search_rpc(mock_supabase):
    provider = SupabasePgVectorProvider()
    
    # Mock RPC database response
    mock_rpc = mock_supabase.rpc.return_value
    mock_execute = mock_rpc.execute.return_value
    mock_execute.data = [
        {
            "id": "chunk-1",
            "document_id": "doc-1",
            "embedding": [0.1, 0.2],
            "text": "clean chunk 1 text",
            "metadata": {"page": 2},
            "embedding_model": "model-abc",
            "embedding_dimension": 2,
            "created_at": "2026-07-16T00:00:00Z",
            "similarity": 0.95
        }
    ]
    
    candidates = provider.similarity_search(
        query_embedding=[0.1, 0.2],
        top_k=2,
        filters={"project_id": "proj-5"},
        search_mode=SearchMode.VECTOR_ONLY
    )
    
    mock_supabase.rpc.assert_called_once_with(
        "match_chunks",
        {
            "query_embedding": [0.1, 0.2],
            "match_count": 2,
            "filter_metadata": {"project_id": "proj-5"}
        }
    )
    
    assert len(candidates) == 1
    assert isinstance(candidates[0], CandidateChunk)
    assert candidates[0].score == 0.95
    assert candidates[0].vector_record.chunk_uuid == "chunk-1"
    assert candidates[0].vector_record.text == "clean chunk 1 text"
