"""Pydantic validation schemas for Site Photo REST APIs."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from app.services.photos.models import SitePhoto


class PhotoUpdatePayload(BaseModel):
    """Payload for updating photo metadata."""
    caption: Optional[str] = None
    category: Optional[str] = None
    location: Optional[str] = None
    equipment_name: Optional[str] = None
    discipline: Optional[str] = None
    tags: Optional[List[str]] = None
    qa_remarks: Optional[str] = None
    inspection_status: Optional[str] = None
    commissioning_notes: Optional[str] = None


class PhotoListResponse(BaseModel):
    """Paginated or filtered response for photo listings."""
    total: int
    photos: List[SitePhoto]


class PhotoActivityLogItem(BaseModel):
    """Activity log item for photo uploads and metadata modifications."""
    id: str
    action: str
    photo_id: str
    user_name: str
    user_role: str
    timestamp: str
    details: str


class PhotoDashboardStats(BaseModel):
    """Summary dashboard statistics for Site Photo Management Module."""
    total_photos: int
    recent_uploads_count: int
    photos_by_category: Dict[str, int]
    photos_by_role: Dict[str, int]
    latest_uploads: List[SitePhoto]
    activity_logs: List[PhotoActivityLogItem]
