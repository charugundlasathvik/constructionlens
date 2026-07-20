"""Vector Store Orchestrator Service.

Defines the coordinator invoking database actions on concrete VectorStoreProviders.
Exposes batch vector insertions, deletions, nearest-neighbor searches, and stats compilation.
"""

import time
from typing import List, Dict, Any, Optional

from app.core.logging import logger
from app.services.vectorstore.models import VectorRecord, CandidateChunk, SearchMode, VectorStoreStatistics
from app.services.vectorstore.providers.base import VectorStoreProvider


class VectorStoreService:
    """Orchestrator invoking vector index operations on providers."""

    def __init__(self, provider: VectorStoreProvider):
        """Initializes service.

        Args:
            provider: Concrete implementation of VectorStoreProvider (e.g. SupabasePgVectorProvider).
        """
        self.provider = provider

    def initialize(self) -> None:
        """Initializes the database connections and structures on the provider."""
        logger.info("Initializing VectorStoreService backend.")
        self.provider.initialize()

    def close(self) -> None:
        """Closes provider database connections."""
        logger.info("Closing VectorStoreService connections.")
        self.provider.close()

    def store_embeddings(self, record: VectorRecord) -> None:
        """Upserts a single vector record in the database.

        Args:
            record: VectorRecord metadata and floats context.
        """
        logger.info(f"Storing single vector record: {record.chunk_uuid}")
        self.provider.upsert_embeddings([record])

    def store_batch(self, records: List[VectorRecord]) -> None:
        """Upserts a batch of vector records in the database.

        Args:
            records: Collection of VectorRecords.
        """
        logger.info(f"Storing batch of {len(records)} vector records.")
        self.provider.upsert_embeddings(records)

    def delete_document(self, document_id: str) -> None:
        """Deletes all vector chunks matching the document ID.

        Args:
            document_id: The document identifier.
        """
        logger.info(f"Triggering deletion of document: {document_id}")
        self.provider.delete_document(document_id)

    def delete_chunks(self, chunk_uuids: List[str]) -> None:
        """Deletes specific vector chunks.

        Args:
            chunk_uuids: List of unique chunk IDs.
        """
        logger.info(f"Triggering deletion of {len(chunk_uuids)} vector chunks.")
        self.provider.delete_chunks(chunk_uuids)

    def similarity_search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None,
        search_mode: SearchMode = SearchMode.VECTOR_ONLY,
    ) -> List[CandidateChunk]:
        """Executes similarity searches and logs metrics.

        Args:
            query_embedding: Query float vector list.
            top_k: Match count limit.
            filters: Metadata matching criteria dict.
            search_mode: Mode of retrieval.

        Returns:
            List of CandidateChunks.
        """
        start_time = time.perf_counter()
        
        results = self.provider.similarity_search(
            query_embedding=query_embedding,
            top_k=top_k,
            filters=filters,
            search_mode=search_mode,
        )
        
        latency = time.perf_counter() - start_time
        logger.info(
            f"Similarity search complete. Matches returned: {len(results)}. "
            f"Orchestration Latency: {latency:.4f} seconds."
        )
        return results

    def statistics(self) -> VectorStoreStatistics:
        """Queries and returns statistics of the active vector database index."""
        logger.info("Querying vector store index statistics.")
        return self.provider.get_statistics()
