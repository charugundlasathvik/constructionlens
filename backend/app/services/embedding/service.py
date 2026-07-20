"""Embedding Orchestrator Service.

Coordinates caching, batch segmenting, and provider vector generation.
Decouples domain objects by operating on the generic EmbeddingInput model.
"""

from datetime import datetime
import time
from typing import List, Tuple, Optional, Dict, Any
import uuid
import numpy as np

from app.core.logging import logger
from app.core.exceptions import EmbeddingGenerationError
from app.services.embedding.models import (
    EmbeddingConfig,
    EmbeddingInput,
    EmbeddingRecord,
    EmbeddingStatistics,
)
from app.services.embedding.providers.base import EmbeddingProvider
from app.services.embedding.cache import EmbeddingCache
from app.services.embedding.batch import BatchProcessor


class EmbeddingService:
    """Orchestrates caching, batch processing, and vector extraction pipelines."""

    def __init__(
        self,
        provider: EmbeddingProvider,
        cache: Optional[EmbeddingCache] = None,
        config: Optional[EmbeddingConfig] = None,
    ):
        """Initializes service.

        Args:
            provider: Concrete implementation of EmbeddingProvider.
            cache: Optional caching layer (e.g. InMemoryEmbeddingCache).
            config: Optional configuration overrides.
        """
        self.provider = provider
        self.cache = cache
        self.config = config or EmbeddingConfig()

    def generate_embedding(self, input_item: EmbeddingInput) -> EmbeddingRecord:
        """Processes a single text input to return an EmbeddingRecord.

        Checks cache first before invoking the local model.

        Args:
            input_item: Containment class for the text to embed.

        Returns:
            The complete EmbeddingRecord including vector floats.
        """
        if not input_item.text:
            raise EmbeddingGenerationError("Cannot generate embedding for empty text input.")

        start_time = time.perf_counter()
        model_name = self.provider.model_name
        dimension = self.provider.dimension

        # 1. Attempt cache lookup
        cached_vector = None
        if self.cache:
            cached_vector = self.cache.get(input_item.text, model_name)

        if cached_vector is not None:
            logger.info(f"Retrieved embedding from cache for input ID {input_item.id}.")
            embedding_list = cached_vector
        else:
            # 2. Cache miss: generate vector
            logger.info(f"Cache miss for input ID {input_item.id}. Generating embedding.")
            vector_array = self.provider.embed_text(input_item.text)
            embedding_list = vector_array.tolist()
            
            # Save in cache
            if self.cache:
                self.cache.set(input_item.text, model_name, embedding_list)

        latency = time.perf_counter() - start_time
        logger.info(f"Generated single embedding for ID {input_item.id} in {latency:.4f} seconds.")

        # Compile extended metadata
        extended_meta = self._compile_metadata(input_item.metadata)

        return EmbeddingRecord(
            chunk_uuid=str(uuid.uuid4()),
            document_id=input_item.metadata.get("document_id") or "unknown_doc",
            embedding=embedding_list,
            metadata=extended_meta,
            text=input_item.text,
            embedding_model=model_name,
            embedding_dimension=dimension,
            created_at=datetime.utcnow(),
        )

    def generate_batch(
        self, input_items: List[EmbeddingInput]
    ) -> Tuple[List[EmbeddingRecord], EmbeddingStatistics]:
        """Orchestrates batch vector calculations with cached-lookups and batch-segmentation.

        Args:
            input_items: Collection of generic EmbeddingInputs.

        Returns:
            Tuple of (List[EmbeddingRecord], EmbeddingStatistics).
        """
        if not input_items:
            return [], EmbeddingStatistics(
                total_chunks=0,
                embedding_dimension=self.provider.dimension,
                model_name=self.provider.model_name,
                generation_time=0.0,
            )

        start_time = time.perf_counter()
        model_name = self.provider.model_name
        dimension = self.provider.dimension

        logger.info(f"Initiating batch embedding process for {len(input_items)} items.")

        # Step 1: Scan cache to isolate hits from misses
        records_map: Dict[str, EmbeddingRecord] = {}
        uncached_inputs: List[EmbeddingInput] = []

        for idx, item in enumerate(input_items):
            cached_vector = None
            if self.cache:
                cached_vector = self.cache.get(item.text, model_name)

            if cached_vector is not None:
                extended_meta = self._compile_metadata(item.metadata)
                records_map[item.id] = EmbeddingRecord(
                    chunk_uuid=str(uuid.uuid4()),
                    document_id=item.metadata.get("document_id") or "unknown_doc",
                    embedding=cached_vector,
                    metadata=extended_meta,
                    text=item.text,
                    embedding_model=model_name,
                    embedding_dimension=dimension,
                    created_at=datetime.utcnow(),
                )
            else:
                uncached_inputs.append(item)

        logger.info(f"Cache summary: {len(records_map)} hits, {len(uncached_inputs)} misses.")

        # Step 2: Batch process uncached inputs
        if uncached_inputs:
            logger.info(f"Processing {len(uncached_inputs)} uncached items in batches.")
            
            # Initialize internal BatchProcessor
            batch_processor = BatchProcessor(uncached_inputs, self.config.batch_size)
            
            for batch_index, batch_slice in enumerate(batch_processor.process()):
                batch_texts = [item.text for item in batch_slice]
                logger.info(f"Encoding batch {batch_index + 1}/{batch_processor.total_batches} (size: {len(batch_texts)}).")
                
                # Execute batch generation -> returns 2D numpy array
                batch_start = time.perf_counter()
                vectors_matrix = self.provider.embed_batch(batch_texts)
                batch_latency = time.perf_counter() - batch_start
                logger.info(f"Batch {batch_index + 1} encoded in {batch_latency:.4f} seconds.")
                
                # Convert matrix back to records and update cache
                for slice_idx, item in enumerate(batch_slice):
                    vector = vectors_matrix[slice_idx]
                    embedding_list = vector.tolist()
                    
                    if self.cache:
                        self.cache.set(item.text, model_name, embedding_list)
                        
                    extended_meta = self._compile_metadata(item.metadata)
                    records_map[item.id] = EmbeddingRecord(
                        chunk_uuid=str(uuid.uuid4()),
                        document_id=item.metadata.get("document_id") or "unknown_doc",
                        embedding=embedding_list,
                        metadata=extended_meta,
                        text=item.text,
                        embedding_model=model_name,
                        embedding_dimension=dimension,
                        created_at=datetime.utcnow(),
                    )

        # Step 3: Re-assemble records in original input order
        ordered_records = []
        for item in input_items:
            record = records_map.get(item.id)
            if record:
                ordered_records.append(record)

        total_latency = time.perf_counter() - start_time
        logger.info(f"Completed batch embedding of {len(input_items)} items in {total_latency:.4f} seconds.")

        # Compile run statistics
        stats = EmbeddingStatistics(
            total_chunks=len(input_items),
            embedding_dimension=dimension,
            model_name=model_name,
            generation_time=total_latency,
        )

        return ordered_records, stats

    def generate_embeddings_batch(
        self, input_items: List[EmbeddingInput]
    ) -> Tuple[List[EmbeddingRecord], EmbeddingStatistics]:
        """Backward compatibility alias for generate_batch."""
        return self.generate_batch(input_items)

    def _compile_metadata(self, source_meta: Dict[str, Any]) -> Dict[str, Any]:
        """Enriches source metadata with extended provider tracing details."""
        extended = dict(source_meta)
        extended.update({
            "provider_name": self.provider.provider_name,
            "normalized": self.config.normalize_embeddings,
            "embedding_version": self.provider.embedding_version,
            "model_revision": self.provider.model_revision,
        })
        return extended
