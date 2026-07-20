"""Dependency Graph & Critical Path Method (CPM) Analyzer.

Calculates Early Start/Finish, Late Start/Finish, slacks, critical path tasks,
and handles downstream delay propagation.
"""

from typing import List, Dict, Set, Optional
from collections import defaultdict


class ActivityNode:
    """Represents a scheduling task node within the CPM dependency network."""

    def __init__(self, activity_id: str, duration: int):
        self.activity_id = activity_id
        self.duration = max(1, duration)  # Ensure duration is at least 1 day
        self.es = 0  # Early Start
        self.ef = 0  # Early Finish
        self.ls = 0  # Late Start
        self.lf = 0  # Late Finish
        self.slack = 0
        self.critical = False


class DependencyGraph:
    """Manages activity dependencies and calculates CPM slacks and paths."""

    def __init__(self):
        self.nodes: Dict[str, ActivityNode] = {}
        # parent -> child relationships (Successors)
        self.successors: Dict[str, Set[str]] = defaultdict(set)
        # child -> parent relationships (Predecessors)
        self.predecessors: Dict[str, Set[str]] = defaultdict(set)

    def add_activity(self, activity_id: str, duration: int) -> None:
        """Adds a new activity node to the graph."""
        self.nodes[activity_id] = ActivityNode(activity_id, duration)

    def add_dependency(self, parent_id: str, child_id: str) -> None:
        """Adds a dependency link from parent to child."""
        if parent_id in self.nodes and child_id in self.nodes:
            self.successors[parent_id].add(child_id)
            self.predecessors[child_id].add(parent_id)

    def get_topological_sort(self) -> List[str]:
        """Runs Kahn's algorithm to retrieve a topologically sorted sequence of nodes."""
        in_degree = {node_id: len(self.predecessors[node_id]) for node_id in self.nodes}
        queue = [node_id for node_id in self.nodes if in_degree[node_id] == 0]
        sorted_nodes = []

        while queue:
            # Sort to keep order consistent
            queue.sort()
            curr = queue.pop(0)
            sorted_nodes.append(curr)

            for succ in self.successors[curr]:
                in_degree[succ] -= 1
                if in_degree[succ] == 0:
                    queue.append(succ)

        # Cyclic fallback: if cycles exist, return all keys sorted to prevent execution halt
        if len(sorted_nodes) < len(self.nodes):
            return sorted(self.nodes.keys())
            
        return sorted_nodes

    def calculate_cpm(self) -> None:
        """Executes forward and backward passes to compute slacks and map the critical path."""
        if not self.nodes:
            return

        sorted_order = self.get_topological_sort()

        # 1. Forward Pass
        for node_id in sorted_order:
            node = self.nodes[node_id]
            parents = self.predecessors[node_id]
            if not parents:
                node.es = 0
            else:
                node.es = max(self.nodes[parent_id].ef for parent_id in parents)
            node.ef = node.es + node.duration

        # Project duration finish limit
        max_ef = max(node.ef for node in self.nodes.values())

        # 2. Backward Pass
        for node_id in reversed(sorted_order):
            node = self.nodes[node_id]
            children = self.successors[node_id]
            if not children:
                node.lf = max_ef
            else:
                node.lf = min(self.nodes[child_id].ls for child_id in children)
            node.ls = node.lf - node.duration

        # 3. Calculate Slacks and flag critical activities
        for node in self.nodes.values():
            node.slack = node.lf - node.ef
            node.critical = (node.slack == 0)

    def propagate_delays(self, predicted_delays: Dict[str, int]) -> Dict[str, int]:
        """Calculates downstream finish shifts based on target activity delays.

        Args:
            predicted_delays: Dictionary mapping activity_id to initial delays (in days).

        Returns:
            Dictionary mapping activity_id to calculated propagated delays (in days).
        """
        sorted_order = self.get_topological_sort()
        
        # Track early finishes shifted by delays
        shifted_ef: Dict[str, int] = {}
        shifted_es: Dict[str, int] = {}
        
        # Base run of early start/finish before delays
        self.calculate_cpm()

        for node_id in sorted_order:
            node = self.nodes[node_id]
            parents = self.predecessors[node_id]
            
            # Resolve shifted Early Start
            if not parents:
                es = 0
            else:
                es = max(shifted_ef[parent_id] for parent_id in parents)
            
            # Apply initial delay to this specific node
            delay = predicted_delays.get(node_id, 0)
            
            shifted_es[node_id] = es
            # Shifted early finish is early start + duration + delay
            shifted_ef[node_id] = es + node.duration + delay

        # The propagated delay for each node is the difference in its early finish
        propagated_delays: Dict[str, int] = {}
        for node_id, node in self.nodes.items():
            base_ef = node.ef
            new_ef = shifted_ef[node_id]
            propagated_delays[node_id] = max(0, new_ef - base_ef)

        return propagated_delays
