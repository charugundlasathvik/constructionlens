"""Data models for the Compliance Intelligence Agent of ConstructionLens.

Defines enums, request schemas, clause findings, and output reports.
"""

from enum import Enum
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class FindingStatus(str, Enum):
    """Reflects the compliance evaluation outcome for a specification clause."""

    COMPLIANT = "COMPLIANT"
    NON_COMPLIANT = "NON_COMPLIANT"
    PARTIAL = "PARTIAL"
    UNKNOWN = "UNKNOWN"  # Insufficient evidence to evaluate


class FindingSeverity(str, Enum):
    """Measures the impact risk of a compliance deviation."""

    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class FindingCategory(str, Enum):
    """Engineering domain categorization."""

    Electrical = "Electrical"
    Cooling = "Cooling"
    Mechanical = "Mechanical"
    Fire_Protection = "Fire Protection"
    Networking = "Networking"
    Civil = "Civil"
    Environmental = "Environmental"
    General = "General"


class OverallStatus(str, Enum):
    """Aggregate rating of the submittal audit compliance."""

    COMPLIANT = "COMPLIANT"
    DEVIATION = "DEVIATION"
    INCOMPLETE = "INCOMPLETE"


class RiskLevel(str, Enum):
    """Calculated overall engineering safety and performance risk level."""

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class ComplianceRequest(BaseModel):
    """Encapsulates files and scopes required to run a compliance audit comparison."""

    spec_document_id: str = Field(..., description="Document ID containing requirements.")
    vendor_document_id: str = Field(..., description="Document ID containing vendor proposal details.")
    scope: str = Field(..., description="Focus scope description (e.g. UPS batteries).")


class ComplianceFinding(BaseModel):
    """Evaluated comparison details for a single clause requirement."""

    clause: str = Field(..., description="The specification clause or requirement evaluated.")
    status: FindingStatus = Field(default=FindingStatus.UNKNOWN, description="Conformity rating.")
    severity: FindingSeverity = Field(default=FindingSeverity.LOW, description="Deviation risk weight.")
    category: FindingCategory = Field(default=FindingCategory.General, description="Engineering category.")
    confidence: float = Field(default=0.0, description="Model self-confidence score in range [0.0, 1.0].")
    confidence_reason: str = Field(default="", description="Justification of confidence score.")
    evidence: str = Field(..., description="Exact snippet or reference found in vendor submittal or spec.")
    reason: str = Field(..., description="Explanation of compliance or deviation details.")
    recommendation: str = Field(default="", description="Actionable fix recommendation if deviations exist.")
    citations: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Preserved citation mappings specific to this finding.",
    )
    finding_id: str = Field(default="", description="Unique finding ID.")
    requirement: str = Field(default="", description="Requirement details.")
    vendor_response: str = Field(default="", description="Vendor response details.")
    compliance_status: str = Field(default="", description="Compliance Status (PASS, WARNING, FAIL).")
    explanation: str = Field(default="", description="AI explanation of finding.")
    citation: str = Field(default="", description="Compiled citation string.")
    confidence_score: float = Field(default=0.0, description="Confidence score out of 100.")
    req_id: str = Field(default="", description="Requirement ID.")
    req_source: str = Field(default="", description="Requirement Source.")
    doc_name: str = Field(default="", description="Document Name.")
    page_number: str = Field(default="", description="Page Number.")


class ComplianceReport(BaseModel):
    """Consolidated compliance audit report output package."""

    executive_summary: str = Field(..., description="High level audit findings overview.")
    findings: List[ComplianceFinding] = Field(..., description="List of evaluated findings.")
    recommendations: List[str] = Field(
        default_factory=list,
        description="Consolidated list of action items.",
    )
    overall_status: OverallStatus = Field(..., description="Consolidated audit rating.")
    risk_level: RiskLevel = Field(..., description="Calculated index risk level.")
    total_findings: int = Field(..., description="Total clauses audited.")
    compliant_count: int = Field(..., description="Count of compliant clauses.")
    non_compliant_count: int = Field(..., description="Count of non-compliant clauses.")
    unknown_count: int = Field(..., description="Count of unknown clauses.")
    compliance_score: float = Field(default=100.0, description="Overall compliance score percentage.")
