"""Custom exceptions for ConstructionLens.

Defines a clean hierarchy of exceptions that can be caught by middleware
to return formatted error messages to API consumers.
"""


class ConstructionLensException(Exception):
    """Base exception for all errors in the ConstructionLens platform."""
    
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class ConfigurationError(ConstructionLensException):
    """Raised when environment variables or application configuration is invalid."""
    pass


class DatabaseError(ConstructionLensException):
    """Raised when connections to Supabase or Postgres database fail."""
    pass


class DocumentProcessingError(ConstructionLensException):
    """Base exception for errors during the document processing pipeline."""
    pass


class ParsingError(DocumentProcessingError):
    """Raised when text extraction from raw document bytes fails."""
    pass


class CleaningError(DocumentProcessingError):
    """Raised when text sanitization or cleanup heuristics fail."""
    pass


class ChunkingError(DocumentProcessingError):
    """Raised when segmenting cleaned text into token blocks fails."""
    pass


class EmbeddingError(ConstructionLensException):
    """Base exception for errors during the embedding generation pipeline."""
    pass


class EmbeddingModelLoadError(EmbeddingError):
    """Raised when the embedding provider fails to load the vector model."""
    pass


class EmbeddingGenerationError(EmbeddingError):
    """Raised when the embedding generation process fails."""
    pass


class VectorStoreError(ConstructionLensException):
    """Base exception for all errors in the Vector Store layer."""
    pass


class VectorInsertError(VectorStoreError):
    """Raised when vector insertion or upsert fails."""
    pass


class VectorSearchError(VectorStoreError):
    """Raised when similarity search fails."""
    pass


class GenerationError(ConstructionLensException):
    """Base exception for all errors in the LLM generation layer."""
    pass


class ProviderUnavailableError(GenerationError):
    """Raised when the LLM provider API is offline, unreachable, or rate limited."""
    pass


class TimeoutError(GenerationError):
    """Raised when the LLM provider API request exceeds execution timeouts."""
    pass



