"""Risk Fusion Engine for Predictive Schedule Risk Engine.

Combines schedule delays, procurement, document, compliance, resource, and weather
signals into a unified, weighted risk score.
"""

from typing import Dict, List, Any
from datetime import date

from app.core.logging import logger
from app.services.schedule.models import ScheduleActivity


class RiskFusionEngine:
    """Consolidates analytical risk signals into a single normalized score."""

    def __init__(self, weights: Dict[str, float] | None = None):
        """Initializes engine with default signal weights.

        Args:
            weights: Optional custom weight overrides.
        """
        # Sum of weights should normalize to 1.0
        self.weights = weights or {
            "schedule": 0.35,
            "procurement": 0.20,
            "document": 0.15,
            "compliance": 0.15,
            "resource": 0.10,
            "weather": 0.05,
        }

    def compute_schedule_lag_score(self, act: ScheduleActivity, current_date: date) -> float:
        """Computes lag risk score based on actual vs. planned duration progress."""
        if act.status == "COMPLETED" or act.actual_progress >= 100.0:
            return 0.0

        total_days = (act.planned_finish - act.planned_start).days
        if total_days <= 0:
            return 1.0

        elapsed_days = (current_date - act.planned_start).days
        if elapsed_days <= 0:
            return 0.0

        # Calculate expected progress based on elapsed time ratio
        elapsed_ratio = min(1.0, elapsed_days / total_days)
        expected_progress = elapsed_ratio * 100.0
        
        lag = max(0.0, expected_progress - act.actual_progress)
        return lag / 100.0

    def fuse_risks(
        self,
        act: ScheduleActivity,
        current_date: date,
        procurement_delays: List[str],
        pending_documents: List[str],
        compliance_issues: List[str],
        weather_alerts: bool = False,
    ) -> tuple[float, Dict[str, float]]:
        """Integrates all signal risk facets to compute a consolidated index.

        Args:
            act: Target ScheduleActivity.
            current_date: Evaluation base date.
            procurement_delays: Delayed materials lists.
            pending_documents: Pending documents lists.
            compliance_issues: Active non-compliance clauses/scopes.
            weather_alerts: Weather alerts indicator.

        Returns:
            Tuple of (fused_risk_score, risk_breakdown).
        """
        # 1. Schedule Lag
        sched_score = self.compute_schedule_lag_score(act, current_date)

        # 2. Procurement (material delay check)
        proc_score = 0.0
        if act.required_materials:
            matched_delays = set(act.required_materials).intersection(set(procurement_delays))
            if matched_delays:
                proc_score = 0.8
                logger.info(f"Procurement risk flagged for {act.activity_id}: delayed {matched_delays}")

        # 3. Document/Approval Pending
        doc_score = 0.0
        if act.required_documents:
            matched_docs = set(act.required_documents).intersection(set(pending_documents))
            if matched_docs:
                doc_score = 0.7
                logger.info(f"Document approval risk flagged for {act.activity_id}: pending {matched_docs}")

        # 4. Compliance Issue
        comp_score = 0.0
        # If activity category or team matches unresolved non-compliance reports
        for issue in compliance_issues:
            if issue.lower() in act.activity_name.lower() or issue.lower() in act.assigned_team.lower():
                comp_score = 0.9
                logger.info(f"Compliance deviation risk flagged for {act.activity_id} matching unresolved issue: '{issue}'")
                break

        # 5. Resource constraint (team overloading simulation)
        res_score = 0.0
        # Overloading indicator: e.g. teams like 'Civil' or 'Electrical' carrying higher default load weights
        if act.assigned_team in ["Electrical", "HVAC", "Civil"]:
            res_score = 0.4

        # 6. Weather Risk
        weather_score = 0.0
        # Weather affects outdoor activities (e.g. Civil site works, Mechanical exterior structures)
        if weather_alerts and act.assigned_team in ["Civil", "Mechanical"]:
            weather_score = 0.8

        # Compute weighted sum
        fused_score = (
            self.weights["schedule"] * sched_score
            + self.weights["procurement"] * proc_score
            + self.weights["document"] * doc_score
            + self.weights["compliance"] * comp_score
            + self.weights["resource"] * res_score
            + self.weights["weather"] * weather_score
        )

        breakdown = {
            "schedule": sched_score,
            "procurement": proc_score,
            "document": doc_score,
            "compliance": comp_score,
            "resource": res_score,
            "weather": weather_score,
        }

        # Clamp fused score in range [0.0, 1.0]
        fused_score = max(0.0, min(1.0, fused_score))
        return fused_score, breakdown
