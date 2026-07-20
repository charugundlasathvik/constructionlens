"""Supabase Connection Client.

Provides a reusable, single-instance Supabase client for all database operations.
Initializes the client using variables configured in the Settings class.
"""

from supabase import create_client, Client
from app.core.config import settings
from app.core.logging import logger
from app.core.exceptions import DatabaseError


def get_supabase_client() -> Client:
    """Helper to initialize or retrieve the singleton client."""
    global _supabase_client
    if _supabase_client is not None:
        return _supabase_client
        
    try:
        logger.info("Initializing Supabase client singleton.")
        _supabase_client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
        return _supabase_client
    except Exception as e:
        logger.error(f"Failed to create Supabase client: {e}")
        raise DatabaseError(
            message="Could not establish connection to Supabase database. Verify configuration.",
            details={"original_error": str(e)}
        ) from e


# Client singleton placeholder
_supabase_client: Client | None = None

try:
    # Initialize the client eagerly at startup, unless mock settings are active.
    # If mock settings are active, it will lazy-load and throw a runtime error on invocation.
    if hasattr(settings, "SUPABASE_URL") and settings.SUPABASE_URL:
        supabase: Client = get_supabase_client()
    else:
        logger.warning("Supabase URL is missing or mock settings are active. Client initialization deferred.")
        supabase = None  # type: ignore
except Exception as e:
    logger.error(f"Eager initialization of Supabase client failed: {e}")
    # Define a lazy proxy that raises when accessed
    class ErrorClient:
        def __getattr__(self, name):
            raise DatabaseError(
                message="Supabase client is uninitialized because setup failed. Check logs."
            )
    supabase = ErrorClient()  # type: ignore
