"""SentenceTransformers Embedding Provider.

Executes vector generation locally using SentenceTransformers.
Supports auto device resolution (CUDA -> MPS -> CPU) and NumPy vector output.
"""

from typing import List, Optional
import numpy as np

from app.core.config import settings
from app.core.logging import logger
from app.core.exceptions import EmbeddingModelLoadError, EmbeddingGenerationError
from app.services.embedding.providers.base import EmbeddingProvider
from app.services.embedding.models import EmbeddingConfig


class SentenceTransformerEmbeddingProvider(EmbeddingProvider):
    """Local embedding execution provider wrapping sentence-transformers library."""

    def __init__(self, config: Optional[EmbeddingConfig] = None):
        """Initializes provider. Model loading is deferred to first embedding request.

        Args:
            config: Configuration settings (e.g. device settings, normalization).
        """
        self.config = config or EmbeddingConfig()
        self.model_name_setting = settings.EMBEDDING_MODEL
        self._model = None
        self._device = self._resolve_device(self.config.device)
        self._dimension = None
        self._model_revision = "main"

    def _resolve_device(self, device_str: str) -> str:
        """Determines placement target: CUDA -> MPS -> CPU if set to auto."""
        if device_str != "auto":
            return device_str
            
        try:
            import torch
            if torch.cuda.is_available():
                logger.info("Auto-detected CUDA GPU backend.")
                return "cuda"
            elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
                logger.info("Auto-detected Apple Silicon MPS backend.")
                return "mps"
        except ImportError:
            logger.warning("torch library not found during device detection. Defaulting to CPU.")
            
        return "cpu"

    def _load_model(self) -> None:
        """Lazy loader caching the model instance on first request."""
        if self._model is not None:
            return

        try:
            logger.info(f"Lazy loading SentenceTransformer model: '{self.model_name_setting}' on device '{self._device}'")
            from sentence_transformers import SentenceTransformer
            
            # Instantiate model
            self._model = SentenceTransformer(
                self.model_name_setting, 
                device=self._device
            )
            
            # Retrieve model properties dynamically
            self._dimension = self._model.get_sentence_embedding_dimension()
            
            # Retrieve model revision if available, fallback to default
            if hasattr(self._model, "active_model_revision") and self._model.active_model_revision:
                self._model_revision = self._model.active_model_revision
            elif hasattr(self._model, "model_card_data") and self._model.model_card_data:
                self._model_revision = getattr(self._model.model_card_data, "model_revision", "main")
                
            logger.info(f"Successfully loaded model. Dimension: {self._dimension}, Revision: {self._model_revision}")
            
        except Exception as e:
            logger.error(f"Failed to load SentenceTransformer model '{self.model_name_setting}': {e}")
            raise EmbeddingModelLoadError(
                message=f"Could not load embedding model: {self.model_name_setting}",
                details={"original_error": str(e)}
            ) from e

    def embed_text(self, text: str) -> np.ndarray:
        if not text:
            raise EmbeddingGenerationError(message="Cannot embed empty or null string.")
            
        self._load_model()
        assert self._model is not None
        
        try:
            # Generate embedding as a NumPy array
            embedding = self._model.encode(
                text,
                normalize_embeddings=self.config.normalize_embeddings,
                show_progress_bar=self.config.show_progress,
                convert_to_numpy=True
            )
            if isinstance(embedding, np.ndarray):
                return embedding
            return np.array(embedding, dtype=np.float32)
            
        except Exception as e:
            logger.error(f"Error encoding single text: {e}")
            raise EmbeddingGenerationError(
                message="Vector generation failed during single encoding.",
                details={"original_error": str(e)}
            ) from e

    def embed_batch(self, texts: List[str]) -> np.ndarray:
        if not texts:
            return np.empty((0, self.dimension), dtype=np.float32)
            
        self._load_model()
        assert self._model is not None
        
        try:
            # Generate batch embeddings as a 2D NumPy array matrix
            embeddings = self._model.encode(
                texts,
                batch_size=self.config.batch_size,
                normalize_embeddings=self.config.normalize_embeddings,
                show_progress_bar=self.config.show_progress,
                convert_to_numpy=True
            )
            if isinstance(embeddings, np.ndarray):
                return embeddings
            return np.array(embeddings, dtype=np.float32)
            
        except Exception as e:
            logger.error(f"Error encoding batch of size {len(texts)}: {e}")
            raise EmbeddingGenerationError(
                message=f"Vector generation failed during batch encoding of {len(texts)} items.",
                details={"original_error": str(e)}
            ) from e

    @property
    def dimension(self) -> int:
        self._load_model()
        return self._dimension or 384

    @property
    def provider_name(self) -> str:
        return "sentence-transformers"

    @property
    def model_name(self) -> str:
        return self.model_name_setting

    @property
    def model_revision(self) -> str:
        self._load_model()
        return self._model_revision

    @property
    def embedding_version(self) -> str:
        return "1.0.0"
