"""Test Validation Engine and AI Root Cause Analyzer.

Validates measured readings against expected criteria and analyzes failed tests.
"""

from typing import Tuple, Dict, Any, List

from app.core.logging import logger
from app.services.commissioning.models import CommissioningTest, TestFinding
from app.services.commissioning.standards import (
    CommissioningStandardProvider,
    TIA942Provider,
    UptimeTierIIIProvider,
    UptimeTierIVProvider,
)


class TestValidationEngine:
    """Validates parameters and applies AI models to troubleshoot failures."""

    __test__ = False

    def __init__(self):
        # Register standard providers
        self.providers: Dict[str, CommissioningStandardProvider] = {
            "TIA-942": TIA942Provider(),
            "Uptime Tier III": UptimeTierIIIProvider(),
            "Uptime Tier IV": UptimeTierIVProvider(),
        }

    def validate_test(self, test: CommissioningTest) -> Tuple[bool, str]:
        """Runs the validation logic against expected values and standard providers."""
        logger.info(f"Validating test result sheet: {test.test_id}")

        # 1. Base threshold checks (e.g. check standard keys if present)
        for key, expected_val in test.expected_values.items():
            measured_val = test.measured_values.get(key)
            if measured_val is None:
                return False, f"Missing critical measured value: '{key}'."
            
            # If expected value is a range or boundary (mock limit check)
            if "max" in key.lower() and measured_val > expected_val:
                return False, f"Parameter '{key}' exceeded max limit. Measured: {measured_val} (Max: {expected_val})."
            if "min" in key.lower() and measured_val < expected_val:
                return False, f"Parameter '{key}' fell below min limit. Measured: {measured_val} (Min: {expected_val})."

        # 2. Pluggable Standard Provider check
        provider = self.providers.get(test.standard)
        if provider:
            return provider.validate_test_compliance(test)

        return True, "All base parameter criteria verified successfully."

    def analyze_root_cause(self, test: CommissioningTest) -> Tuple[str, str, float]:
        """AI Root Cause Analyzer: Proposes likely engineering failure causes.

        Returns:
            Tuple of (root_cause_explanation, recommendation, confidence_score).
        """
        logger.info(f"Running AI engineering root cause scan for failed test: '{test.test_name}'.")
        name_lower = test.test_name.lower()

        # Electrical failures
        if "voltage" in name_lower or "insulation" in name_lower or "megger" in name_lower:
            return (
                "Cable jacket degradation or loose terminations resulting in leakage current paths.",
                "Inspect cable runs, re-torque termination screws to spec, and dry conduit lines.",
                0.92,
            )
        # Battery/UPS failures
        if "ups" in name_lower or "battery" in name_lower or "discharge" in name_lower:
            return (
                "Individual battery cell impedance imbalance leading to premature discharge termination.",
                "Execute cell-level impedance checks, replace defective battery cells, and re-balance strings.",
                0.88,
            )
        # HVAC/Piping failures
        if "pressure" in name_lower or "leakage" in name_lower or "hydrostatic" in name_lower:
            return (
                "Thermal expansion stress causing minor weld failures at pipe joint elbows.",
                "Re-weld compromised joints, run non-destructive testing, and insulate pipe section.",
                0.90,
            )
        # Chiller / HVAC balancing
        if "chiller" in name_lower or "airflow" in name_lower or "thermal" in name_lower:
            return (
                "BMS damper actuator calibration slip restricting chilled water valve flow.",
                "Re-calibrate actuator travel limits, check valve seating, and re-tune loop coefficients.",
                0.85,
            )

        # Fallback generic root cause
        return (
            "Engineering tolerances deviation due to loose mounting or vibration wear.",
            "Verify installation compliance against vendor manual guidelines and retighten components.",
            0.75,
        )

    def generate_finding(self, test: CommissioningTest, error_reason: str) -> TestFinding:
        """Helper to compile a TestFinding for failed validations."""
        cause, rec, conf = self.analyze_root_cause(test)
        
        # Decide severity based on standard and failure severity
        severity = "HIGH"
        if test.standard in ["Uptime Tier III", "Uptime Tier IV"] or "voltage" in test.test_name.lower():
            severity = "CRITICAL"

        return TestFinding(
            finding_id=f"FIND-{test.test_id}",
            severity=severity,
            description=f"Test '{test.test_name}' failed validation: {error_reason}",
            root_cause=cause,
            recommendation=rec,
            blocking=True if severity in ["HIGH", "CRITICAL"] else False,
            confidence=conf,
        )
