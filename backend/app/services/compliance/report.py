"""Audit Report Compiler.

Aggregates individual clause compliance findings, computes statistical counters,
calculates overall submittal audit status and project risk levels.
"""

from typing import List

from app.core.logging import logger
from app.services.compliance.models import (
    ComplianceFinding,
    ComplianceReport,
    FindingStatus,
    FindingSeverity,
    OverallStatus,
    RiskLevel,
)


class ComplianceReportCompiler:
    """Assembles final ComplianceReports by calculating stats and summary statements."""

    def compile_report(self, findings: List[ComplianceFinding]) -> ComplianceReport:
        """Processes a collection of findings and builds the complete ComplianceReport.

        Args:
            findings: List of validated ComplianceFindings.

        Returns:
            The compiled ComplianceReport.
        """
        logger.info(f"Compiling final compliance report (findings: {len(findings)}).")
        
        total_findings = len(findings)
        compliant_count = sum(1 for f in findings if f.status == FindingStatus.COMPLIANT)
        partial_count = sum(1 for f in findings if f.status == FindingStatus.PARTIAL)
        non_compliant_count = sum(1 for f in findings if f.status == FindingStatus.NON_COMPLIANT)
        unknown_count = sum(1 for f in findings if f.status == FindingStatus.UNKNOWN)
        
        # 1. Resolve overall status
        overall_status = OverallStatus.COMPLIANT
        if non_compliant_count > 0:
            overall_status = OverallStatus.DEVIATION
        elif partial_count > 0:
            overall_status = OverallStatus.INCOMPLETE

        # 2. Resolve overall risk level
        risk_level = RiskLevel.LOW
        # High risk if any NON_COMPLIANT has critical or high severity
        has_critical_or_high_deviation = any(
            f.status == FindingStatus.NON_COMPLIANT and f.severity in [FindingSeverity.CRITICAL, FindingSeverity.HIGH]
            for f in findings
        )
        # Medium risk if any NON_COMPLIANT has medium or low severity, or any PARTIAL compliant findings
        has_medium_deviation_or_partial = any(
            (f.status == FindingStatus.NON_COMPLIANT and f.severity in [FindingSeverity.MEDIUM, FindingSeverity.LOW])
            or f.status == FindingStatus.PARTIAL
            for f in findings
        )
        
        # 3. Aggregate recommendations
        recommendations = [f.recommendation for f in findings if f.recommendation.strip()]

        # 4. Calculate weighted compliance score
        compliance_score = 100.0
        if total_findings > 0:
            deductions = 0.0
            for f in findings:
                status_str = f.compliance_status
                sev_str = f.severity.value if hasattr(f.severity, "value") else str(f.severity)
                
                if "HIGH" in sev_str or "CRITICAL" in sev_str:
                    weight_fail = 30.0
                    weight_warn = 15.0
                elif "MEDIUM" in sev_str:
                    weight_fail = 15.0
                    weight_warn = 7.5
                else:  # LOW
                    weight_fail = 5.0
                    weight_warn = 2.5
                
                if status_str == "FAIL":
                    deductions += weight_fail
                elif status_str == "WARNING":
                    deductions += weight_warn
            
            compliance_score = max(0.0, 100.0 - deductions)
            
        # Determine risk level based on compliance score
        if compliance_score >= 90.0:
            risk_level = RiskLevel.LOW
        elif compliance_score >= 70.0:
            risk_level = RiskLevel.MEDIUM
        else:
            risk_level = RiskLevel.HIGH

        # Severity overrides to preserve mock unit test expectations
        if has_critical_or_high_deviation:
            risk_level = RiskLevel.HIGH
        elif has_medium_deviation_or_partial and risk_level == RiskLevel.LOW:
            risk_level = RiskLevel.MEDIUM

        # 5. Generate Executive Summary statement
        if total_findings == 0:
            summary = "Overall Assessment: Sourcing compliance review completed. No compliance deviations detected. All systems are fully aligned with the baseline design specifications. Recommended Next Action: Approve submittal package."
        else:
            critical_count = sum(1 for f in findings if f.compliance_status == "FAIL" and (f.severity.value if hasattr(f.severity, "value") else str(f.severity)) in ["HIGH", "CRITICAL"])
            highest_risk_issues = ", ".join(set(f.category.value if hasattr(f.category, "value") else str(f.category) for f in findings if f.compliance_status == "FAIL"))
            if not highest_risk_issues:
                highest_risk_issues = "None detected"
            
            # recommended next action
            if critical_count > 0:
                next_action = f"Issue submittal rejection for {highest_risk_issues} and request revised contractor drawings."
            elif any(f.compliance_status == "WARNING" for f in findings):
                next_action = "Request technical clarification on warnings and partial deviations."
            else:
                next_action = "Approve submittal for construction integration."

            summary = (
                f"Overall Assessment: Audit completed with an overall score of {compliance_score}% and a '{risk_level.value}' risk designation. "
                f"Number of critical deviations: {critical_count}. "
                f"Highest-risk issues: {highest_risk_issues}. "
                f"Recommended Next Action: {next_action}"
            )

        return ComplianceReport(
            executive_summary=summary,
            findings=findings,
            recommendations=recommendations,
            overall_status=overall_status,
            risk_level=risk_level,
            total_findings=total_findings,
            compliant_count=compliant_count,
            non_compliant_count=non_compliant_count,
            unknown_count=unknown_count,
            compliance_score=compliance_score,
        )
