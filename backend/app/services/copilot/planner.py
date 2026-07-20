"""Retrieval Planner Module for ConstructionLens AI Engineering Copilot V2.

Formulates adaptive retrieval strategies, dynamic candidate Top-K limits,
and target metadata filters based on classified query intent and knowledge source.
"""

from typing import Dict, Any, List, Optional
from app.core.logging import logger
from app.services.copilot.models import Intent, RetrievalStrategy
from app.services.copilot.router import KnowledgeSource


class RetrievalPlanner:
    """Calculates adaptive search strategies and candidate budgets based on intent and source."""

    def plan_retrieval(
        self,
        query: str,
        intent: Intent,
        source: Optional[KnowledgeSource] = None,
        filters: Optional[Dict[str, Any]] = None,
    ) -> RetrievalStrategy:
        """Formulates a RetrievalStrategy payload for the given query, intent, and source.

        Zero vector retrieval (top_k=0) is assigned for Document Catalog, Repository Intelligence,
        Site Photo, Compliance Engine, and Schedule Engine queries.
        """
        logger.info(f"Formulating retrieval plan for intent: '{intent.value}', source: '{source}'")

        # Zero vector retrieval for structured metadata / domain engine queries
        if source in (
            KnowledgeSource.DOCUMENT_CATALOG,
            KnowledgeSource.REPOSITORY_INTEL,
            KnowledgeSource.COMPLIANCE_ENGINE,
            KnowledgeSource.SCHEDULE_ENGINE,
            KnowledgeSource.PHOTO_MODULE,
            KnowledgeSource.ANALYTICS_ENGINE,
        ):
            return RetrievalStrategy(
                strategy_name="zero-retrieval-metadata",
                top_k=0,
                require_multi_doc=False,
                demote_toc_chunks=False,
            )

        # Dynamic Top-K for Hybrid RAG queries
        if intent in (Intent.DOCUMENT_SUMMARY, Intent.REPOSITORY_SUMMARY):
            strategy_name = "summarization"
            top_k = 15
            require_multi_doc = True

        elif intent == Intent.FACT_LOOKUP:
            strategy_name = "fact-lookup"
            top_k = 5
            require_multi_doc = False

        else:
            strategy_name = "hybrid-multi-doc"
            top_k = 8
            require_multi_doc = True

        return RetrievalStrategy(
            strategy_name=strategy_name,
            top_k=top_k,
            target_disciplines=None,
            target_document_types=None,
            require_multi_doc=require_multi_doc,
            demote_toc_chunks=True,
        )
