"""Pydantic data models for the Vector Store Layer of ConstructionLens.

Defines schemas for vector storage records, search modes, candidate outputs, 
and stats tracking.
"""

from datetime import datetime
from enum import Enum
from typing import Dict, Any, List
from pydantic import BaseModel, Field


class SearchMode(str, Enum):
    """Retrieval execution strategy selection."""

    VECTOR_ONLY = "VECTOR_ONLY"
    KEYWORD_ONLY = "KEYWORD_ONLY"
    HYBRID = "HYBRID"


class VectorRecord(BaseModel):
    """Represents a vector embedding and its metadata ready for DB persistence.

    NOTE: Storing the raw 'text' string directly in this record is an MVP optimization.
    In a scale production architecture, this record would link back to a normalized,
    centralized document storage collection instead of duplicating the chunk text in the vector table.
    """

    chunk_uuid: str = Field(..., description="Unique identifier for the specific chunk embedding.")
    document_id: str = Field(..., description="Sourcing document ID identifier.")
    embedding: List[float] = Field(..., description="Float vector values representing the chunk text.")
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Associated layout context, pages, sections, and provider info.",
    )
    text: str = Field(..., description="Original clean chunk text segment.")
    embedding_model: str = Field(..., description="Model identifier used to encode the vector.")
    embedding_dimension: int = Field(..., description="Vector length dimensionality.")
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="UTC timestamp of the record insertion.",
    )


class CandidateChunk(BaseModel):
    """Pairs a vector search match record with its calculated similarity/distance score."""

    score: float = Field(..., description="Cosine similarity score (higher is more relevant).")
    vector_record: VectorRecord = Field(..., description="The matched database record details.")


class VectorStoreStatistics(BaseModel):
    """Performance statistics tracking output for the Vector Store database."""

    total_vectors: int = Field(..., description="Total count of individual vectors stored.")
    total_documents: int = Field(..., description="Total count of unique documents stored.")
    average_dimension: float = Field(..., description="Average vector dimension length.")
    provider_name: str = Field(..., description="Name of the active vector database provider.")
