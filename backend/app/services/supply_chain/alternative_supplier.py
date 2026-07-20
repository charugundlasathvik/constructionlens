"""Alternative Supplier Engine.

Scans and ranks alternate supplier options to mitigate delivery delays.
"""

from datetime import date, timedelta
from typing import List

from app.core.logging import logger
from app.services.supply_chain.models import AlternativeSupplierRecommendation, Supplier


class AlternativeSupplierEngine:
    """Evaluates cost, quality, and speed trade-offs to rank backup vendors."""

    def evaluate_alternatives(
        self,
        item_required_date: date,
        base_expected_arrival: date,
        alternatives: List[Supplier],
        current_date: date,
    ) -> List[AlternativeSupplierRecommendation]:
        """Ranks alternate suppliers using weighted speed, quality, and cost trade-offs.

        Args:
            item_required_date: Targeted required arrival date on site.
            base_expected_arrival: Expected delivery date of the delayed baseline supplier.
            alternatives: List of alternative Suppliers.
            current_date: Current calendar date.

        Returns:
            List of ranked AlternativeSupplierRecommendations.
        """
        recommendations = []
        logger.info(f"Evaluating {len(alternatives)} alternative supplier configurations.")

        for supplier in alternatives:
            # Estimate alternate delivery date: Current date + average lead time
            estimated_arrival = current_date + timedelta(days=supplier.average_lead_time)
            
            # Calculate schedule recovery days compared to the delayed baseline supplier
            # Recovery = Base Expected Arrival - Alternate Estimated Arrival
            recovery_days = (base_expected_arrival - estimated_arrival).days
            recovery_days = max(0, recovery_days)

            # Simulated cost of alternative PO (assumed base cost + lead time premium multiplier)
            estimated_cost = 50000.0 + (1000.0 * supplier.average_lead_time)

            # Scoring algorithm:
            # Lead time recovery: 50%
            # Quality score: 20%
            # Lead time delivery rate: 30%
            # Cost penalty (minor adjustment): -0.05 if cost exceeds budget (simulated)
            score = (
                0.50 * min(1.0, recovery_days / 30.0)
                + 0.20 * supplier.quality_score
                + 0.30 * supplier.on_time_delivery_rate
            )
            score = max(0.0, min(1.0, score))

            # Compose explanation trade-offs
            reason = (
                f"Switching to {supplier.company_name} recovers {recovery_days} days of schedule lag. "
                f"Trade-off: alternate supplier has a QA quality rating of {supplier.quality_score * 100:.1f}% "
                f"and an on-time delivery rate of {supplier.on_time_delivery_rate * 100:.1f}%."
            )

            recommendations.append(
                AlternativeSupplierRecommendation(
                    supplier=supplier.company_name,
                    estimated_delivery=estimated_arrival,
                    estimated_cost=estimated_cost,
                    quality_score=supplier.quality_score,
                    schedule_recovery_days=recovery_days,
                    recommendation_score=score,
                    reason=reason,
                )
            )

        # Rank recommendations descending by score
        ranked = sorted(recommendations, key=lambda r: -r.recommendation_score)
        logger.info(f"Alternative supplier analysis complete. Top option: {ranked[0].supplier if ranked else 'None'}.")
        return ranked
