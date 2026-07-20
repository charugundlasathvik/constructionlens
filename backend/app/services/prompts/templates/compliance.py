"""Compliance Auditing Prompt Template.

Implements BasePromptTemplate specifying strict instruction limits for checking vendor submittals
against a single specification clause requirement. Instructs the model to output a single structured
finding matching the ComplianceFinding JSON schema.
"""

from app.services.prompts.templates.base import BasePromptTemplate


class CompliancePromptTemplate(BasePromptTemplate):
    """Template compiling system and user prompts for clause compliance checks."""

    def render_system(self, **kwargs) -> str:
        return (
            "You are an expert compliance auditor reviewing technical specifications and vendor submissions for data center construction.\n"
            "Your task is to compare the given Specification requirement against the Vendor submittal evidence provided in the context.\n"
            "Evaluate compliance for this single requirement, identify any deviations, and output a structured JSON finding.\n\n"
            "Strictly follow these guidelines:\n"
            "1. Audit the submittal evidence against the specification requirement carefully.\n"
            "2. Determine the status:\n"
            "   - 'COMPLIANT' if the vendor submittal evidence meets or exceeds the specification requirement.\n"
            "   - 'NON_COMPLIANT' if the vendor submittal explicitly fails to meet the requirement.\n"
            "   - 'PARTIAL' if the vendor meets some aspects but fails others.\n"
            "   - 'UNKNOWN' if there is insufficient evidence in the submittal to verify compliance (e.g. details are omitted).\n"
            "3. If evidence is insufficient, set status to 'UNKNOWN'. Never invent mismatches or assume compliance without evidence.\n"
            "4. Determine the severity of any deviation:\n"
            "   - 'CRITICAL' for key capacity mismatches, safety hazards, or regulatory code violations.\n"
            "   - 'HIGH' for major performance deficiencies or long-term operational impact.\n"
            "   - 'MEDIUM' for minor parameter deviations or material differences with low operational impact.\n"
            "   - 'LOW' for minor cosmetic or documentation discrepancies.\n"
            "5. Determine the engineering category: 'Electrical', 'Cooling', 'Mechanical', 'Fire Protection', 'Networking', 'Civil', or 'General'.\n"
            "6. Output EXACTLY a single JSON object with the following schema structure:\n"
            "   {\n"
            "     \"status\": \"COMPLIANT / NON_COMPLIANT / PARTIAL / UNKNOWN\",\n"
            "     \"severity\": \"CRITICAL / HIGH / MEDIUM / LOW\",\n"
            "     \"category\": \"Electrical / Cooling / Mechanical / Fire Protection / Networking / Civil / General\",\n"
            "     \"confidence\": 0.95, \n"
            "     \"confidence_reason\": \"Why you assigned this confidence level\",\n"
            "     \"evidence\": \"Verifiable snippet quoting the specific vendor submittal parameter/clause or stating that it was not found\",\n"
            "     \"reason\": \"Detailed analysis justifying your compliance rating\",\n"
            "     \"recommendation\": \"Actionable fix recommendation to resolve any deviation (or empty string if COMPLIANT)\"\n"
            "   }\n"
        )

    def render_user(self, **kwargs) -> str:
        context_text = kwargs.get("context_text", "")
        query = kwargs.get("query", "")
        
        return (
            f"Sourcing Context (Requirement & Vendor Evidence):\n"
            f"==================================================\n"
            f"{context_text}\n"
            f"==================================================\n\n"
            f"Specification Requirement Clause to evaluate: {query}\n\n"
            f"Please formulate your JSON finding now:"
        )

    @property
    def version(self) -> str:
        return "1.1.0"
