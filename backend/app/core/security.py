"""Enterprise Security, Multi-Tenancy, and Subscription Middleware for ConstructionLens.

Extracts organization context, enforces server-side role authorization (RBAC),
and validates subscription tier feature bounds across all backend requests.
"""

from enum import Enum
from typing import List, Optional
from fastapi import Header, HTTPException
from pydantic import BaseModel, Field
from app.core.logging import logger


class SubscriptionTier(str, Enum):
    """Enterprise subscription tiers governing module access limits."""
    STARTER = "Starter"
    GROWTH = "Growth"
    ENTERPRISE = "Enterprise"


class UserRole(str, Enum):
    """System administration roles with defined permission matrix."""
    PROJECT_DIRECTOR = "PROJECT DIRECTOR"
    PROJECT_MANAGER = "PROJECT MANAGER"
    PLANNING_ENGINEER = "PLANNING ENGINEER"
    QA_QC_ENGINEER = "QA/QC ENGINEER"
    COMMISSIONING_ENGINEER = "COMMISSIONING ENGINEER"


class RequestContext(BaseModel):
    """Unified multi-tenant request context extracted per incoming HTTP request."""
    user_name: str = Field(default="Administrator")
    user_role: str = Field(default=UserRole.PROJECT_DIRECTOR.value)
    organization_id: str = Field(default="ORG-INTEL-EPC")
    project_id: str = Field(default="PRJ-HOU-2026")
    subscription_tier: str = Field(default=SubscriptionTier.ENTERPRISE.value)


def get_request_context(
    x_user_name: Optional[str] = Header("Administrator", alias="X-User-Name"),
    x_user_role: Optional[str] = Header("PROJECT DIRECTOR", alias="X-User-Role"),
    x_organization_id: Optional[str] = Header("ORG-INTEL-EPC", alias="X-Organization-Id"),
    x_project_id: Optional[str] = Header("PRJ-HOU-2026", alias="X-Project-Id"),
    x_subscription_tier: Optional[str] = Header("Enterprise", alias="X-Subscription-Tier"),
) -> RequestContext:
    """Dependency provider extracting unified multi-tenant context from request headers."""
    return RequestContext(
        user_name=x_user_name or "Administrator",
        user_role=(x_user_role or UserRole.PROJECT_DIRECTOR.value).upper().strip(),
        organization_id=x_organization_id or "ORG-INTEL-EPC",
        project_id=x_project_id or "PRJ-HOU-2026",
        subscription_tier=(x_subscription_tier or SubscriptionTier.ENTERPRISE.value).capitalize().strip(),
    )


def enforce_role_permission(
    allowed_roles: List[str],
    action_description: str,
    context: RequestContext,
) -> None:
    """Enforces server-side Role-Based Access Control (RBAC).

    Args:
        allowed_roles: List of permitted role names.
        action_description: Name of the restricted operation.
        context: Active RequestContext.

    Raises:
        HTTPException: 403 Forbidden if user_role is not in allowed_roles.
    """
    user_role = context.user_role.upper()
    allowed_upper = [r.upper() for r in allowed_roles]

    if user_role not in allowed_upper and user_role != UserRole.PROJECT_DIRECTOR.value:
        logger.warning(
            f"Authorization Denied: User '{context.user_name}' ({user_role}) "
            f"attempted unauthorized action '{action_description}' in Org '{context.organization_id}'."
        )
        raise HTTPException(
            status_code=403,
            detail=f"Server-Side Authorization Failed: Role '{context.user_role}' is not authorized to execute '{action_description}'."
        )


def enforce_subscription_tier(
    min_required_tier: SubscriptionTier,
    feature_name: str,
    context: RequestContext,
) -> None:
    """Enforces server-side subscription feature entitlements.

    Starter Tier Limits:
    - Restricted to 1 Active Project.
    - Blocked from ESG Intelligence, Schedule Risk Engine (CPM), Digital Twin, and Custom APIs.

    Growth Tier Limits:
    - Restricted to 5 Active Projects.
    - Includes ESG, Schedule Risk, and Digital Twin.
    - Blocked from SAP / Primavera connectors.

    Enterprise Tier:
    - Unlimited Projects and all premium connectors.

    Args:
        min_required_tier: Minimum required subscription tier.
        feature_name: Human readable feature name.
        context: Active RequestContext.

    Raises:
        HTTPException: 402 Payment Required / Subscription Limit Exceeded.
    """
    tier_weights = {
        SubscriptionTier.STARTER.value: 1,
        SubscriptionTier.GROWTH.value: 2,
        SubscriptionTier.ENTERPRISE.value: 3,
    }

    user_tier = context.subscription_tier.capitalize()
    user_weight = tier_weights.get(user_tier, 3)
    required_weight = tier_weights.get(min_required_tier.value, 1)

    if user_weight < required_weight:
        logger.warning(
            f"Subscription Tier Limit Exceeded: Org '{context.organization_id}' ({user_tier}) "
            f"attempted to access feature '{feature_name}' requiring '{min_required_tier.value}'."
        )
        raise HTTPException(
            status_code=402,
            detail=f"Subscription Tier Limit Exceeded: Feature '{feature_name}' requires a '{min_required_tier.value}' tier subscription. Current plan: '{user_tier}'."
        )
