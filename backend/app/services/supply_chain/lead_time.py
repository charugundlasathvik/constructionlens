"""Long Lead Equipment Analyzer.

Identifies equipment with lead times greater than 60 days, calculates ordering
deadlines, and generates early warning alerts.
"""

from datetime import date, timedelta
from typing import List, Dict, Any, Optional

from app.core.logging import logger
from app.services.supply_chain.models import ProcurementItem, ManufacturingStatus


class LongLeadAnalyzer:
    """Detects procurement deadlines and raises alerts for long-lead equipment."""

    def __init__(self, lead_time_threshold_days: int = 60):
        self.threshold = lead_time_threshold_days

    def is_long_lead(self, item: ProcurementItem) -> bool:
        """Determines if an item is categorized as long-lead equipment."""
        return item.lead_time_days >= self.threshold

    def calculate_order_deadline(self, item: ProcurementItem) -> date:
        """Calculates the absolute deadline date by which the order must be confirmed."""
        # Deadline = RequiredDate - LeadTime
        deadline = item.required_date - timedelta(days=item.lead_time_days)
        return deadline

    def generate_early_warning_alert(self, item: ProcurementItem, current_date: date) -> Optional[str]:
        """Generates early warning alerts if PO dates approach deadlines.

        Args:
            item: Sourcing ProcurementItem.
            current_date: Evaluation base date.

        Returns:
            Optional warning alert string.
        """
        if not self.is_long_lead(item):
            return None

        deadline = self.calculate_order_deadline(item)
        days_until_deadline = (deadline - current_date).days

        # Alert trigger conditions:
        # If PO is not confirmed/placed, or is lagging, and current date is within 30 days of deadline
        if item.manufacturing_status == ManufacturingStatus.ORDER_CONFIRMED:
            if 0 <= days_until_deadline <= 30:
                alert = (
                    f"CRITICAL: Long-lead equipment '{item.equipment_name}' is nearing "
                    f"ordering deadline ({deadline}). Days remaining: {days_until_deadline}. "
                    f"Expedite production start immediately."
                )
                logger.warning(alert)
                return alert
            elif days_until_deadline < 0:
                alert = (
                    f"EXPOSURE WARNING: Long-lead equipment '{item.equipment_name}' has "
                    f"passed its order deadline ({deadline}) by {abs(days_until_deadline)} days. "
                    f"Immediate delivery risk."
                )
                logger.error(alert)
                return alert

        return None
