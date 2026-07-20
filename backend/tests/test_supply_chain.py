"""Unit tests for the Supply Chain Visibility & Risk Agent of ConstructionLens.

Verifies supplier reliability, shipment congestions, alternative ranking models,
manufacturing milestones, ERP adapters, and schedule integration.
"""

from datetime import date, timedelta
from unittest.mock import MagicMock
import pytest

from app.services.retrieval.models import RetrievalCandidate, RetrievalContext
from app.services.schedule.models import ScheduleActivity, ProjectHealth
from app.services.schedule.dependency_graph import DependencyGraph
from app.services.schedule.predictor import ScheduleRiskPredictor
from app.services.schedule.service import ScheduleRiskService
from app.services.supply_chain.models import (
    ProcurementItem,
    Shipment,
    Supplier,
    ManufacturingStatus,
)
from app.services.supply_chain.supplier import SupplierIntelligence
from app.services.supply_chain.shipment import ShipmentIntelligence
from app.services.supply_chain.manufacturing import ManufacturingTracker
from app.services.supply_chain.lead_time import LongLeadAnalyzer
from app.services.supply_chain.alternative_supplier import AlternativeSupplierEngine
from app.services.supply_chain.erp import SAPAdapter, OracleAdapter, DynamicsAdapter
from app.services.supply_chain.risk_engine import SupplyChainRiskEngine
from app.services.supply_chain.service import SupplyChainVisibilityService


@pytest.fixture
def mock_retrieval_service():
    mock_service = MagicMock()
    chunk = RetrievalCandidate(
        chunk_uuid="chunk-xyz",
        score=0.88,
        document_id="specs.txt",
        metadata={"filename": "specs.txt"},
        text="Section 4.2 states that the contractor faces strict liquidated damages if cooling equipment is late.",
    )
    mock_context = RetrievalContext(
        query="...",
        selected_chunks=[chunk],
        total_candidates=1,
        final_context="...",
        estimated_tokens=5
    )
    mock_service.retrieve_context.return_value = mock_context
    return mock_service


@pytest.fixture
def mock_compliance_service():
    return MagicMock()


@pytest.fixture
def sample_schedule():
    act_1 = ScheduleActivity(
        activity_id="ACT-1",
        activity_name="Install main cooling tower",
        planned_start=date(2026, 7, 1),
        planned_finish=date(2026, 7, 15),
        actual_progress=10.0,
        status="IN_PROGRESS",
        assigned_team="Mechanical",
        dependencies=[],
        required_materials=["Primary Cooling Fan"],
        cost_per_day=2000.0,
    )
    act_2 = ScheduleActivity(
        activity_id="ACT-2",
        activity_name="Piping connections tests",
        planned_start=date(2026, 7, 15),
        planned_finish=date(2026, 7, 25),
        actual_progress=0.0,
        status="PLANNED",
        assigned_team="Piping",
        dependencies=["ACT-1"],
        cost_per_day=1500.0,
    )
    return [act_1, act_2]


def test_supplier_intelligence_scoring():
    intel = SupplierIntelligence()
    
    # Supplier with clean history and low active workload (0 active orders)
    sup_clean = Supplier(
        supplier_id="SUP-01",
        company_name="Alpha Turbines Inc",
        country="Germany",
        performance_score=0.95,
        on_time_delivery_rate=0.98,
        quality_score=0.99,
        average_lead_time=120,
        active_orders=0,
    )
    # Supplier with heavy workload (10 active orders)
    sup_busy = Supplier(
        supplier_id="SUP-02",
        company_name="Beta Pumps Ltd",
        country="China",
        performance_score=0.95,
        on_time_delivery_rate=0.98,
        quality_score=0.99,
        average_lead_time=90,
        active_orders=10,
    )

    score_clean = intel.compute_reliability_score(sup_clean)
    score_busy = intel.compute_reliability_score(sup_busy)

    # Clean score includes full workload capacity bonus (+0.10)
    assert score_clean == pytest.approx(0.95 * 0.20 + 0.98 * 0.40 + 0.99 * 0.30 + 0.10)
    # Busy score includes workload penalty cap (-0.10 deduction from capacity bonus)
    assert score_busy == pytest.approx(0.95 * 0.20 + 0.98 * 0.40 + 0.99 * 0.30 + 0.0)
    assert score_clean > score_busy


def test_shipment_intelligence_bottlenecks():
    intel = ShipmentIntelligence()
    
    # Customs pending delay shipment
    shipment_customs = Shipment(
        shipment_id="TRK-901",
        carrier="DHL Ocean",
        origin="Shanghai Port",
        destination="Houston Site",
        current_location="Customs Hub",
        estimated_arrival=date(2026, 7, 20),
        transport_mode="SEA",
        customs_status="PENDING",
        tracking_events=[{"event": "Customs inspection pending since July 10"}],
    )
    # Congested Port anchorage shipment
    shipment_port = Shipment(
        shipment_id="TRK-902",
        carrier="Maersk Line",
        origin="Shanghai Port",
        destination="LA Site",
        current_location="LA Anchorage Port Terminal",
        estimated_arrival=date(2026, 7, 22),
        transport_mode="SEA",
        customs_status="CLEARED",
        tracking_events=[],
    )

    delays_customs = intel.predict_delivery_delay(shipment_customs)
    delays_port = intel.predict_delivery_delay(shipment_port)

    assert delays_customs == 7  # customs delay penalty
    assert delays_port == 5     # port congestion delay penalty


def test_manufacturing_intelligence_tracker():
    tracker = ManufacturingTracker()
    
    # Delayed item
    item_delayed = ProcurementItem(
        item_id="ITEM-1",
        equipment_name="Cooling Tower fan",
        category="Mechanical",
        manufacturer="FanCo",
        supplier="FanCo",
        purchase_order="PO-01",
        required_date=date(2026, 7, 1),
        expected_delivery=date(2026, 7, 10),
        linked_schedule_activity="ACT-1",
        manufacturing_status=ManufacturingStatus.DELAYED,
        order_date=date(2026, 3, 1),
    )
    # Confirmed item (minor buffer check)
    item_confirmed = ProcurementItem(
        item_id="ITEM-2",
        equipment_name="Piping valving",
        category="HVAC",
        manufacturer="ValveCo",
        supplier="ValveCo",
        purchase_order="PO-02",
        required_date=date(2026, 7, 10),
        expected_delivery=date(2026, 7, 12),
        linked_schedule_activity="ACT-2",
        manufacturing_status=ManufacturingStatus.ORDER_CONFIRMED,
        order_date=date(2026, 5, 1),
    )

    delay_delayed = tracker.evaluate_manufacturing_delay(item_delayed)
    delay_confirmed = tracker.evaluate_manufacturing_delay(item_confirmed)

    assert delay_delayed == 10
    assert delay_confirmed == 2


def test_long_lead_analyzer_order_deadlines():
    analyzer = LongLeadAnalyzer()
    
    # Item with 90 days lead time
    item = ProcurementItem(
        item_id="ITEM-3",
        equipment_name="Gas Turbine Gen",
        category="Electrical",
        manufacturer="GenCo",
        supplier="GenCo",
        purchase_order="PO-03",
        required_date=date(2026, 10, 1),
        expected_delivery=date(2026, 10, 5),
        linked_schedule_activity="ACT-1",
        manufacturing_status=ManufacturingStatus.ORDER_CONFIRMED,
        lead_time_days=90,
        order_date=date(2026, 5, 1),
    )

    # Deadline = Oct 1 - 90 days = July 3
    deadline = analyzer.calculate_order_deadline(item)
    assert deadline == date(2026, 7, 3)

    # Evaluate warning alerts at July 1 (2 days before deadline) -> trigger warning
    alert_near = analyzer.generate_early_warning_alert(item, date(2026, 7, 1))
    # Evaluate warning alerts at July 5 (passed deadline by 2 days) -> trigger critical alert
    alert_passed = analyzer.generate_early_warning_alert(item, date(2026, 7, 5))

    assert alert_near is not None
    assert "nearing ordering deadline" in alert_near
    assert alert_passed is not None
    assert "passed its order deadline" in alert_passed


def test_alternative_supplier_ranking():
    engine = AlternativeSupplierEngine()
    
    backup_1 = Supplier(
        supplier_id="BK-1",
        company_name="Alt Sourcing A",
        country="USA",
        average_lead_time=15,  # Faster
        quality_score=0.92,
        on_time_delivery_rate=0.94,
    )
    backup_2 = Supplier(
        supplier_id="BK-2",
        company_name="Alt Sourcing B",
        country="Japan",
        average_lead_time=25,  # Slower
        quality_score=0.98,
        on_time_delivery_rate=0.97,
    )

    recs = engine.evaluate_alternatives(
        item_required_date=date(2026, 7, 10),
        base_expected_arrival=date(2026, 7, 30),  # delayed arrival is July 30
        alternatives=[backup_1, backup_2],
        current_date=date(2026, 7, 1),
    )

    # Backup 1 estimated arrival: July 16. Recovery = July 30 - July 16 = 14 days.
    # Backup 2 estimated arrival: July 26. Recovery = July 30 - July 26 = 4 days.
    assert recs[0].supplier == "Alt Sourcing A"  # Ranks higher due to 14 days recovery
    assert recs[0].schedule_recovery_days == 14
    assert recs[1].schedule_recovery_days == 4


def test_erp_adapter_abstractions():
    # Verify concrete clients implement ERP base contract
    sap = SAPAdapter()
    oracle = OracleAdapter()
    dynamics = DynamicsAdapter()

    po_sap = sap.fetch_purchase_order("PO-SAP-01")
    ship_oracle = oracle.fetch_shipment_status("TRK-ORC-01")
    mfg_dyn = dynamics.fetch_manufacturing_status("ITEM-DYN-01")

    assert po_sap["po_code"] == "PO-SAP-01"
    assert po_sap["source"] == "SAP_MM"
    
    assert ship_oracle["tracking"] == "TRK-ORC-01"
    assert ship_oracle["source"] == "Oracle_OTM"
    
    assert mfg_dyn["item_id"] == "ITEM-DYN-01"
    assert mfg_dyn["manufacturing_status"] == "Production Started"


def test_supply_chain_visibility_service_audit(
    mock_retrieval_service, mock_compliance_service, sample_schedule
):
    # Setup schedule risk mock dependencies
    sched_predictor = ScheduleRiskPredictor(
        retrieval_service=mock_retrieval_service,
        compliance_service=mock_compliance_service,
    )
    schedule_service = ScheduleRiskService(predictor=sched_predictor)

    # Setup supply chain risk mock dependencies
    risk_engine = SupplyChainRiskEngine(
        retrieval_service=mock_retrieval_service,
        compliance_service=mock_compliance_service,
    )
    alternative_engine = AlternativeSupplierEngine()
    
    visibility_service = SupplyChainVisibilityService(
        schedule_service=schedule_service,
        risk_engine=risk_engine,
        alternative_engine=alternative_engine,
    )

    # PO item delayed in factory floor (Manufacturing delayed -> 10 days delay)
    item = ProcurementItem(
        item_id="ITEM-COOL-01",
        equipment_name="Primary Cooling Fan",
        category="Mechanical",
        manufacturer="FanCo",
        supplier="FanCo",
        purchase_order="PO-COOL",
        required_date=date(2026, 7, 10),
        expected_delivery=date(2026, 7, 10),
        linked_schedule_activity="ACT-1",
        manufacturing_status=ManufacturingStatus.DELAYED,
        order_date=date(2026, 3, 1),
    )

    supplier = Supplier(
        supplier_id="SUP-FAN",
        company_name="FanCo",
        country="USA",
        average_lead_time=30,
        active_orders=2,
    )

    backup_supplier = Supplier(
        supplier_id="SUP-BACK",
        company_name="Alternate Fan Inc",
        country="Germany",
        average_lead_time=12,  # recovers delay
        quality_score=0.95,
        on_time_delivery_rate=0.96,
    )

    report = visibility_service.analyze_supply_chain(
        items=[item],
        suppliers=[supplier],
        shipments=[],
        current_date=date(2026, 7, 1),
        schedule_activities=sample_schedule,
        backup_suppliers=[backup_supplier],
    )

    assert len(report.high_risk_items) == 1
    # Check bidirectional CPM schedule shift integration
    # Delay on ACT-1 shifted the project revised completion
    assert report.predicted_schedule_impact["revised_completion_date"] > date(2026, 7, 25)
    # Check alternate recommendations ranking was populated
    assert len(report.recommended_actions) > 0
