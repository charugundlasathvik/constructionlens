"""Impact Analyzer for Predictive Schedule Risk Engine.

Traverses dependency graphs to identify downstream pushed activities,
affected milestones, and team assignments.
"""

from typing import List, Dict, Set, Tuple

from app.core.logging import logger
from app.services.schedule.models import ScheduleActivity
from app.services.schedule.dependency_graph import DependencyGraph


class ImpactAnalyzer:
    """Calculates downstream operational impact details for schedule delays."""

    def analyze_impact(
        self, start_id: str, graph: DependencyGraph, activities: List[ScheduleActivity]
    ) -> Tuple[List[str], List[str], List[str]]:
        """Traverses the successor network to determine downstream delay impacts.

        Args:
            start_id: The initially delayed activity ID.
            graph: Calculated DependencyGraph.
            activities: List of all activities in the schedule.

        Returns:
            Tuple of (affected_activities, affected_milestones, affected_teams).
        """
        # Create map of activities for quick metadata lookup
        activity_map = {act.activity_id: act for act in activities}
        
        affected_activities: List[str] = []
        affected_milestones: List[str] = []
        affected_teams_set: Set[str] = set()

        if start_id not in graph.nodes:
            return [], [], []

        # Execute BFS downstream traversal
        visited = {start_id}
        queue = list(graph.successors[start_id])

        while queue:
            curr_id = queue.pop(0)
            if curr_id in visited:
                continue
                
            visited.add(curr_id)
            affected_activities.append(curr_id)
            
            # Lookup metadata
            act = activity_map.get(curr_id)
            if act:
                if act.milestone:
                    affected_milestones.append(act.activity_name)
                if act.assigned_team:
                    affected_teams_set.add(act.assigned_team)
            
            # Queue successors
            for succ in graph.successors[curr_id]:
                if succ not in visited:
                    queue.append(succ)

        logger.info(
            f"Impact analysis for '{start_id}' complete. "
            f"Pushed tasks: {len(affected_activities)}, milestones: {len(affected_milestones)}."
        )
        return affected_activities, affected_milestones, sorted(list(affected_teams_set))
