"""Unit tests for the Compliance Intelligence Agent of ConstructionLens.

Mocks Retrieval and Generation layers to verify clause comparison pipelines,
JSON structure validations, stats reporting, and risk rating mapping rules.
"""

from unittest.mock import MagicMock
import pytest

from app.services.retrieval.models import RetrievalCandidate, RetrievalContext
from app.services.prompts.models import PromptPackage, ExpectedResponseFormat
from app.services.generation.models import LLMResponse
from app.services.compliance.models import (
    ComplianceRequest,
    ComplianceFinding,
    ComplianceReport,
    FindingStatus,
    FindingSeverity,
    FindingCategory,
    OverallStatus,
    RiskLevel,
)
from app.services.compliance.service import ComplianceService


@pytest.fixture
def mock_retrieval_service():
    mock_service = MagicMock()
    
    # Mock spec clauses list return
    spec_clause = RetrievalCandidate(
        chunk_uuid="spec-1",
        score=0.85,
        document_id="spec.pdf",
        metadata={"chunk_index": 0},
        text="The mechanical cooling tower shall supply 500 gpm minimum flow rate.",
    )
    mock_spec_context = RetrievalContext(
        query="cooling flow rate",
        selected_chunks=[spec_clause],
        total_candidates=1,
        final_context="...",
        estimated_tokens=10
    )
    
    # Mock vendor evidence list return
    vendor_chunk = RetrievalCandidate(
        chunk_uuid="vendor-1",
        score=0.80,
        document_id="vendor.pdf",
        metadata={"chunk_index": 0},
        text="Cooling capacity is certified at 480 gpm.",
    )
    mock_vendor_context = RetrievalContext(
        query="...",
        selected_chunks=[vendor_chunk],
        total_candidates=1,
        final_context="...",
        estimated_tokens=10
    )
    
    # Set side effects: first call returns spec clause, second returns vendor evidence
    mock_service.retrieve_context.side_effect = [mock_spec_context, mock_vendor_context]
    
    return mock_service


@pytest.fixture
def mock_prompt_composer():
    mock_composer = MagicMock()
    mock_composer.compose.return_value = PromptPackage(
        messages=[],
        response_format=ExpectedResponseFormat.JSON,
        prompt_version="1.1.0",
        estimated_tokens=50,
        metadata={"citations": [{"chunk_uuid": "spec-1", "document_id": "spec.pdf"}]}
    )
    return mock_composer


@pytest.fixture
def mock_generation_service():
    return MagicMock()


@pytest.fixture
def compliance_setup(mock_retrieval_service, mock_prompt_composer, mock_generation_service):
    service = ComplianceService(
        retrieval_service=mock_retrieval_service,
        prompt_composer=mock_prompt_composer,
        generation_service=mock_generation_service,
    )
    return service, mock_retrieval_service, mock_generation_service


def test_compliance_agent_successful_compliant_run(compliance_setup):
    service, _, mock_gen = compliance_setup
    
    # Mock LLM response yielding COMPLIANT JSON finding
    mock_gen.generate.return_value = LLMResponse(
        answer=(
            '{\n'
            '  "status": "COMPLIANT",\n'
            '  "severity": "LOW",\n'
            '  "category": "Cooling",\n'
            '  "confidence": 0.95,\n'
            '  "confidence_reason": "Vendor submittal matches requirement details.",\n'
            '  "evidence": "Vendor certified at 520 gpm.",\n'
            '  "reason": "Certified flow exceeds specification requirements.",\n'
            '  "recommendation": ""\n'
            '}'
        ),
        citations=[{"chunk_uuid": "spec-1", "document_id": "spec.pdf"}],
        usage={},
        latency=0.4,
        model="mock-model",
        finish_reason="stop",
        raw_response={}
    )
    
    request = ComplianceRequest(
        spec_document_id="spec.pdf",
        vendor_document_id="vendor.pdf",
        scope="cooling flow rate"
    )
    
    report = service.analyze_compliance(request)
    
    # Assertions
    assert isinstance(report, ComplianceReport)
    assert report.overall_status == OverallStatus.COMPLIANT
    assert report.risk_level == RiskLevel.LOW
    assert report.total_findings == 1
    assert report.compliant_count == 1
    assert report.non_compliant_count == 0
    assert report.unknown_count == 0
    
    assert len(report.findings) == 1
    finding = report.findings[0]
    assert finding.status == FindingStatus.COMPLIANT
    assert finding.category == FindingCategory.Cooling
    assert finding.severity == FindingSeverity.LOW
    assert finding.confidence == 0.95
    assert len(finding.citations) == 1
    assert finding.citations[0]["chunk_uuid"] == "spec-1"


def test_compliance_agent_deviation_high_risk_run(compliance_setup):
    service, _, mock_gen = compliance_setup
    
    # Mock LLM response yielding NON_COMPLIANT JSON finding with HIGH severity
    mock_gen.generate.return_value = LLMResponse(
        answer=(
            '{\n'
            '  "status": "NON_COMPLIANT",\n'
            '  "severity": "HIGH",\n'
            '  "category": "Cooling",\n'
            '  "confidence": 0.90,\n'
            '  "confidence_reason": "Vendor submittal explicitly shows capacity shortfall.",\n'
            '  "evidence": "Vendor proposal certified at 480 gpm.",\n'
            '  "reason": "Shortfall of 20 gpm under required specification.",\n'
            '  "recommendation": "Instruct vendor to scale mechanical capacity to 500 gpm."\n'
            '}'
        ),
        citations=[],
        usage={},
        latency=0.5,
        model="mock-model",
        finish_reason="stop",
        raw_response={}
    )
    
    request = ComplianceRequest(
        spec_document_id="spec.pdf",
        vendor_document_id="vendor.pdf",
        scope="cooling flow rate"
    )
    
    report = service.analyze_compliance(request)
    
    # Assertions
    assert report.overall_status == OverallStatus.DEVIATION
    assert report.risk_level == RiskLevel.HIGH
    assert report.non_compliant_count == 1
    assert len(report.recommendations) == 1
    assert "Instruct vendor to scale" in report.recommendations[0]


def test_compliance_agent_unknown_insufficient_evidence_run(compliance_setup):
    service, _, mock_gen = compliance_setup
    
    # Mock LLM response yielding UNKNOWN JSON finding (insufficient evidence)
    mock_gen.generate.return_value = LLMResponse(
        answer=(
            '{\n'
            '  "status": "UNKNOWN",\n'
            '  "severity": "LOW",\n'
            '  "category": "General",\n'
            '  "confidence": 0.50,\n'
            '  "confidence_reason": "No submittal pages mention cooling flow capacity.",\n'
            '  "evidence": "Omitted in submittal.",\n'
            '  "reason": "Vendor documentation does not reference cooling tower gpm.",\n'
            '  "recommendation": "Request clarification from vendor."\n'
            '}'
        ),
        citations=[],
        usage={},
        latency=0.3,
        model="mock-model",
        finish_reason="stop",
        raw_response={}
    )
    
    request = ComplianceRequest(
        spec_document_id="spec.pdf",
        vendor_document_id="vendor.pdf",
        scope="cooling flow rate"
    )
    
    report = service.analyze_compliance(request)
    
    # Assertions
    # Unknown findings should not cause OverallStatus to become DEVIATION
    assert report.overall_status == OverallStatus.COMPLIANT  # compliantly audited with no verified deviations
    assert report.risk_level == RiskLevel.LOW
    assert report.unknown_count == 1
    assert report.non_compliant_count == 0


def test_compliance_agent_fail_safe_error_handling(compliance_setup):
    service, _, mock_gen = compliance_setup
    
    # Simulate completely corrupted response raising API errors
    mock_gen.generate.side_effect = Exception("LLM connection timed out.")
    
    request = ComplianceRequest(
        spec_document_id="spec.pdf",
        vendor_document_id="vendor.pdf",
        scope="cooling flow rate"
    )
    
    report = service.analyze_compliance(request)
    
    # Assertions: service captures exception and maps findings to UNKNOWN
    assert report.overall_status == OverallStatus.COMPLIANT
    assert report.risk_level == RiskLevel.LOW
    assert report.unknown_count == 1
    assert len(report.findings) == 1
    assert report.findings[0].status == FindingStatus.UNKNOWN
    assert "LLM connection timed out" in report.findings[0].reason
