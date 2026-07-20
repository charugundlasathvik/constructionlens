"""Knowledge Source Router for ConstructionLens Copilot V2.

Classifies incoming queries into explicit intent categories and routes them
to the optimal knowledge subsystem (Catalog, Repository Intel, Compliance, Schedule, Photos, Analytics, or Hybrid RAG).
"""

from enum import Enum
from typing import Tuple
from app.services.copilot.models import Intent
from app.core.logging import logger


class KnowledgeSource(str, Enum):
    """Target data subsystem selected by KnowledgeSourceRouter."""
    DOCUMENT_CATALOG = "DOCUMENT_CATALOG"
    REPOSITORY_INTEL = "REPOSITORY_INTEL"
    COMPLIANCE_ENGINE = "COMPLIANCE_ENGINE"
    SCHEDULE_ENGINE = "SCHEDULE_ENGINE"
    PHOTO_MODULE = "PHOTO_MODULE"
    ANALYTICS_ENGINE = "ANALYTICS_ENGINE"
    HYBRID_RAG = "HYBRID_RAG"


class KnowledgeSourceRouter:
    """Intelligent classification and routing engine for Knowledge Copilot V2."""

    def route_query(self, query_text: str) -> Tuple[Intent, KnowledgeSource]:
        """Analyzes query text and maps to (Intent, KnowledgeSource)."""
        q = (query_text or "").lower().strip()

        # 1. Document Catalog / Listing Queries
        if any(kw in q for kw in ["what documents", "list documents", "uploaded documents", "list drawings", "document list", "show catalog", "uploaded files"]):
            logger.info(f"[ROUTER] Route -> DOCUMENT_CATALOG for query: '{q}'")
            return Intent.DOCUMENT_LIST, KnowledgeSource.DOCUMENT_CATALOG

        # 2. Repository Summary Queries
        if any(kw in q for kw in ["summarize the uploaded", "summarize repository", "repository summary", "overview of documents", "summarize project documents"]):
            logger.info(f"[ROUTER] Route -> REPOSITORY_INTEL for query: '{q}'")
            return Intent.REPOSITORY_SUMMARY, KnowledgeSource.REPOSITORY_INTEL

        # 3. Document Search & Vendor Queries
        if any(kw in q for kw in ["which vendor", "vendor submitted", "who submitted", "which document contains", "find drawings for"]):
            logger.info(f"[ROUTER] Route -> DOCUMENT_CATALOG for vendor/doc search: '{q}'")
            return Intent.DOCUMENT_SEARCH, KnowledgeSource.DOCUMENT_CATALOG

        # 4. Compliance & ESG Queries
        if any(kw in q for kw in ["compliance", "esg", "deviation", "non-conformance", "water stress", "audit issues", "spec violation"]):
            intent = Intent.ESG_QUERY if "esg" in q or "water" in q else Intent.COMPLIANCE_QUERY
            logger.info(f"[ROUTER] Route -> COMPLIANCE_ENGINE ({intent}) for query: '{q}'")
            return intent, KnowledgeSource.COMPLIANCE_ENGINE

        # 5. Schedule & Timeline Queries
        if any(kw in q for kw in ["delayed", "critical path", "schedule", "milestones", "slack", "cpm", "activity delay"]):
            logger.info(f"[ROUTER] Route -> SCHEDULE_ENGINE for query: '{q}'")
            return Intent.SCHEDULE_QUERY, KnowledgeSource.SCHEDULE_ENGINE

        # 6. Site Photo Queries
        if any(kw in q for kw in ["photo", "photos", "picture", "site photo", "inspection photo", "qa photo"]):
            logger.info(f"[ROUTER] Route -> PHOTO_MODULE for query: '{q}'")
            return Intent.PHOTO_QUERY, KnowledgeSource.PHOTO_MODULE

        # 7. Analytics & Dashboard KPI Queries
        if any(kw in q for kw in ["total chunks", "readiness score", "how many documents", "kpi", "dashboard stats"]):
            logger.info(f"[ROUTER] Route -> ANALYTICS_ENGINE for query: '{q}'")
            return Intent.KPI_QUERY, KnowledgeSource.ANALYTICS_ENGINE

        # 8. Single Document Summaries
        if any(kw in q for kw in ["summarize specs_", "summarize submittal_", "summarize drawing_"]):
            logger.info(f"[ROUTER] Route -> DOCUMENT_CATALOG for single doc summary: '{q}'")
            return Intent.DOCUMENT_SUMMARY, KnowledgeSource.DOCUMENT_CATALOG

        # Default fallback: Engineering Technical Query -> Hybrid RAG Pipeline
        logger.info(f"[ROUTER] Route -> HYBRID_RAG for engineering query: '{q}'")
        return Intent.FACT_LOOKUP, KnowledgeSource.HYBRID_RAG
