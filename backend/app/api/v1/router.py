"""V1 API Router Registry.

Gathers all V1 API routes and exposes them under a unified sub-router.
"""

from fastapi import APIRouter
from app.api.v1.routes import health, documents, knowledge, compliance, dashboard, schedule, supply_chain, commissioning
from app.services.photos.routes import router as photos_router

api_router = APIRouter()

# Include versioned sub-routers
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(documents.router)
api_router.include_router(knowledge.router)
api_router.include_router(compliance.router)
api_router.include_router(dashboard.router)
api_router.include_router(schedule.router)
api_router.include_router(supply_chain.router)
api_router.include_router(commissioning.router)
api_router.include_router(photos_router)
