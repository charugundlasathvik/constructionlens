"""Adaptive Prompt Builder Module for ConstructionLens AI Engineering Copilot.

Provides specialized prompt construction strategies tailored to specific query intents
(Fact Lookup, Comparison, Compliance Check, Executive Summary, Risk Analysis).
"""

from typing import List, Dict, Any
from app.services.copilot.models import Intent
from app.services.retrieval.models import RetrievalCandidate


class AdaptivePromptBuilder:
    """Constructs intent-tailored system instructions and prompt packages."""

    def build_system_instruction(self, intent: Intent) -> str:
        """Returns specialized system instructions tailored to query intent.

        Args:
            intent: Classified query intent mode.

        Returns:
            Specialized system instruction prompt string.
        """
        base_instruction = (
            "You are a Senior Principal EPC Project Engineer for NorthCloud Data Centers. "
            "Your responses MUST be strictly grounded in the provided document context. "
            "Always state exact numerical parameters, equipment model tags, and standards references."
        )

        if intent in (Intent.FACT_LOOKUP, Intent.DEFINITION):
            return (
                f"{base_instruction}\n\n"
                "RESPONSE MODE: FACT LOOKUP\n"
                "• State the requested technical value or specification directly in the first sentence.\n"
                "• Provide exact numbers, units (kVA, kW, gpm, V, A), and section references.\n"
                "• Keep the response concise, clear, and professional."
            )

        elif intent in (Intent.COMPARISON, Intent.COMPLIANCE_CHECK):
            return (
                f"{base_instruction}\n\n"
                "RESPONSE MODE: SPECIFICATION VS SUBMITTAL COMPARISON\n"
                "• Format your answer using a Markdown comparison table.\n"
                "• Include columns: | Parameter | Baseline Specification | Proposed Submittal | Compliance Verdict |\n"
                "• State an explicit COMPLIANT or NON-COMPLIANT verdict for each item.\n"
                "• Highlight any performance deviations, capacity gaps, or schedule risks."
            )

        elif intent in (Intent.SINGLE_DOC_SUMMARY, Intent.REPOSITORY_SUMMARY):
            return (
                f"{base_instruction}\n\n"
                "RESPONSE MODE: EXECUTIVE ENGINEERING SUMMARY\n"
                "• Organize your summary with clear section headers (e.g. Executive Overview, Key Ratings, Equipment Inventory, Compliance Status).\n"
                "• Retain all equipment tags, vendor model names, and numerical parameters.\n"
                "• Provide a high-level summary suitable for project directors and senior engineering leadership."
            )

        elif intent in (Intent.TIMELINE_SCHEDULE, Intent.RISK_ANALYSIS):
            return (
                f"{base_instruction}\n\n"
                "RESPONSE MODE: ENGINEERING RISK & SCHEDULE ANALYSIS\n"
                "• Highlight schedule-critical milestones, lead-time bottlenecks, and customs release dependencies.\n"
                "• Explicitly identify non-conformance items recorded in Quality Control logs or procurement registers.\n"
                "• Categorize risk impact (High / Medium / Low) and provide actionable mitigation steps."
            )

        elif intent == Intent.TECHNICAL_EXPLANATION:
            return (
                f"{base_instruction}\n\n"
                "RESPONSE MODE: TECHNICAL SYSTEM EXPLANATION\n"
                "• Explain the underlying engineering design philosophy (e.g. N+1 redundancy, water-cooled chilled loop).\n"
                "• Break down operating modes, normal vs emergency transfers, and maintenance bypass procedures.\n"
                "• Use structured bullet points and technical diagrams where appropriate."
            )

        # Default fallback
        return base_instruction
