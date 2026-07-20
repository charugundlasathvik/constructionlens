"""Query Decomposition Engine Module for ConstructionLens AI Engineering Copilot.

Deconstructs complex multi-part engineering queries into atomic sub-queries.
Activates conditionally for multi-document, comparison, and compliance intents.
"""

import re
from typing import List
from app.core.logging import logger
from app.services.copilot.models import Intent


class QueryDecompositionEngine:
    """Decomposes complex engineering queries into targeted sub-queries."""

    def should_decompose(self, query: str, intent: Intent) -> bool:
        """Determines whether query decomposition should activate.

        Activation Criteria:
        - Intent is Comparison, Compliance Check, Risk Analysis, or Repository Summary.
        - OR query contains multiple subjects joined by 'and', 'vs', 'versus', 'against', 'compared to'.

        Args:
            query: Normalized query string.
            intent: Classified query intent mode.

        Returns:
            Boolean flag indicating if decomposition is required.
        """
        if intent in (Intent.FACT_LOOKUP, Intent.DEFINITION, Intent.OUT_OF_SCOPE):
            return False

        q_lower = query.lower()
        triggers = ["compare", "versus", " vs ", "against", "difference between", "compared to"]
        has_trigger = any(t in q_lower for t in triggers)

        if intent in (Intent.COMPARISON, Intent.COMPLIANCE_CHECK, Intent.RISK_ANALYSIS) or has_trigger:
            return True

        return False

    def decompose(self, query: str) -> List[str]:
        """Deconstructs query into atomic sub-queries.

        Args:
            query: Raw user query text.

        Returns:
            List of sub-query strings.
        """
        if not query:
            return [query]

        logger.info(f"Executing query decomposition for complex query: '{query}'")
        q_lower = query.lower()

        # Split on 'compare X against Y', 'compare X and Y', 'X vs Y'
        parts = re.split(r"\b(?:against|versus|vs|compared to|and)\b", query, flags=re.IGNORECASE)
        parts = [p.strip() for p in parts if len(p.strip()) > 3]

        if len(parts) >= 2:
            sub_queries = []
            prefix = ""
            if "compare" in parts[0].lower():
                prefix = "specification requirements for "
                parts[0] = re.sub(r"(?i)\bcompare\b", "", parts[0]).strip()

            for p in parts:
                sq = f"{prefix}{p}".strip()
                sub_queries.append(sq)

            logger.info(f"Decomposed query into {len(sub_queries)} sub-queries: {sub_queries}")
            return sub_queries

        return [query]
