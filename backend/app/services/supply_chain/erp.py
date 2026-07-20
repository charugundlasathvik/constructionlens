"""ERP client adapter abstraction layer for ConstructionLens.

Declares interfaces and adapters to fetch data from SAP, Oracle, and Microsoft Dynamics.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any

from app.core.logging import logger


class ERPClientAdapter(ABC):
    """Abstract Base Class specifying the ERP data extraction contract."""

    @abstractmethod
    def fetch_purchase_order(self, po_code: str) -> Dict[str, Any]:
        """Queries ERP PO tables for logistics and quantity details."""
        pass

    @abstractmethod
    def fetch_shipment_status(self, tracking_number: str) -> Dict[str, Any]:
        """Queries external shipping systems for current location coordinates."""
        pass

    @abstractmethod
    def fetch_manufacturing_status(self, item_id: str) -> Dict[str, Any]:
        """Queries factory execution tables for progress milestones."""
        pass


class SAPAdapter(ERPClientAdapter):
    """Concrete adapter fetching data from SAP ECC or S/4HANA."""

    def fetch_purchase_order(self, po_code: str) -> Dict[str, Any]:
        logger.info(f"[SAP S/4HANA] Querying PO tables for code: {po_code}")
        # Return mock PO structure
        return {"po_code": po_code, "status": "RELEASED", "source": "SAP_MM"}

    def fetch_shipment_status(self, tracking_number: str) -> Dict[str, Any]:
        logger.info(f"[SAP Logistics] Querying shipment: {tracking_number}")
        return {"tracking": tracking_number, "status": "IN_TRANSIT", "source": "SAP_LE"}

    def fetch_manufacturing_status(self, item_id: str) -> Dict[str, Any]:
        logger.info(f"[SAP PP-PI] Querying production status for: {item_id}")
        return {"item_id": item_id, "manufacturing_status": "Ready for Dispatch"}


class OracleAdapter(ERPClientAdapter):
    """Concrete adapter fetching data from Oracle Cloud ERP or Primavera."""

    def fetch_purchase_order(self, po_code: str) -> Dict[str, Any]:
        logger.info(f"[Oracle ERP] Querying PO: {po_code}")
        return {"po_code": po_code, "status": "APPROVED", "source": "Oracle_PO"}

    def fetch_shipment_status(self, tracking_number: str) -> Dict[str, Any]:
        logger.info(f"[Oracle Logistics] Querying tracking: {tracking_number}")
        return {"tracking": tracking_number, "status": "DEPARTED_PORT", "source": "Oracle_OTM"}

    def fetch_manufacturing_status(self, item_id: str) -> Dict[str, Any]:
        logger.info(f"[Oracle Manufacturing] Querying item: {item_id}")
        return {"item_id": item_id, "manufacturing_status": "QA Inspection"}


class DynamicsAdapter(ERPClientAdapter):
    """Concrete adapter fetching data from Microsoft Dynamics 365 Finance & Operations."""

    def fetch_purchase_order(self, po_code: str) -> Dict[str, Any]:
        logger.info(f"[Dynamics 365] Querying PO: {po_code}")
        return {"po_code": po_code, "status": "OPEN", "source": "Dynamics_D365"}

    def fetch_shipment_status(self, tracking_number: str) -> Dict[str, Any]:
        logger.info(f"[Dynamics Logistics] Querying shipment: {tracking_number}")
        return {"tracking": tracking_number, "status": "PORT_ARRIVAL", "source": "Dynamics_WMS"}

    def fetch_manufacturing_status(self, item_id: str) -> Dict[str, Any]:
        logger.info(f"[Dynamics Manufacturing] Querying item: {item_id}")
        return {"item_id": item_id, "manufacturing_status": "Production Started"}
