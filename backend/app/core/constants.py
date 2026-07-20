"""Core constants for ConstructionLens.

Contains global constants used across the application.
"""

# API Constants
API_V1_STR: str = "/api/v1"
PROJECT_NAME: str = "ConstructionLens"

# Document Constraints
MAX_DOCUMENT_SIZE_MB: int = 50
ALLOWED_EXTENSIONS: set[str] = {"pdf", "docx", "txt", "md"}

# Global defaults
DEFAULT_ENCODING: str = "utf-8"
