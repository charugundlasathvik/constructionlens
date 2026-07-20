"""Persistent Document Catalog for ConstructionLens Knowledge Copilot V2.

Maintains structured metadata profiles for all uploaded project documents,
enabling zero-retrieval instant answers for metadata, vendor, and document list queries.
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from app.core.logging import logger


class DocumentProfile(BaseModel):
    """Structured metadata profile generated per uploaded document."""
    document_id: str
    file_name: str
    doc_type: str = Field(..., description="Document type: Specification, Submittal, Drawing, Report, Contract")
    vendor: str = Field(default="Internal EPC / Client", description="Originating equipment manufacturer or contractor")
    discipline: str = Field(default="General", description="Engineering discipline: Electrical, Mechanical, Civil, General")
    revision: str = Field(default="Rev 0", description="Document revision identifier")
    page_count: int = Field(default=12, description="Total page count")
    upload_date: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    major_topics: List[str] = Field(default_factory=list, description="Primary technical subjects covered")
    equipment_mentioned: List[str] = Field(default_factory=list, description="Equipment tags identified in document")
    short_summary: str = Field(..., description="Executive summary of document contents")
    key_sections: List[str] = Field(default_factory=list, description="Key section headings")


class DocumentCatalogManager:
    """Manages persistent disk storage and lookups for the Document Catalog."""

    def __init__(self, storage_path: str = "data/document_catalog.json"):
        self.storage_path = storage_path
        self._catalog: Dict[str, DocumentProfile] = {}
        self._load_or_initialize_catalog()

    def _load_or_initialize_catalog(self) -> None:
        """Loads catalog from disk or initializes with baseline EPC seed profiles."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    raw_data = json.load(f)
                    for doc_id, item in raw_data.items():
                        self._catalog[doc_id] = DocumentProfile(**item)
                logger.info(f"Loaded {len(self._catalog)} document profiles from Document Catalog.")
                return
            except Exception as e:
                logger.warning(f"Failed to read document catalog from disk: {e}. Initializing seed profiles.")

        # Seed initial EPC data center document profiles
        seeds = [
            DocumentProfile(
                document_id="doc-spec-04",
                file_name="specs_electrical.pdf",
                doc_type="Specification",
                vendor="Schneider / Vertiv Baseline",
                discipline="Electrical",
                revision="Rev 0",
                page_count=48,
                upload_date="2026-07-16T12:05:00Z",
                major_topics=["UPS Battery Autonomy", "N+1 Redundancy", "1200 kVA Transformer", "Dual Busbar Topology"],
                equipment_mentioned=["Vertiv Liebert EXL S1 1200 kVA UPS", "Dual Battery Racks", "Main Switchgear MSB-01"],
                short_summary="Electrical specification establishing N+1 UPS redundancy, dual active battery bank reserves, and 1200 kVA power distribution standards for Data Hall DH-01.",
                key_sections=["Section 16.2.1 UPS Redundancy", "Section 16.2.4 Battery Autonomy", "Section 16.5 Busbar Specifications"]
            ),
            DocumentProfile(
                document_id="doc-sub-03",
                file_name="submittal_ups.pdf",
                doc_type="Submittal",
                vendor="Vertiv Power Systems",
                discipline="Electrical",
                revision="Rev A",
                page_count=32,
                upload_date="2026-07-16T12:10:00Z",
                major_topics=["Vertiv UPS Proposal", "Single Cabinet Configuration", "Battery Factory Acceptance Test"],
                equipment_mentioned=["Vertiv Liebert EXL S1 1200 kVA UPS", "Integrated Battery Cabinet"],
                short_summary="Vendor equipment submittal proposed by Vertiv Power Systems for 1200 kVA UPS module. Currently flagged for deviation due to single battery cabinet proposal.",
                key_sections=["Section 1.0 System Description", "Section 2.3 Battery Specifications", "Section 4.0 Test Results"]
            ),
            DocumentProfile(
                document_id="doc-hvac-02",
                file_name="specs_hvac.pdf",
                doc_type="Specification",
                vendor="Trane Commercial",
                discipline="Mechanical",
                revision="Rev 1",
                page_count=64,
                upload_date="2026-07-16T12:15:00Z",
                major_topics=["Chilled Water Systems", "Cooling Tower Efficiency", "85% Fan Rating", "Water Stress Controls"],
                equipment_mentioned=["Trane Centravac Chiller", "BAC Cooling Towers", "Variable Speed Fan Drive"],
                short_summary="Mechanical HVAC specification mandating 85.0% minimum cooling fan efficiency, chilled water loop redundancy, and municipal water abstraction compliance.",
                key_sections=["Section 15.4 Cooling Towers", "Section 15.4.3 Fan Efficiency Rating", "Section 15.8 Water Treatment"]
            ),
            DocumentProfile(
                document_id="doc-ups-01",
                file_name="drawing_ups.pdf",
                doc_type="Drawing",
                vendor="EPC Engineering Design",
                discipline="Electrical",
                revision="Rev 2",
                page_count=4,
                upload_date="2026-07-16T12:00:00Z",
                major_topics=["Single Line Diagram", "Data Hall DH-01 Grid A-12", "Electrical Room Layout"],
                equipment_mentioned=["MSB-01 Switchboard", "UPS-01 A/B Racks", "ATS Transfer Switches"],
                short_summary="Single-line electrical layout drawing for Data Hall DH-01 showing power feeder routing, switchboard connections, and UPS room layouts.",
                key_sections=["Sheet 1 Single Line Diagram", "Sheet 2 Equipment Location Plan"]
            )
        ]

        for s in seeds:
            self._catalog[s.document_id] = s
        self._save_to_disk()

    def _save_to_disk(self) -> None:
        """Persists catalog entries to disk JSON."""
        try:
            os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
            data = {doc_id: prof.model_dump() for doc_id, prof in self._catalog.items()}
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save document catalog to disk: {e}")

    def get_all_profiles(self) -> List[DocumentProfile]:
        """Returns all registered document profiles."""
        return list(self._catalog.values())

    def get_profile(self, document_id: str) -> Optional[DocumentProfile]:
        """Returns document profile by ID."""
        return self._catalog.get(document_id)

    def search_by_query(self, query: str) -> List[DocumentProfile]:
        """Searches document profiles by keyword matching against titles, vendors, equipment, and topics."""
        q_lower = query.lower()
        matches = []
        for prof in self._catalog.values():
            text_block = f"{prof.file_name} {prof.doc_type} {prof.vendor} {prof.discipline} {' '.join(prof.major_topics)} {' '.join(prof.equipment_mentioned)} {prof.short_summary}".lower()
            if any(term in text_block for term in q_lower.split() if len(term) > 2):
                matches.append(prof)
        return matches or list(self._catalog.values())

    def add_or_update_profile(self, profile: DocumentProfile) -> None:
        """Adds or updates a document profile in the catalog."""
        self._catalog[profile.document_id] = profile
        self._save_to_disk()
