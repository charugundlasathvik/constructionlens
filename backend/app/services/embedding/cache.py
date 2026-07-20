"""Caching Layer for the Embedding Service.

Provides an abstract interface and an in-memory implementation to store and retrieve
already generated vector embeddings based on text hashes and model configuration.
"""

from abc import ABC, abstractmethod
import hashlib
from typing import Dict, List, Optional
from app.core.logging import logger


class EmbeddingCache(ABC):
    """Abstract Base Class defining the contract for embedding caches."""

    @abstractmethod
    def get(self, text: str, model_name: str) -> Optional[List[float]]:
        """Retrieves a cached embedding if it exists.

        Args:
            text: The text that was embedded.
            model_name: The model identifier used.

        Returns:
            The cached embedding list of floats, or None.
        """
        pass

    @abstractmethod
    def set(self, text: str, model_name: str, embedding: List[float]) -> None:
        """Saves a generated embedding in the cache.

        Args:
            text: The text that was embedded.
            model_name: The model identifier used.
            embedding: The float vector.
        """
        pass

    def compute_hash(self, text: str, model_name: str) -> str:
        """Generates a deterministic hash key for a given text and model."""
        hasher = hashlib.md5()
        hasher.update(text.encode("utf-8"))
        hasher.update(b":")
        hasher.update(model_name.encode("utf-8"))
        return hasher.hexdigest()


class InMemoryEmbeddingCache(EmbeddingCache):
    """Simple dictionary-backed in-memory cache for development and testing."""

    def __init__(self):
        self._store: Dict[str, List[float]] = {}

    def get(self, text: str, model_name: str) -> Optional[List[float]]:
        key = self.compute_hash(text, model_name)
        cached = self._store.get(key)
        if cached:
            logger.debug("Embedding cache HIT.")
            return list(cached)  # return a copy to prevent mutation
        logger.debug("Embedding cache MISS.")
        return None

    def set(self, text: str, model_name: str, embedding: List[float]) -> None:
        key = self.compute_hash(text, model_name)
        # Store a copy of the list
        self._store[key] = list(embedding)
        logger.debug("Cached embedding for text hash.")
