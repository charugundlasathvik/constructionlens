"""Shipment Checkpoint and Port Congestion Intelligence.

Analyzes transit checkpoints (Customs, Port, warehouse) to flag delays.
"""

from typing import List, Dict, Any

from app.core.logging import logger
from app.services.supply_chain.models import Shipment


class ShipmentIntelligence:
    """Calculates transport bottleneck risks based on shipment status and tracking logs."""

    def analyze_shipment_bottlenecks(self, shipment: Shipment) -> List[str]:
        """Scans tracking events and status to identify delays.

        Args:
            shipment: Sourcing Shipment coordinates and status metadata.

        Returns:
            List of detected bottleneck descriptions.
        """
        bottlenecks = []
        status_upper = shipment.current_location.upper()

        # 1. Customs checkpoint delay
        if shipment.customs_status == "PENDING":
            # Scan if customs is stuck (mock condition checking event logs)
            customs_events = [e for e in shipment.tracking_events if "customs" in e.get("event", "").lower()]
            if len(customs_events) >= 1:
                # If customs event holds a pending state for multiple days, flag it
                bottlenecks.append("Customs clearance delay bottleneck")
                logger.info(f"Customs bottleneck flagged for shipment: {shipment.shipment_id}")

        # 2. Port Congestion
        if "PORT" in status_upper or "ANCHORAGE" in status_upper:
            # Check if port location matches known high-congestion ports (mock check)
            if any(port in status_upper for port in ["LA", "LONG BEACH", "SHANGHAI", "ROTTERDAM"]):
                bottlenecks.append("Port anchorage congestion backlog")
                logger.info(f"Port congestion bottleneck flagged for shipment: {shipment.shipment_id}")

        # 3. Transport disruptions
        for event in shipment.tracking_events:
            desc = event.get("event", "").lower()
            if any(term in desc for term in ["rerouted", "weather delay", "carrier disruption", "lost"]):
                bottlenecks.append(f"Transit disruption event: '{event.get('event')}'")
                logger.info(f"Transit event bottleneck flagged for shipment: {shipment.shipment_id}")

        return bottlenecks

    def predict_delivery_delay(self, shipment: Shipment) -> int:
        """Estimates added delay days based on shipment progress and checkpoints."""
        bottlenecks = self.analyze_shipment_bottlenecks(shipment)
        
        delay_days = 0
        for b in bottlenecks:
            if "customs" in b.lower():
                delay_days += 7
            elif "port" in b.lower():
                delay_days += 5
            else:
                delay_days += 3

        return delay_days
