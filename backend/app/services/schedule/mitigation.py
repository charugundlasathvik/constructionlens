"""Actionable Mitigation Engine.

Generates and ranks project-recovery recommendations based on detected delay root causes,
expected recovery days, difficulty, confidence, and business impact.
"""

from typing import List, Dict, Any

from app.core.logging import logger


class MitigationRecommendation:
    """Internal model wrapping a prioritized mitigation option."""

    def __init__(
        self,
        action: str,
        root_cause: str,
        recovery_days: int,
        difficulty: str,
        confidence: float,
        business_impact: str,
        benefit: str,
    ):
        self.action = action
        self.root_cause = root_cause
        self.recovery_days = recovery_days
        self.difficulty = difficulty  # EASY, MEDIUM, HARD
        self.confidence = confidence
        self.business_impact = business_impact  # HIGH, MEDIUM, LOW
        self.benefit = benefit

    def to_summary_string(self) -> str:
        """Formats the recommendation as an action item."""
        return (
            f"Action: {self.action} (Target: {self.root_cause}). "
            f"Priority Metrics: recovering ~{self.recovery_days} days | "
            f"Difficulty: {self.difficulty} | "
            f"Business Impact: {self.business_impact} | "
            f"Benefit: {self.benefit}"
        )


class MitigationEngine:
    """Generates and prioritizes schedule recovery recommendations."""

    def generate_recommendations(self, root_causes: List[str]) -> List[MitigationRecommendation]:
        """Formulates targeted recovery options based on the detected root causes.

        Args:
            root_causes: List of detected delay root cause strings.

        Returns:
            List of prioritized MitigationRecommendation objects.
        """
        recommendations: List[MitigationRecommendation] = []

        for cause in root_causes:
            cause_lower = cause.lower()
            
            if "progress lag" in cause_lower:
                recommendations.append(
                    MitigationRecommendation(
                        action="Increase sub-contractor manpower on activity site work",
                        root_cause=cause,
                        recovery_days=6,
                        difficulty="EASY",
                        confidence=0.85,
                        business_impact="HIGH",
                        benefit="Accelerates task completion rate by 15-20% through shift work.",
                    )
                )
                recommendations.append(
                    MitigationRecommendation(
                        action="Resequence downstream successors in parallel (FS to SS/FF relationships)",
                        root_cause=cause,
                        recovery_days=12,
                        difficulty="HARD",
                        confidence=0.70,
                        business_impact="HIGH",
                        benefit="Compresses remaining schedule path to recover critical path float.",
                    )
                )
                
            elif "procurement" in cause_lower:
                recommendations.append(
                    MitigationRecommendation(
                        action="Expedite shipping and logistics routes for required materials",
                        root_cause=cause,
                        recovery_days=5,
                        difficulty="EASY",
                        confidence=0.90,
                        business_impact="MEDIUM",
                        benefit="Slices transit delays through priority routing.",
                    )
                )
                recommendations.append(
                    MitigationRecommendation(
                        action="Source materials from alternative local supplier",
                        root_cause=cause,
                        recovery_days=14,
                        difficulty="MEDIUM",
                        confidence=0.80,
                        business_impact="HIGH",
                        benefit="Bypasses international supply bottlenecks completely.",
                    )
                )
                
            elif "document" in cause_lower:
                recommendations.append(
                    MitigationRecommendation(
                        action="Escalate drawing approval sequence with client program manager",
                        root_cause=cause,
                        recovery_days=8,
                        difficulty="EASY",
                        confidence=0.95,
                        business_impact="HIGH",
                        benefit="Reduces engineering review cycle backlog times.",
                    )
                )
                recommendations.append(
                    MitigationRecommendation(
                        action="Raise engineering RFI to resolve drawing design discrepancies",
                        root_cause=cause,
                        recovery_days=4,
                        difficulty="EASY",
                        confidence=0.90,
                        business_impact="MEDIUM",
                        benefit="Unblocks downstream procurement dependencies.",
                    )
                )
                
            elif "compliance" in cause_lower:
                recommendations.append(
                    MitigationRecommendation(
                        action="Re-run compliance inspection and verification checklist",
                        root_cause=cause,
                        recovery_days=7,
                        difficulty="MEDIUM",
                        confidence=0.85,
                        business_impact="HIGH",
                        benefit="Resolves deviations before final testing stages, preventing inspection delays.",
                    )
                )

        # Rank recommendations:
        # 1. Recovery Days descending (highest impact first)
        # 2. Difficulty ascending (EASY -> MEDIUM -> HARD)
        # 3. Confidence descending
        difficulty_weight = {"EASY": 1, "MEDIUM": 2, "HARD": 3}
        
        sorted_recs = sorted(
            recommendations,
            key=lambda r: (
                -r.recovery_days,
                difficulty_weight.get(r.difficulty, 2),
                -r.confidence,
            ),
        )

        logger.info(f"Generated {len(sorted_recs)} ranked mitigation recommendations.")
        return sorted_recs
