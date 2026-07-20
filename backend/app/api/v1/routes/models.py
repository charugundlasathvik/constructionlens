"""FastAPI request/response schemas for the API Layer.
"""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    """Result return schema for document uploads."""

    document_id: str = Field(..., description="Unique generated UUID of the document.")
    processing_status: str = Field(..., description="Ingestion pipeline state (e.g. completed).")
    metadata: Dict[str, Any] = Field(..., description="Extracted file and system metadata.")


class DocumentResponse(BaseModel):
    """Metadata containment schema representing an uploaded document."""

    document_id: str = Field(..., description="Document identifier.")
    metadata: Dict[str, Any] = Field(..., description="Extracted document metadata.")


class DashboardSummary(BaseModel):
    """Consolidated KPI indicators for project health dashboards."""

    total_documents: int = Field(..., description="Count of uploaded files.")
    total_chunks: int = Field(..., description="Total vector rows stored.")
    compliance_findings: int = Field(..., description="Total clauses audited by compliance agent.")
    high_risk_findings: int = Field(..., description="Count of critical or high-severity deviations.")
    recent_uploads: List[DocumentResponse] = Field(
        default_factory=list,
        description="Collection of recently ingested files metadata.",
    )
    knowledge_queries: int = Field(..., description="Estimated total queries executed by copilot.")
