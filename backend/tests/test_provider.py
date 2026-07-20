"""Unit tests for the SentenceTransformerEmbeddingProvider.
"""

import pytest
import numpy as np
from app.services.embedding.providers.sentence_transformer import SentenceTransformerEmbeddingProvider
from app.core.exceptions import EmbeddingModelLoadError, EmbeddingGenerationError
from app.services.embedding.models import EmbeddingConfig


def test_provider_initialization():
    config = EmbeddingConfig(device="cpu", normalize_embeddings=True)
    provider = SentenceTransformerEmbeddingProvider(config)
    assert provider.provider_name == "sentence-transformers"
    assert provider.embedding_version == "1.0.0"
    # Loading is lazy, so private model is still None
    assert provider._model is None


def test_embedding_dimensions():
    provider = SentenceTransformerEmbeddingProvider()
    # Forces load
    dim = provider.dimension
    assert dim == 384  # BAAI/bge-small-en-v1.5 has 384 dimensions
    assert provider.model_name == "BAAI/bge-small-en-v1.5"
    assert provider.model_revision != ""


def test_embed_single_text():
    provider = SentenceTransformerEmbeddingProvider()
    text = "ConstructionLens backend is operational."
    vector = provider.embed_text(text)
    
    assert isinstance(vector, np.ndarray)
    assert vector.shape == (384,)
    # Normalized embeddings should have L2 norm close to 1.0
    norm = np.linalg.norm(vector)
    assert pytest.approx(norm, rel=1e-5) == 1.0


def test_embed_batch():
    provider = SentenceTransformerEmbeddingProvider()
    texts = [
        "First project design document chunk.",
        "Second compliance checklist item.",
        "Third HVAC schematic detail."
    ]
    vectors = provider.embed_batch(texts)
    
    assert isinstance(vectors, np.ndarray)
    assert vectors.shape == (3, 384)
    # Check norms for all row vectors
    for i in range(3):
        norm = np.linalg.norm(vectors[i])
        assert pytest.approx(norm, rel=1e-5) == 1.0


def test_invalid_model_handling(monkeypatch):
    # Temporarily override settings model path to an invalid identifier
    monkeypatch.setattr("app.services.embedding.providers.sentence_transformer.settings.EMBEDDING_MODEL", "nonexistent/mock-model-123")
    provider = SentenceTransformerEmbeddingProvider()
    
    with pytest.raises(EmbeddingModelLoadError):
        _ = provider.dimension
