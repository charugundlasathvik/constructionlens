"""Main Entrypoint for the ConstructionLens FastAPI Application.

Configures middleware, handles global exceptions, sets up lifecycle events,
and registers API routes.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.logging import logger
from app.core.exceptions import ConstructionLensException


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifetime manager handling startup and shutdown events."""
    logger.info(f"Starting ConstructionLens API in {settings.ENVIRONMENT} mode.")
    
    # Auto-ingest seed documents from backend/data/seed_documents/ on startup
    try:
        from app.services.document.seed import ingest_seed_documents
        ingest_seed_documents()
    except Exception as e:
        logger.error(f"Error during startup seed document ingestion: {e}")

    yield
    logger.info("Stopping ConstructionLens API.")
    # Clean up connections here if required


# Instantiate FastAPI Application
app = FastAPI(
    title="ConstructionLens Backend",
    description="Backend API platform for AI-powered Data Centre EPC Project Intelligence.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware configuration for future frontend connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production via configuration settings
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(ConstructionLensException)
async def construction_lens_exception_handler(
    request: Request, exc: ConstructionLensException
) -> JSONResponse:
    """Catches custom domain exceptions and maps them to clean client responses."""
    logger.error(f"Application error: {exc.message} - Details: {exc.details}")
    return JSONResponse(
        status_code=400,
        content={
            "error": exc.__class__.__name__,
            "message": exc.message,
            "details": exc.details,
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catches unhandled standard exceptions to protect service integrity."""
    logger.exception(f"Unhandled system error encountered: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "InternalServerError",
            "message": "An unexpected system error occurred. Please try again later.",
        },
    )


# Root endpoint
@app.get(
    "/",
    summary="Get API root information",
    description="Returns service status information showing that the API is running.",
)
async def read_root():
    """Returns basic service index and health status."""
    return {
        "service": "ConstructionLens Backend",
        "status": "running",
    }


# Register versioned routes under /api/v1
app.include_router(api_router, prefix="/api/v1")
