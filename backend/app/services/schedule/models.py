"""Data models for the Predictive Schedule Risk Engine of ConstructionLens.

Defines activities, dependencies, risks, and report packages.
"""

from datetime import date
from enum import Enum
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class DependencyType(str, Enum):
    """Activity relationship dependency models."""

    FS = "FS"  # Finish-to-Start
    SS = "SS"  # Start-to-Start
    FF = "FF"  # Finish-to-Finish
    SF = "SF"  # Start-to-Finish


class ProjectHealth(str, Enum):
    """Aggregate health ratings for schedules."""

    HEALTHY = "HEALTHY"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class RiskLevel(str, Enum):
    """Risk weighting tags."""

    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class MitigationPriority(str, Enum):
    """Action priority classification."""

    IMMEDIATE = "IMMEDIATE"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class ScheduleActivity(BaseModel):
    """Represents a single project task or event in the schedule."""

    activity_id: str = Field(..., description="Unique task identifier (e.g. ACT-101).")
    activity_name: str = Field(..., description="Descriptive task title.")
    planned_start: date = Field(..., description="Target planned start date.")
    planned_finish: date = Field(..., description="Target planned completion date.")
    actual_progress: float = Field(default=0.0, description="Completed progress percentage [0.0, 100.0].")
    status: str = Field(default="PLANNED", description="Task state (PLANNED, IN_PROGRESS, COMPLETED).")
    assigned_team: str = Field(..., description="Responsible engineering/subcontractor team.")
    dependencies: List[str] = Field(default_factory=list, description="IDs of parent activities.")
    required_materials: List[str] = Field(default_factory=list, description="Critical parts list.")
    required_documents: List[str] = Field(default_factory=list, description="Drawings or approval file tags.")
    milestone: bool = Field(default=False, description="Flags if this activity is a project milestone.")
    cost_per_day: float = Field(default=1000.0, description="Estimated delay burn rate cost per day.")


class ScheduleDependency(BaseModel):
    """Represents a relationship link between parent and child tasks."""

    parent_activity: str = Field(..., description="Sourcing parent activity ID.")
    child_activity: str = Field(..., description="Target successor activity ID.")
    dependency_type: DependencyType = Field(default=DependencyType.FS, description="Task link model.")
    critical: bool = Field(default=False, description="Flags if link is on critical path.")


class ScheduleRisk(BaseModel):
    """Predicted risk details compiled for an activity."""

    activity_id: str = Field(..., description="At-risk activity identifier.")
    activity_name: str = Field(..., description="Activity title.")
    risk_level: RiskLevel = Field(..., description="Risk rating.")
    probability: float = Field(..., description="Delay probability score [0.0, 1.0].")
    predicted_delay: int = Field(..., description="Predicted shift delay in days.")
    root_causes: List[str] = Field(..., description="Detected trigger factors (e.g. weather, materials).")
    affected_activities: List[str] = Field(..., description="Successor activities pushed.")
    affected_milestones: List[str] = Field(..., description="Successor milestones affected.")
    critical_path: bool = Field(..., description="Flags if activity resides on critical path.")
    recommended_actions: List[str] = Field(..., description="Actionable mitigation recommendations.")
    confidence: float = Field(..., description="Self-confidence score [0.0, 1.0].")
    risk_breakdown: Dict[str, float] = Field(
        ...,
        description="Faceted scores (schedule, procurement, document, compliance, resource, weather).",
    )
    estimated_cost_impact: float = Field(..., description="Estimated cost burn impact.")
    predicted_completion_date: date = Field(..., description="Calculated task finish date.")
    mitigation_priority: MitigationPriority = Field(..., description="Action urgency tag.")


class ScheduleAnalysisReport(BaseModel):
    """Consolidated project schedule risk analysis report."""

    summary: str = Field(..., description="Executive overview of schedule risks.")
    overall_project_health: ProjectHealth = Field(..., description="Aggregate health rating.")
    high_risk_activities: List[ScheduleRisk] = Field(..., description="High risk schedule risks.")
    medium_risk_activities: List[ScheduleRisk] = Field(..., description="Medium risk schedule risks.")
    low_risk_activities: List[ScheduleRisk] = Field(..., description="Low risk schedule risks.")
    critical_path_analysis: str = Field(..., description="Critical path diagnostics summary.")
    recommendations: List[str] = Field(..., description="Grouped prioritized action items.")
    predicted_project_completion: date = Field(..., description="Aggregated project completion date.")
