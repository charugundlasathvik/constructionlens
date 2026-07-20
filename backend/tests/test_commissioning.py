"""Unit tests for the Commissioning Quality Assurance Copilot of ConstructionLens.

Verifies Digital Twin aggregations, Uptime standards, checklists, test validations,
dependency blockages, what-if simulations, and documentation punches.
"""

from datetime import datetime, date
import copy
from unittest.mock import MagicMock
import pytest

from app.services.retrieval.models import RetrievalCandidate, RetrievalContext
from app.services.schedule.models import ScheduleActivity, ProjectHealth
from app.services.schedule.service import ScheduleRiskService
from app.services.supply_chain.service import SupplyChainVisibilityService
from app.services.commissioning.models import (
    CommissioningSystem,
    CommissioningTest,
    TestFinding,
)
from app.services.commissioning.twin import DigitalTwinNode
from app.services.commissioning.ist import ISTEngine, ISTSequence, ISTStep
from app.services.commissioning.standards import UptimeTierIIIProvider, UptimeTierIVProvider
from app.services.commissioning.checklist import ChecklistEngine
from app.services.commissioning.test_engine import TestValidationEngine
from app.services.commissioning.readiness import ReadinessEngine
from app.services.commissioning.service import CommissioningService


@pytest.fixture
def mock_retrieval_service():
    return MagicMock()


@pytest.fixture
def mock_compliance_service():
    return MagicMock()


@pytest.fixture
def mock_schedule_service():
    # Mock Schedule service output report
    mock_service = MagicMock()
    mock_report = MagicMock()
    mock_report.critical_path_analysis = "ACT-1"
    mock_report.overall_project_health = ProjectHealth.HEALTHY
    mock_report.predicted_project_completion = date(2026, 7, 25)
    mock_service.analyze_schedule.return_value = mock_report
    return mock_service


@pytest.fixture
def mock_supply_chain_service():
    return MagicMock()


@pytest.fixture
def sample_schedule():
    act_1 = ScheduleActivity(
        activity_id="ACT-1",
        activity_name="UPS system on-site energization",
        planned_start=date(2026, 7, 1),
        planned_finish=date(2026, 7, 15),
        actual_progress=50.0,
        status="IN_PROGRESS",
        assigned_team="Electrical",
        dependencies=[],
        cost_per_day=3000.0,
    )
    return [act_1]


@pytest.fixture
def sample_systems():
    # SYS-UPS-01 is critical, SYS-CHILLER-01 depends on SYS-UPS-01
    sys_ups = CommissioningSystem(
        system_id="SYS-UPS-01",
        system_name="Main Uninterruptible Power Supply",
        discipline="Electrical",
        tier_level="Tier IV",
        status="TESTING",
        dependencies=[],
        linked_schedule_activity="ACT-1",
        linked_documents=["drawing_ups.pdf"],
        required_tests=["Insulation Resistance Test (Megger)", "UPS Load Bank Testing & Battery Discharge"],
    )
    sys_chiller = CommissioningSystem(
        system_id="SYS-CHILLER-01",
        system_name="Chilled Water Cooling System",
        discipline="Mechanical",
        tier_level="Tier III",
        status="INSTALLED",
        dependencies=["SYS-UPS-01"],
        linked_schedule_activity="ACT-2",
        linked_documents=["drawing_chiller.pdf"],
        required_tests=["Hydrostatic Piping Pressure Test"],
    )
    return [sys_ups, sys_chiller]


def test_digital_twin_readiness_aggregation():
    # Root: Data Centre
    root = DigitalTwinNode("DC-01", "Hyperscale Main Building", "SYSTEM")
    
    # Subsystems
    sub_elec = DigitalTwinNode("SUB-ELEC", "Electrical Infrastructure", "SUBSYSTEM")
    sub_mech = DigitalTwinNode("SUB-MECH", "Mechanical Infrastructure", "SUBSYSTEM")

    # Equipment (terminal nodes)
    eq_ups_1 = DigitalTwinNode("EQ-UPS-1", "UPS Cabin A", "EQUIPMENT", base_readiness=95.0)
    eq_ups_2 = DigitalTwinNode("EQ-UPS-2", "UPS Cabin B", "EQUIPMENT", base_readiness=85.0)
    eq_chiller = DigitalTwinNode("EQ-CHILL", "Chiller unit", "EQUIPMENT", base_readiness=60.0)

    sub_elec.add_child(eq_ups_1)
    sub_elec.add_child(eq_ups_2)
    sub_mech.add_child(eq_chiller)

    root.add_child(sub_elec)
    root.add_child(sub_mech)

    # Subsystem electrical aggregation = (95 + 85) / 2 = 90.0%
    # Subsystem mechanical aggregation = 60.0%
    # Root system aggregation = (90 + 60) / 2 = 75.0%
    assert sub_elec.aggregate_readiness() == 90.0
    assert sub_mech.aggregate_readiness() == 60.0
    assert root.aggregate_readiness() == 75.0


def test_ist_engine_sequence_validation():
    engine = ISTEngine()
    
    # Generator failure load transfer sequence
    seq = ISTSequence("IST-GEN-01", "Generator Black Start Failure Sequence")
    seq.add_step(ISTStep("S1", "Gen signals start", "SYS-GEN", "RUNNING"))
    seq.add_step(ISTStep("S2", "ATS switch", "SYS-ATS", "TRANSFERRED"))
    seq.add_step(ISTStep("S3", "UPS power supply switch", "SYS-UPS", "BATTERY"))

    # Case 1: Valid run
    states_passed = {
        "SYS-GEN": "RUNNING",
        "SYS-ATS": "TRANSFERRED",
        "SYS-UPS": "BATTERY",
    }
    passed, errors = engine.validate_sequence_run(seq, states_passed)
    assert passed is True
    assert len(errors) == 0

    # Case 2: Failed step run
    states_failed = {
        "SYS-GEN": "RUNNING",
        "SYS-ATS": "TRANSFERRED",
        "SYS-UPS": "OFFLINE",  # failed
    }
    passed_f, errors_f = engine.validate_sequence_run(seq, states_failed)
    assert passed_f is False
    assert len(errors_f) == 1
    assert "OFFLINE" in errors_f[0]


def test_uptime_standards_provider_compliance():
    tier_iii = UptimeTierIIIProvider()
    tier_iv = UptimeTierIVProvider()

    # Test 1: Tier III Dual feed check
    test_iii = CommissioningTest(
        test_id="TST-01",
        system="SYS-UPS",
        test_name="UPS voltage drop checks",
        standard="Uptime Tier III",
        category="Electrical",
        acceptance_criteria="Dual feeds >= 218.5V",
        measured_values={"voltage_feed_a": 225.0, "voltage_feed_b": 205.0},  # Feed B fell below 218.5V (nominal 230V)
        expected_values={"nominal_voltage": 230.0},
        engineer="Dave",
    )

    passed_iii, reason_iii = tier_iii.validate_test_compliance(test_iii)
    assert passed_iii is False
    assert "Feed B: 205.0V" in reason_iii

    # Test 2: Tier IV Load imbalance check
    test_iv = CommissioningTest(
        test_id="TST-02",
        system="SYS-UPS-02",
        test_name="UPS active-active balance checks",
        standard="Uptime Tier IV",
        category="Electrical",
        acceptance_criteria="Load imbalance <= 20%",
        measured_values={"load_percentage_a": 65.0, "load_percentage_b": 35.0},  # Imbalance is 30%
        expected_values={},
        engineer="Dave",
    )

    passed_iv, reason_iv = tier_iv.validate_test_compliance(test_iv)
    assert passed_iv is False
    assert "Imbalance: 30.0%" in reason_iv


def test_ai_root_cause_analysis():
    engine = TestValidationEngine()
    
    # Test discharge failure -> cell imbalance
    test_batt = CommissioningTest(
        test_id="TST-03",
        system="SYS-UPS",
        test_name="UPS Load Bank Testing & Battery Discharge",
        standard="BICSI",
        category="Electrical",
        acceptance_criteria="...",
        measured_values={},
        expected_values={},
        engineer="Dave",
    )

    cause, rec, conf = engine.analyze_root_cause(test_batt)
    assert "impedance imbalance" in cause.lower()
    assert "impedance checks" in rec.lower()
    assert conf == 0.88


def test_commissioning_service_what_if_analysis(
    mock_schedule_service, mock_supply_chain_service, sample_systems, sample_schedule
):
    service = CommissioningService(
        schedule_service=mock_schedule_service,
        supply_chain_service=mock_supply_chain_service,
    )

    # Incomplete test sheets (Failed megger check)
    failed_test = CommissioningTest(
        test_id="T-UPS-01",
        system="SYS-UPS-01",
        test_name="Insulation Resistance Test (Megger)",
        standard="TIA-942",
        category="Electrical",
        acceptance_criteria="Max leakage db <= 3.0",
        measured_values={"max_attenuation_db": 5.2},  # failed limit
        expected_values={"max_attenuation_db": 3.0},
        engineer="Dave",
    )

    # Run evaluations with documentation APPROVED = False
    doc_statuses = {"SYS-UPS-01": False}  # documentation missing -> NOT_READY
    
    report_blocked = service.evaluate_commissioning(
        systems=copy.deepcopy(sample_systems),
        tests=[failed_test],
        current_date=date(2026, 7, 1),
        schedule_activities=sample_schedule,
        mock_doc_statuses=doc_statuses,
    )

    # 1. SYS-UPS-01 fails validation -> raises critical finding
    # 2. SYS-CHILLER-01 depends on SYS-UPS-01 -> blocks downstream system!
    assert len(report_blocked.failed_tests) == 1
    assert len(report_blocked.critical_findings) == 1
    assert "SYS-CHILLER-01" in report_blocked.blocked_systems
    
    # What-if scenario: Switch doc status to True and resolve failed test
    doc_statuses_ok = {"SYS-UPS-01": True}
    passed_test = CommissioningTest(
        test_id="T-UPS-01",
        system="SYS-UPS-01",
        test_name="Insulation Resistance Test (Megger)",
        standard="TIA-942",
        category="Electrical",
        acceptance_criteria="Max leakage db <= 3.0",
        measured_values={"max_attenuation_db": 2.1},  # passes!
        expected_values={"max_attenuation_db": 3.0},
        engineer="Dave",
    )

    report_ok = service.evaluate_commissioning(
        systems=copy.deepcopy(sample_systems),
        tests=[passed_test],
        current_date=date(2026, 7, 1),
        schedule_activities=sample_schedule,
        mock_doc_statuses=doc_statuses_ok,
    )

    # Verify that the test passed, blockages are cleared, and CHILLER is no longer blocked!
    assert len(report_ok.failed_tests) == 0
    assert "SYS-CHILLER-01" not in report_ok.blocked_systems
