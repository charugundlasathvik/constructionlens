"""Configuration Module for ConstructionLens.

This module defines the global settings for the application using Pydantic Settings.
It reads configuration values from environment variables or a local `.env` file,
performs type validation, and exposes a global `settings` instance.
"""

from typing import Literal
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings class container.
    
    Reads variables from environment or .env file and validates them.
    """
    
    # Supabase Configuration
    SUPABASE_URL: str = Field(..., description="Supabase API project URL")
    SUPABASE_KEY: str = Field(..., description="Supabase service role or anon key")
    
    # AI Providers Configuration
    GROQ_API_KEY: str = Field(..., description="Groq API connection key")
    EMBEDDING_MODEL: str = Field(..., description="Target model name for embeddings")
    LLM_MODEL: str = Field(..., description="Target model name for general LLM usage")
    
    # Environment Settings
    ENVIRONMENT: Literal["development", "staging", "production"] = Field(
        default="development", 
        description="Target runtime environment mapping"
    )
    
    # Config configuration for Pydantic Settings
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore" # Ignores extra environment variables passed
    )


# Instantiate settings singleton to be imported across modules
try:
    settings = Settings()
except Exception as e:
    # Fallback to help during initial empty configuration runs or testing
    import sys
    print(f"CRITICAL CONFIGURATION ERROR: Failed to initialize settings. {e}", file=sys.stderr)
    print("Please ensure your .env file is populated with valid settings. See .env.example.", file=sys.stderr)
    err_msg = str(e)
    class MockSettings:
        def __getattr__(self, name):
            raise RuntimeError(
                f"Settings failed to load. Tried to access '{name}' but configurations are missing. "
                f"Original error: {err_msg}"
            )
    settings = MockSettings()  # type: ignore
