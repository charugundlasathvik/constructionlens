"""End-to-End Enterprise Integration & Reconciliation Test Suite for ConstructionLens.

Verifies:
1. Multi-tenant Organization & Project Context extraction.
2. Server-side Role-Based Access Control (RBAC) across all 5 administration roles.
3. Subscription Tier feature bound enforcement (Starter vs Growth vs Enterprise).
4. ESG & Water Stress Intelligence Rule Engine execution.
5. Live Dashboard summary APIs.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_request_context_and_dashboard_summary():
    """Verifies multi-tenant headers and live dashboard summary endpoint."""
    headers = {
        "X-Organization-Id": "ORG-INTEL-EPC",
        "X-Project-Id": "PRJ-HOU-2026",
        "X-User-Name": "Sarah Jenkins",
        "X-User-Role": "PROJECT DIRECTOR",
        "X-Subscription-Tier": "Enterprise",
    }
    response = client.get("/api/v1/dashboard/summary", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "total_documents" in data
    assert "compliance_findings" in data


def test_subscription_tier_enforcement_starter_tier_blocked():
    """Verifies that Starter tier users are blocked from Schedule Risk Engine with HTTP 402."""
    headers = {
        "X-Organization-Id": "ORG-STARTER-SITE",
        "X-Project-Id": "PRJ-SMALL-001",
        "X-User-Name": "Alex Rivera",
        "X-User-Role": "PLANNING ENGINEER",
        "X-Subscription-Tier": "Starter",
    }
    payload = {
        "activities": [
            {
                "activity_id": "ACT-01",
                "activity_name": "Foundation Slab Pour",
                "planned_start": "2026-08-01",
                "planned_finish": "2026-08-11",
                "actual_progress": 0.0,
                "status": "PLANNED",
                "assigned_team": "Civil Team",
            }
        ],
        "current_date": "2026-08-01"
    }
    response = client.post("/api/v1/schedule/analyze", json=payload, headers=headers)
    assert response.status_code == 402
    assert "Subscription Tier Limit Exceeded" in response.json()["detail"]


def test_subscription_tier_enforcement_growth_tier_allowed():
    """Verifies that Growth tier users can access Schedule Risk Engine."""
    headers = {
        "X-Organization-Id": "ORG-GROWTH-EPC",
        "X-Project-Id": "PRJ-HOU-2026",
        "X-User-Name": "Elena Rostova",
        "X-User-Role": "PLANNING ENGINEER",
        "X-Subscription-Tier": "Growth",
    }
    payload = {
        "activities": [
            {
                "activity_id": "ACT-01",
                "activity_name": "Foundation Slab Pour",
                "planned_start": "2026-08-01",
                "planned_finish": "2026-08-11",
                "actual_progress": 0.0,
                "status": "PLANNED",
                "assigned_team": "Civil Team",
            }
        ],
        "current_date": "2026-08-01"
    }
    response = client.post("/api/v1/schedule/analyze", json=payload, headers=headers)
    assert response.status_code == 200
    assert "overall_project_health" in response.json()


def test_server_side_rbac_authorization_failure():
    """Verifies server-side RBAC blocks unauthorized roles (e.g. QA/QC trying to analyze schedule)."""
    headers = {
        "X-Organization-Id": "ORG-INTEL-EPC",
        "X-Project-Id": "PRJ-HOU-2026",
        "X-User-Name": "Marcus Vance",
        "X-User-Role": "QA/QC ENGINEER",
        "X-Subscription-Tier": "Enterprise",
    }
    payload = {
        "activities": [],
        "current_date": "2026-08-01"
    }
    response = client.post("/api/v1/schedule/analyze", json=payload, headers=headers)
    assert response.status_code == 403
    assert "Server-Side Authorization Failed" in response.json()["detail"]


def test_esg_water_stress_engine_integration():
    """Verifies ESG Water Stress Rule Engine automatically generates compliance findings."""
    headers = {
        "X-Organization-Id": "ORG-INTEL-EPC",
        "X-Project-Id": "PRJ-HOU-2026",
        "X-User-Name": "Sarah Jenkins",
        "X-User-Role": "PROJECT DIRECTOR",
        "X-Subscription-Tier": "Enterprise",
    }
    payload = {
        "spec_document_id": "doc-spec-hvac",
        "vendor_document_id": "doc-sub-chiller",
        "scope": "Houston, TX Data Center"
    }
    response = client.post("/api/v1/compliance/analyze", json=payload, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "findings" in data
    categories = [f.get("category") for f in data["findings"]]
    assert "Environmental" in categories
