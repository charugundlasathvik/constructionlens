"""Base Vector Store Provider Contract.

Defines the interface that all vector database backends must implement.
Allows switching vector store providers (Supabase, Pinecone, Weaviate)
without affecting upper business layer retrieval components.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from app.services.vectorstore.models import VectorRecord, CandidateChunk, SearchMode, VectorStoreStatistics


class VectorStoreProvider(ABC):
    """Abstract Base Class specifying the operations for vector storage providers."""

    @abstractmethod
    def initialize(self) -> None:
        """Initializes database connections, tables, and custom stored procedures."""
        pass

    @abstractmethod
    def close(self) -> None:
        """Safely closes connections or release resources."""
        pass

    @abstractmethod
    def upsert_embeddings(self, records: List[VectorRecord]) -> None:
        """Inserts or updates vector records in the database.

        Args:
            records: List of VectorRecord containing text, vector, and metadata.

        Raises:
            VectorInsertError: If the database write operation fails.
        """
        pass

    @abstractmethod
    def delete_document(self, document_id: str) -> None:
        """Deletes all vector chunks belonging to the specified document.

        Args:
            document_id: The document identifier.

        Raises:
            VectorStoreError: If deletion fails.
        """
        pass

    @abstractmethod
    def delete_chunks(self, chunk_uuids: List[str]) -> None:
        """Deletes specific vector chunks by their UUIDs.

        Args:
            chunk_uuids: List of unique chunk UUID strings.

        Raises:
            VectorStoreError: If deletion fails.
        """
        pass

    @abstractmethod
    def similarity_search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None,
        search_mode: SearchMode = SearchMode.VECTOR_ONLY,
    ) -> List[CandidateChunk]:
        """Performs nearest-neighbor similarity search on stored vectors.

        Args:
            query_embedding: Float vector list representing the query.
            top_k: Maximum number of candidate matches to return.
            filters: Optional dictionary containing metadata column matching rules.
            search_mode: Mode of retrieval (supports VECTOR_ONLY).

        Returns:
            List of CandidateChunk containing similarity score and matching record.

        Raises:
            VectorSearchError: If database search fails.
        """
        pass

    @abstractmethod
    def count(self) -> int:
        """Returns the total number of vector records currently stored."""
        pass

    @abstractmethod
    def get_statistics(self) -> VectorStoreStatistics:
        """Queries and returns statistics of the active vector database index."""
        pass

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Returns the name of the database provider (e.g. 'supabase-pgvector')."""
        pass
