"""In-Memory Vector Store Provider for ConstructionLens.

Provides a fast, zero-dependency local vector registry for testing
retrieval and ingestion pipelines before persistent database coupling.
"""

import time
from datetime import datetime
from typing import List, Dict, Any, Optional
import numpy as np

from app.services.vectorstore.providers.base import VectorStoreProvider
from app.services.vectorstore.models import VectorRecord, CandidateChunk, SearchMode, VectorStoreStatistics


class InMemoryVectorStoreProvider(VectorStoreProvider):
    """Concrete in-memory provider storing vectors and chunk metadata."""

    def __init__(self):
        # Maps chunk_uuid to VectorRecord
        self.records: Dict[str, VectorRecord] = {}

    def initialize(self) -> None:
        pass

    def close(self) -> None:
        pass

    def upsert_embeddings(self, records: List[VectorRecord]) -> None:
        for record in records:
            self.records[str(record.chunk_uuid)] = record

    def delete_document(self, document_id: str) -> None:
        to_delete = [
            uuid for uuid, rec in self.records.items()
            if str(rec.document_id) == str(document_id)
        ]
        for uuid in to_delete:
            self.records.pop(uuid, None)

    def delete_chunks(self, chunk_uuids: List[str]) -> None:
        for uuid in chunk_uuids:
            self.records.pop(str(uuid), None)

    def similarity_search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None,
        search_mode: SearchMode = SearchMode.VECTOR_ONLY,
    ) -> List[CandidateChunk]:
        candidates = []
        q_vec = np.array(query_embedding)
        
        q_norm = np.linalg.norm(q_vec)
        if q_norm > 0:
            q_vec = q_vec / q_norm
            
        for rec in self.records.values():
            if filters:
                match = True
                for k, v in filters.items():
                    if k == "project_id":
                        continue
                    metadata = rec.metadata or {}
                    val = metadata.get(k) or getattr(rec, k, None)
                    if str(val) != str(v):
                        match = False
                        break
                if not match:
                    continue
            
            r_vec = np.array(rec.embedding)
            r_norm = np.linalg.norm(r_vec)
            if r_norm > 0:
                r_vec = r_vec / r_norm
            
            similarity = float(np.dot(q_vec, r_vec))
            
            candidates.append(
                CandidateChunk(
                    score=similarity,
                    vector_record=rec
                )
            )
            
        candidates.sort(key=lambda x: x.score, reverse=True)
        return candidates[:top_k]

    def count(self) -> int:
        return len(self.records)

    def get_statistics(self) -> VectorStoreStatistics:
        unique_docs = len({rec.document_id for rec in self.records.values()})
        return VectorStoreStatistics(
            total_vectors=len(self.records),
            total_documents=unique_docs,
            average_dimension=384.0,
            provider_name="in-memory"
        )

    @property
    def provider_name(self) -> str:
        return "in-memory"
