"""Health check endpoint.

Provides a fast, low-overhead endpoint to verify that the service is running.
Typically monitored by container orchestration systems, load balancers, and ping monitors.
"""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class HealthCheckResponse(BaseModel):
    """Pydantic model representing standard health check status structure."""
    status: str


@router.get(
    "/health",
    response_model=HealthCheckResponse,
    summary="Get Service Health Status",
    description="Returns standard JSON indicating the application is operational without database queries."
)
async def check_health() -> HealthCheckResponse:
    """Performs light health evaluation and returns OK status."""
    return HealthCheckResponse(status="healthy")
