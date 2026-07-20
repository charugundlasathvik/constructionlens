"""Data models for the Prompt Composer Layer of ConstructionLens.

Defines schemas for message lists, expected response formats, and prompt packages.
"""

from enum import Enum
from typing import Dict, Any, List
from pydantic import BaseModel, Field


class ExpectedResponseFormat(str, Enum):
    """Specifies the target layout constraints of the LLM completion response."""

    TEXT = "TEXT"
    JSON = "JSON"
    MARKDOWN = "MARKDOWN"
    TABLE = "TABLE"


class PromptType(str, Enum):
    """Delineates distinct prompt composition tasks."""

    KNOWLEDGE = "KNOWLEDGE"
    COMPLIANCE = "COMPLIANCE"


class PromptMessage(BaseModel):
    """Represents a single structured message in a multi-turn chat sequence."""

    role: str = Field(..., description="Role of the message author (system, user, assistant).")
    content: str = Field(..., description="Raw text context of the message.")
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Associated diagnostic or layout offsets.",
    )


class PromptPackage(BaseModel):
    """Complete prompt payload ready for dispatch to LLM completion APIs."""

    messages: List[PromptMessage] = Field(
        ...,
        description="List of ordered PromptMessage inputs (e.g., system followed by user).",
    )
    response_format: ExpectedResponseFormat = Field(
        default=ExpectedResponseFormat.TEXT,
        description="Target structure expected from the LLM outputs.",
    )
    prompt_version: str = Field(
        default="1.0.0",
        description="SemVer tracking for prompts audit control.",
    )
    estimated_tokens: int = Field(
        ...,
        description="Combined token estimate calculated by the TokenBudgetManager.",
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Preserved citation records or project variables.",
    )
