"""Procurement Dependency Graph for Supply Chain Visibility Agent.

Models task links between procurement materials and schedule activities.
"""

from typing import Dict, List, Set, Tuple

from app.core.logging import logger
from app.services.schedule.dependency_graph import DependencyGraph


class ProcurementDependencyGraph:
    """Manages the mapping from procurement items to schedule activities."""

    def __init__(self):
        # Maps item_id -> linked schedule activity_id
        self.procurement_to_activity: Dict[str, str] = {}
        # Maps activity_id -> list of linked item_ids
        self.activity_to_procurement: Dict[str, List[str]] = {}

    def link_item_to_activity(self, item_id: str, activity_id: str) -> None:
        """Creates a dependency edge from a procurement item to a schedule activity."""
        self.procurement_to_activity[item_id] = activity_id
        if activity_id not in self.activity_to_procurement:
            self.activity_to_procurement[activity_id] = []
        self.activity_to_procurement[activity_id].append(item_id)
        logger.info(f"Linked procurement item '{item_id}' to schedule activity '{activity_id}'.")

    def propagate_procurement_delays(
        self,
        predicted_item_delays: Dict[str, int],
        schedule_graph: DependencyGraph,
    ) -> Dict[str, int]:
        """Maps procurement delays to activities and propagates them downstream.

        Args:
            predicted_item_delays: Dict of item_id -> predicted delay days.
            schedule_graph: Base CPM DependencyGraph.

        Returns:
            Dict of activity_id -> total propagated delay days.
        """
        logger.info("Propagating procurement delays through schedule critical path.")
        
        # 1. Gather delays per activity
        activity_delays: Dict[str, int] = {}
        for item_id, delay in predicted_item_delays.items():
            act_id = self.procurement_to_activity.get(item_id)
            if act_id:
                # If multiple items link to same activity, take the maximum delay
                activity_delays[act_id] = max(activity_delays.get(act_id, 0), delay)

        # 2. Propagate through the schedule dependency network
        propagated = schedule_graph.propagate_delays(activity_delays)
        return propagated
