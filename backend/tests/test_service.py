"""Unit tests for the EmbeddingService.
"""

import pytest
import time
from app.services.embedding.service import EmbeddingService
from app.services.embedding.providers.sentence_transformer import SentenceTransformerEmbeddingProvider
from app.services.embedding.cache import InMemoryEmbeddingCache
from app.services.embedding.models import EmbeddingConfig, EmbeddingInput, EmbeddingRecord


@pytest.fixture
def embedding_setup():
    provider = SentenceTransformerEmbeddingProvider()
    cache = InMemoryEmbeddingCache()
    config = EmbeddingConfig(batch_size=2)
    service = EmbeddingService(provider=provider, cache=cache, config=config)
    return service, provider, cache


def test_single_embedding_record_mapping(embedding_setup):
    service, provider, _ = embedding_setup
    item = EmbeddingInput(
        id="chunk-101",
        text="A RAG system retrieves context from a vector database.",
        metadata={"document_id": "doc-99", "page_number": 4}
    )
    record = service.generate_embedding(item)
    
    assert isinstance(record, EmbeddingRecord)
    assert record.document_id == "doc-99"
    assert record.text == item.text
    assert len(record.embedding) == 384
    assert record.embedding_model == provider.model_name
    assert record.embedding_dimension == 384
    
    # Extended metadata validation
    assert record.metadata["provider_name"] == "sentence-transformers"
    assert record.metadata["normalized"] is True
    assert record.metadata["embedding_version"] == "1.0.0"
    assert record.metadata["model_revision"] != ""
    assert record.metadata["page_number"] == 4


def test_batch_embedding_and_statistics(embedding_setup):
    service, _, _ = embedding_setup
    items = [
        EmbeddingInput(id="id-1", text="Data Centre cooling architecture."),
        EmbeddingInput(id="id-2", text="BIM model specifications."),
        EmbeddingInput(id="id-3", text="Electrical load distribution calculations.")
    ]
    
    records, stats = service.generate_batch(items)
    
    assert len(records) == 3
    assert stats.total_chunks == 3
    assert stats.embedding_dimension == 384
    assert stats.model_name == "BAAI/bge-small-en-v1.5"
    assert stats.generation_time > 0.0
    
    for record in records:
        assert len(record.embedding) == 384


def test_cache_hits_and_misses(embedding_setup):
    service, _, cache = embedding_setup
    
    text = "Unique text segment to test caching metrics."
    item = EmbeddingInput(id="unique-id", text=text)
    
    # First execution: Cache miss
    rec1 = service.generate_embedding(item)
    assert len(rec1.embedding) == 384
    
    # Verify cache key exists in store
    cache_key = cache.compute_hash(text, "BAAI/bge-small-en-v1.5")
    assert cache_key in cache._store
    
    # Clear active provider state to guarantee any subsequent call returns from cache
    # instead of doing model generation
    # We monkeypatch the provider's embed_text to throw an error if called
    def error_embed_text(t):
        raise RuntimeError("Model was called instead of cache!")
        
    service.provider.embed_text = error_embed_text
    
    # Second execution: Cache hit (should not raise)
    rec2 = service.generate_embedding(item)
    assert rec2.embedding == rec1.embedding
