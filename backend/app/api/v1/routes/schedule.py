"""FastAPI router for Schedule Risk Engine.

Enforces server-side subscription tier bounds (Growth/Enterprise required; Starter blocked with HTTP 402)
and Role Authorization (Planning Engineer, Project Manager, Project Director).
"""

from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict
from datetime import date
from pydantic import BaseModel, Field

from app.core.security import RequestContext, get_request_context, enforce_role_permission, enforce_subscription_tier, SubscriptionTier
from app.services.schedule.models import ScheduleActivity, ScheduleAnalysisReport
from app.services.schedule.service import ScheduleRiskService
from app.services.schedule.simulator import ScenarioSimulator
from app.dependencies import get_schedule_service

router = APIRouter(prefix="/schedule", tags=["Schedule"])


class AnalyzeScheduleRequest(BaseModel):
    activities: List[ScheduleActivity]
    current_date: date
    procurement_delays: List[str] = Field(default_factory=list)
    pending_documents: List[str] = Field(default_factory=list)


class SimulateScheduleRequest(BaseModel):
    activities: List[ScheduleActivity]
    delay_inputs: Dict[str, int] = Field(default_factory=dict)
    duration_modifiers: Dict[str, float] = Field(default_factory=dict)


class SimulationResponse(BaseModel):
    predicted_project_completion: date
    critical_path: List[str]


@router.post("/analyze", response_model=ScheduleAnalysisReport)
def analyze_schedule(
    req: AnalyzeScheduleRequest,
    service: ScheduleRiskService = Depends(get_schedule_service),
    context: RequestContext = Depends(get_request_context),
):
    """Analyzes CPM schedule risk, critical path, and slack bounds.

    Requires Growth or Enterprise Subscription tier. Enforces Planning / PM role checks.
    """
    enforce_subscription_tier(SubscriptionTier.GROWTH, "Schedule Risk Engine (CPM)", context)
    enforce_role_permission(["PROJECT DIRECTOR", "PROJECT MANAGER", "PLANNING ENGINEER"], "Schedule Risk Analysis", context)

    try:
        return service.analyze_schedule(
            activities=req.activities,
            current_date=req.current_date,
            procurement_delays=req.procurement_delays,
            pending_documents=req.pending_documents,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/simulate", response_model=SimulationResponse)
def simulate_schedule(
    req: SimulateScheduleRequest,
    context: RequestContext = Depends(get_request_context),
):
    """Simulates what-if delay scenarios on CPM critical path activities.

    Requires Growth or Enterprise Subscription tier. Enforces Planning / PM role checks.
    """
    enforce_subscription_tier(SubscriptionTier.GROWTH, "Schedule Risk Simulation", context)
    enforce_role_permission(["PROJECT DIRECTOR", "PROJECT MANAGER", "PLANNING ENGINEER"], "Schedule Risk Simulation", context)

    try:
        simulator = ScenarioSimulator()
        new_date, crit_path = simulator.simulate_scenario(
            activities=req.activities,
            delay_inputs=req.delay_inputs,
            duration_modifiers=req.duration_modifiers,
        )
        return SimulationResponse(
            predicted_project_completion=new_date,
            critical_path=crit_path,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
