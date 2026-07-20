"""Compliance Response Validator.

Parses raw LLM JSON outputs into Pydantic models, validating enum categories,
confidence ranges, and appending metadata citations.
"""

from typing import Dict, Any, List

from app.core.logging import logger
from app.core.exceptions import GenerationError
from app.services.compliance.models import (
    ComplianceFinding,
    FindingStatus,
    FindingSeverity,
    FindingCategory,
)


class ComplianceValidator:
    """Validates and parses raw dictionary findings into ComplianceFinding objects."""

    def validate_finding(
        self, raw_data: Dict[str, Any], clause_text: str, citations: List[Dict[str, Any]]
    ) -> ComplianceFinding:
        """Parses and validates a single finding.

        Args:
            raw_data: Unvalidated dict parsed from LLM JSON response.
            clause_text: Original clause statement.
            citations: Citation references linked to this finding.

        Returns:
            The validated ComplianceFinding object.

        Raises:
            GenerationError: If validation checks fail.
        """
        logger.info(f"Validating compliance finding for clause: '{clause_text[:40]}...'")
        
        try:
            # 1. Parse status, severity, category, maps them to Enums with fallback/validation
            status_str = raw_data.get("status", "").upper()
            if status_str not in FindingStatus.__members__:
                logger.warning(f"Invalid status '{status_str}' returned. Fallback to UNKNOWN.")
                status = FindingStatus.UNKNOWN
            else:
                status = FindingStatus(status_str)

            severity_str = raw_data.get("severity", "").upper()
            if severity_str not in FindingSeverity.__members__:
                logger.warning(f"Invalid severity '{severity_str}' returned. Fallback to LOW.")
                severity = FindingSeverity.LOW
            else:
                severity = FindingSeverity(severity_str)

            category_raw = raw_data.get("category", "")
            # Handle category strings that might have spaces like "Fire Protection"
            category_normalized = category_raw.replace(" ", "_")
            if category_normalized not in FindingCategory.__members__:
                # Try raw string matches
                matched = False
                for cat in FindingCategory:
                    if cat.value.lower() == category_raw.lower():
                        category = cat
                        matched = True
                        break
                if not matched:
                    logger.warning(f"Invalid category '{category_raw}' returned. Fallback to General.")
                    category = FindingCategory.General
            else:
                category = FindingCategory[category_normalized]

            confidence = float(raw_data.get("confidence", 0.0))
            if not (0.0 <= confidence <= 1.0):
                logger.warning(f"Invalid confidence range '{confidence}'. Clamping to [0.0, 1.0].")
                confidence = max(0.0, min(1.0, confidence))

            status_str = status.value
            comp_status = "PASS"
            if status == FindingStatus.NON_COMPLIANT:
                comp_status = "FAIL"
            elif status == FindingStatus.PARTIAL:
                comp_status = "WARNING"
            elif status == FindingStatus.UNKNOWN:
                comp_status = "WARNING"

            severity_str = severity.value
            if severity == FindingSeverity.CRITICAL:
                severity_str = "HIGH"

            # Compile citation string
            citation_list = []
            for c in citations:
                doc_name = c.get("document_id") or c.get("document_name") or "Document"
                page = c.get("page") or c.get("page_number")
                chunk_ref = c.get("chunk_uuid") or c.get("chunk_reference")
                parts = [doc_name]
                if page:
                    parts.append(f"Page {page}")
                if chunk_ref:
                    parts.append(f"Ref {chunk_ref[:8]}")
                citation_list.append(" - ".join(str(p) for p in parts))
            compiled_citation = " | ".join(citation_list) if citation_list else "No citations available."

            doc_name_val = "Unknown Document"
            page_val = "N/A"
            if citations:
                doc_name_val = citations[0].get("document_id") or citations[0].get("document_name") or "Unknown Document"
                page_val = str(citations[0].get("page") or citations[0].get("page_number") or "N/A")

            finding = ComplianceFinding(
                clause=clause_text,
                status=status,
                severity=severity,
                category=category,
                confidence=confidence,
                confidence_reason=raw_data.get("confidence_reason", "N/A"),
                evidence=raw_data.get("evidence", "Omitted"),
                reason=raw_data.get("reason", "Omitted"),
                recommendation=raw_data.get("recommendation", ""),
                citations=citations,
                finding_id="",  # Will be assigned index-based in service
                requirement=clause_text,
                vendor_response=raw_data.get("evidence", "Omitted"),
                compliance_status=comp_status,
                explanation=raw_data.get("reason", "Omitted"),
                citation=compiled_citation,
                confidence_score=round(confidence * 100.0, 1),
                req_id="REQ-GEN-" + str(hash(clause_text) % 1000).zfill(3),
                req_source=clause_text[:40] + "...",
                doc_name=doc_name_val,
                page_number=page_val,
            )
            
            return finding
            
        except Exception as e:
            logger.error(f"Pydantic compliance finding structure validation failure: {e}")
            raise GenerationError(
                message="Failed to validate structured JSON compliance finding.",
                details={"original_error": str(e), "raw_data": raw_data},
            ) from e
