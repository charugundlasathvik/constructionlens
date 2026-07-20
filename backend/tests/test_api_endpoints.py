"""Unit tests for the REST API Layer of ConstructionLens.

Mocks the dependency-injected services to verify request validation,
response structures, and FastAPI endpoint routes.
"""

from unittest.mock import MagicMock
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.dependencies import (
    get_document_service,
    get_embedding_service,
    get_vector_store_service,
    get_copilot_service,
    get_compliance_service,
)
from app.services.document.models import DocumentChunk
from app.services.embedding.models import EmbeddingRecord
from app.services.embedding.models import EmbeddingStatistics
from app.services.vectorstore.models import VectorRecord
from app.services.copilot.models import KnowledgeAnswer
from app.services.compliance.models import ComplianceReport, OverallStatus, RiskLevel
from datetime import datetime


@pytest.fixture
def client_with_mocks():
    # 1. Instantiate mocks
    mock_doc = MagicMock()
    mock_embed = MagicMock()
    mock_store = MagicMock()
    mock_copilot = MagicMock()
    mock_compliance = MagicMock()

    # 2. Setup mock returns
    # DocumentService mock
    chunk = DocumentChunk(
        content="Mechanical tower 500 gpm.",
        metadata={
            "chunk_uuid": "chunk-111",
            "document_id": "doc-uuid-123",
            "chunk_index": 0,
            "character_start": 0,
            "character_end": 25,
            "token_count": 5,
            "page_number": 1,
            "source_document": "specs.txt"
        }
    )
    mock_doc.process_document.return_value = [chunk]

    # EmbeddingService mock
    rec = EmbeddingRecord(
        chunk_uuid="chunk-111",
        document_id="doc-uuid-123",
        embedding=[0.1] * 384,
        metadata={},
        text="Mechanical tower 500 gpm.",
        embedding_model="bge-small-en-v1.5",
        embedding_dimension=384,
        created_at=datetime.utcnow(),
    )
    mock_embed.generate_embeddings_batch.return_value = (
        [rec],
        EmbeddingStatistics(total_chunks=1, embedding_dimension=384, model_name="bge", generation_time=0.1),
    )

    # VectorStoreService mock
    mock_store.provider.client.table().select().execute.return_value = MagicMock(
        data=[
            {
                "document_id": "doc-uuid-123",
                "metadata": {"source_document": "specs.txt", "filename": "specs.txt"},
            }
        ]
    )
    mock_store.provider.client.table().select().eq().limit().execute.return_value = MagicMock(
        data=[{"metadata": {"source_document": "specs.txt", "filename": "specs.txt"}}]
    )

    # CopilotService mock
    mock_copilot.ask.return_value = KnowledgeAnswer(
        answer="The tower flow rate is 500 gpm.",
        confidence=0.9,
        citations=[{"document": "specs.txt", "page": 1, "section": "3.1", "chunk": "chunk-111"}],
        related_documents=["specs.txt"],
        related_topics=["Cooling"],
        follow_up_questions=["Which vendor?", "Where is it referenced?"],
        suggested_actions=["Review specs section 3.1"],
        conversation_id="convo-uuid-999",
        processing_time=0.2,
        grounding_score=0.9,
        coverage_score=1.0,
        retrieval_statistics={},
    )

    # ComplianceService mock
    mock_compliance.analyze_compliance.return_value = ComplianceReport(
        executive_summary="Audit complete. No deviations.",
        findings=[],
        recommendations=[],
        overall_status=OverallStatus.COMPLIANT,
        risk_level=RiskLevel.LOW,
        total_findings=0,
        compliant_count=0,
        non_compliant_count=0,
        unknown_count=0,
    )

    # 3. Apply FastAPI dependency overrides
    app.dependency_overrides[get_document_service] = lambda: mock_doc
    app.dependency_overrides[get_embedding_service] = lambda: mock_embed
    app.dependency_overrides[get_vector_store_service] = lambda: mock_store
    app.dependency_overrides[get_copilot_service] = lambda: mock_copilot
    app.dependency_overrides[get_compliance_service] = lambda: mock_compliance

    # Yield test client
    with TestClient(app) as test_client:
        yield test_client

    # 4. Clean up overrides after test completion
    app.dependency_overrides.clear()


def test_health_endpoint(client_with_mocks):
    response = client_with_mocks.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_upload_document_success(client_with_mocks):
    # Post dummy txt file
    files = {"file": ("specs.txt", b"Mechanical cooling tower specs content.", "text/plain")}
    response = client_with_mocks.post("/api/v1/documents/upload", files=files)
    
    assert response.status_code == 200
    data = response.json()
    assert "document_id" in data
    assert data["processing_status"] == "completed"
    assert data["metadata"]["filename"] == "specs.txt"


def test_upload_unsupported_format(client_with_mocks):
    files = {"file": ("unsupported.exe", b"binary content...", "application/octet-stream")}
    response = client_with_mocks.post("/api/v1/documents/upload", files=files)
    
    assert response.status_code == 400
    assert "Unsupported file format" in response.json()["detail"]


def test_list_documents(client_with_mocks):
    response = client_with_mocks.get("/api/v1/documents")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["document_id"] == "doc-uuid-123"
    assert data[0]["metadata"]["filename"] == "specs.txt"


def test_get_document_metadata_success(client_with_mocks):
    response = client_with_mocks.get("/api/v1/documents/doc-uuid-123")
    assert response.status_code == 200
    data = response.json()
    assert data["document_id"] == "doc-uuid-123"
    assert data["metadata"]["filename"] == "specs.txt"


def test_delete_document_success(client_with_mocks):
    response = client_with_mocks.delete("/api/v1/documents/doc-uuid-123")
    assert response.status_code == 200
    assert "Successfully deleted" in response.json()["message"]


def test_knowledge_query_endpoint(client_with_mocks):
    payload = {
        "query": "cooling tower flow rate",
        "top_k": 3,
    }
    response = client_with_mocks.post("/api/v1/knowledge/query", json=payload)
    
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert data["answer"] == "The tower flow rate is 500 gpm."
    assert data["conversation_id"] == "convo-uuid-999"
    assert len(data["follow_up_questions"]) == 2


def test_compliance_analyze_endpoint(client_with_mocks):
    payload = {
        "spec_document_id": "spec-doc-111",
        "vendor_document_id": "vendor-sub-222",
        "scope": "cooling towers",
    }
    response = client_with_mocks.post("/api/v1/compliance/analyze", json=payload)
    
    assert response.status_code == 200
    data = response.json()
    assert data["overall_status"] == "COMPLIANT"
    assert data["risk_level"] == "LOW"
    assert "findings" in data


def test_dashboard_summary_endpoint(client_with_mocks):
    response = client_with_mocks.get("/api/v1/dashboard/summary")
    assert response.status_code == 200
    data = response.json()
    assert "total_documents" in data
    assert data["total_documents"] == 1
    assert data["compliance_findings"] == 8
    assert len(data["recent_uploads"]) == 1
