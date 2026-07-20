"""Unit tests for the Prompt Composer Layer of ConstructionLens.

Verifies message-based output structures, expected response configurations,
citation metadata preservation, and budget warning log triggers.
"""

import logging
from datetime import datetime
import pytest

from app.services.retrieval.models import RetrievalContext, RetrievalCandidate
from app.services.prompts.models import ExpectedResponseFormat, PromptMessage
from app.services.prompts.budget import TokenBudgetManager
from app.services.prompts.templates.knowledge import KnowledgePromptTemplate
from app.services.prompts.templates.compliance import CompliancePromptTemplate
from app.services.prompts.composer import KnowledgePromptComposer, CompliancePromptComposer


@pytest.fixture
def dummy_retrieval_context():
    candidate_1 = RetrievalCandidate(
        chunk_uuid="chunk-111",
        score=0.92,
        document_id="specifications_mechanical.pdf",
        metadata={"page_number": 4, "section": "3.2 Cooling Towers"},
        text="The mechanical cooling tower shall supply 500 gpm flow rate minimum.",
    )
    candidate_2 = RetrievalCandidate(
        chunk_uuid="chunk-222",
        score=0.88,
        document_id="vendor_submittal_subzero.pdf",
        metadata={"page_number": 12, "section": "Technical Schedule"},
        text="Cooling tower flow rate capacity is certified at 520 gpm.",
    )
    
    return RetrievalContext(
        query="Verify cooling tower flow rate compliance",
        selected_chunks=[candidate_1, candidate_2],
        total_candidates=2,
        final_context="Concatenated texts...",
        estimated_tokens=30,
    )


def test_knowledge_prompt_composer(dummy_retrieval_context):
    template = KnowledgePromptTemplate()
    composer = KnowledgePromptComposer(template=template)
    
    package = composer.compose(
        query=dummy_retrieval_context.query,
        context=dummy_retrieval_context,
        max_tokens=4000
    )
    
    # Assert package structure
    assert len(package.messages) == 2
    assert package.messages[0].role == "system"
    assert "answer user queries using ONLY the retrieved document chunks" in package.messages[0].content
    
    assert package.messages[1].role == "user"
    assert "Verify cooling tower flow rate compliance" in package.messages[1].content
    assert "specifications_mechanical.pdf" in package.messages[1].content
    
    # Assert response format
    assert package.response_format == ExpectedResponseFormat.MARKDOWN
    assert package.prompt_version == "1.0.0"
    
    # Assert citations metadata preserved
    citations = package.metadata.get("citations", [])
    assert len(citations) == 2
    assert citations[0]["chunk_uuid"] == "chunk-111"
    assert citations[0]["document_id"] == "specifications_mechanical.pdf"
    assert citations[0]["page"] == 4
    assert citations[0]["section"] == "3.2 Cooling Towers"


def test_compliance_prompt_composer(dummy_retrieval_context):
    template = CompliancePromptTemplate()
    composer = CompliancePromptComposer(template=template)
    
    package = composer.compose(
        query=dummy_retrieval_context.query,
        context=dummy_retrieval_context,
        max_tokens=4000
    )
    
    # Assert roles and format
    assert len(package.messages) == 2
    assert package.messages[0].role == "system"
    assert "compare the given Specification requirement against the Vendor submittal evidence" in package.messages[0].content
    
    # Compliance should default response format to JSON
    assert package.response_format == ExpectedResponseFormat.JSON
    assert package.prompt_version == "1.1.0"


def test_token_budget_manager_warning(caplog):
    budget_manager = TokenBudgetManager()
    
    # Create a message sequence that is relatively large
    messages = [
        PromptMessage(role="system", content="A " * 3000),
        PromptMessage(role="user", content="B " * 1500)
    ]
    
    # Run budget validation with a small token cap of 1000
    with caplog.at_level(logging.WARNING):
        budget_manager.validate_budget(messages, max_tokens=1000)
        
    # Check that the token budget warnings were logged
    assert any("TOKEN LIMIT EXCEEDED" in record.message for record in caplog.records)
