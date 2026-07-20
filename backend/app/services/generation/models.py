"""Pydantic data models for the Generation Layer of ConstructionLens.

Defines schemas for completion results, token usage metadata, and statistics.
"""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class LLMResponse(BaseModel):
    """Encapsulates the final structured execution payload returned by LLM Providers."""

    answer: str = Field(..., description="The textual answer or structured content returned by the model.")
    citations: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Preserved citation mappings carried over from the input prompt package.",
    )
    usage: Dict[str, int] = Field(
        default_factory=dict,
        description="Tokens utilized during completion, e.g. prompt_tokens, completion_tokens.",
    )
    latency: float = Field(..., description="Execution latency duration in seconds.")
    model: str = Field(..., description="Name of the model that executed the completion.")
    finish_reason: str = Field(
        default="stop",
        description="Reason the completion was terminated (e.g. stop, length).",
    )
    raw_response: Dict[str, Any] = Field(
        default_factory=dict,
        description="Raw API dictionary output returned from the provider.",
    )


class GenerationStatistics(BaseModel):
    """Diagnostic usage statistics tracking performance across LLM completions."""

    latency: float = Field(..., description="Calculated API call latency in seconds.")
    prompt_tokens: int = Field(..., description="Input prompt tokens count.")
    completion_tokens: int = Field(..., description="Generated completion tokens count.")
    total_tokens: int = Field(..., description="Combined message sequence tokens count.")
