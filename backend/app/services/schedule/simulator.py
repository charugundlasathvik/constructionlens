"""Scenario Simulator for Predictive Schedule Risk Engine.

Evaluates "what-if" scheduling situations such as delayed deliveries (adds delay days)
or additional resource staffing (compresses task duration).
"""

from datetime import date, timedelta
from typing import List, Dict, Tuple

from app.core.logging import logger
from app.services.schedule.models import ScheduleActivity
from app.services.schedule.dependency_graph import DependencyGraph


class ScenarioSimulator:
    """Simulates dependency network changes under custom delay or speedup scenarios."""

    def simulate_scenario(
        self,
        activities: List[ScheduleActivity],
        delay_inputs: Dict[str, int],
        duration_modifiers: Dict[str, float],
    ) -> Tuple[date, List[str]]:
        """Simulates schedule changes and computes new completion date and critical path.

        Args:
            activities: Baseline list of ScheduleActivities.
            delay_inputs: Dictionary mapping activity_id to added delays (in days).
            duration_modifiers: Dictionary mapping activity_id to duration multipliers.
                                (e.g. 0.75 maps to 25% faster duration via manpower addition).

        Returns:
            Tuple of (new_project_completion_date, new_critical_path_activity_ids).
        """
        logger.info("Initializing what-if scenario simulation.")
        
        # 1. Build a new dependency graph
        sim_graph = DependencyGraph()
        
        # Calculate earliest planned start date to use as calendar baseline anchor
        if not activities:
            return date.today(), []
            
        start_anchor = min(act.planned_start for act in activities)

        for act in activities:
            base_duration = (act.planned_finish - act.planned_start).days
            base_duration = max(1, base_duration)
            
            # Apply duration modifier (e.g. speedup via manpower)
            mod_factor = duration_modifiers.get(act.activity_id, 1.0)
            modified_duration = max(1, int(base_duration * mod_factor))
            
            sim_graph.add_activity(act.activity_id, modified_duration)

        # Map dependencies
        for act in activities:
            for parent_id in act.dependencies:
                sim_graph.add_dependency(parent_id, act.activity_id)

        # 2. Run initial CPM to build baseline slacks
        sim_graph.calculate_cpm()

        # 3. Propagate delays
        propagated = sim_graph.propagate_delays(delay_inputs)

        # Calculate new shifted early finish for the project
        max_shifted_ef = 0
        for node_id, node in sim_graph.nodes.items():
            shifted_ef = node.ef + propagated.get(node_id, 0)
            max_shifted_ef = max(max_shifted_ef, shifted_ef)

        # Calculate project completion date
        new_completion_date = start_anchor + timedelta(days=max_shifted_ef)

        # 4. Extract new critical path after CPM adjustments
        sim_graph.calculate_cpm()
        new_critical_path = [
            node_id for node_id, node in sim_graph.nodes.items() if node.critical
        ]

        logger.info(
            f"Scenario simulation complete. New finish: {new_completion_date}. "
            f"Critical path size: {len(new_critical_path)}."
        )
        return new_completion_date, new_critical_path
