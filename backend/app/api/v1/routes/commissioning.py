"""FastAPI router for Commissioning QA Copilot.

Enforces server-side Role Authorization (Commissioning Engineer, QA/QC Engineer, Project Manager, Project Director).
"""

from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict
from datetime import date
from pydantic import BaseModel, Field

from app.core.security import RequestContext, get_request_context, enforce_role_permission, enforce_subscription_tier, SubscriptionTier
from app.services.commissioning.models import (
    CommissioningSystem,
    CommissioningTest,
    CommissioningReport,
)
from app.services.schedule.models import ScheduleActivity
from app.services.commissioning.service import CommissioningService
from app.dependencies import get_commissioning_service

router = APIRouter(prefix="/commissioning", tags=["Commissioning"])


class EvaluateCommissioningRequest(BaseModel):
    systems: List[CommissioningSystem]
    tests: List[CommissioningTest]
    current_date: date
    schedule_activities: List[ScheduleActivity]
    mock_doc_statuses: Dict[str, bool] = Field(default_factory=dict)


@router.post("/evaluate", response_model=CommissioningReport)
def evaluate_commissioning(
    req: EvaluateCommissioningRequest,
    service: CommissioningService = Depends(get_commissioning_service),
    context: RequestContext = Depends(get_request_context),
):
    """Evaluates commissioning readiness, test scripts, and system dependency trees.

    Requires Growth or Enterprise Subscription tier. Enforces Commissioning / QA / PM / Director role checks.
    """
    enforce_subscription_tier(SubscriptionTier.GROWTH, "Commissioning QA Engine", context)
    enforce_role_permission(
        allowed_roles=["PROJECT DIRECTOR", "PROJECT MANAGER", "COMMISSIONING ENGINEER", "QA/QC ENGINEER"],
        action_description="Commissioning QA Evaluation",
        context=context,
    )

    try:
        return service.evaluate_commissioning(
            systems=req.systems,
            tests=req.tests,
            current_date=req.current_date,
            schedule_activities=req.schedule_activities,
            mock_doc_statuses=req.mock_doc_statuses,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
