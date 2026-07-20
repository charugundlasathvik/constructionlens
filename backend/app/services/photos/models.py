"""Data models and enums for Site Photo Management Module.

Supports role-based site photo metadata, file storage attributes, and future
AI vision model extensibility.
"""

from enum import Enum
from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class PhotoCategory(str, Enum):
    """Supported site photo classification categories."""
    PROGRESS = "Progress"
    ELECTRICAL = "Electrical"
    MECHANICAL = "Mechanical"
    CIVIL = "Civil"
    QA_QC = "QA/QC"
    COMMISSIONING = "Commissioning"
    SAFETY = "Safety"
    GENERAL = "General"


class UserRole(str, Enum):
    """System administration roles with defined photo permission bounds."""
    PROJECT_DIRECTOR = "PROJECT DIRECTOR"
    PROJECT_MANAGER = "PROJECT MANAGER"
    PLANNING_ENGINEER = "PLANNING ENGINEER"
    QA_QC_ENGINEER = "QA/QC ENGINEER"
    COMMISSIONING_ENGINEER = "COMMISSIONING ENGINEER"


class SitePhoto(BaseModel):
    """Core domain model representing a construction site photograph record."""
    photo_id: str = Field(description="Unique identifier (UUID) for the photo.")
    project_id: str = Field(default="PRJ-HOU-2026", description="Associated EPC Project ID.")
    uploaded_by: str = Field(description="Full name or user ID of uploader.")
    user_role: str = Field(description="Role of uploader at time of submission.")
    upload_timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), description="ISO timestamp of upload.")
    caption: str = Field(description="User descriptive caption for the photo.")
    category: str = Field(description="Photo category classification.")
    location: str = Field(description="Specific site location or grid coordinate.")
    equipment_name: Optional[str] = Field(default=None, description="Associated equipment tag or name.")
    discipline: Optional[str] = Field(default=None, description="Engineering discipline (Electrical, Mechanical, Civil, etc.).")
    tags: List[str] = Field(default_factory=list, description="Keywords or milestone tags.")
    file_name: str = Field(description="Original or generated file name.")
    storage_path: str = Field(description="Relative disk storage path.")
    file_size: int = Field(description="File size in bytes.")
    file_size_formatted: Optional[str] = Field(default="1.2 MB", description="Human readable file size.")
    mime_type: str = Field(description="MIME content type (e.g. image/jpeg).")
    file_url: str = Field(description="Public or API accessible HTTP URL for image binary.")
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    
    # Role-Specific Remarks
    qa_remarks: Optional[str] = Field(default=None, description="QA/QC inspection remarks.")
    inspection_status: Optional[str] = Field(default=None, description="Quality status (e.g., Passed, Pending, NCR).")
    commissioning_notes: Optional[str] = Field(default=None, description="Commissioning & SAT/FAT test notes.")

    # Future AI Compatibility Extension Layer
    ai_description: Optional[str] = Field(default=None, description="Future AI generated detailed image narrative.")
    detected_equipment: Optional[List[str]] = Field(default=None, description="Future AI computer vision detected equipment tags.")
    detected_defects: Optional[List[Dict[str, Any]]] = Field(default=None, description="Future AI detected quality or structural defects.")
    progress_percentage: Optional[float] = Field(default=None, description="Future AI estimated visual progress percentage.")
    safety_violations: Optional[List[str]] = Field(default=None, description="Future AI detected EHS safety non-compliances.")
    ocr_text: Optional[str] = Field(default=None, description="Future AI OCR extracted nameplate or document text.")
    image_embeddings: Optional[List[float]] = Field(default=None, description="Future 512-dim visual CLIP vector embedding.")
