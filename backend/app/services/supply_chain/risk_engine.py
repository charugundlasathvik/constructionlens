"""Supply Chain Risk Engine.

Fuses supplier reliability, transit checkpoints, customs clearance, manufacturing delays,
unresolved compliance findings, and critical path scheduling into a procurement health score.
"""

from typing import Dict, List, Any, Tuple, Optional
from datetime import date

from app.core.logging import logger
from app.services.retrieval.service import RetrievalService
from app.services.retrieval.models import QueryInput
from app.services.retrieval.policies.knowledge import KnowledgePolicy
from app.services.compliance.service import ComplianceService
from app.services.supply_chain.models import ProcurementItem, Shipment, Supplier, SupplyChainRisk
from app.services.supply_chain.supplier import SupplierIntelligence
from app.services.supply_chain.shipment import ShipmentIntelligence
from app.services.supply_chain.manufacturing import ManufacturingTracker


class SupplyChainRiskEngine:
    """Fuses procurement signals and compliance logs to predict delivery risk exposures."""

    def __init__(
        self,
        retrieval_service: RetrievalService,
        compliance_service: ComplianceService,
    ):
        """Initializes risk engine.

        Args:
            retrieval_service: Retrieval Layer service.
            compliance_service: Compliance Layer service.
        """
        self.retrieval_service = retrieval_service
        self.compliance_service = compliance_service

        # Sub-pipeline trackers
        self.supplier_intel = SupplierIntelligence()
        self.shipment_intel = ShipmentIntelligence()
        self.manufacturing_tracker = ManufacturingTracker()

    def fetch_contract_lead_evidence(self, item: ProcurementItem) -> Tuple[List[str], float]:
        """Queries retrieval service to find contractual commitments or delivery constraints."""
        query = f"{item.equipment_name} contract delivery commitment schedule lead time"
        logger.info(f"RAG contract evidence search: '{query[:50]}'")

        try:
            context = self.retrieval_service.retrieve_context(
                input_item=QueryInput(query=query, filters={"source_document": "specs.txt"}),
                policy=KnowledgePolicy(),
            )
            evidence = []
            risk_modifier = 0.0
            
            for chunk in context.selected_chunks:
                text_lower = chunk.text.lower()
                if any(w in text_lower for w in ["penalty", "liquidated damages", "strict", "cancel", "delay"]):
                    evidence.append(f"Contract commit [{chunk.document_id}]: {chunk.text[:60]}...")
                    risk_modifier += 0.15

            return evidence, min(0.3, risk_modifier)
        except Exception as e:
            logger.warning(f"Failed to query contract evidence RAG: {e}")
            return [], 0.0

    def check_unresolved_compliance_approvals(self, item: ProcurementItem) -> float:
        """Checks if unresolved compliance findings exist matching this equipment."""
        logger.info(f"Scanning unresolved compliance drawings status for '{item.equipment_name}'")
        try:
            client = self.retrieval_service.vector_store.provider.client
            response = client.table("chunks").select("metadata").execute()
            
            for row in (response.data or []):
                meta = row.get("metadata") or {}
                if meta.get("status") == "NON_COMPLIANT":
                    text = meta.get("source_document", "").lower() + " " + meta.get("filename", "").lower()
                    if item.category.lower() in text or item.equipment_name.lower() in text:
                        logger.warning(f"Unresolved compliance deviation found matching '{item.equipment_name}'. Increasing risk.")
                        return 0.85
            return 0.0
        except Exception as e:
            logger.warning(f"Compliance scan failed: {e}")
            return 0.0

    def calculate_health_score(
        self,
        item: ProcurementItem,
        supplier: Supplier,
        shipment: Optional[Shipment],
        current_date: date,
        is_critical_path: bool = False,
    ) -> Tuple[float, Dict[str, float]]:
        """Calculates an overall procurement health metric [0.0, 1.0].

        Combines:
            - Supplier reliability (25%)
            - Manufacturing status (25%)
            - Shipment status (25%)
            - Compliance drawing rejections (15%)
            - Critical path dependency weight (10%)
        """
        # 1. Supplier reliability
        supplier_reliability = self.supplier_intel.compute_reliability_score(supplier)
        
        # 2. Manufacturing delays
        mfg_delay = self.manufacturing_tracker.evaluate_manufacturing_delay(item)
        mfg_health = max(0.0, 1.0 - (mfg_delay / 15.0))

        # 3. Shipment delays
        ship_health = 1.0
        if shipment:
            ship_delay = self.shipment_intel.predict_delivery_delay(shipment)
            ship_health = max(0.0, 1.0 - (ship_delay / 20.0))

        # 4. Compliance drawing status
        comp_penalty = self.check_unresolved_compliance_approvals(item)
        comp_health = 1.0 - comp_penalty

        # 5. Critical path penalty (lowers health if item sits on critical path to reflect urgency)
        crit_health = 0.5 if is_critical_path else 1.0

        # Weighted calculation
        health_score = (
            0.25 * supplier_reliability
            + 0.25 * mfg_health
            + 0.25 * ship_health
            + 0.15 * comp_health
            + 0.10 * crit_health
        )

        breakdown = {
            "supplier_reliability": supplier_reliability,
            "manufacturing": mfg_health,
            "shipment": ship_health,
            "compliance": comp_health,
            "critical_path": crit_health,
        }

        health_score = max(0.0, min(1.0, health_score))
        return health_score, breakdown

    def fuse_procurement_risk(
        self,
        item: ProcurementItem,
        supplier: Supplier,
        shipment: Optional[Shipment],
        current_date: date,
        is_critical_path: bool = False,
    ) -> SupplyChainRisk:
        """Evaluates overall procurement delay probability and details."""
        # Calculate health score
        health, breakdown = self.calculate_health_score(
            item=item,
            supplier=supplier,
            shipment=shipment,
            current_date=current_date,
            is_critical_path=is_critical_path,
        )

        # Risk probability is inverse of health
        probability = 1.0 - health
        
        # RAG contract checks
        evidence, rag_modifier = self.fetch_contract_lead_evidence(item)
        probability = min(1.0, probability + rag_modifier)

        # Estimate delay days
        predicted_delay = 0
        if probability >= 0.25:
            # Estimate delay days based on health deficit
            predicted_delay = int(probability * item.lead_time_days * 0.4)
            # Add manufacturing & shipment explicit delays
            mfg_delay = self.manufacturing_tracker.evaluate_manufacturing_delay(item)
            ship_delay = self.shipment_intel.predict_delivery_delay(shipment) if shipment else 0
            predicted_delay = max(predicted_delay, mfg_delay + ship_delay)

        # Risk categorization
        risk_category = "General Logistics"
        if breakdown["supplier_reliability"] < 0.6:
            risk_category = "Supplier Reliability"
        elif breakdown["manufacturing"] < 0.8:
            risk_category = "Manufacturing Delay"
        elif breakdown["shipment"] < 0.8:
            risk_category = "Customs/Transit Checkpoints"
        elif breakdown["compliance"] < 0.8:
            risk_category = "Drawing Compliance Deviations"

        # Impact mapping
        business_impact = "LOW"
        if probability >= 0.6:
            business_impact = "HIGH"
        elif probability >= 0.3:
            business_impact = "MEDIUM"

        # Root causes compiling
        root_causes = []
        if breakdown["supplier_reliability"] < 0.7:
            root_causes.append("Low supplier reliability scoring")
        if breakdown["manufacturing"] < 0.9:
            root_causes.append("Factory floor manufacturing lag")
        if breakdown["shipment"] < 0.9:
            root_causes.append("Transit checkpoint bottleneck")
        if breakdown["compliance"] < 0.9:
            root_causes.append("Unresolved compliance drawings status")
        if evidence:
            root_causes.append("Contract lead time commitment risks")

        return SupplyChainRisk(
            risk_id=f"RISK-{item.item_id}",
            equipment=item.equipment_name,
            supplier=supplier.company_name,
            shipment=shipment.shipment_id if shipment else None,
            risk_category=risk_category,
            risk_probability=probability,
            business_impact=business_impact,
            critical_path_impact=is_critical_path,
            predicted_delay_days=predicted_delay,
            root_causes=root_causes,
            recommended_actions=[],  # Populated by service orchestrator
            confidence=0.90 if evidence else 0.80,
        )
