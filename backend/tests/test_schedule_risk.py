"""Unit tests for the Predictive Schedule Risk Engine of ConstructionLens.

Verifies Critical Path Method (CPM) slacks, delay propagation shifts,
Risk Fusion score calculations, scenario simulations, and mitigations.
"""

from datetime import date, timedelta
from unittest.mock import MagicMock
import pytest

from app.services.retrieval.models import RetrievalCandidate, RetrievalContext
from app.services.schedule.models import (
    ScheduleActivity,
    ScheduleRisk,
    RiskLevel,
    ProjectHealth,
)
from app.services.schedule.dependency_graph import DependencyGraph
from app.services.schedule.fusion import RiskFusionEngine
from app.services.schedule.analyzer import ImpactAnalyzer
from app.services.schedule.simulator import ScenarioSimulator
from app.services.schedule.predictor import ScheduleRiskPredictor
from app.services.schedule.service import ScheduleRiskService


@pytest.fixture
def mock_retrieval_service():
    mock_service = MagicMock()
    # Mock return context for RAG delay evidence lookup
    chunk = RetrievalCandidate(
        chunk_uuid="chunk-abc",
        score=0.9,
        document_id="specs.txt",
        metadata={"filename": "specs.txt"},
        text="The mechanical vendor reported a delay in cooling tower shipping.",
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
def sample_activities():
    # Define a simple schedule of 4 activities
    # Project Start: 2026-07-01
    act_1 = ScheduleActivity(
        activity_id="ACT-1",
        activity_name="Civil site foundation work",
        planned_start=date(2026, 7, 1),
        planned_finish=date(2026, 7, 10),  # duration = 9 days
        actual_progress=30.0,
        status="IN_PROGRESS",
        assigned_team="Civil",
        dependencies=[],
        cost_per_day=2000.0,
    )
    act_2 = ScheduleActivity(
        activity_id="ACT-2",
        activity_name="Mechanical framings setup",
        planned_start=date(2026, 7, 10),
        planned_finish=date(2026, 7, 20),  # duration = 10 days
        actual_progress=0.0,
        status="PLANNED",
        assigned_team="Mechanical",
        dependencies=["ACT-1"],
        cost_per_day=1500.0,
    )
    act_3 = ScheduleActivity(
        activity_id="ACT-3",
        activity_name="HVAC exterior piping",
        planned_start=date(2026, 7, 10),
        planned_finish=date(2026, 7, 15),  # duration = 5 days, non-critical path
        actual_progress=0.0,
        status="PLANNED",
        assigned_team="HVAC",
        dependencies=["ACT-1"],
        required_materials=["power valves"],
        cost_per_day=1000.0,
    )
    act_4 = ScheduleActivity(
        activity_id="ACT-4",
        activity_name="Final testing and commissioning",
        planned_start=date(2026, 7, 20),
        planned_finish=date(2026, 7, 25),  # duration = 5 days
        actual_progress=0.0,
        status="PLANNED",
        assigned_team="Commissioning",
        dependencies=["ACT-2", "ACT-3"],
        milestone=True,
        cost_per_day=3000.0,
    )
    return [act_1, act_2, act_3, act_4]


def test_critical_path_method_calculations(sample_activities):
    graph = DependencyGraph()
    for act in sample_activities:
        duration = (act.planned_finish - act.planned_start).days
        graph.add_activity(act.activity_id, duration)

    for act in sample_activities:
        for parent_id in act.dependencies:
            graph.add_dependency(parent_id, act.activity_id)

    graph.calculate_cpm()

    # Assertions
    # Project total baseline duration is 24 days (ACT-1 (9) + ACT-2 (10) + ACT-4 (5))
    # ACT-3 has 5 days of float slack (Late Finish 19 - Early Finish 14)
    assert graph.nodes["ACT-1"].slack == 0
    assert graph.nodes["ACT-1"].critical is True
    
    assert graph.nodes["ACT-2"].slack == 0
    assert graph.nodes["ACT-2"].critical is True
    
    assert graph.nodes["ACT-3"].slack == 5
    assert graph.nodes["ACT-3"].critical is False
    
    assert graph.nodes["ACT-4"].slack == 0
    assert graph.nodes["ACT-4"].critical is True


def test_delay_propagation_checks(sample_activities):
    graph = DependencyGraph()
    for act in sample_activities:
        duration = (act.planned_finish - act.planned_start).days
        graph.add_activity(act.activity_id, duration)

    for act in sample_activities:
        for parent_id in act.dependencies:
            graph.add_dependency(parent_id, act.activity_id)

    # Scenarios:
    # 1. Delay ACT-1 (critical) by 6 days -> Pushes successor ACT-2, ACT-3, ACT-4 by 6 days.
    delays_1 = {"ACT-1": 6}
    propagated_1 = graph.propagate_delays(delays_1)
    
    assert propagated_1["ACT-1"] == 6
    assert propagated_1["ACT-2"] == 6
    assert propagated_1["ACT-4"] == 6
    assert propagated_1["ACT-3"] == 6

    # 2. Delay ACT-3 (non-critical with 5 days slack) by 3 days -> Should NOT delay ACT-4.
    delays_2 = {"ACT-3": 3}
    propagated_2 = graph.propagate_delays(delays_2)
    assert propagated_2["ACT-3"] == 3
    # ACT-4 is not delayed since slack (5) absorbed the delay (3)
    assert propagated_2["ACT-4"] == 0


def test_risk_fusion_engine_computes_weighted_score(sample_activities):
    engine = RiskFusionEngine()
    act = sample_activities[0]  # ACT-1 (Civil Foundation, Planned Start: 2026-07-01, Finish: 2026-07-10)
    
    # Progress lag check:
    # Evaluate at 2026-07-07. Elapsed days: 6. Total duration: 9 days.
    # Expected progress ratio: 6/9 = 66.6%. Actual progress: 30%. Lag: 36.6% -> score = 0.366
    score, breakdown = engine.fuse_risks(
        act=act,
        current_date=date(2026, 7, 7),
        procurement_delays=[],
        pending_documents=[],
        compliance_issues=[],
    )
    
    assert 0.35 <= breakdown["schedule"] <= 0.38
    # Fused score is weighted schedule score (0.35 * 0.366) + default resources (0.10 * 0.0) = ~0.13
    assert 0.10 <= score <= 0.20


def test_scenario_simulator_what_if_analysis(sample_activities):
    simulator = ScenarioSimulator()
    
    # Delay ACT-3 by 7 days (pushed project completion since slack is 5 days, causing 2 days total delay)
    # Speedup ACT-2 by 50% (duration multiplier = 0.5, compresses duration from 10 to 5 days)
    delay_inputs = {"ACT-3": 7}
    duration_modifiers = {"ACT-2": 0.5}
    
    new_completion, new_critical_path = simulator.simulate_scenario(
        activities=sample_activities,
        delay_inputs=delay_inputs,
        duration_modifiers=duration_modifiers,
    )
    
    # Baseline total duration: 24 days.
    # Modified: ACT-1 (9) + ACT-2 (5) + ACT-4 (5) = 19 days.
    # Shifted: ACT-3 duration remains 5 days. Delay of 7 days means total EF = 9 + 5 + 7 = 21 days.
    # ACT-4 starts after max(ACT-2 EF (14), ACT-3 EF (21)) = 21. ACT-4 EF = 21 + 5 = 26 days.
    # Project completion should be Anchor (2026-07-01) + 26 days = 2026-07-27.
    assert new_completion == date(2026, 7, 1) + timedelta(days=26)
    # ACT-3 should now reside on the critical path since it caused the bottleneck
    assert "ACT-3" in new_critical_path


def test_schedule_service_auditing(
    mock_retrieval_service, mock_compliance_service, sample_activities
):
    predictor = ScheduleRiskPredictor(
        retrieval_service=mock_retrieval_service,
        compliance_service=mock_compliance_service,
    )
    service = ScheduleRiskService(predictor=predictor)
    
    # Run analysis at 2026-07-07. Mock procurement delays on valves.
    report = service.analyze_schedule(
        activities=sample_activities,
        current_date=date(2026, 7, 7),
        procurement_delays=["power valves"],
        pending_documents=[],
    )
    
    assert isinstance(report.overall_project_health, ProjectHealth)
    assert len(report.recommendations) > 0
    # Valuing cost impact calculations
    assert report.predicted_project_completion > date(2026, 7, 25)
