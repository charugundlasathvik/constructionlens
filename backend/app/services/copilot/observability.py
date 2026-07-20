"""Retrieval Observability Suite for ConstructionLens.

Provides structured JSON telemetry logging for debugging and tracking retrieval quality,
latency, similarity score distributions, candidate counts, and token budget efficiency.
"""

import json
from datetime import datetime
from typing import Dict, Any
from app.core.logging import logger


class RetrievalObservabilityLogger:
    """Telemetry logger tracking query execution metrics and retrieval health."""

    def log_telemetry(self, telemetry_data: Dict[str, Any]) -> None:
        """Formats and logs a structured JSON telemetry log event.

        Args:
            telemetry_data: Dictionary payload containing execution stats.
        """
        payload = {
            "timestamp": datetime.utcnow().isoformat(),
            "query_id": telemetry_data.get("query_id"),
            "intent_mode": telemetry_data.get("intent_mode"),
            "retrieval_strategy": telemetry_data.get("retrieval_strategy"),
            "execution_time_ms": telemetry_data.get("execution_time_ms", 0.0),
            "total_candidates": telemetry_data.get("total_candidates", 0),
            "selected_chunks_count": telemetry_data.get("selected_chunks_count", 0),
            "toc_chunks_demoted": telemetry_data.get("toc_chunks_demoted", 0),
            "top_1_similarity_score": telemetry_data.get("top_1_similarity_score", 0.0),
            "estimated_prompt_tokens": telemetry_data.get("estimated_prompt_tokens", 0),
            "grounding_score": telemetry_data.get("grounding_score", 0.0),
        }
        
        logger.info(f"[TELEMETRY] Retrieval Execution Event: {json.dumps(payload)}")
