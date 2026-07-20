"""Supplier Intelligence Engine.

Evaluates historical delivery rate, lead-time consistency, QA quality inspections,
and active workloads to rate supplier risk scores.
"""

from typing import List, Dict

from app.core.logging import logger
from app.services.supply_chain.models import Supplier


class SupplierIntelligence:
    """Computes vendor reliability score and workload capacities."""

    def compute_reliability_score(self, supplier: Supplier) -> float:
        """Calculates a normalized reliability rating score [0.0, 1.0].

        Weights:
            - On-time delivery rate: 40%
            - Quality score (QA pass rate): 30%
            - Performance score: 20%
            - Workload penalty: up to 10% (subtracts 0.02 per active order, max 0.10)

        Args:
            supplier: Sourcing Supplier metadata.

        Returns:
            Computed reliability score floats.
        """
        # Base weights sum to 0.90
        base_score = (
            0.40 * supplier.on_time_delivery_rate
            + 0.30 * supplier.quality_score
            + 0.20 * supplier.performance_score
        )

        # Workload penalty (subtracts based on order load)
        workload_penalty = min(0.10, 0.02 * supplier.active_orders)
        
        # Reliability score = base_score + (0.10 - workload_penalty)
        final_score = base_score + (0.10 - workload_penalty)
        
        # Clamp to [0.0, 1.0]
        final_score = max(0.0, min(1.0, final_score))
        logger.info(f"Supplier '{supplier.company_name}' reliability score: {final_score:.4f} (workload: {supplier.active_orders}).")
        return final_score

    def classify_supplier_risk(self, supplier: Supplier) -> str:
        """Classifies supplier risk based on their computed reliability score."""
        score = self.compute_reliability_score(supplier)
        if score < 0.6:
            return "HIGH"
        elif score < 0.8:
            return "MEDIUM"
        return "LOW"
