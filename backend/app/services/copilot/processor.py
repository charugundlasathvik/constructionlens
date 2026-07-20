"""Conversation Context Processor & Intent Detector for Project Knowledge Copilot.

Provides history compression, semantic keyword pruning, and intent tagging
for user queries.
"""

from typing import List, Set
import re

from app.core.logging import logger
from app.services.document.chunker import TiktokenCounter
from app.services.copilot.models import ConversationMessage, Intent


class ConversationProcessor:
    """Manages conversational memory pruning, token budget limits, and context relevance."""

    def __init__(self):
        """Initializes compressor using standard TiktokenCounter."""
        self.counter = TiktokenCounter()

    def process_history(
        self, history: List[ConversationMessage], current_query: str, token_budget: int = 1000
    ) -> List[ConversationMessage]:
        """Filters, compresses, and trims history turns to fit within limits.

        Args:
            history: List of past ConversationMessages.
            current_query: Latest user query string.
            token_budget: Target token limit allocated for history.

        Returns:
            Filtered and budget-compliant message history list.
        """
        if not history:
            return []

        # 1. Prune unrelated exchanges (keyword intersection checks)
        # Extract keywords (words longer than 3 characters to exclude standard stopwords)
        query_words = {w.lower() for w in re.findall(r"\w+", current_query) if len(w) > 3}
        
        filtered: List[ConversationMessage] = []
        
        # Always preserve the most recent user + assistant turn (2 messages) to keep conversational flow
        always_keep_count = 2
        always_keep = history[-always_keep_count:] if len(history) >= always_keep_count else history
        older_messages = history[:-always_keep_count] if len(history) > always_keep_count else []
        
        for msg in older_messages:
            msg_words = {w.lower() for w in re.findall(r"\w+", msg.content)}
            # Keep if there's any keyword overlap with the current query
            if msg_words.intersection(query_words):
                filtered.append(msg)
            else:
                logger.debug(f"Pruned unrelated historical turn: '{msg.content[:40]}...'")

        # Re-attach direct turns
        filtered.extend(always_keep)

        # 2. Compress/Slice history to satisfy token budget (pruning the oldest turns first)
        while filtered:
            total_tokens = sum(self.counter.count_tokens(m.content) for m in filtered)
            if total_tokens <= token_budget:
                break
            removed = filtered.pop(0)
            logger.info(f"Compressed history: dropped oldest message '{removed.content[:30]}...' to satisfy budget.")
            
        return filtered


from app.services.copilot.router import KnowledgeSourceRouter

class IntentDetector:
    """Classifier mapping queries to project intelligence search intents."""

    def __init__(self):
        self.router = KnowledgeSourceRouter()

    def detect_intent(self, query: str) -> Intent:
        """Rule-based scanner checking query intents."""
        intent, _ = self.router.route_query(query)
        return intent
