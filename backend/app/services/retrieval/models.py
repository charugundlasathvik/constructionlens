"""Pydantic data models for the Retrieval Layer of ConstructionLens.

Defines schemas for query input payloads, candidate retrieval mappings, 
context selectors, and configs.
"""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

from app.services.vectorstore.models import SearchMode


class RetrievalConfig(BaseModel):
    """Configuration settings for retrieval filtering, ranking, and budget allocation."""

    default_top_k: int = Field(
        default=5,
        description="Default number of vectors to fetch from database search.",
        gt=0,
    )
    max_context_tokens: int = Field(
        default=1500,
        description="Target maximum token budget allocated for LLM context injection.",
        gt=0,
    )
    minimum_similarity: float = Field(
        default=0.5,
        description="Similarity score threshold below which candidate chunks are ignored.",
        ge=0.0,
        le=1.0,
    )
    enable_deduplication: bool = Field(
        default=True,
        description="If True, filters out near-duplicate chunks.",
    )
    enable_reranking: bool = Field(
        default=True,
        description="If True, executes reranking pipeline steps.",
    )


class QueryInput(BaseModel):
    """Encapsulates request fields for a user search or copilot query."""

    query: str = Field(..., description="The query string to search.")
    top_k: Optional[int] = Field(
        default=None,
        description="Optional override match count limit.",
    )
    filters: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Optional metadata matching filters (e.g. document_id).",
    )
    search_mode: SearchMode = Field(
        default=SearchMode.VECTOR_ONLY,
        description="Retrieval search mode strategy.",
    )


class RetrievalCandidate(BaseModel):
    """Represents a retrieved chunk candidates containing scores and layout context."""

    chunk_uuid: str = Field(..., description="Unique chunk UUID.")
    score: float = Field(..., description="Similarity rank score.")
    document_id: str = Field(..., description="Document source ID.")
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Pagination details, headers, and model metadata.",
    )
    text: str = Field(..., description="Original clean chunk text.")


class RetrievalContext(BaseModel):
    """Final output payload containing structured citation-ready chunks and joined text."""

    query: str = Field(..., description="Original normalized user query.")
    selected_chunks: List[RetrievalCandidate] = Field(
        ...,
        description="The ordered collection of chunks fitting in the context window.",
    )
    total_candidates: int = Field(
        ...,
        description="Count of valid candidates identified prior to token pruning.",
    )
    final_context: str = Field(
        ...,
        description="Concatenated string format context ready for prompt templates.",
    )
    estimated_tokens: int = Field(
        ...,
        description="Estimated token count of final_context.",
    )
