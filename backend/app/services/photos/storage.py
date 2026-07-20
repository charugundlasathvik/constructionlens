"""Disk and file validation storage provider for Site Photo Management Module."""

import hashlib
import os
import uuid
from typing import Tuple
from fastapi import UploadFile, HTTPException
from app.core.logging import logger

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
ALLOWED_MIME_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/webp"}
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
STORAGE_DIR = os.path.join("data", "site_photos")


class PhotoStorageProvider:
    """Manages disk storage operations, MIME type validation, and file size limits."""

    def __init__(self, base_dir: str = STORAGE_DIR):
        self.base_dir = base_dir
        self._ensure_storage_dir()

    def _ensure_storage_dir(self) -> None:
        if not os.path.exists(self.base_dir):
            os.makedirs(self.base_dir, exist_ok=True)

    def validate_file(self, file: UploadFile, content: bytes) -> None:
        """Validates file MIME type, extension, and 10 MB maximum size limit.

        Args:
            file: FastAPI UploadFile handle.
            content: Raw binary file content.

        Raises:
            HTTPException: 400 Bad Request if validation fails.
        """
        # 1. Size Validation
        if len(content) > MAX_FILE_SIZE_BYTES:
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds 10 MB maximum limit. Received: {len(content) / (1024*1024):.2f} MB."
            )

        # 2. Extension & MIME Validation
        filename = file.filename or "photo.jpg"
        ext = os.path.splitext(filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file format '{ext}'. Supported formats: JPG, JPEG, PNG, WEBP."
            )

        mime = file.content_type or ""
        if mime and mime.lower() not in ALLOWED_MIME_TYPES and "image" not in mime.lower():
            raise HTTPException(
                status_code=400,
                detail=f"Invalid MIME content type '{mime}'. Expected image/jpeg, image/png, or image/webp."
            )

    def compute_hash(self, content: bytes) -> str:
        """Computes sha256 checksum of image binary for duplicate detection."""
        hasher = hashlib.sha256()
        hasher.update(content)
        return hasher.hexdigest()

    def save_file(self, file: UploadFile, content: bytes) -> Tuple[str, str, str]:
        """Saves image binary to disk storage with a unique filename.

        Args:
            file: UploadFile instance.
            content: Binary file bytes.

        Returns:
            Tuple of (generated_filename, relative_storage_path, sha256_hash).
        """
        self.validate_file(file, content)
        ext = os.path.splitext(file.filename or ".jpg")[1].lower()
        if not ext:
            ext = ".jpg"

        unique_id = str(uuid.uuid4())
        generated_filename = f"photo-{unique_id}{ext}"
        storage_path = os.path.join(self.base_dir, generated_filename)

        with open(storage_path, "wb") as f:
            f.write(content)

        file_hash = self.compute_hash(content)
        logger.info(f"Successfully saved site photo to '{storage_path}' (size: {len(content)} bytes).")
        return generated_filename, storage_path, file_hash

    def delete_file(self, storage_path: str) -> bool:
        """Deletes photo file from disk if present."""
        if os.path.exists(storage_path):
            try:
                os.remove(storage_path)
                logger.info(f"Deleted photo file at '{storage_path}'.")
                return True
            except Exception as e:
                logger.error(f"Failed deleting photo file '{storage_path}': {e}")
                return False
        return False
