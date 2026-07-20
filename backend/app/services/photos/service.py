"""Core domain business logic and role-based authorization for Site Photo Management Module."""

from typing import List, Optional, Dict, Any
from fastapi import UploadFile, HTTPException
from app.core.logging import logger
from app.services.photos.models import SitePhoto, UserRole, PhotoCategory
from app.services.photos.schemas import PhotoDashboardStats, PhotoUpdatePayload
from app.services.photos.repository import PhotoRepository
from app.services.photos.storage import PhotoStorageProvider


class PhotoManagementService:
    """Service layer enforcing role-based permissions, storage, and photo CRUD."""

    def __init__(
        self,
        repository: Optional[PhotoRepository] = None,
        storage_provider: Optional[PhotoStorageProvider] = None,
    ):
        self.repository = repository or PhotoRepository()
        self.storage_provider = storage_provider or PhotoStorageProvider()

    def check_role_permission(
        self,
        action: str,
        user_role: str,
        user_name: str,
        photo: Optional[SitePhoto] = None,
    ) -> None:
        """Enforces administrative role permission matrix for photos.

        Args:
            action: Action type ('upload', 'view', 'edit', 'delete').
            user_role: Role of the acting user.
            user_name: Name of the acting user.
            photo: Targeted SitePhoto record (if applicable).

        Raises:
            HTTPException: 403 Forbidden if user lacks required permission.
        """
        role = (user_role or "").upper().strip()

        # All 5 authenticated roles can View
        if action == "view":
            return

        # All 5 authenticated roles can Upload
        if action == "upload":
            return

        # Edit Permissions
        if action == "edit":
            # Project Director and Project Manager can edit any photo metadata
            if role in (UserRole.PROJECT_DIRECTOR.value, UserRole.PROJECT_MANAGER.value):
                return

            # Role-specific fields or owner updates allowed
            if role in (UserRole.PLANNING_ENGINEER.value, UserRole.QA_QC_ENGINEER.value, UserRole.COMMISSIONING_ENGINEER.value):
                return

        # Delete Permissions Enforcement
        if action == "delete":
            if role == UserRole.PROJECT_DIRECTOR.value:
                return  # Director can delete ANY photo

            if role == UserRole.PROJECT_MANAGER.value:
                return  # Manager can delete project photos

            if role == UserRole.PLANNING_ENGINEER.value:
                # Planning engineer cannot delete other users' photos
                if photo and photo.uploaded_by.lower() == user_name.lower():
                    return
                raise HTTPException(
                    status_code=403,
                    detail="Planning Engineers cannot delete photographs uploaded by other team members."
                )

            if role in (UserRole.QA_QC_ENGINEER.value, UserRole.COMMISSIONING_ENGINEER.value):
                raise HTTPException(
                    status_code=403,
                    detail=f"Role '{role}' is not authorized to delete project site photographs."
                )

    def upload_photo(
        self,
        file: UploadFile,
        content: bytes,
        uploaded_by: str,
        user_role: str,
        caption: str,
        category: str,
        location: str,
        project_id: str = "PRJ-HOU-2026",
        equipment_name: Optional[str] = None,
        discipline: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> SitePhoto:
        """Handles file validation, duplicate detection, disk saving, and record persistence.

        Args:
            file: UploadFile handle.
            content: Raw image file bytes.
            uploaded_by: Name of uploading user.
            user_role: Administrative role of user.
            caption: Descriptive caption.
            category: Category tag.
            location: Site location.
            project_id: Project identifier.
            equipment_name: Optional equipment tag.
            discipline: Optional discipline.
            tags: Optional tags list.

        Returns:
            Newly created SitePhoto model.
        """
        self.check_role_permission(action="upload", user_role=user_role, user_name=uploaded_by)

        # 1. Storage validation & saving
        filename, storage_path, file_hash = self.storage_provider.save_file(file, content)

        # 2. Check duplicate uploads
        duplicate = self.repository.is_duplicate(file_hash)
        if duplicate:
            logger.warning(f"Duplicate photo uploaded by '{uploaded_by}' (matches {duplicate.photo_id}).")

        # Format file size
        size_bytes = len(content)
        size_fmt = f"{size_bytes / (1024*1024):.1f} MB" if size_bytes >= 1024*1024 else f"{size_bytes / 1024:.0f} KB"

        # 3. Create photo record
        import uuid
        photo_id = f"photo-{uuid.uuid4()}"
        photo = SitePhoto(
            photo_id=photo_id,
            project_id=project_id,
            uploaded_by=uploaded_by,
            user_role=user_role,
            caption=caption,
            category=category,
            location=location,
            equipment_name=equipment_name,
            discipline=discipline or "General",
            tags=tags or [],
            file_name=filename,
            storage_path=storage_path,
            file_size=size_bytes,
            file_size_formatted=size_fmt,
            mime_type=file.content_type or "image/jpeg",
            file_url=f"/api/v1/photos/file/{filename}",
        )

        saved = self.repository.save_photo(photo, file_hash=file_hash)
        logger.info(f"Successfully processed and stored site photo '{photo_id}' for user '{uploaded_by}'.")
        return saved

    def list_photos(
        self,
        category: Optional[str] = None,
        project_id: Optional[str] = None,
        uploaded_by: Optional[str] = None,
        user_role: Optional[str] = None,
        location: Optional[str] = None,
        tag: Optional[str] = None,
        search: Optional[str] = None,
    ) -> List[SitePhoto]:
        """Lists site photos with multi-attribute filtering."""
        return self.repository.list_photos(
            category=category,
            project_id=project_id,
            uploaded_by=uploaded_by,
            user_role=user_role,
            location=location,
            tag=tag,
            search=search,
        )

    def get_photo_by_id(self, photo_id: str) -> SitePhoto:
        """Retrieves photo by photo_id or raises 404 Not Found."""
        photo = self.repository.get_by_id(photo_id)
        if not photo:
            raise HTTPException(status_code=404, detail=f"Site photo with ID '{photo_id}' not found.")
        return photo

    def update_photo(
        self,
        photo_id: str,
        payload: PhotoUpdatePayload,
        modifier_name: str,
        modifier_role: str,
    ) -> SitePhoto:
        """Updates photo metadata with role verification."""
        photo = self.get_photo_by_id(photo_id)
        self.check_role_permission(action="edit", user_role=modifier_role, user_name=modifier_name, photo=photo)

        updates = payload.dict(exclude_unset=True)
        updated_photo = self.repository.update_photo(
            photo_id=photo_id,
            updates=updates,
            modifier_name=modifier_name,
            modifier_role=modifier_role,
        )
        if not updated_photo:
            raise HTTPException(status_code=404, detail=f"Site photo '{photo_id}' not found.")
        return updated_photo

    def delete_photo(
        self,
        photo_id: str,
        deleter_name: str,
        deleter_role: str,
    ) -> Dict[str, Any]:
        """Deletes photo record and associated storage file with role verification."""
        photo = self.get_photo_by_id(photo_id)
        self.check_role_permission(action="delete", user_role=deleter_role, user_name=deleter_name, photo=photo)

        # Delete disk file
        self.storage_provider.delete_file(photo.storage_path)

        # Delete repository record
        success = self.repository.delete_photo(photo_id, deleter_name=deleter_name, deleter_role=deleter_role)
        if not success:
            raise HTTPException(status_code=404, detail=f"Site photo '{photo_id}' not found.")

        return {
            "status": "success",
            "message": f"Successfully deleted photo '{photo_id}'.",
            "deleted_photo_id": photo_id,
        }

    def get_dashboard_stats(self) -> PhotoDashboardStats:
        """Calculates dashboard metrics and activity feed."""
        return self.repository.get_dashboard_stats()
