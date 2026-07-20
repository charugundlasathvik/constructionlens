"""Documentation Engine for Commissioning QA Copilot.

Automatically compiles punch lists, handover packages, and compliance certificates.
"""

from typing import List, Dict, Any

from app.core.logging import logger
from app.services.commissioning.models import CommissioningSystem, TestFinding


class DocumentationEngine:
    """Generates cited commissioning delivery documentation packages."""

    def generate_punch_list(self, system_id: str, findings: List[TestFinding]) -> Dict[str, Any]:
        """Generates a certified Punch List document for outstanding deficiencies.

        Args:
            system_id: Target system ID.
            findings: Outstanding TestFindings.

        Returns:
            Dict containing punch list structure.
        """
        logger.info(f"Generating certified Punch List for system: '{system_id}'. Outstanding items: {len(findings)}.")
        
        punch_items = []
        for i, f in enumerate(findings):
            punch_items.append({
                "item_no": i + 1,
                "finding_id": f.finding_id,
                "description": f.description,
                "severity": f.severity,
                "corrective_action": f.recommendation,
                "status": "OPEN",
            })

        return {
            "document_type": "Certified Punch List",
            "system_id": system_id,
            "items": punch_items,
            "disclaimers": "Handover blocked until all CRITICAL and HIGH severity punch list items are fully cleared and verified.",
        }

    def generate_handover_certificate(self, system: CommissioningSystem, overall_score: float) -> Dict[str, Any]:
        """Generates a formal System Handover Certificate package.

        Args:
            system: Sourcing CommissioningSystem.
            overall_score: System readiness overall score.

        Returns:
            Dict containing certificate structure.
        """
        logger.info(f"Generating system handover package for: '{system.system_id}'.")
        
        return {
            "document_type": "System Handover Certificate",
            "system_id": system.system_id,
            "system_name": system.system_name,
            "readiness_score": f"{overall_score:.2f}%",
            "status": "APPROVED FOR HANDOVER" if overall_score >= 90.0 else "REJECTED - PUNCH ITEMS PENDING",
            "certified_by": "ConstructionLens Commissioning Copilot AI",
            "citations": [f"Drawing approval: {doc}" for doc in system.linked_documents],
        }
