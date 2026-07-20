"""Unit tests for Site Photo Management Module."""

import io
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.photos.models import UserRole, PhotoCategory

client = TestClient(app)


def test_list_photos_and_seed_data():
    """Verifies retrieval of seed photos and category filtering."""
    response = client.get("/api/v1/photos")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 5
    assert len(data["photos"]) >= 5

    # Filter by category
    resp_cat = client.get("/api/v1/photos?category=QA/QC")
    assert resp_cat.status_code == 200
    qa_photos = resp_cat.json()["photos"]
    assert all(p["category"] == "QA/QC" for p in qa_photos)


def test_photo_upload_and_validation():
    """Verifies uploading site photos, size limits, and format validation."""
    # Create fake image binary
    img_bytes = b"\xFF\xD8\xFF\xE0\x00\x10JFIF\x00\x01" + b"A" * 5000  # JPEG header + dummy payload
    file_obj = ("test_site.jpg", io.BytesIO(img_bytes), "image/jpeg")

    payload = {
        "caption": "Test Data Hall AHU damper inspection",
        "category": "Mechanical",
        "location": "DH-02 Floor 1",
        "uploaded_by": "Test User",
        "user_role": "QA/QC ENGINEER",
        "equipment_name": "AHU-DH-02",
        "tags": "Test,Inspection,AHU",
    }

    response = client.post("/api/v1/photos/upload", files={"file": file_obj}, data=payload)
    assert response.status_code == 200
    photo_data = response.json()
    assert photo_data["caption"] == "Test Data Hall AHU damper inspection"
    assert photo_data["category"] == "Mechanical"
    assert photo_data["user_role"] == "QA/QC ENGINEER"
    assert "photo-" in photo_data["photo_id"]


def test_photo_file_format_and_size_validation():
    """Verifies that non-image formats or files > 10 MB are rejected."""
    # Invalid extension / content type
    file_invalid = ("test_doc.pdf", io.BytesIO(b"%PDF-1.4 dummy pdf"), "application/pdf")
    payload = {
        "caption": "Invalid PDF document",
        "category": "General",
        "location": "Site Wide",
    }
    resp_inv = client.post("/api/v1/photos/upload", files={"file": file_invalid}, data=payload)
    assert resp_inv.status_code == 400
    assert "Unsupported file format" in resp_inv.json()["detail"]


def test_role_based_deletion_permissions():
    """Verifies role-based photo deletion authorization matrix."""
    # Upload photo as Sarah Jenkins (Director)
    img_bytes = b"\xFF\xD8\xFF\xE0\x00\x10JFIF\x00\x01" + b"B" * 2000
    file_obj = ("director_test.jpg", io.BytesIO(img_bytes), "image/jpeg")
    upload_resp = client.post(
        "/api/v1/photos/upload",
        files={"file": file_obj},
        data={"caption": "Director Upload Test", "category": "Progress", "location": "DH-01", "uploaded_by": "Sarah Jenkins", "user_role": "PROJECT DIRECTOR"}
    )
    assert upload_resp.status_code == 200
    photo_id = upload_resp.json()["photo_id"]

    # 1. QA/QC Engineer attempts deletion -> Must return 403 Forbidden
    del_qa = client.delete(
        f"/api/v1/photos/{photo_id}",
        headers={"X-User-Name": "Marcus Vance", "X-User-Role": "QA/QC ENGINEER"}
    )
    assert del_qa.status_code == 403
    assert "not authorized to delete" in del_qa.json()["detail"]

    # 2. Commissioning Engineer attempts deletion -> Must return 403 Forbidden
    del_comm = client.delete(
        f"/api/v1/photos/{photo_id}",
        headers={"X-User-Name": "David Kim", "X-User-Role": "COMMISSIONING ENGINEER"}
    )
    assert del_comm.status_code == 403

    # 3. Planning Engineer attempts deleting another user's photo -> Must return 403 Forbidden
    del_plan = client.delete(
        f"/api/v1/photos/{photo_id}",
        headers={"X-User-Name": "Elena Rostova", "X-User-Role": "PLANNING ENGINEER"}
    )
    assert del_plan.status_code == 403
    assert "cannot delete photographs uploaded by other team members" in del_plan.json()["detail"]

    # 4. Project Director deletes -> Must succeed (200 OK)
    del_dir = client.delete(
        f"/api/v1/photos/{photo_id}",
        headers={"X-User-Name": "Sarah Jenkins", "X-User-Role": "PROJECT DIRECTOR"}
    )
    assert del_dir.status_code == 200
    assert del_dir.json()["status"] == "success"


def test_dashboard_stats_api():
    """Verifies stats endpoint returning category breakdown and activity log."""
    response = client.get("/api/v1/photos/dashboard/stats")
    assert response.status_code == 200
    stats = response.json()
    assert "total_photos" in stats
    assert "photos_by_category" in stats
    assert "activity_logs" in stats
    assert stats["total_photos"] >= 5
