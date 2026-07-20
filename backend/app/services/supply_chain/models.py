"""Data models for the Supply Chain Visibility & Risk Agent of ConstructionLens.

Defines procurement items, shipments, suppliers, alternative recommendations, and reports.
"""

from datetime import date
from enum import Enum
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class ManufacturingStatus(str, Enum):
    """Reflects the manufacturing progress state of a procurement item."""

    ORDER_CONFIRMED = "Order Confirmed"
    PRODUCTION_STARTED = "Production Started"
    QA_INSPECTION = "QA Inspection"
    READY_FOR_DISPATCH = "Ready for Dispatch"
    DELAYED = "Delayed"
    COMPLETED = "Completed"


class ProcurementItem(BaseModel):
    """Represents a single purchased equipment or material block."""

    item_id: str = Field(..., description="Unique procurement ID (e.g. ITEM-501).")
    equipment_name: str = Field(..., description="Purchased equipment title.")
    category: str = Field(..., description="Engineering domain category.")
    manufacturer: str = Field(..., description="Manufacturing company.")
    supplier: str = Field(..., description="Supplier company name.")
    purchase_order: str = Field(..., description="Purchase Order (PO) code.")
    quantity: int = Field(default=1, description="Quantity ordered.")
    required_date: date = Field(..., description="Deadline date required on site.")
    expected_delivery: date = Field(..., description="Forecasted delivery date.")
    actual_delivery: Optional[date] = Field(default=None, description="Actual arrival date on site.")
    current_location: str = Field(default="Factory", description="Geospatial or status tracker.")
    status: str = Field(default="MANUFACTURING", description="Procurement stage status.")
    criticality: str = Field(default="MEDIUM", description="Schedule criticality weight (HIGH, MEDIUM, LOW).")
    linked_schedule_activity: str = Field(..., description="Associated schedule activity ID.")
    manufacturing_status: ManufacturingStatus = Field(
        default=ManufacturingStatus.ORDER_CONFIRMED,
        description="Active state in factory floor.",
    )
    lead_time_days: int = Field(default=90, description="Standard supplier lead time in days.")
    order_date: date = Field(..., description="Date PO was issued.")


class Shipment(BaseModel):
    """Details active ocean, air, or road freight transit details."""

    shipment_id: str = Field(..., description="Unique tracking number.")
    carrier: str = Field(..., description="Logistics company name.")
    origin: str = Field(..., description="Origin port or warehouse.")
    destination: str = Field(..., description="Destination site or port.")
    current_location: str = Field(..., description="Geospatial status context.")
    estimated_arrival: date = Field(..., description="Forecasted arrival date.")
    actual_arrival: Optional[date] = Field(default=None, description="Actual arrival date.")
    transport_mode: str = Field(default="SEA", description="Freight mode (SEA, AIR, ROAD, RAIL).")
    tracking_events: List[Dict[str, Any]] = Field(default_factory=list, description="Historical events log.")
    customs_status: str = Field(default="PENDING", description="Customs clearance status (PENDING, CLEARED).")


class Supplier(BaseModel):
    """Represents an external equipment manufacturer or vendor profile."""

    supplier_id: str = Field(..., description="Unique supplier code.")
    company_name: str = Field(..., description="Supplier company name.")
    country: str = Field(..., description="Country of origin.")
    performance_score: float = Field(default=1.0, description="Performance ranking [0.0, 1.0].")
    on_time_delivery_rate: float = Field(default=1.0, description="Lead-time correctness rate [0.0, 1.0].")
    quality_score: float = Field(default=1.0, description="QA inspection pass rate [0.0, 1.0].")
    average_lead_time: int = Field(..., description="Standard order lead time in days.")
    active_orders: int = Field(default=0, description="Count of open PO orders.")
    past_delays: int = Field(default=0, description="Count of past delayed shipments.")
    risk_level: str = Field(default="LOW", description="Risk level (HIGH, MEDIUM, LOW).")


class SupplyChainRisk(BaseModel):
    """Predicted risk details compiled for a procurement item."""

    risk_id: str = Field(..., description="Unique risk prediction identifier.")
    equipment: str = Field(..., description="Purchased equipment title.")
    supplier: str = Field(..., description="Supplier company name.")
    shipment: Optional[str] = Field(default=None, description="Tracking code reference.")
    risk_category: str = Field(..., description="Risk class (Supplier, Customs, Port Congestion).")
    risk_probability: float = Field(..., description="Fitted delay probability [0.0, 1.0].")
    business_impact: str = Field(..., description="Rating (HIGH, MEDIUM, LOW).")
    critical_path_impact: bool = Field(..., description="Flags if linked activity is critical path.")
    predicted_delay_days: int = Field(..., description="Estimated delivery shift delay in days.")
    root_causes: List[str] = Field(..., description="Faceted list of risk causes.")
    recommended_actions: List[str] = Field(..., description="Mitigation recommendations.")
    confidence: float = Field(..., description="Self-confidence score [0.0, 1.0].")


class AlternativeSupplierRecommendation(BaseModel):
    """Alternative supply source options generated by AI engine."""

    supplier: str = Field(..., description="Alternate supplier name.")
    estimated_delivery: date = Field(..., description="Expected arrival date if switched.")
    estimated_cost: float = Field(..., description="Estimated cost of PO if switched.")
    quality_score: float = Field(..., description="Alternate supplier quality score.")
    schedule_recovery_days: int = Field(..., description="Estimated schedule days recovered.")
    recommendation_score: float = Field(..., description="Weighted score ranking [0.0, 1.0].")
    reason: str = Field(..., description="Trade-off details (speed vs. cost vs. quality).")


class ShipmentInfo(BaseModel):
    """Refined transit and scheduling details for a specific shipment."""

    shipment_id: str = Field(..., description="Unique tracking number.")
    equipment: str = Field(..., description="Equipment name associated with the shipment.")
    supplier: str = Field(..., description="Supplier company name.")
    status: str = Field(..., description="Current shipment status.")
    origin: str = Field(..., description="Origin port or site.")
    current_location: str = Field(..., description="Geospatial or site tracker location.")
    destination: str = Field(..., description="Destination site or port.")
    eta: date = Field(..., description="Estimated time of arrival.")
    delay_days: int = Field(default=0, description="Total days of delay in transit.")
    timeline_stage: str = Field(default="Ordered", description="Active stage in timeline.")
    risk_level: str = Field(default="LOW", description="Overall shipment risk level (LOW, MEDIUM, HIGH).")
    affected_activities: List[str] = Field(default_factory=list, description="Downstream activities affected by delays.")
    ai_summary: str = Field(..., description="AI generated summary statement.")
    related_documents: List[str] = Field(default_factory=list, description="Indexed documents related to this shipment.")


class SupplierPerformance(BaseModel):
    """Consolidated performance profile for active procurement suppliers."""

    supplier_name: str = Field(..., description="Supplier company name.")
    qa_pass_rate: float = Field(..., description="Quality verification rate.")
    delivery_performance: float = Field(..., description="On-time delivery rate.")
    average_delay_days: int = Field(..., description="Average delay in days.")
    documents_submitted: int = Field(..., description="Count of project submittals/documents uploaded.")
    open_ncr_count: int = Field(..., description="Count of unresolved Quality Non-Conformance Reports.")
    overall_risk: str = Field(..., description="Supplier overall risk category.")


class SupplyChainReport(BaseModel):
    """Consolidated project procurement visibility and risk report."""

    summary: str = Field(..., description="Executive summary overview.")
    high_risk_items: List[SupplyChainRisk] = Field(..., description="List of high risk items.")
    supplier_rankings: Dict[str, float] = Field(..., description="Calculated supplier score index.")
    shipment_status: Dict[str, Any] = Field(..., description="Tracking summary details.")
    predicted_schedule_impact: Dict[str, Any] = Field(..., description="Downstream CPM schedule impact details.")
    recommended_actions: List[str] = Field(..., description="Consolidated action recommendations.")
    executive_summary: str = Field(..., description="Summary statement for dashboard.")
    shipments: List[ShipmentInfo] = Field(default_factory=list, description="Enriched shipments list.")
    suppliers: List[SupplierPerformance] = Field(default_factory=list, description="Enriched suppliers profiles.")
