"""Manufacturing Intelligence status tracker for ConstructionLens.

Monitors manufacturing progress states before transit starts.
"""

from typing import Dict, Any

from app.core.logging import logger
from app.services.supply_chain.models import ProcurementItem, ManufacturingStatus


class ManufacturingTracker:
    """Evaluates factory floor milestones to identify delays."""

    def evaluate_manufacturing_delay(self, item: ProcurementItem) -> int:
        """Determines expected factory delay days based on active ManufacturingStatus.

        Args:
            item: Sourcing ProcurementItem.

        Returns:
            Estimated factory delay days.
        """
        status = item.manufacturing_status
        logger.info(f"Evaluating factory state: '{status.value}' for item '{item.item_id}'.")

        # Delayed state triggers explicit delay days
        if status == ManufacturingStatus.DELAYED:
            return 10

        # If order is confirmed but production hasn't started, and order date was long ago
        if status == ManufacturingStatus.ORDER_CONFIRMED:
            # If lead time is short and order remains confirmed, predict minor delay
            return 2

        # QA Inspection taking too long
        if status == ManufacturingStatus.QA_INSPECTION:
            # General inspection delay fallback
            return 1

        return 0
