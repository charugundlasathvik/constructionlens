"""Retrieval Orchestrator Service.

Pipes clean user queries through normalization, vectorization, database search, 
semantic deduplication, pipelined ranking, context expansion, and token budget selection.
"""

from typing import List, Tuple, Optional, Dict, Any

from app.core.logging import logger
from app.services.vectorstore.service import VectorStoreService
from app.services.retrieval.models import (
    RetrievalConfig,
    QueryInput,
    RetrievalCandidate,
    RetrievalContext,
)
from app.services.retrieval.processor import QueryProcessor
from app.services.retrieval.encoder import QueryEncoder
from app.services.retrieval.deduplicator import Deduplicator, JaccardSimilarityStrategy
from app.services.retrieval.ranker import RankingPipeline, VectorSimilarityRanker
from app.services.retrieval.expander import ContextExpander
from app.services.retrieval.context_selector import ContextSelector
from app.services.retrieval.policies.base import RetrievalPolicy
from app.services.retrieval.policies.knowledge import KnowledgePolicy
from app.services.document.chunker import TiktokenCounter


class RetrievalService:
    """Orchestrates query transformation and context search pipeline calculations."""

    def __init__(
        self,
        query_encoder: QueryEncoder,
        vector_store: VectorStoreService,
        config: Optional[RetrievalConfig] = None,
    ):
        """Initializes service.

        Args:
            query_encoder: Concrete implementation of QueryEncoder.
            vector_store: Instance of VectorStoreService.
            config: Optional global configuration overrides.
        """
        self.query_encoder = query_encoder
        self.vector_store = vector_store
        self.config = config or RetrievalConfig()
        
        # Instantiate sub-pipeline components
        self.processor = QueryProcessor()
        self.deduplicator = Deduplicator(JaccardSimilarityStrategy())
        self.expander = ContextExpander()
        
        # Instantiate TokenCounter using default TiktokenCounter wrapper from embedding layer
        self.token_counter = TiktokenCounter()
        self.context_selector = ContextSelector(self.token_counter)
        
        # Instantiate ranking pipeline and register default VectorSimilarityRanker
        self.ranking_pipeline = RankingPipeline()
        self.ranking_pipeline.add_ranker(VectorSimilarityRanker())

    def retrieve_context(
        self, input_item: QueryInput, policy: Optional[RetrievalPolicy] = None
    ) -> RetrievalContext:
        """Runs the context retrieval pipeline for the user query.

        Pipeline path:
            Query -> Processor -> Encoder -> VectorStore -> Deduplicator -> Ranker -> Expander -> Selector

        Args:
            input_item: User QueryInput parameters.
            policy: Optional RetrievalPolicy configuring limits. Defaults to KnowledgePolicy.

        Returns:
            The citation-ready RetrievalContext.
        """
        # 1. Resolve Retrieval Policy
        active_policy = policy or KnowledgePolicy()
        
        # Merge input filters with default policy filters
        active_filters = dict(active_policy.default_filters)
        if input_item.filters:
            active_filters.update(input_item.filters)
            
        top_k = input_item.top_k or active_policy.top_k
        min_score = active_policy.minimum_similarity
        max_tokens = active_policy.max_context_tokens

        logger.info(f"Running retrieval pipeline. Policy: {active_policy.__class__.__name__}")

        # 2. Preprocess and rewrite query
        normalized_query = self.processor.rewrite_query(input_item.query)

        # 3. Vectorize query
        query_vector = self.query_encoder.encode_query(normalized_query)

        # 4. Search Vector Store
        db_candidates = self.vector_store.similarity_search(
            query_embedding=query_vector,
            top_k=top_k,
            filters=active_filters,
            search_mode=input_item.search_mode,
        )

        # 5. Map and filter by minimum similarity score
        candidates: List[RetrievalCandidate] = []
        for candidate in db_candidates:
            if candidate.score >= min_score:
                rec = candidate.vector_record
                candidates.append(
                    RetrievalCandidate(
                        chunk_uuid=rec.chunk_uuid,
                        score=candidate.score,
                        document_id=rec.document_id,
                        metadata=rec.metadata,
                        text=rec.text,
                    )
                )

        logger.info(f"Retrieved {len(candidates)} candidates matching score threshold >= {min_score}.")
        total_candidates_before_pruning = len(candidates)

        # 6. Deduplicate candidates
        if active_policy.enable_deduplication:
            logger.info("Executing candidate deduplication.")
            candidates = self.deduplicator.deduplicate(candidates)

        # 7. Rank candidates using the pipeline
        if active_policy.enable_reranking:
            logger.info("Executing candidate ranking pipeline.")
            candidates = self.ranking_pipeline.rank(candidates, normalized_query)

        # 8. Expand context
        candidates = self.expander.expand_context(candidates)

        # 9. Perform token-budget round-robin selection
        selected_candidates, estimated_tokens = self.context_selector.select_context(
            candidates=candidates,
            max_tokens=max_tokens,
        )

        # 10. Compile final context string
        # GenerationService will format prompt layouts later, but we provide the concatenated
        # string representation as a convenient pre-built field
        final_context_string = "\n\n".join([c.text for c in selected_candidates])

        logger.info(
            f"Retrieval pipeline complete. Chunks selected: {len(selected_candidates)} "
            f"(Estimated tokens: {estimated_tokens})."
        )

        return RetrievalContext(
            query=normalized_query,
            selected_chunks=selected_candidates,
            total_candidates=total_candidates_before_pruning,
            final_context=final_context_string,
            estimated_tokens=estimated_tokens,
        )
