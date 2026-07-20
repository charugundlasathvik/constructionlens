"""Schedule Risk analysis Orchestrator Service.

Coordinates building CPM graph structures, predicting delay probabilities,
traversing downstream successor impacts, prioritizing mitigations,
and compiling consolidated schedule reports.
"""

from datetime import date, timedelta
from typing import List, Dict, Any

from app.core.logging import logger
from app.services.schedule.models import (
    ScheduleActivity,
    ScheduleRisk,
    ScheduleAnalysisReport,
    ProjectHealth,
    RiskLevel,
)
from app.services.schedule.dependency_graph import DependencyGraph
from app.services.schedule.predictor import ScheduleRiskPredictor
from app.services.schedule.mitigation import MitigationEngine


class ScheduleRiskService:
    """Orchestrates schedule CPM analysis, delay predictions, and mitigation recommendations."""

    def __init__(self, predictor: ScheduleRiskPredictor):
        """Initializes service.

        Args:
            predictor: ScheduleRiskPredictor instance.
        """
        self.predictor = predictor
        self.mitigation_engine = MitigationEngine()

    def analyze_schedule(
        self,
        activities: List[ScheduleActivity],
        current_date: date,
        procurement_delays: List[str],
        pending_documents: List[str],
    ) -> ScheduleAnalysisReport:
        """Runs the CPM analysis and risk prediction pipeline.

        Args:
            activities: List of baseline ScheduleActivities.
            current_date: Evaluation calendar date.
            procurement_delays: Delayed parts/materials lists.
            pending_documents: Pending approvals/documents lists.

        Returns:
            The compiled ScheduleAnalysisReport.
        """
        logger.info(f"Starting schedule risk analysis (activities: {len(activities)}).")
        
        if not activities:
            return ScheduleAnalysisReport(
                summary="Empty schedule provided. No risk analysis executed.",
                overall_project_health=ProjectHealth.HEALTHY,
                high_risk_activities=[],
                medium_risk_activities=[],
                low_risk_activities=[],
                critical_path_analysis="No critical path identified.",
                recommendations=[],
                predicted_project_completion=current_date,
            )

        # 1. Build CPM Dependency Graph
        graph = DependencyGraph()
        start_anchor = min(act.planned_start for act in activities)

        for act in activities:
            duration = (act.planned_finish - act.planned_start).days
            graph.add_activity(act.activity_id, duration)

        for act in activities:
            for parent_id in act.dependencies:
                graph.add_dependency(parent_id, act.activity_id)

        # Calculate baseline Critical Path
        graph.calculate_cpm()

        # 2. Predict Risk for each Activity
        predicted_risks: List[ScheduleRisk] = []
        for act in activities:
            risk = self.predictor.predict_activity_risk(
                act=act,
                current_date=current_date,
                graph=graph,
                all_activities=activities,
                procurement_delays=procurement_delays,
                pending_documents=pending_documents,
            )
            
            # Generate and attach ranked mitigations
            recommendations = self.mitigation_engine.generate_recommendations(risk.root_causes)
            risk.recommended_actions = [r.to_summary_string() for r in recommendations]
            
            predicted_risks.append(risk)

        # Group activities by risk level
        high_risks = [r for r in predicted_risks if r.risk_level == RiskLevel.HIGH]
        medium_risks = [r for r in predicted_risks if r.risk_level == RiskLevel.MEDIUM]
        low_risks = [r for r in predicted_risks if r.risk_level == RiskLevel.LOW]

        # 3. Propagate delays to predict new project completion
        delays_map = {r.activity_id: r.predicted_delay for r in predicted_risks}
        propagated_delays = graph.propagate_delays(delays_map)

        max_shifted_ef = 0
        for node_id, node in graph.nodes.items():
            shifted_ef = node.ef + propagated_delays.get(node_id, 0)
            max_shifted_ef = max(max_shifted_ef, shifted_ef)

        predicted_project_completion = start_anchor + timedelta(days=max_shifted_ef)
        total_project_delay = max(0, max_shifted_ef - max(n.ef for n in graph.nodes.values()))

        # 4. Determine overall project health
        overall_health = ProjectHealth.HEALTHY
        critical_high_risks = [r for r in high_risks if r.critical_path]
        
        if critical_high_risks or total_project_delay >= 15:
            overall_health = ProjectHealth.CRITICAL
        elif len(high_risks) > 0 or total_project_delay > 5:
            overall_health = ProjectHealth.WARNING

        # 5. Extract critical path diagnostics
        critical_activities = [act.activity_name for act in activities if graph.nodes[act.activity_id].critical]
        critical_path_text = (
            f"The critical path comprises {len(critical_activities)} activities: "
            f"{', '.join(critical_activities)}. "
            f"Predicted delay propagation shifts project completion by {total_project_delay} days."
        )

        # 6. Gather top recommendations
        flat_recommendations = []
        for risk in sorted(predicted_risks, key=lambda r: (-r.predicted_delay, r.mitigation_priority.value)):
            # Gather top action items from each task
            recs = self.mitigation_engine.generate_recommendations(risk.root_causes)
            for r in recs:
                flat_recommendations.append(
                    f"[Task: {risk.activity_name}] {r.to_summary_string()}"
                )

        # Summary statement
        summary_text = (
            f"Project schedule risk audit identified {len(high_risks)} High Risk and "
            f"{len(medium_risks)} Medium Risk tasks. "
            f"The baseline critical path is threatened by delay propagation, predicting a "
            f"total delay of {total_project_delay} days. "
            f"Estimated project finish is calculated as {predicted_project_completion}."
        )

        return ScheduleAnalysisReport(
            summary=summary_text,
            overall_project_health=overall_health,
            high_risk_activities=high_risks,
            medium_risk_activities=medium_risks,
            low_risk_activities=low_risks,
            critical_path_analysis=critical_path_text,
            recommendations=flat_recommendations[:5],  # top 5 immediate recommendations
            predicted_project_completion=predicted_project_completion,
        )
