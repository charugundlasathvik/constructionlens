"""Pydantic models for the Embedding Layer of ConstructionLens.

Defines schemas for configurations, inputs, records, and performance metrics.
"""

from datetime import datetime
from typing import Dict, Any, List
from pydantic import BaseModel, Field


class EmbeddingConfig(BaseModel):
    """Centralized configuration settings for the embedding pipeline."""

    batch_size: int = Field(
        default=32,
        description="Number of text fragments embedded simultaneously.",
        gt=0,
    )
    normalize_embeddings: bool = Field(
        default=True,
        description="Whether to scale vectors to unit length (L2 normalized) for cosine similarity.",
    )
    device: str = Field(
        default="auto",
        description="Hardware placement target ('cpu', 'cuda', 'mps', or 'auto').",
    )
    show_progress: bool = Field(
        default=False,
        description="If True, shows progress bar during encoding.",
    )


class EmbeddingInput(BaseModel):
    """Generic text container to be processed by the EmbeddingService.
    
    Decoupled from specific document chunk structures to allow embedding queries,
    RFIs, meetings, and other text structures.
    """

    id: str = Field(..., description="Unique identifier for the input fragment.")
    text: str = Field(..., description="The text content to be embedded.")
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Associated layout, sourcing, or context metadata.",
    )


class EmbeddingRecord(BaseModel):
    """Data record representing a generated vector embedding paired with its text and metadata."""

    chunk_uuid: str = Field(
        ...,
        description="Unique identifier generated for this specific embedding record.",
    )
    document_id: str = Field(
        ...,
        description="Sourcing document ID (or generic owner identifier).",
    )
    embedding: List[float] = Field(
        ...,
        description="The generated float vector values representing the text.",
    )
    metadata: Dict[str, Any] = Field(
        ...,
        description="Metadata payload containing pagination, sections, provider_name, normalized, embedding_version, and model_revision.",
    )
    text: str = Field(..., description="The original clean text segment.")
    embedding_model: str = Field(..., description="Name of the model used to encode.")
    embedding_dimension: int = Field(
        ...,
        description="Length of the generated embedding vector.",
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="UTC timestamp of the record creation.",
    )


class EmbeddingStatistics(BaseModel):
    """Performance statistics tracking output for a batch embedding run."""

    total_chunks: int = Field(..., description="Total count of text items embedded.")
    embedding_dimension: int = Field(
        ...,
        description="Length of the generated embedding vector.",
    )
    model_name: str = Field(..., description="Name of the model used to encode.")
    generation_time: float = Field(
        ...,
        description="Duration of vector generation run in seconds.",
    )
