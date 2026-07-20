"""Digital Twin hierarchy builder for ConstructionLens.

Models System -> Subsystem -> Equipment tree nodes and aggregates readiness scores.
"""

from typing import List, Optional

from app.core.logging import logger


class DigitalTwinNode:
    """Represents a node (System, Subsystem, or physical Equipment) in the digital twin."""

    def __init__(self, node_id: str, name: str, node_type: str, base_readiness: float = 0.0):
        """Initializes twin node.

        Args:
            node_id: Unique identifier.
            name: Node name description.
            node_type: Type ("SYSTEM", "SUBSYSTEM", "EQUIPMENT").
            base_readiness: Default readiness for terminal nodes.
        """
        self.node_id = node_id
        self.name = name
        self.node_type = node_type.upper()
        self.base_readiness = base_readiness
        self.children: List[DigitalTwinNode] = []

    def add_child(self, child: "DigitalTwinNode") -> None:
        """Appends a child node under this parent node."""
        self.children.append(child)
        logger.info(f"Digital Twin: Added child '{child.node_id}' under parent '{self.node_id}'.")

    def aggregate_readiness(self) -> float:
        """Recursively aggregates readiness scores from children bottom-up.

        Returns:
            Computed readiness score [0.0, 100.0].
        """
        if not self.children:
            # Terminal node (Equipment level) returns its base readiness score
            return self.base_readiness

        total = sum(child.aggregate_readiness() for child in self.children)
        score = total / len(self.children)
        
        # Clamp score between [0.0, 100.0]
        score = max(0.0, min(100.0, score))
        logger.info(f"Digital Twin Aggregated readiness for '{self.node_id}' ({self.node_type}): {score:.2f}%")
        return score
