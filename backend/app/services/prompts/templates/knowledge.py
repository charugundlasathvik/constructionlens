"""Knowledge Grounding Prompt Template.

Implements BasePromptTemplate specifying strict instruction limits for general Q&A,
grounding the model to only use provided context blocks and cite its references.
"""

from app.services.prompts.templates.base import BasePromptTemplate


class KnowledgePromptTemplate(BasePromptTemplate):
    """Template compiling system and user prompts for grounding search queries."""

    def render_system(self, **kwargs) -> str:
        response_mode = kwargs.get("response_mode", "Fact Lookup")
        
        system_instructions = (
            "You are a Senior EPC Engineering Consultant and Knowledge Assistant.\n"
            "Answer ONLY the user's question based strictly on the provided context evidence.\n"
            "Strictly follow these engineering instructions:\n"
            "1. Answer ONLY what the user asked. Do not summarize the entire document or retrieved chunks.\n"
            "2. Do not include unrelated engineering details, notes, or delivery terms unless explicitly asked.\n"
            "3. If multiple values or specifications conflict (e.g. baseline vs vendor submittal), compare them, state the difference, and flag compliance deviations.\n"
            "4. If the retrieved context does not contain enough information to answer, reply exactly with:\n"
            "   'The uploaded project documents do not contain enough information to answer this question.'\n"
            "5. Structure your output exactly as follow:\n\n"
        )
        
        if response_mode == "Fact Lookup":
            system_instructions += (
                "### Direct Answer\n"
                "[Provide a 1-2 sentence precise lookup statement]\n\n"
                "### Supporting Evidence\n"
                "[Provide exact direct quotes from the context]\n\n"
                "### Sources\n"
                "[List document names and page numbers]"
            )
        elif response_mode == "Comparison":
            system_instructions += (
                "### Specification Value\n"
                "[Baseline specified value]\n\n"
                "### Vendor Value\n"
                "[Proposed vendor submittal value]\n\n"
                "### Difference\n"
                "[Compare the values and identify deviation status]\n\n"
                "### Impact\n"
                "[Engineering or operational impact analysis]\n\n"
                "### Sources\n"
                "[List document names and page numbers]"
            )
        elif response_mode == "Engineering Reasoning":
            system_instructions += (
                "### Conclusion\n"
                "[1-sentence engineering conclusion]\n\n"
                "### Reasoning\n"
                "[Explain technical rationale clearly]\n\n"
                "### Supporting Evidence\n"
                "[Grounded quote from context]\n\n"
                "### Recommendation\n"
                "[Suggested engineering next steps]\n\n"
                "### Sources\n"
                "[List document names and page numbers]"
            )
        else:  # Summary / default
            system_instructions += (
                "### Summary Points\n"
                "[Provide structured bullet points answering only the request]\n\n"
                "### Sources\n"
                "[List document names and page numbers]"
            )
            
        return system_instructions

    def render_user(self, **kwargs) -> str:
        context_text = kwargs.get("context_text", "")
        query = kwargs.get("query", "")
        
        return (
            f"Here is the filtered evidence extracted from project documents:\n"
            f"==================================================\n"
            f"{context_text}\n"
            f"==================================================\n\n"
            f"User Query: {query}\n\n"
            f"Formulate your grounded answer according to the system prompt structure:"
        )

    @property
    def version(self) -> str:
        return "2.0.0"
