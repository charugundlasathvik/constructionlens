"""Clause-by-Clause Compliance Comparator.

Retrieves specification clauses, fetches relevant vendor evidence for each clause separately,
and merges them into individual RetrievalContext objects for prompt composition.
"""

from typing import List

from app.core.logging import logger
from app.services.retrieval.service import RetrievalService
from app.services.retrieval.models import QueryInput, RetrievalCandidate, RetrievalContext
from app.services.retrieval.policies.compliance import CompliancePolicy


class ComplianceComparator:
    """Handles step-by-step vector fetching of spec requirements and submittal evidence."""

    def __init__(self, retrieval_service: RetrievalService):
        """Initializes comparator.

        Args:
            retrieval_service: Instantiated RetrievalService.
        """
        self.retrieval_service = retrieval_service
        self.policy = CompliancePolicy()

    def fetch_specification_clauses(self, spec_doc_id: str, scope: str) -> List[RetrievalCandidate]:
        """Retrieves engineering clauses matching scope from the specification document.

        Args:
            spec_doc_id: Document ID containing specification requirements.
            scope: Filtering scope query (e.g. 'battery flow capacity').

        Returns:
            List of specification clauses chunks.
        """
        logger.info(f"Retrieving specification clauses for scope: '{scope}' in doc: {spec_doc_id}.")
        
        query_input = QueryInput(
            query=scope,
            filters={"document_id": spec_doc_id}
        )
        
        context = self.retrieval_service.retrieve_context(query_input, policy=self.policy)
        return context.selected_chunks

    def fetch_vendor_evidence_for_clause(
        self, vendor_doc_id: str, clause_text: str
    ) -> List[RetrievalCandidate]:
        """Retrieves submittal segments relevant to a specific engineering clause requirement.

        Args:
            vendor_doc_id: Document ID containing vendor submittal proposal details.
            clause_text: Core requirement clause text to execute similarity check against.

        Returns:
            List of submittal candidate chunks.
        """
        logger.info(f"Retrieving vendor evidence for spec clause: '{clause_text[:60]}...' in doc: {vendor_doc_id}.")
        
        # We query the vector database using the specification clause text as search query
        query_input = QueryInput(
            query=clause_text,
            filters={"document_id": vendor_doc_id}
        )
        
        context = self.retrieval_service.retrieve_context(query_input, policy=self.policy)
        return context.selected_chunks

    def merge_clause_context(
        self, spec_clause: RetrievalCandidate, vendor_evidence: List[RetrievalCandidate]
    ) -> RetrievalContext:
        """Merges a single spec clause and its corresponding vendor snippets into a context.

        Args:
            spec_clause: Sourcing specification requirement clause chunk.
            vendor_evidence: List of matching submittal candidate chunks.

        Returns:
            Merged RetrievalContext.
        """
        # Prefix the source text with markers to clarify requirements vs submissions
        marked_spec_text = f"[SPECIFICATION REQUIREMENT]\n{spec_clause.text}"
        
        marked_vendor_blocks = []
        for idx, chunk in enumerate(vendor_evidence):
            marked_vendor_blocks.append(
                f"[VENDOR SUBMITTAL EVIDENCE CHUNK {idx + 1}]\n{chunk.text}"
            )
            
        combined_text = marked_spec_text + "\n\n" + "\n\n".join(marked_vendor_blocks)
        
        # Combine candidate blocks
        merged_chunks = [spec_clause] + vendor_evidence
        
        return RetrievalContext(
            query=spec_clause.text,
            selected_chunks=merged_chunks,
            total_candidates=len(merged_chunks),
            final_context=combined_text,
            estimated_tokens=sum(chunk.metadata.get("token_count", 0) for chunk in merged_chunks),
        )
