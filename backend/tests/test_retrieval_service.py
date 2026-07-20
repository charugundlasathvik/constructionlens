"""Unit tests for the RetrievalService.

Mocks the EmbeddingService and VectorStoreService to verify query processing,
ranking pipelines, deduplication strategies, and round-robin token selection in isolation.
"""

from unittest.mock import MagicMock
import pytest

from app.services.retrieval.service import RetrievalService
from app.services.retrieval.encoder import EmbeddingServiceQueryEncoder
from app.services.retrieval.models import QueryInput, RetrievalContext
from app.services.retrieval.policies.knowledge import KnowledgePolicy
from app.services.retrieval.policies.compliance import CompliancePolicy
from app.services.vectorstore.models import CandidateChunk, VectorRecord


@pytest.fixture
def mock_embedding_service():
    mock_service = MagicMock()
    mock_provider = MagicMock()
    mock_provider.model_name = "mock-embedding-model"
    mock_service.provider = mock_provider
    
    # Mock single embedding generation record return
    mock_record = MagicMock()
    mock_record.embedding = [0.1, -0.2, 0.3]
    mock_service.generate_embedding.return_value = mock_record
    
    return mock_service


@pytest.fixture
def mock_vector_store():
    return MagicMock()


@pytest.fixture
def retrieval_setup(mock_embedding_service, mock_vector_store):
    encoder = EmbeddingServiceQueryEncoder(embedding_service=mock_embedding_service)
    service = RetrievalService(query_encoder=encoder, vector_store=mock_vector_store)
    return service, mock_embedding_service, mock_vector_store


def test_retrieval_policy_routing_configurations(retrieval_setup):
    service, _, mock_vs = retrieval_setup
    
    # Configure mock VS search response
    mock_vs.similarity_search.return_value = []
    
    # Run with default KnowledgePolicy
    query_input = QueryInput(query="What is the design load?")
    context_knowledge = service.retrieve_context(query_input, policy=KnowledgePolicy())
    
    # Assert KnowledgePolicy configurations were routed
    # KnowledgePolicy.top_k = 8
    mock_vs.similarity_search.assert_called_with(
        query_embedding=[0.1, -0.2, 0.3],
        top_k=8,
        filters={},
        search_mode=query_input.search_mode
    )
    
    # Run with CompliancePolicy
    mock_vs.reset_mock()
    context_compliance = service.retrieve_context(query_input, policy=CompliancePolicy())
    
    # Assert CompliancePolicy configurations were routed
    # CompliancePolicy.top_k = 12
    mock_vs.similarity_search.assert_called_with(
        query_embedding=[0.1, -0.2, 0.3],
        top_k=12,
        filters={},
        search_mode=query_input.search_mode
    )


def test_jaccard_deduplication(retrieval_setup):
    service, _, mock_vs = retrieval_setup
    
    # Configure mock VS search to return nearly identical chunk texts
    candidate_1 = CandidateChunk(
        score=0.9,
        vector_record=VectorRecord(
            chunk_uuid="chunk-1",
            document_id="doc-A",
            embedding=[0.1],
            metadata={"chunk_index": 0},
            text="The cooling system has a target design load of 1500 kW.",
            embedding_model="model",
            embedding_dimension=1
        )
    )
    # Candidate 2 text has high word overlap with candidate 1 (redundant)
    candidate_2 = CandidateChunk(
        score=0.8,
        vector_record=VectorRecord(
            chunk_uuid="chunk-2",
            document_id="doc-A",
            embedding=[0.1],
            metadata={"chunk_index": 1},
            text="The cooling system has target design load of 1500 kW.",
            embedding_model="model",
            embedding_dimension=1
        )
    )
    
    mock_vs.similarity_search.return_value = [candidate_1, candidate_2]
    
    query_input = QueryInput(query="cooling design load")
    context = service.retrieve_context(query_input)
    
    # Verify candidate_2 was pruned by deduplicator
    assert len(context.selected_chunks) == 1
    assert context.selected_chunks[0].chunk_uuid == "chunk-1"
    assert context.total_candidates == 2


def test_token_budget_pruning(retrieval_setup):
    service, _, mock_vs = retrieval_setup
    
    # Configure mock VS search to return 3 chunks
    # We will use CompliancePolicy but mock max_context_tokens to be very small in a custom policy
    class TinyPolicy(CompliancePolicy):
        @property
        def max_context_tokens(self) -> int:
            return 15  # only enough to fit 1 or 2 chunks
            
    c1 = CandidateChunk(
        score=0.9,
        vector_record=VectorRecord(
            chunk_uuid="chunk-1", document_id="doc-A", embedding=[0.1],
            metadata={"chunk_index": 0}, text="First clean text paragraph is here.",
            embedding_model="model", embedding_dimension=1
        )
    )  # ~8 tokens
    c2 = CandidateChunk(
        score=0.8,
        vector_record=VectorRecord(
            chunk_uuid="chunk-2", document_id="doc-B", embedding=[0.1],
            metadata={"chunk_index": 0}, text="Second clean text paragraph segment.",
            embedding_model="model", embedding_dimension=1
        )
    )  # ~7 tokens
    c3 = CandidateChunk(
        score=0.7,
        vector_record=VectorRecord(
            chunk_uuid="chunk-3", document_id="doc-C", embedding=[0.1],
            metadata={"chunk_index": 0}, text="Third long paragraph text segment exceeds limit.",
            embedding_model="model", embedding_dimension=1
        )
    )  # ~8 tokens
    
    mock_vs.similarity_search.return_value = [c1, c2, c3]
    
    query_input = QueryInput(query="test budget")
    context = service.retrieve_context(query_input, policy=TinyPolicy())
    
    # Check that it fits within max_tokens (15)
    # c1 (8) + c2 (7) = 15 <= 15. Adding c3 would make 23 > 15, so it is pruned.
    assert len(context.selected_chunks) == 2
    assert context.estimated_tokens <= 15
    assert "Third long paragraph" not in context.final_context


def test_document_diversity_round_robin(retrieval_setup):
    service, _, mock_vs = retrieval_setup
    
    # Configure candidates:
    # doc-A has 3 high scoring candidates, doc-B and doc-C have 1 candidate each.
    # Standard selection without diversity would pick all doc-A chunks.
    # Round-robin diversity should select across different documents first.
    class CustomPolicy(KnowledgePolicy):
        @property
        def max_context_tokens(self) -> int:
            return 15  # enough for 3 chunks (~5 tokens each)
            
    c1 = CandidateChunk(
        score=0.95,
        vector_record=VectorRecord(
            chunk_uuid="chunk-a1", document_id="doc-A", embedding=[0.1],
            metadata={"chunk_index": 0}, text="Document A paragraph one.",
            embedding_model="model", embedding_dimension=1
        )
    )
    c2 = CandidateChunk(
        score=0.90,
        vector_record=VectorRecord(
            chunk_uuid="chunk-a2", document_id="doc-A", embedding=[0.1],
            metadata={"chunk_index": 1}, text="Document A paragraph two.",
            embedding_model="model", embedding_dimension=1
        )
    )
    c3 = CandidateChunk(
        score=0.85,
        vector_record=VectorRecord(
            chunk_uuid="chunk-b1", document_id="doc-B", embedding=[0.1],
            metadata={"chunk_index": 0}, text="Document B paragraph one.",
            embedding_model="model", embedding_dimension=1
        )
    )
    c4 = CandidateChunk(
        score=0.80,
        vector_record=VectorRecord(
            chunk_uuid="chunk-c1", document_id="doc-C", embedding=[0.1],
            metadata={"chunk_index": 0}, text="Document C paragraph one.",
            embedding_model="model", embedding_dimension=1
        )
    )
    
    mock_vs.similarity_search.return_value = [c1, c2, c3, c4]
    
    query_input = QueryInput(query="test diversity")
    context = service.retrieve_context(query_input, policy=CustomPolicy())
    
    # Round-robin selection checks doc-A (picks a1), doc-B (picks b1), doc-C (picks c1)
    # before circling back to doc-A (picks a2).
    # Since budget fits 3 chunks: selected should contain a1, b1, and c1!
    # (It should NOT contain a2, even though a2 has a higher score than b1 or c1!)
    selected_uuids = [c.chunk_uuid for c in context.selected_chunks]
    assert "chunk-a1" in selected_uuids
    assert "chunk-b1" in selected_uuids
    assert "chunk-c1" in selected_uuids
    assert "chunk-a2" not in selected_uuids
