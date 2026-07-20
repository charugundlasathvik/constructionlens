"""Conversation Memory Storage for Project Knowledge Copilot.

Provides an abstract ConversationStore and an in-memory dictionary-backed
implementation to track dialogue history across sessions.
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, Optional, List
import uuid

from app.core.logging import logger
from app.services.copilot.models import KnowledgeConversation, ConversationMessage


class ConversationStore(ABC):
    """Abstract Base Class specifying operations for conversation memory storage."""

    @abstractmethod
    def create_conversation(self) -> str:
        """Initializes a new conversation session and return its unique ID."""
        pass

    @abstractmethod
    def get_conversation(self, conversation_id: str) -> Optional[KnowledgeConversation]:
        """Retrieves history for the specified conversation session."""
        pass

    @abstractmethod
    def append_history(self, conversation_id: str, role: str, content: str) -> None:
        """Appends a new turn to the conversation history list."""
        pass

    @abstractmethod
    def clear_history(self, conversation_id: str) -> None:
        """Deletes all messages associated with the conversation session."""
        pass


class InMemoryConversationStore(ConversationStore):
    """Memory-backed storage store for tracking session history."""

    def __init__(self):
        """Initializes memory store dictionary."""
        self._store: Dict[str, KnowledgeConversation] = {}

    def create_conversation(self) -> str:
        conversation_id = str(uuid.uuid4())
        convo = KnowledgeConversation(
            conversation_id=conversation_id,
            history=[],
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        self._store[conversation_id] = convo
        logger.info(f"Created new in-memory conversation: {conversation_id}")
        return conversation_id

    def get_conversation(self, conversation_id: str) -> Optional[KnowledgeConversation]:
        return self._store.get(conversation_id)

    def append_history(self, conversation_id: str, role: str, content: str) -> None:
        convo = self.get_conversation(conversation_id)
        if not convo:
            logger.warning(f"Failed to append turn: Conversation '{conversation_id}' not found. Creating it.")
            # Auto-create
            convo = KnowledgeConversation(
                conversation_id=conversation_id,
                history=[],
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            self._store[conversation_id] = convo

        msg = ConversationMessage(
            role=role,
            content=content,
            created_at=datetime.utcnow()
        )
        convo.history.append(msg)
        convo.updated_at = datetime.utcnow()
        logger.info(f"Appended turn to conversation '{conversation_id}' (role: {role}). History count: {len(convo.history)}.")

    def clear_history(self, conversation_id: str) -> None:
        convo = self.get_conversation(conversation_id)
        if convo:
            convo.history.clear()
            convo.updated_at = datetime.utcnow()
            logger.info(f"Cleared history for conversation: {conversation_id}")
