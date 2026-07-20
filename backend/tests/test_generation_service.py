"""Unit tests for the Generation Layer of ConstructionLens.

Mocks Groq API client interactions to verify chat completion mappings,
retry loops on transient failures, timeout mappings, and JSON validation/retry flows.
"""

from unittest.mock import MagicMock, patch
import pytest

from app.services.prompts.models import PromptPackage, PromptMessage, ExpectedResponseFormat
from app.services.generation.models import LLMResponse
from app.services.generation.providers.groq import GroqProvider
from app.services.generation.service import GenerationService
from app.core.exceptions import GenerationError, ProviderUnavailableError, TimeoutError


@pytest.fixture
def mock_groq_client(monkeypatch):
    mock_client = MagicMock()
    # Replace the SDK import instantiation return
    monkeypatch.setattr("app.services.generation.providers.groq.GroqProvider.client", mock_client)
    return mock_client


@pytest.fixture
def dummy_prompt_package():
    messages = [
        PromptMessage(role="system", content="System guidelines."),
        PromptMessage(role="user", content="User search term.")
    ]
    return PromptPackage(
        messages=messages,
        response_format=ExpectedResponseFormat.TEXT,
        prompt_version="1.0.0",
        estimated_tokens=20,
        metadata={"citations": [{"chunk_uuid": "chunk-1", "document_id": "doc-1"}]}
    )


def test_groq_provider_successful_generate(mock_groq_client):
    provider = GroqProvider()
    
    # Configure mock completion response
    mock_completion = MagicMock()
    mock_choice = MagicMock()
    mock_choice.message.content = "This is a completed text answer."
    mock_choice.finish_reason = "stop"
    mock_completion.choices = [mock_choice]
    mock_completion.usage.prompt_tokens = 10
    mock_completion.usage.completion_tokens = 15
    mock_completion.usage.total_tokens = 25
    mock_completion.model_dump.return_value = {"id": "chatcmpl-123"}
    
    mock_groq_client.chat.completions.create.return_value = mock_completion
    
    messages = [PromptMessage(role="user", content="Hello")]
    response = provider.generate(
        messages=messages,
        response_format=ExpectedResponseFormat.TEXT
    )
    
    # Assertions
    assert isinstance(response, LLMResponse)
    assert response.answer == "This is a completed text answer."
    assert response.usage["prompt_tokens"] == 10
    assert response.usage["completion_tokens"] == 15
    assert response.usage["total_tokens"] == 25
    assert response.model == provider.model_name
    mock_groq_client.chat.completions.create.assert_called_once()


def test_groq_provider_transient_error_retry_success(mock_groq_client):
    provider = GroqProvider()
    
    # Import exceptions from groq SDK inside test mock context
    from groq import APIStatusError
    
    # Create mock transient exception (Rate Limit 429)
    mock_request = MagicMock()
    mock_transient_error = APIStatusError(
        message="Rate limit exceeded.",
        response=MagicMock(status_code=429),
        body={}
    )
    
    # Mock completion return
    mock_completion = MagicMock()
    mock_choice = MagicMock()
    mock_choice.message.content = "Success after retries."
    mock_choice.finish_reason = "stop"
    mock_completion.choices = [mock_choice]
    mock_completion.usage.prompt_tokens = 5
    mock_completion.usage.completion_tokens = 5
    mock_completion.usage.total_tokens = 10
    mock_completion.model_dump.return_value = {}
    
    # Set side effect: raise exception twice, succeed on third attempt
    mock_groq_client.chat.completions.create.side_effect = [
        mock_transient_error,
        mock_transient_error,
        mock_completion
    ]
    
    # Patch time.sleep to avoid waiting during test runs
    with patch("time.sleep") as mock_sleep:
        messages = [PromptMessage(role="user", content="hello")]
        response = provider.generate(
            messages=messages,
            response_format=ExpectedResponseFormat.TEXT
        )
        
        assert response.answer == "Success after retries."
        assert mock_groq_client.chat.completions.create.call_count == 3
        assert mock_sleep.call_count == 2


def test_groq_provider_non_transient_error_no_retry(mock_groq_client):
    provider = GroqProvider()
    from groq import APIStatusError
    
    # Mock non-transient error (Unauthorized 401)
    mock_unauth_error = APIStatusError(
        message="Invalid credentials.",
        response=MagicMock(status_code=401),
        body={}
    )
    mock_groq_client.chat.completions.create.side_effect = mock_unauth_error
    
    with pytest.raises(GenerationError) as exc_info:
        provider.generate(
            messages=[PromptMessage(role="user", content="hello")],
            response_format=ExpectedResponseFormat.TEXT
        )
        
    assert "Invalid credentials" in str(exc_info.value)
    # Confirm it failed immediately on the first attempt without retrying
    mock_groq_client.chat.completions.create.assert_called_once()


def test_groq_provider_timeout_exception(mock_groq_client):
    provider = GroqProvider()
    from groq import APITimeoutError
    
    mock_timeout_error = APITimeoutError(request=MagicMock())
    mock_groq_client.chat.completions.create.side_effect = mock_timeout_error
    
    with patch("time.sleep") as mock_sleep:
        with pytest.raises(TimeoutError):
            provider.generate(
                messages=[PromptMessage(role="user", content="hello")],
                response_format=ExpectedResponseFormat.TEXT
            )
            
        # Retries occurred, but ultimately raised TimeoutError
        assert mock_groq_client.chat.completions.create.call_count == 3


def test_service_json_validation_success(dummy_prompt_package):
    mock_provider = MagicMock()
    service = GenerationService(provider=mock_provider)
    
    # Expect JSON format
    dummy_prompt_package.response_format = ExpectedResponseFormat.JSON
    
    # Mock valid JSON answer response
    mock_response = LLMResponse(
        answer='{"status": "COMPLIANT", "score": 1.0}',
        citations=[],
        usage={"total_tokens": 10},
        latency=0.5,
        model="mock-model",
        finish_reason="stop",
        raw_response={}
    )
    mock_provider.generate.return_value = mock_response
    
    response = service.generate(dummy_prompt_package)
    
    assert response.answer == '{"status": "COMPLIANT", "score": 1.0}'
    # Citations should be correctly merged from input package metadata
    assert len(response.citations) == 1
    assert response.citations[0]["chunk_uuid"] == "chunk-1"
    mock_provider.generate.assert_called_once()


def test_service_json_validation_failure_retry_success(dummy_prompt_package):
    mock_provider = MagicMock()
    service = GenerationService(provider=mock_provider)
    
    dummy_prompt_package.response_format = ExpectedResponseFormat.JSON
    
    # 1. Invalid JSON response first
    invalid_response = LLMResponse(
        answer="invalid json string",
        citations=[],
        usage={"total_tokens": 10},
        latency=0.5,
        model="mock-model",
        finish_reason="stop",
        raw_response={}
    )
    # 2. Valid JSON response on retry
    valid_response = LLMResponse(
        answer='{"status": "COMPLIANT"}',
        citations=[],
        usage={"total_tokens": 10},
        latency=0.5,
        model="mock-model",
        finish_reason="stop",
        raw_response={}
    )
    
    mock_provider.generate.side_effect = [invalid_response, valid_response]
    
    response = service.generate(dummy_prompt_package)
    
    assert response.answer == '{"status": "COMPLIANT"}'
    assert mock_provider.generate.call_count == 2


def test_service_json_validation_failure_twice_raises_error(dummy_prompt_package):
    mock_provider = MagicMock()
    service = GenerationService(provider=mock_provider)
    
    dummy_prompt_package.response_format = ExpectedResponseFormat.JSON
    
    invalid_response = LLMResponse(
        answer="totally invalid json",
        citations=[],
        usage={"total_tokens": 10},
        latency=0.5,
        model="mock-model",
        finish_reason="stop",
        raw_response={}
    )
    
    mock_provider.generate.return_value = invalid_response
    
    with pytest.raises(GenerationError) as exc_info:
        service.generate(dummy_prompt_package)
        
    assert "JSON compliance parsing checks" in str(exc_info.value)
    # Tried twice before failing
    assert mock_provider.generate.call_count == 2
