"""Unit tests for the Project Knowledge Copilot of ConstructionLens.

Verifies dialogue compression, intent classification, terminology expansion,
grounding validator checks, citation formatting, and follow-up generation.
"""

from unittest.mock import MagicMock
import pytest

from app.services.retrieval.models import RetrievalCandidate, RetrievalContext
from app.services.prompts.models import PromptPackage, ExpectedResponseFormat, PromptMessage
from app.services.generation.models import LLMResponse
from app.services.copilot.models import KnowledgeQuery, KnowledgeAnswer, ConversationMessage, Intent
from app.services.copilot.processor import ConversationProcessor, IntentDetector
from app.services.copilot.dictionary import EngineeringDictionary
from app.services.copilot.validator import AnswerValidator
from app.services.copilot.formatter import CitationFormatter
from app.services.copilot.service import KnowledgeCopilotService
from app.core.exceptions import GenerationError


@pytest.fixture
def mock_retrieval_service():
    mock_service = MagicMock()
    
    # Mock retrieved chunks
    chunk_1 = RetrievalCandidate(
        chunk_uuid="chunk-111",
        score=0.88,
        document_id="HVAC_spec.pdf",
        metadata={"page_number": 5, "section": "3.1 Cooling Requirements"},
        text="The mechanical cooling tower shall supply 500 gpm minimum flow rate.",
    )
    mock_context = RetrievalContext(
        query="cooling capacity requirements",
        selected_chunks=[chunk_1],
        total_candidates=1,
        final_context="The mechanical cooling tower shall supply 500 gpm minimum flow rate.",
        estimated_tokens=10
    )
    mock_service.retrieve_context.return_value = mock_context
    return mock_service


@pytest.fixture
def mock_prompt_composer():
    mock_composer = MagicMock()
    # Mock prompt packages returns
    mock_composer.compose.return_value = PromptPackage(
        messages=[
            PromptMessage(role="system", content="System guidelines."),
            PromptMessage(role="user", content="User search query.")
        ],
        response_format=ExpectedResponseFormat.MARKDOWN,
        prompt_version="1.0.0",
        estimated_tokens=50,
        metadata={"citations": [{"chunk_uuid": "chunk-111", "document_id": "HVAC_spec.pdf", "page": 5, "section": "3.1 Cooling Requirements"}]}
    )
    return mock_composer


@pytest.fixture
def mock_generation_service():
    return MagicMock()


@pytest.fixture
def copilot_setup(mock_retrieval_service, mock_prompt_composer, mock_generation_service):
    service = KnowledgeCopilotService(
        retrieval_service=mock_retrieval_service,
        prompt_composer=mock_prompt_composer,
        generation_service=mock_generation_service,
    )
    return service, mock_retrieval_service, mock_generation_service


def test_conversation_processor_compression_and_pruning():
    processor = ConversationProcessor()
    
    # Dialogue history
    history = [
        ConversationMessage(role="user", content="What about electrical systems?"),
        ConversationMessage(role="assistant", content="Electrical panel rating is 400A."),
        ConversationMessage(role="user", content="What is the generator rating?"),
        ConversationMessage(role="assistant", content="The generator capacity is certified at 2.5 MW.")
    ]
    
    # Query is focused on generators
    processed = processor.process_history(history, current_query="generator capacity", token_budget=500)
    
    # Pruning checks: message 1 and 2 (electrical) should be dropped due to keyword mismatch,
    # and message 3 and 4 (generators) are kept as relevant direct turns.
    assert len(processed) == 2
    assert "generator" in processed[0].content


def test_intent_detector():
    detector = IntentDetector()
    
    assert detector.detect_intent("What is the cooling capacity?") == Intent.KNOWLEDGE_QUESTION
    assert detector.detect_intent("Define STS and AHU specifications.") == Intent.DEFINITION
    assert detector.detect_intent("Compare spec requirements vs vendor submittal.") == Intent.COMPARISON
    assert detector.detect_intent("Show drawing document for mechanical room.") == Intent.DOCUMENT_LOOKUP
    assert detector.detect_intent("Where does the spec refer to cable tray sizes?") == Intent.REFERENCE_LOOKUP


def test_engineering_dictionary_expansion():
    dictionary = EngineeringDictionary()
    
    query = "Design criteria for HVAC and UPS systems."
    expanded = dictionary.expand_query(query)
    
    assert "HVAC (Heating, Ventilation, and Air Conditioning)" in expanded
    assert "UPS (Uninterruptible Power Supply)" in expanded


def test_answer_validator_grounding():
    validator = AnswerValidator()
    
    context = "The primary cooling loop has a flow rate capacity of 1200 gpm."
    
    # Grounded answer (shares overlap keywords)
    valid_answer = "The cooling flow capacity is certified at 1200 gpm."
    is_valid, score, _ = validator.validate(valid_answer, context, ExpectedResponseFormat.TEXT)
    assert is_valid
    assert score > 0.4
    
    # Ungrounded answer (completely different keywords/claims)
    hallucinated_answer = "The electrical backup generator is rated at 50 kW power capacity."
    is_valid, score, _ = validator.validate(hallucinated_answer, context, ExpectedResponseFormat.TEXT)
    assert not is_valid
    assert score < 0.2


def test_citation_formatter():
    formatter = CitationFormatter()
    
    raw_citations = [
        {"document_id": "doc-1", "page": 2, "section": "3.1", "chunk_uuid": "chunk-a"},
        {"document": "doc-1", "page_number": 2, "section": "3.1", "chunk": "chunk-a"},  # duplicate
        {"document_id": "doc-2", "page": 4, "section": "General", "chunk_uuid": "chunk-b"}
    ]
    
    cleaned = formatter.format_citations(raw_citations)
    assert len(cleaned) == 2
    assert cleaned[0]["document"] == "doc-1"
    assert cleaned[0]["page"] == 2
    assert cleaned[1]["document"] == "doc-2"


def test_copilot_service_grounded_answer_success(copilot_setup):
    service, _, mock_gen = copilot_setup
    
    # Mock LLM response with grounded text answer
    mock_gen.generate.return_value = LLMResponse(
        answer="The mechanical cooling tower flow rate is 500 gpm minimum.",
        citations=[{"chunk_uuid": "chunk-111", "document_id": "HVAC_spec.pdf", "page": 5, "section": "3.1 Cooling Requirements"}],
        usage={"prompt_tokens": 10, "completion_tokens": 10, "total_tokens": 20},
        latency=0.3,
        model="mock-model",
        finish_reason="stop",
        raw_response={}
    )
    
    query = KnowledgeQuery(query="What is the mechanical cooling tower flow rate?")
    result = service.ask(query)
    
    # Assertions
    assert isinstance(result, KnowledgeAnswer)
    assert result.answer == "The mechanical cooling tower flow rate is 500 gpm minimum."
    assert result.confidence > 0.5
    assert len(result.citations) == 1
    assert result.citations[0]["document"] == "HVAC_spec.pdf"
    assert "HVAC_spec.pdf" in result.related_documents
    assert len(result.follow_up_questions) == 3


def test_copilot_service_insufficient_evidence_handling(copilot_setup):
    service, _, mock_gen = copilot_setup
    
    # Mock LLM response expressing uncertainty
    mock_gen.generate.return_value = LLMResponse(
        answer="I cannot find enough evidence or detail in the context to answer.",
        citations=[],
        usage={},
        latency=0.2,
        model="mock-model",
        finish_reason="stop",
        raw_response={}
    )
    
    query = KnowledgeQuery(query="What is the generator spacing?")
    result = service.ask(query)
    
    # Grounding score should default to 1.0 (valid uncertainty statement)
    # and answer text mapped to the requested standard fallback phrase
    assert result.answer == "I couldn't find enough evidence in the uploaded project documents."
    assert result.grounding_score == 1.0
