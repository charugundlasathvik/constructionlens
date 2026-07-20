"""Commissioning Dependency Graph.

Models task links between parent systems and downstream commissioning milestones,
automatically raising blockages when parent validation fails.
"""

from typing import Dict, List, Set, Tuple

from app.core.logging import logger
from app.services.commissioning.models import CommissioningSystem


class CommissioningDependencyGraph:
    """Manages system dependencies and resolves commissioning blockages."""

    def __init__(self):
        # parent_system -> children systems (Successors)
        self.successors: Dict[str, Set[str]] = {}
        # child_system -> parent systems (Predecessors)
        self.predecessors: Dict[str, Set[str]] = {}

    def add_system(self, system_id: str) -> None:
        """Registers a system node in the graph."""
        if system_id not in self.successors:
            self.successors[system_id] = set()
        if system_id not in self.predecessors:
            self.predecessors[system_id] = set()

    def add_dependency(self, parent_id: str, child_id: str) -> None:
        """Adds a dependency indicating child depends on parent validation."""
        self.add_system(parent_id)
        self.add_system(child_id)
        self.successors[parent_id].add(child_id)
        self.predecessors[child_id].add(parent_id)
        logger.info(f"Commissioning Graph: Linked dependency '{child_id}' -> Prerequisite '{parent_id}'.")

    def resolve_blocked_systems(
        self, systems: List[CommissioningSystem]
    ) -> Tuple[Set[str], Dict[str, List[str]]]:
        """Scans the systems network to flag downstream blockages.

        A downstream system is blocked if any of its parent prerequisite systems
        has status 'FAILED' or has active failed tests.

        Args:
            systems: Collection of all CommissioningSystems.

        Returns:
            Tuple of (set_of_blocked_system_ids, dict_of_block_reasons).
        """
        # Create map of system statuses
        system_map = {sys.system_id: sys for sys in systems}
        
        blocked_systems: Set[str] = set()
        block_reasons: Dict[str, List[str]] = {}

        # 1. Identify initial failed/invalid systems
        failed_origins: Set[str] = set()
        for sys in systems:
            if sys.status == "FAILED" or len(sys.failed_tests) > 0:
                failed_origins.add(sys.system_id)

        # 2. Traverse downstream to propagate blockages
        visited = set()
        queue = list(failed_origins)

        while queue:
            curr = queue.pop(0)
            if curr in visited:
                continue
            visited.add(curr)

            # For every downstream successor child
            for child in self.successors.get(curr, set()):
                if child not in blocked_systems:
                    blocked_systems.add(child)
                    
                    # Track why it was blocked
                    if child not in block_reasons:
                        block_reasons[child] = []
                    block_reasons[child].append(f"Prerequisite system '{curr}' has failed tests or status FAILED.")
                    
                    # Queue child to propagate further downstream
                    queue.append(child)

        logger.info(f"Resolved commissioning blockages: {len(blocked_systems)} systems blocked.")
        return blocked_systems, block_reasons
