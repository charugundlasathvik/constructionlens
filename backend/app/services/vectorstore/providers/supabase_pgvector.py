"""Supabase pgvector Vector Store Provider.

Implements VectorStoreProvider wrapping the singleton Supabase client.
Communicates via table operations and RPC stored procedures to run L2 similarity checks.
"""

from datetime import datetime
from typing import List, Dict, Any, Optional
import time

from app.db.supabase import supabase
from app.core.logging import logger
from app.core.exceptions import VectorInsertError, VectorSearchError, VectorStoreError
from app.services.vectorstore.providers.base import VectorStoreProvider
from app.services.vectorstore.models import VectorRecord, CandidateChunk, SearchMode, VectorStoreStatistics


class SupabasePgVectorProvider(VectorStoreProvider):
    """Supabase connection provider utilizing pgvector extensions in PostgreSQL."""

    def __init__(self):
        """Initializes provider with the global Supabase client singleton."""
        self.client = supabase
        self.table_name = "chunks"

    def initialize(self) -> None:
        if self.client is None:
            raise VectorStoreError("Supabase connection client is uninitialized or missing.")
        logger.info("Initializing Supabase pgvector provider connection checks.")
        # Perform check
        self.health_check()

    def close(self) -> None:
        logger.info("Closing Supabase pgvector provider resources.")

    def upsert_embeddings(self, records: List[VectorRecord]) -> None:
        if not records:
            return

        db_start = time.perf_counter()
        logger.info(f"Upserting batch of {len(records)} vector records to table '{self.table_name}'.")

        data = []
        for r in records:
            data.append({
                "id": r.chunk_uuid,
                "document_id": r.document_id,
                "embedding": r.embedding,
                "metadata": r.metadata,
                "text": r.text,
                "embedding_model": r.embedding_model,
                "embedding_dimension": r.embedding_dimension,
                "created_at": r.created_at.isoformat(),
            })

        try:
            self.client.table(self.table_name).upsert(data).execute()
            db_latency = time.perf_counter() - db_start
            logger.info(f"Database upsert complete in {db_latency:.4f} seconds.")
        except Exception as e:
            logger.error(f"Database write transaction failed: {e}")
            raise VectorInsertError(
                message="Failed to write vector records to Supabase pgvector store.",
                details={"original_error": str(e)},
            ) from e

    def delete_document(self, document_id: str) -> None:
        if not document_id:
            return

        logger.info(f"Deleting vector records associated with document: {document_id}")
        db_start = time.perf_counter()

        try:
            self.client.table(self.table_name).delete().eq("document_id", document_id).execute()
            db_latency = time.perf_counter() - db_start
            logger.info(f"Document delete execution completed in {db_latency:.4f} seconds.")
        except Exception as e:
            logger.error(f"Document delete execution failed: {e}")
            raise VectorStoreError(
                message=f"Failed to delete document records for ID '{document_id}'.",
                details={"original_error": str(e)},
            ) from e

    def delete_chunks(self, chunk_uuids: List[str]) -> None:
        if not chunk_uuids:
            return

        logger.info(f"Deleting {len(chunk_uuids)} specific vector chunks.")
        db_start = time.perf_counter()

        try:
            self.client.table(self.table_name).delete().in_("id", chunk_uuids).execute()
            db_latency = time.perf_counter() - db_start
            logger.info(f"Chunks delete execution completed in {db_latency:.4f} seconds.")
        except Exception as e:
            logger.error(f"Chunks delete execution failed: {e}")
            raise VectorStoreError(
                message="Failed to delete specific chunk records.",
                details={"original_error": str(e)},
            ) from e

    def similarity_search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None,
        search_mode: SearchMode = SearchMode.VECTOR_ONLY,
    ) -> List[CandidateChunk]:
        """Runs L2 nearest-neighbor search invoking the stored database procedure."""
        if not query_embedding:
            return []

        logger.info(f"Executing similarity search (top_k: {top_k}, mode: {search_mode}).")
        db_start = time.perf_counter()

        params = {
            "query_embedding": query_embedding,
            "match_count": top_k,
            "filter_metadata": filters or {},
        }

        try:
            response = self.client.rpc("match_chunks", params).execute()
            db_latency = time.perf_counter() - db_start
            
            logger.info(f"Database query complete. Similarity search latency: {db_latency:.4f} seconds.")
            
            candidates = []
            for row in response.data:
                record = VectorRecord(
                    chunk_uuid=row["id"],
                    document_id=row["document_id"],
                    embedding=row.get("embedding") or [],
                    metadata=row["metadata"],
                    text=row["text"],
                    embedding_model=row["embedding_model"],
                    embedding_dimension=row["embedding_dimension"],
                    created_at=datetime.fromisoformat(row["created_at"].replace("Z", "+00:00")),
                )
                candidates.append(
                    CandidateChunk(score=row["similarity"], vector_record=record)
                )
                
            return candidates

        except Exception as e:
            logger.error(f"Database search execution failed: {e}")
            raise VectorSearchError(
                message="Vector similarity search failed inside database provider.",
                details={"original_error": str(e)},
            ) from e

    def count(self) -> int:
        try:
            response = self.client.table(self.table_name).select("id", count="exact").limit(1).execute()
            return response.count or 0
        except Exception as e:
            logger.error(f"Failed to fetch table records count: {e}")
            raise VectorStoreError(
                message="Could not count vector database table records.",
                details={"original_error": str(e)},
            ) from e

    def get_statistics(self) -> VectorStoreStatistics:
        logger.info("Compiling vector store index statistics.")
        try:
            total_vectors = self.count()
            
            # Fetch unique document IDs
            response = self.client.table(self.table_name).select("document_id").execute()
            unique_docs = len(set(row["document_id"] for row in response.data))
            
            # Fetch dimension length sample
            response_dim = self.client.table(self.table_name).select("embedding_dimension").limit(1).execute()
            avg_dim = 0.0
            if response_dim.data:
                avg_dim = float(response_dim.data[0]["embedding_dimension"])
                
            return VectorStoreStatistics(
                total_vectors=total_vectors,
                total_documents=unique_docs,
                average_dimension=avg_dim,
                provider_name=self.provider_name,
            )
        except Exception as e:
            logger.error(f"Failed to compile database statistics: {e}")
            raise VectorStoreError(
                message="Could not load vector store statistics.",
                details={"original_error": str(e)},
            ) from e

    def health_check(self) -> bool:
        try:
            self.client.table(self.table_name).select("id").limit(1).execute()
            return True
        except Exception as e:
            logger.warning(f"Health check for Supabase pgvector failed: {e}")
            return False

    @property
    def provider_name(self) -> str:
        return "supabase-pgvector"
