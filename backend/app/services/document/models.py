"""Pydantic Data Models for the Document Processing Layer.

Defines the structure of documents, chunks, and metadata flowing through
the ingestion and processing pipeline.
"""

from typing import Dict, Any, Optional
from pydantic import BaseModel, Field


class DocumentProcessingConfig(BaseModel):
    """Centralized configuration for the document processing and chunking pipeline."""

    chunk_size: int = Field(
        default=500,
        description="Target maximum number of tokens per text chunk.",
        gt=0,
    )
    chunk_overlap: int = Field(
        default=50,
        description="Target token overlap between consecutive chunks.",
        ge=0,
    )
    min_chunk_size: int = Field(
        default=50,
        description="Minimum token threshold below which a chunk is discarded (unless it is the only chunk).",
        ge=0,
    )
    preserve_headings: bool = Field(
        default=True,
        description="If True, chunking will try to preserve structural headers intact.",
    )
    preserve_tables: bool = Field(
        default=True,
        description="If True, chunking will avoid splitting markdown or layout tables.",
    )


class RawDocument(BaseModel):
    """Represents a document in its raw parsed form prior to cleaning and chunking."""

    content: str = Field(..., description="Raw extracted text content of the document.")
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Arbitrary parsed document metadata (e.g. file source, original headers).",
    )


class CleanDocument(BaseModel):
    """Represents a document after text sanitization and normalization."""

    content: str = Field(..., description="Cleaned and normalized text content.")
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Source document metadata.",
    )


class ChunkMetadata(BaseModel):
    """Granular metadata associated with a specific chunk.
    
    Used to trace chunks back to their source document locations (citations).
    """

    document_id: str = Field(..., description="Unique identifier of the document.")
    chunk_index: int = Field(..., description="Zero-based sequence index of the chunk.")
    page_number: Optional[int] = Field(
        default=None,
        description="Page number in the original document, if identifiable.",
    )
    section_title: Optional[str] = Field(
        default=None,
        description="Title of the section or heading this chunk belongs to.",
    )
    character_start: int = Field(
        ...,
        description="Zero-based character offset of the chunk start in the clean text.",
    )
    character_end: int = Field(
        ...,
        description="Zero-based character offset of the chunk end in the clean text.",
    )
    token_count: int = Field(..., description="Calculated number of tokens in the chunk.")
    source_document: str = Field(
        ...,
        description="Name or file path of the source document.",
    )
    is_toc: bool = Field(
        default=False,
        description="True if chunk originates from Table of Contents or document outline index.",
    )
    document_type: Optional[str] = Field(
        default=None,
        description="Type of document (e.g., Specification, Submittal, Schedule).",
    )
    discipline: Optional[str] = Field(
        default=None,
        description="Engineering discipline (e.g., Electrical, Mechanical, Project Controls).",
    )
    equipment_type: Optional[str] = Field(
        default=None,
        description="Primary equipment type referenced in chunk (e.g., UPS, Chiller).",
    )
    specification_category: Optional[str] = Field(
        default=None,
        description="Specification category (e.g., Power Architecture, Cooling Philosophy).",
    )


class DocumentChunk(BaseModel):
    """A clean block of text paired with rich location metadata."""

    content: str = Field(..., description="Text segment content.")
    metadata: ChunkMetadata = Field(..., description="Location and sourcing metadata.")
