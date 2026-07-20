"""Test suite for ConstructionLens V2 Knowledge Copilot Intelligence Refactor.

Verifies:
1. Knowledge Source Router classification and decision cascade.
2. Document Catalog metadata retrieval (zero vector search).
3. Repository Intelligence summary generation.
4. Domain engine routing (Compliance, ESG, Schedule, Site Photos, Analytics).
5. Hybrid RAG technical query execution.
"""

import pytest
from app.services.copilot.router import KnowledgeSourceRouter, KnowledgeSource
from app.services.copilot.models import Intent, KnowledgeQuery
from app.services.copilot.catalog import DocumentCatalogManager
from app.services.copilot.repository_intel import RepositoryIntelligence
from app.dependencies import get_copilot_service


def test_knowledge_source_router_classification():
    """Verifies that query intents map to appropriate Knowledge Sources."""
    router = KnowledgeSourceRouter()

    # Document List
    intent, source = router.route_query("What documents are uploaded?")
    assert intent == Intent.DOCUMENT_LIST
    assert source == KnowledgeSource.DOCUMENT_CATALOG

    # Repository Summary
    intent, source = router.route_query("Summarize the uploaded repository")
    assert intent == Intent.REPOSITORY_SUMMARY
    assert source == KnowledgeSource.REPOSITORY_INTEL

    # Vendor Query
    intent, source = router.route_query("Which vendor submitted the UPS specification?")
    assert intent == Intent.DOCUMENT_SEARCH
    assert source == KnowledgeSource.DOCUMENT_CATALOG

    # Compliance & ESG Query
    intent, source = router.route_query("Are there any ESG water stress compliance issues?")
    assert intent == Intent.ESG_QUERY
    assert source == KnowledgeSource.COMPLIANCE_ENGINE

    # Schedule Query
    intent, source = router.route_query("Which activities are delayed on the critical path?")
    assert intent == Intent.SCHEDULE_QUERY
    assert source == KnowledgeSource.SCHEDULE_ENGINE

    # Photo Query
    intent, source = router.route_query("Show recent site photos and QA inspection pictures")
    assert intent == Intent.PHOTO_QUERY
    assert source == KnowledgeSource.PHOTO_MODULE

    # Fact Lookup -> Hybrid RAG
    intent, source = router.route_query("What is the UPS battery autonomy requirement?")
    assert intent == Intent.FACT_LOOKUP
    assert source == KnowledgeSource.HYBRID_RAG


def test_document_catalog_and_repository_intel():
    """Verifies catalog lookups and repository-level summary generation."""
    catalog = DocumentCatalogManager()
    profiles = catalog.get_all_profiles()
    assert len(profiles) >= 3

    intel = RepositoryIntelligence(catalog)
    summary = intel.get_repository_summary()
    assert "summary_text" in summary
    assert summary["total_documents"] >= 3
    assert len(summary["vendors"]) >= 2


def test_copilot_v2_end_to_end_asking():
    """Verifies end-to-end Copilot V2 ask execution across catalog and hybrid RAG routes."""
    copilot_service = get_copilot_service()

    # 1. Test Document List Query (Zero-vector retrieval)
    q1 = KnowledgeQuery(query="What documents are uploaded?")
    ans1 = copilot_service.ask(q1)
    assert ans1.confidence >= 0.95
    assert "Active Document Catalog" in ans1.answer
    assert ans1.retrieval_statistics["selected_chunks"] == 0

    # 2. Test Repository Summary Query (Zero-vector retrieval)
    q2 = KnowledgeQuery(query="Summarize the uploaded repository")
    ans2 = copilot_service.ask(q2)
    assert ans2.confidence >= 0.95
    assert "Project Document Repository Overview" in ans2.answer
    assert ans2.retrieval_statistics["selected_chunks"] == 0

    # 3. Test Technical RAG Query
    q3 = KnowledgeQuery(query="What is the UPS battery autonomy requirement?")
    ans3 = copilot_service.ask(q3)
    assert ans3.answer != ""
    assert len(ans3.sources) >= 1 or len(ans3.citations) >= 1
