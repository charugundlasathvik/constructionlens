"""ESG & Water Stress Intelligence Engine for ConstructionLens.

Analyzes data center mechanical cooling configurations against regional water stress indices
(e.g., WRI Aqueduct Index) and generates automated compliance non-conformance findings.
"""

from typing import List, Dict, Any, Optional
from app.core.logging import logger

HIGH_WATER_STRESS_LOCATIONS = {
    "dublin": "High Water Stress (WRI Index 3.8)",
    "phoenix": "Extremely High Water Stress (WRI Index 4.6)",
    "chennai": "Extremely High Water Stress (WRI Index 4.8)",
    "houston": "High Water Stress (WRI Index 3.9)",
    "austin": "High Water Stress (WRI Index 4.1)",
    "riyadh": "Extremely High Water Stress (WRI Index 5.0)",
    "dubai": "Extremely High Water Stress (WRI Index 4.9)",
    "las vegas": "Extremely High Water Stress (WRI Index 4.7)",
}

WATER_COOLED_KEYWORDS = {"water_cooled", "water cooled", "evaporative", "cooling tower", "chilled water tower"}


class ESGWaterStressEngine:
    """Automated backend ESG compliance engine evaluating water stress risks."""

    def evaluate_water_stress_risk(
        self,
        location: str,
        cooling_type: str,
        project_id: str = "PRJ-HOU-2026",
    ) -> Optional[Dict[str, Any]]:
        """Evaluates whether cooling strategy violates ESG water sustainability targets.

        Args:
            location: Project geographic location.
            cooling_type: Mechanical cooling specification type.
            project_id: Associated project identifier.

        Returns:
            Dictionary compliance finding if non-conformance detected; else None.
        """
        loc_lower = (location or "").lower()
        cooling_lower = (cooling_type or "").lower()

        # Check water stress location match
        stress_info = None
        for loc_key, desc in HIGH_WATER_STRESS_LOCATIONS.items():
            if loc_key in loc_lower:
                stress_info = desc
                break

        is_water_cooled = any(kw in cooling_lower for kw in WATER_COOLED_KEYWORDS)

        if is_water_cooled and stress_info:
            logger.info(
                f"[ESG ENGINE] Non-conformance detected: Water-cooled system specified in '{location}' ({stress_info})."
            )
            return {
                "finding_id": "ESG-WS-2026-001",
                "project_id": project_id,
                "title": "ESG Non-Conformance: Water-Cooled Condenser in High Water Stress Zone",
                "category": "ESG & Environmental Risk",
                "severity": "HIGH",
                "clause_reference": "ISO 14001 Sec 6.1.2 & Corporate ESG Sustainability Guideline 4.2",
                "description": (
                    f"Project location '{location}' is designated as a {stress_info}. Specifying a 500+ GPM "
                    f"evaporative water-cooled tower violates municipal groundwater drawdown limits and "
                    f"corporate ESG carbon/water neutrality commitments."
                ),
                "recommendation": (
                    "Transition to Air-Cooled Centrifugal Chillers with Adiabatic Pre-Cooling or Direct "
                    "Expansion (DX) Closed-Loop Systems to eliminate potable water consumption."
                ),
                "location": location,
                "status": "NON-CONFORMING",
                "action_required": "Review alternate cooling submittals in What-If Decision Engine.",
            }

        return None

    def get_default_esg_findings(self, project_id: str = "PRJ-HOU-2026", location: str = "Houston, TX") -> List[Dict[str, Any]]:
        """Returns default active ESG findings for data center project locations."""
        finding = self.evaluate_water_stress_risk(
            location=location,
            cooling_type="water_cooled evaporative cooling tower",
            project_id=project_id,
        )
        return [finding] if finding else []
