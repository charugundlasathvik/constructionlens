"""Prompt Composer Classes for ConstructionLens.

Defines the BasePromptComposer class and implements specialized composers for
grounding knowledge-based queries and checking vendor compliance.
"""

from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any

from app.core.logging import logger
from app.services.retrieval.models import RetrievalContext
from app.services.prompts.models import (
    PromptPackage,
    PromptMessage,
    ExpectedResponseFormat,
)
from app.services.prompts.templates.base import BasePromptTemplate
from app.services.prompts.budget import TokenBudgetManager


class BasePromptComposer(ABC):
    """Abstract Base Class specifying prompt message assembly pipelines."""

    def __init__(
        self,
        template: BasePromptTemplate,
        budget_manager: Optional[TokenBudgetManager] = None,
    ):
        """Initializes composer.

        Args:
            template: Rendering template class.
            budget_manager: Token budget calculator.
        """
        self.template = template
        self.budget_manager = budget_manager or TokenBudgetManager()

    @abstractmethod
    def compose(
        self, query: str, context: RetrievalContext, max_tokens: int = 4096
    ) -> PromptPackage:
        """Assembles prompt messages, runs token budget checks, and compiles packaging metadata.

        Args:
            query: Normalized user query.
            context: Retrieval context blocks.
            max_tokens: Target token limit budget.

        Returns:
            The PromptPackage payload.
        """
        pass

    def _format_context_text(self, context: RetrievalContext) -> str:
        """Utility to format structured retrieval candidates into numbered text blocks."""
        blocks = []
        for idx, chunk in enumerate(context.selected_chunks):
            doc_id = chunk.document_id
            page = chunk.metadata.get("page_label") or chunk.metadata.get("page_number") or "N/A"
            section = chunk.metadata.get("section") or "General"
            
            blocks.append(
                f"[Source Document: {doc_id}, Page: {page}, Section: {section}]\n"
                f"Content:\n{chunk.text}\n"
            )
            
        return "\n---\n".join(blocks)

    def _extract_citations(self, context: RetrievalContext) -> List[Dict[str, Any]]:
        """Utility to extract citation lookups for validation tracking."""
        citations = []
        for chunk in context.selected_chunks:
            citations.append({
                "chunk_uuid": chunk.chunk_uuid,
                "document_id": chunk.document_id,
                "page": chunk.metadata.get("page_label") or chunk.metadata.get("page_number") or "N/A",
                "section": chunk.metadata.get("section") or "General",
            })
        return citations


class KnowledgePromptComposer(BasePromptComposer):
    """Assembles prompts optimized for semantic search grounding."""

    def compose(
        self, query: str, context: RetrievalContext, max_tokens: int = 4096, **kwargs
    ) -> PromptPackage:
        logger.info(f"Composing knowledge prompt package (chunks: {len(context.selected_chunks)}).")
        
        # 1. Format context blocks
        context_text = self._format_context_text(context)
        
        # 2. Render templates
        system_content = self.template.render_system(**kwargs)
        user_content = self.template.render_user(context_text=context_text, query=query, **kwargs)
        
        # 3. Build messages
        messages = [
            PromptMessage(role="system", content=system_content),
            PromptMessage(role="user", content=user_content),
        ]
        
        # 4. Count tokens and validate budget boundaries
        estimated_tokens = self.budget_manager.validate_budget(messages, max_tokens)
        
        # 5. Extract citations tracking
        citations = self._extract_citations(context)
        
        return PromptPackage(
            messages=messages,
            response_format=ExpectedResponseFormat.MARKDOWN,
            prompt_version=self.template.version,
            estimated_tokens=estimated_tokens,
            metadata={"citations": citations},
        )


class CompliancePromptComposer(BasePromptComposer):
    """Assembles prompts optimized for engineering audit reviews."""

    def compose(
        self, query: str, context: RetrievalContext, max_tokens: int = 4096
    ) -> PromptPackage:
        logger.info(f"Composing compliance prompt package (chunks: {len(context.selected_chunks)}).")
        
        # 1. Format context blocks
        context_text = self._format_context_text(context)
        
        # 2. Render templates
        system_content = self.template.render_system()
        user_content = self.template.render_user(context_text=context_text, query=query)
        
        # 3. Build messages
        messages = [
            PromptMessage(role="system", content=system_content),
            PromptMessage(role="user", content=user_content),
        ]
        
        # 4. Count tokens and validate budget boundaries
        estimated_tokens = self.budget_manager.validate_budget(messages, max_tokens)
        
        # 5. Extract citations tracking
        citations = self._extract_citations(context)
        
        return PromptPackage(
            messages=messages,
            response_format=ExpectedResponseFormat.JSON,
            prompt_version=self.template.version,
            estimated_tokens=estimated_tokens,
            metadata={"citations": citations},
        )
