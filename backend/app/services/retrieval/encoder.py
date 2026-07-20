"""Query Encoder Abstraction for ConstructionLens.

Provides an interface for converting query text into float embeddings,
wrapping the underlying EmbeddingService or other external APIs.
"""

from abc import ABC, abstractmethod
from typing import List

from app.core.logging import logger
from app.services.embedding.service import EmbeddingService
from app.services.embedding.models import EmbeddingInput


class QueryEncoder(ABC):
    """Abstract Base Class specifying the operations for query encoders."""

    @abstractmethod
    def encode_query(self, query: str) -> List[float]:
        """Converts query text into a list of floats (embedding vector).

        Args:
            query: Normalized query string.

        Returns:
            List of floats representing the embedding vector.
        """
        pass


class EmbeddingServiceQueryEncoder(QueryEncoder):
    """Concrete implementation of QueryEncoder wrapping the internal EmbeddingService."""

    def __init__(self, embedding_service: EmbeddingService):
        """Initializes encoder.

        Args:
            embedding_service: Instance of EmbeddingService.
        """
        self.embedding_service = embedding_service

    def encode_query(self, query: str) -> List[float]:
        logger.info(f"Generating query embedding vector using model: {self.embedding_service.provider.model_name}")
        
        # Build embedding input wrapper
        input_item = EmbeddingInput(
            id="query-input",
            text=query,
            metadata={}
        )
        
        # Invoke embedding generation
        record = self.embedding_service.generate_embedding(input_item)
        return record.embedding
