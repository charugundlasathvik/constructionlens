"""FastAPI router for Supply Chain Visibility Agent.
"""

from fastapi import APIRouter, Depends, HTTPException
from typing import List
from datetime import date
from pydantic import BaseModel, Field

from app.services.supply_chain.models import ProcurementItem, Supplier, Shipment, SupplyChainReport
from app.services.schedule.models import ScheduleActivity
from app.services.supply_chain.service import SupplyChainVisibilityService
from app.dependencies import get_supply_chain_service

router = APIRouter(prefix="/supply-chain", tags=["Supply Chain"])


class AnalyzeSupplyChainRequest(BaseModel):
    items: List[ProcurementItem]
    suppliers: List[Supplier]
    shipments: List[Shipment]
    current_date: date
    schedule_activities: List[ScheduleActivity]
    backup_suppliers: List[Supplier] = Field(default_factory=list)
    sync_count: int = Field(default=0, description="Deterministic count of Sync operations.")


@router.post("/analyze", response_model=SupplyChainReport)
def analyze_supply_chain(
    req: AnalyzeSupplyChainRequest,
    service: SupplyChainVisibilityService = Depends(get_supply_chain_service),
):
    try:
        return service.analyze_supply_chain(
            items=req.items,
            suppliers=req.suppliers,
            shipments=req.shipments,
            current_date=req.current_date,
            schedule_activities=req.schedule_activities,
            backup_suppliers=req.backup_suppliers,
            sync_count=req.sync_count,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
