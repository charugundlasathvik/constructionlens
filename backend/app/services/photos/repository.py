"""Repository persistence layer for Site Photo Management Module.

Uses JSON file persistence (backend/data/photos_db.json) with seed initialization
to store and retrieve photo records, activity logs, and duplicate hashes.
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from app.core.logging import logger
from app.services.photos.models import SitePhoto, PhotoCategory, UserRole
from app.services.photos.schemas import PhotoDashboardStats, PhotoActivityLogItem

DB_FILE_PATH = os.path.join("data", "photos_db.json")


class PhotoRepository:
    """Repository handling CRUD operations and JSON persistence for site photos."""

    def __init__(self, db_path: str = DB_FILE_PATH):
        self.db_path = db_path
        self._photos: Dict[str, SitePhoto] = {}
        self._hashes: Dict[str, str] = {}  # sha256_hash -> photo_id
        self._activity_logs: List[PhotoActivityLogItem] = []
        self._ensure_db_dir()
        self._load_or_seed()

    def _ensure_db_dir(self) -> None:
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)

    def _load_or_seed(self) -> None:
        """Loads database from disk or seeds initial realistic site photos."""
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r", encoding="utf-8") as f:
                    data = json.load(f)

                for item in data.get("photos", []):
                    photo = SitePhoto(**item)
                    self._photos[photo.photo_id] = photo
                    if item.get("file_hash"):
                        self._hashes[item["file_hash"]] = photo.photo_id

                for log in data.get("activity_logs", []):
                    self._activity_logs.append(PhotoActivityLogItem(**log))

                logger.info(f"Loaded {len(self._photos)} site photos from '{self.db_path}'.")
                return
            except Exception as e:
                logger.error(f"Failed loading photos DB ({e}). Re-seeding defaults.")

        self._seed_default_photos()

    def _seed_default_photos(self) -> None:
        """Populates seed photos representing realistic data center construction site activities."""
        seed_data = [
            SitePhoto(
                photo_id="photo-seed-001",
                project_id="PRJ-HOU-2026",
                uploaded_by="Sarah Jenkins",
                user_role=UserRole.PROJECT_DIRECTOR.value,
                upload_timestamp="2026-07-18T09:30:00Z",
                caption="Main CUP Central Utility Plant structural steel erection progress at Grid Line A-12.",
                category=PhotoCategory.PROGRESS.value,
                location="CUP Building - Level 2 Grid A-12",
                equipment_name="Structural Steel Frame",
                discipline="Civil",
                tags=["Milestone", "Structural", "Steel", "DailyProgress"],
                file_name="cup_structural_erection.jpg",
                storage_path="data/site_photos/cup_structural_erection.jpg",
                file_size=2450112,
                file_size_formatted="2.4 MB",
                mime_type="image/jpeg",
                file_url="/api/v1/photos/file/cup_structural_erection.jpg",
                created_at="2026-07-18T09:30:00Z",
                updated_at="2026-07-18T09:30:00Z"
            ),
            SitePhoto(
                photo_id="photo-seed-002",
                project_id="PRJ-HOU-2026",
                uploaded_by="Marcus Vance",
                user_role=UserRole.QA_QC_ENGINEER.value,
                upload_timestamp="2026-07-19T11:15:00Z",
                caption="QA Inspection of Vertiv 1200 kVA UPS module main busbar torque verification and clearance check.",
                category=PhotoCategory.QA_QC.value,
                location="Data Hall DH-01 Electrical Room",
                equipment_name="Vertiv Trinergy 1200 kVA UPS",
                discipline="Electrical",
                tags=["Inspection", "QA/QC", "Busbar", "TorqueCheck"],
                file_name="ups_busbar_qa.jpg",
                storage_path="data/site_photos/ups_busbar_qa.jpg",
                file_size=1890432,
                file_size_formatted="1.8 MB",
                mime_type="image/jpeg",
                file_url="/api/v1/photos/file/ups_busbar_qa.jpg",
                qa_remarks="Torque values verified at 45 Nm per specification EL-SPEC-402. Clearance compliant.",
                inspection_status="Passed",
                created_at="2026-07-19T11:15:00Z",
                updated_at="2026-07-19T11:15:00Z"
            ),
            SitePhoto(
                photo_id="photo-seed-003",
                project_id="PRJ-HOU-2026",
                uploaded_by="David Kim",
                user_role=UserRole.COMMISSIONING_ENGINEER.value,
                upload_timestamp="2026-07-19T14:45:00Z",
                caption="Chiller Unit CVHF-01 Factory Acceptance Test (FAT) vibration measurement instrument setup.",
                category=PhotoCategory.COMMISSIONING.value,
                location="Central Utility Plant Chiller Bay 1",
                equipment_name="Trane CVHF Centrifugal Chiller",
                discipline="Mechanical",
                tags=["SAT/FAT", "Commissioning", "VibrationTest", "Startup"],
                file_name="chiller_fat_vibration.jpg",
                storage_path="data/site_photos/chiller_fat_vibration.jpg",
                file_size=3120900,
                file_size_formatted="3.1 MB",
                mime_type="image/jpeg",
                file_url="/api/v1/photos/file/chiller_fat_vibration.jpg",
                commissioning_notes="Baseline vibration level 0.12 in/sec RMS verified during 100% full load run.",
                created_at="2026-07-19T14:45:00Z",
                updated_at="2026-07-19T14:45:00Z"
            ),
            SitePhoto(
                photo_id="photo-seed-004",
                project_id="PRJ-HOU-2026",
                uploaded_by="Elena Rostova",
                user_role=UserRole.PLANNING_ENGINEER.value,
                upload_timestamp="2026-07-20T08:20:00Z",
                caption="Chilled water piping installation work-front status and valve assembly alignment at Yard Pipe Rack.",
                category=PhotoCategory.MECHANICAL.value,
                location="Yard Pipe Rack Segment 4",
                equipment_name="Chilled Water Header 24-inch",
                discipline="Mechanical",
                tags=["WorkFront", "DelayDoc", "Piping", "Milestone"],
                file_name="chw_piping_rack.jpg",
                storage_path="data/site_photos/chw_piping_rack.jpg",
                file_size=2100450,
                file_size_formatted="2.1 MB",
                mime_type="image/jpeg",
                file_url="/api/v1/photos/file/chw_piping_rack.jpg",
                created_at="2026-07-20T08:20:00Z",
                updated_at="2026-07-20T08:20:00Z"
            ),
            SitePhoto(
                photo_id="photo-seed-005",
                project_id="PRJ-HOU-2026",
                uploaded_by="Robert Chen",
                user_role=UserRole.PROJECT_MANAGER.value,
                upload_timestamp="2026-07-20T10:00:00Z",
                caption="EHS safety barricade and lock-out tag-out (LOTO) inspection at Substation Transformer Transformer Yard 1.",
                category=PhotoCategory.SAFETY.value,
                location="Substation Yard 138kV",
                equipment_name="Step-Down Transformer 34.5kV",
                discipline="Electrical",
                tags=["Safety", "LOTO", "EHS", "Audit"],
                file_name="substation_loto_inspection.jpg",
                storage_path="data/site_photos/substation_loto_inspection.jpg",
                file_size=1750000,
                file_size_formatted="1.7 MB",
                mime_type="image/jpeg",
                file_url="/api/v1/photos/file/substation_loto_inspection.jpg",
                created_at="2026-07-20T10:00:00Z",
                updated_at="2026-07-20T10:00:00Z"
            ),
        ]

        for p in seed_data:
            self._photos[p.photo_id] = p

        self._activity_logs = [
            PhotoActivityLogItem(
                id="log-001",
                action="UPLOAD",
                photo_id="photo-seed-001",
                user_name="Sarah Jenkins",
                user_role="PROJECT DIRECTOR",
                timestamp="2026-07-18T09:30:00Z",
                details="Uploaded CUP structural steel progress photograph."
            ),
            PhotoActivityLogItem(
                id="log-002",
                action="INSPECTION_UPDATE",
                photo_id="photo-seed-002",
                user_name="Marcus Vance",
                user_role="QA/QC ENGINEER",
                timestamp="2026-07-19T11:15:00Z",
                details="Verified torque check remarks and passed QA inspection."
            ),
            PhotoActivityLogItem(
                id="log-003",
                action="COMMISSIONING_NOTE",
                photo_id="photo-seed-003",
                user_name="David Kim",
                user_role="COMMISSIONING ENGINEER",
                timestamp="2026-07-19T14:45:00Z",
                details="Logged FAT vibration test measurement notes."
            ),
        ]

        self.save_to_disk()

    def save_to_disk(self) -> None:
        """Persists current in-memory dataset to JSON file."""
        try:
            serialized_photos = [p.dict() for p in self._photos.values()]
            serialized_logs = [l.dict() for l in self._activity_logs]
            payload = {
                "photos": serialized_photos,
                "activity_logs": serialized_logs,
            }
            with open(self.db_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
            logger.info(f"Persisted {len(self._photos)} photos to '{self.db_path}'.")
        except Exception as e:
            logger.error(f"Error persisting photos database: {e}")

    def save_photo(self, photo: SitePhoto, file_hash: Optional[str] = None) -> SitePhoto:
        """Saves a new photo record and logs upload activity."""
        self._photos[photo.photo_id] = photo
        if file_hash:
            self._hashes[file_hash] = photo.photo_id

        log_item = PhotoActivityLogItem(
            id=f"log-{len(self._activity_logs) + 1:03d}",
            action="UPLOAD",
            photo_id=photo.photo_id,
            user_name=photo.uploaded_by,
            user_role=photo.user_role,
            timestamp=datetime.utcnow().isoformat(),
            details=f"Uploaded photo in category '{photo.category}' at location '{photo.location}'."
        )
        self._activity_logs.insert(0, log_item)
        self.save_to_disk()
        return photo

    def is_duplicate(self, file_hash: str) -> Optional[SitePhoto]:
        """Checks if exact file hash already exists in database."""
        existing_id = self._hashes.get(file_hash)
        if existing_id and existing_id in self._photos:
            return self._photos[existing_id]
        return None

    def get_by_id(self, photo_id: str) -> Optional[SitePhoto]:
        """Retrieves photo by photo_id."""
        return self._photos.get(photo_id)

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
        """Lists site photos with multi-parameter filtering."""
        results = list(self._photos.values())

        if category and category.lower() != "all":
            results = [p for p in results if p.category.lower() == category.lower()]

        if project_id:
            results = [p for p in results if p.project_id.lower() == project_id.lower()]

        if uploaded_by:
            results = [p for p in results if uploaded_by.lower() in p.uploaded_by.lower()]

        if user_role and user_role.lower() != "all":
            results = [p for p in results if p.user_role.lower() == user_role.lower()]

        if location:
            results = [p for p in results if location.lower() in p.location.lower()]

        if tag:
            results = [p for p in results if any(tag.lower() in t.lower() for t in p.tags)]

        if search:
            s = search.lower()
            results = [
                p for p in results
                if s in p.caption.lower()
                or s in p.location.lower()
                or (p.equipment_name and s in p.equipment_name.lower())
                or (p.uploaded_by and s in p.uploaded_by.lower())
                or any(s in t.lower() for t in p.tags)
            ]

        # Sort by timestamp descending
        results.sort(key=lambda p: p.upload_timestamp, reverse=True)
        return results

    def update_photo(self, photo_id: str, updates: Dict[str, Any], modifier_name: str, modifier_role: str) -> Optional[SitePhoto]:
        """Updates photo attributes and appends activity log."""
        photo = self._photos.get(photo_id)
        if not photo:
            return None

        for k, v in updates.items():
            if v is not None and hasattr(photo, k):
                setattr(photo, k, v)

        photo.updated_at = datetime.utcnow().isoformat()
        self._photos[photo_id] = photo

        log_item = PhotoActivityLogItem(
            id=f"log-{len(self._activity_logs) + 1:03d}",
            action="UPDATE",
            photo_id=photo_id,
            user_name=modifier_name,
            user_role=modifier_role,
            timestamp=datetime.utcnow().isoformat(),
            details=f"Updated photo attributes: {', '.join(updates.keys())}."
        )
        self._activity_logs.insert(0, log_item)
        self.save_to_disk()
        return photo

    def delete_photo(self, photo_id: str, deleter_name: str, deleter_role: str) -> bool:
        """Deletes photo record and logs deletion activity."""
        if photo_id in self._photos:
            photo = self._photos.pop(photo_id)
            
            # Remove hash mapping if present
            self._hashes = {h: pid for h, pid in self._hashes.items() if pid != photo_id}

            log_item = PhotoActivityLogItem(
                id=f"log-{len(self._activity_logs) + 1:03d}",
                action="DELETE",
                photo_id=photo_id,
                user_name=deleter_name,
                user_role=deleter_role,
                timestamp=datetime.utcnow().isoformat(),
                details=f"Deleted photo '{photo.file_name}' (Category: {photo.category})."
            )
            self._activity_logs.insert(0, log_item)
            self.save_to_disk()
            return True
        return False

    def get_dashboard_stats(self) -> PhotoDashboardStats:
        """Calculates dashboard metrics, category distributions, and activity logs."""
        photos = list(self._photos.values())
        cat_counts: Dict[str, int] = {}
        role_counts: Dict[str, int] = {}

        for p in photos:
            cat_counts[p.category] = cat_counts.get(p.category, 0) + 1
            role_counts[p.user_role] = role_counts.get(p.user_role, 0) + 1

        latest = sorted(photos, key=lambda p: p.upload_timestamp, reverse=True)[:5]

        return PhotoDashboardStats(
            total_photos=len(photos),
            recent_uploads_count=len(photos),
            photos_by_category=cat_counts,
            photos_by_role=role_counts,
            latest_uploads=latest,
            activity_logs=self._activity_logs[:10],
        )
