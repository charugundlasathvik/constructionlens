"""Data models for the Commissioning Quality Assurance Copilot of ConstructionLens.

Defines systems, test results, findings, readiness score breakdowns, and reports.
"""

from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class CommissioningSystem(BaseModel):
    """Represents an engineering system being prepared for integrated system testing."""

    system_id: str = Field(..., description="Unique system code (e.g. SYS-UPS-01).")
    system_name: str = Field(..., description="Descriptive system name.")
    discipline: str = Field(..., description="Engineering discipline (Electrical, Mechanical, Controls).")
    tier_level: str = Field(default="Tier III", description="Data centre Tier classification.")
    status: str = Field(default="INSTALLED", description="System state (INSTALLED, TESTING, COMMISSIONED).")
    dependencies: List[str] = Field(default_factory=list, description="IDs of prerequisite systems.")
    linked_schedule_activity: str = Field(..., description="Associated schedule activity ID.")
    linked_procurement_items: List[str] = Field(default_factory=list, description="Associated PO item IDs.")
    linked_documents: List[str] = Field(default_factory=list, description="Required drawings and manuals.")
    required_tests: List[str] = Field(default_factory=list, description="List of required test names.")
    completed_tests: List[str] = Field(default_factory=list, description="List of passed test names.")
    failed_tests: List[str] = Field(default_factory=list, description="List of failed test names.")


class CommissioningTest(BaseModel):
    """Represents a checklist procedure run by a commissioning engineer."""

    test_id: str = Field(..., description="Unique test sheet ID.")
    system: str = Field(..., description="Linked system ID.")
    test_name: str = Field(..., description="Test name.")
    standard: str = Field(..., description="Applied acceptance standard (TIA-942, BICSI).")
    category: str = Field(..., description="Testing category.")
    status: str = Field(default="PENDING", description="Result (PASSED, FAILED, PENDING).")
    acceptance_criteria: str = Field(..., description="Acceptance thresholds definition.")
    measured_values: Dict[str, Any] = Field(default_factory=dict, description="Test output readings.")
    expected_values: Dict[str, Any] = Field(default_factory=dict, description="Engineering expected values limits.")
    evidence: str = Field(default="", description="Citations or file logs.")
    engineer: str = Field(..., description="Testing engineer name.")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Test execution timestamp.")


class TestFinding(BaseModel):
    """Quality finding or deviation identified during testing validation."""

    __test__ = False

    finding_id: str = Field(..., description="Unique finding ID.")
    severity: str = Field(..., description="Severity scale (CRITICAL, HIGH, MEDIUM, LOW).")
    description: str = Field(..., description="Description of the failure.")
    root_cause: str = Field(..., description="AI predicted root cause explanation.")
    recommendation: str = Field(..., description="AI auto corrective action recommendation.")
    blocking: bool = Field(default=False, description="Flags if this finding blocks energization/handover.")
    confidence: float = Field(default=0.80, description="Confidence rating of the AI analysis [0.0, 1.0].")


class CommissioningReadiness(BaseModel):
    """Multi-dimensional readiness breakdown scores for a system."""

    system: str = Field(..., description="Target system ID.")
    overall_score: float = Field(..., description="Weighted overall readiness score [0.0, 100.0].")
    documentation_ready: bool = Field(..., description="O&M manuals status.")
    equipment_ready: bool = Field(..., description="Equipment arrival status.")
    quality_ready: bool = Field(..., description="No outstanding critical findings.")
    schedule_ready: bool = Field(..., description="Activity slack status.")
    procurement_ready: bool = Field(..., description="Spare parts available.")
    overall_status: str = Field(..., description="Calculated status (READY, NOT_READY, BLOCKED).")


class CommissioningReport(BaseModel):
    """Consolidated commissioning validation report."""

    summary: str = Field(..., description="Narrative summary of commissioning status.")
    executive_summary: str = Field(..., description="Executive briefing statements.")
    system_readiness: List[CommissioningReadiness] = Field(..., description="Ready breakdown list.")
    failed_tests: List[CommissioningTest] = Field(..., description="List of failed tests.")
    critical_findings: List[TestFinding] = Field(..., description="Outstanding blocking findings.")
    blocked_systems: List[str] = Field(..., description="List of blocked system IDs.")
    recommended_actions: List[str] = Field(..., description="Prioritized corrective actions.")
    generated_documents: List[str] = Field(..., description="Completed package documents list.")
