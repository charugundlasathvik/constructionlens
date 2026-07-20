"""Readiness Engine and Auto Corrective Action Planner.

Computes system-level multi-dimensional readiness scores and plans corrective actions.
"""

from typing import List, Dict, Any, Tuple

from app.core.logging import logger
from app.services.commissioning.models import (
    CommissioningSystem,
    CommissioningReadiness,
    TestFinding,
)


class ReadinessEngine:
    """Calculates weighted readiness percentages across 6 project dimensions."""

    def compute_system_readiness(
        self,
        system: CommissioningSystem,
        doc_approved: bool,
        eq_arrived: bool,
        compliance_clear: bool,
        has_critical_findings: bool,
        schedule_lag_free: bool,
        procurement_parts_ready: bool,
    ) -> CommissioningReadiness:
        """Calculates multi-dimensional readiness scores.

        Scores are aggregated as follows:
            - Equipment: 100 if eq_arrived else 0
            - Documentation: 100 if doc_approved else 0
            - Compliance: 100 if compliance_clear else 0
            - Schedule: 100 if schedule_lag_free else 50
            - Procurement: 100 if procurement_parts_ready else 60
            - Testing: (completed_tests / required_tests) * 100.0 (if required_tests is empty, 100.0)

        Args:
            system: Target CommissioningSystem.
            doc_approved: Documentation approved.
            eq_arrived: Equipment arrived.
            compliance_clear: No compliance blockages.
            has_critical_findings: True if failed tests have blocking findings.
            schedule_lag_free: Schedule activity is on track.
            procurement_parts_ready: Spare parts available.

        Returns:
            Computed CommissioningReadiness model.
        """
        logger.info(f"Computing multi-dimensional readiness for system '{system.system_id}'.")

        # 1. Calculate Testing Score
        total_req = len(system.required_tests)
        if total_req == 0:
            testing_score = 100.0
        else:
            testing_score = (len(system.completed_tests) / total_req) * 100.0

        # 2. Dimensions mapping
        eq_score = 100.0 if eq_arrived else 0.0
        doc_score = 100.0 if doc_approved else 0.0
        comp_score = 100.0 if compliance_clear else 0.0
        sched_score = 100.0 if schedule_lag_free else 50.0
        proc_score = 100.0 if procurement_parts_ready else 60.0

        # 3. Overall Weighted Score calculation
        # Weights: Testing (30%), Equipment (20%), Docs (15%), Compliance (15%), Schedule (10%), Procurement (10%)
        overall = (
            0.30 * testing_score
            + 0.20 * eq_score
            + 0.15 * doc_score
            + 0.15 * comp_score
            + 0.10 * sched_score
            + 0.10 * proc_score
        )

        # 4. Status determination
        # Blocked if critical quality findings exist or if parent dependency fails (handled in coordinator)
        overall_status = "READY"
        if has_critical_findings:
            overall_status = "BLOCKED"
        elif overall < 80.0:
            overall_status = "NOT_READY"

        logger.info(f"Readiness computed. System: '{system.system_id}', Score: {overall:.2f}%, Status: {overall_status}.")
        return CommissioningReadiness(
            system=system.system_id,
            overall_score=overall,
            documentation_ready=doc_approved,
            equipment_ready=eq_arrived,
            quality_ready=not has_critical_findings,
            schedule_ready=schedule_lag_free,
            procurement_ready=procurement_parts_ready,
            overall_status=overall_status,
        )


class AutoCorrectiveActionPlanner:
    """Plans corrective actions and resources required to resolve failures."""

    def plan_corrective_action(self, finding: TestFinding, discipline: str) -> Dict[str, Any]:
        """Maps failed findings to corrective plans.

        Args:
            finding: The validated TestFinding.
            discipline: Engineering discipline.

        Returns:
            Dict containing recommended recovery details.
        """
        logger.info(f"Formulating action plan for finding: '{finding.finding_id}' ({discipline}).")
        
        # Estimate recovery hours based on severity
        severity_hours = {"CRITICAL": 48, "HIGH": 24, "MEDIUM": 8, "LOW": 2}
        hours = severity_hours.get(finding.severity.upper(), 4)

        return {
            "finding_id": finding.finding_id,
            "action": finding.recommendation,
            "verification_steps": f"Re-run standard test checklist verification. Confirm measured values reside inside expected bounds.",
            "estimated_recovery_time_hours": hours,
            "responsible_discipline": discipline,
            "business_impact": f"Clears path to resume downstream commissioning, avoiding liquidated damages delay costs.",
        }
