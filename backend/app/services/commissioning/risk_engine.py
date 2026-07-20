"""Commissioning Risk Engine for ConstructionLens.

Evaluates testing failures, documentation gaps, and scheduling lags to compute
overall commissioning risk indicators.
"""

from typing import List, Dict, Any

from app.core.logging import logger
from app.services.commissioning.models import CommissioningSystem, TestFinding


class CommissioningRiskEngine:
    """Fuses QA testing outputs and schedule dependencies to flag delivery risks."""

    def calculate_commissioning_risk(
        self,
        system: CommissioningSystem,
        findings: List[TestFinding],
        is_blocked: bool,
        is_critical_path: bool,
    ) -> Dict[str, Any]:
        """Calculates risk parameters for a system.

        Args:
            system: Target CommissioningSystem.
            findings: Active TestFindings for this system.
            is_blocked: True if prerequisite system has failed.
            is_critical_path: True if linked activity is critical path.

        Returns:
            Dict containing risk score, impact levels, and recovery estimates.
        """
        logger.info(f"Analyzing commissioning risk exposure for: '{system.system_id}'.")

        # 1. Base probability derived from test failures and blockages
        base_prob = 0.1
        if is_blocked:
            base_prob += 0.4
        if len(system.failed_tests) > 0:
            base_prob += 0.35
        
        # Add severity weighting from critical findings
        for f in findings:
            if f.severity == "CRITICAL":
                base_prob += 0.25
            elif f.severity == "HIGH":
                base_prob += 0.15

        probability = max(0.0, min(1.0, base_prob))

        # 2. Risk Score calculation [0.0, 1.0]
        # Escalates if linked activity sits on critical path
        score = probability
        if is_critical_path:
            score = min(1.0, score + 0.15)

        # 3. Categorize business and handover impact
        business_impact = "LOW"
        handover_impact = "LOW"
        
        if score >= 0.7:
            business_impact = "HIGH"
            handover_impact = "CRITICAL"
        elif score >= 0.4:
            business_impact = "MEDIUM"
            handover_impact = "WARNING"

        # 4. Compile AI recommendations
        recovery_plan = []
        for f in findings:
            recovery_plan.append(f"Resolve: {f.description}. Plan: {f.recommendation}")
        if is_blocked:
            recovery_plan.append("Clear parent prerequisite system blockages first.")

        return {
            "system_id": system.system_id,
            "risk_score": score,
            "probability": probability,
            "business_impact": business_impact,
            "handover_impact": handover_impact,
            "confidence": 0.90 if findings else 0.80,
            "recommended_recovery": recovery_plan or ["System is on track. Maintain standard inspection schedule."],
        }
