"""REST API routes for Site Photo Management Module."""

import json
import os
from typing import List, Optional
from fastapi import APIRouter, Depends, UploadFile, File, Form, Header, HTTPException
from fastapi.responses import FileResponse

from app.services.photos.models import SitePhoto, PhotoCategory, UserRole
from app.services.photos.schemas import PhotoListResponse, PhotoDashboardStats, PhotoUpdatePayload
from app.services.photos.service import PhotoManagementService
from app.dependencies import get_photo_service

router = APIRouter(prefix="/photos", tags=["Site Photos"])


@router.post("/upload", response_model=SitePhoto, summary="Upload site photo with metadata")
async def upload_photo(
    file: UploadFile = File(...),
    caption: str = Form(...),
    category: str = Form("General"),
    location: str = Form("Site Wide"),
    uploaded_by: str = Form("Administrator"),
    user_role: str = Form("PROJECT DIRECTOR"),
    project_id: str = Form("PRJ-HOU-2026"),
    equipment_name: Optional[str] = Form(None),
    discipline: Optional[str] = Form(None),
    tags: Optional[str] = Form(None),  # Comma-separated or JSON list
    x_user_name: Optional[str] = Header(None, alias="X-User-Name"),
    x_user_role: Optional[str] = Header(None, alias="X-User-Role"),
    service: PhotoManagementService = Depends(get_photo_service),
):
    """Uploads a construction site photo (JPG, JPEG, PNG, WEBP, max 10MB) and stores metadata."""
    effective_name = x_user_name or uploaded_by
    effective_role = x_user_role or user_role

    # Parse tags string into list
    tag_list = []
    if tags:
        try:
            if tags.startswith("["):
                tag_list = json.loads(tags)
            else:
                tag_list = [t.strip() for t in tags.split(",") if t.strip()]
        except Exception:
            tag_list = [t.strip() for t in tags.split(",") if t.strip()]

    content = await file.read()

    return service.upload_photo(
        file=file,
        content=content,
        uploaded_by=effective_name,
        user_role=effective_role,
        caption=caption,
        category=category,
        location=location,
        project_id=project_id,
        equipment_name=equipment_name,
        discipline=discipline,
        tags=tag_list,
    )


@router.get("", response_model=PhotoListResponse, summary="List and filter site photos")
def list_photos(
    category: Optional[str] = None,
    project_id: Optional[str] = None,
    uploaded_by: Optional[str] = None,
    user_role: Optional[str] = None,
    location: Optional[str] = None,
    tag: Optional[str] = None,
    search: Optional[str] = None,
    service: PhotoManagementService = Depends(get_photo_service),
):
    """Retrieves list of site photos matching multi-parameter filters."""
    photos = service.list_photos(
        category=category,
        project_id=project_id,
        uploaded_by=uploaded_by,
        user_role=user_role,
        location=location,
        tag=tag,
        search=search,
    )
    return PhotoListResponse(total=len(photos), photos=photos)


@router.get("/dashboard/stats", response_model=PhotoDashboardStats, summary="Get photo statistics and activity logs")
def get_dashboard_stats(
    service: PhotoManagementService = Depends(get_photo_service),
):
    """Returns total photos count, category/role breakdowns, latest uploads, and activity logs."""
    return service.get_dashboard_stats()


@router.get("/file/{file_name}", summary="Serve binary image file")
def serve_photo_file(
    file_name: str,
):
    """Serves site photo binary file directly from disk storage for UI image tags."""
    file_path = os.path.join("data", "site_photos", file_name)
    if not os.path.exists(file_path):
        # Fallback to placeholder image if not found
        file_path = os.path.join("data", "seed_documents", "sample_drawing.png")
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Photo file not found.")

    ext = os.path.splitext(file_name)[1].lower()
    media_type = "image/jpeg"
    if ext == ".png":
        media_type = "image/png"
    elif ext == ".webp":
        media_type = "image/webp"

    return FileResponse(path=file_path, media_type=media_type)


@router.get("/{photo_id}", response_model=SitePhoto, summary="Get single photo details")
def get_photo(
    photo_id: str,
    service: PhotoManagementService = Depends(get_photo_service),
):
    """Retrieves full metadata for a specific photo ID."""
    return service.get_photo_by_id(photo_id)


@router.patch("/{photo_id}", response_model=SitePhoto, summary="Update photo metadata")
def update_photo(
    photo_id: str,
    payload: PhotoUpdatePayload,
    x_user_name: Optional[str] = Header("Administrator", alias="X-User-Name"),
    x_user_role: Optional[str] = Header("PROJECT DIRECTOR", alias="X-User-Role"),
    service: PhotoManagementService = Depends(get_photo_service),
):
    """Updates caption, category, location, or role-specific remarks (QA remarks, commissioning notes)."""
    return service.update_photo(
        photo_id=photo_id,
        payload=payload,
        modifier_name=x_user_name or "Administrator",
        modifier_role=x_user_role or "PROJECT DIRECTOR",
    )


@router.delete("/{photo_id}", summary="Delete site photo")
def delete_photo(
    photo_id: str,
    x_user_name: Optional[str] = Header("Administrator", alias="X-User-Name"),
    x_user_role: Optional[str] = Header("PROJECT DIRECTOR", alias="X-User-Role"),
    service: PhotoManagementService = Depends(get_photo_service),
):
    """Deletes site photo and file binary with role authorization enforcement."""
    return service.delete_photo(
        photo_id=photo_id,
        deleter_name=x_user_name or "Administrator",
        deleter_role=x_user_role or "PROJECT DIRECTOR",
    )
