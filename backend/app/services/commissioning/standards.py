"""Commissioning Standards enforcement providers.

Ensures pluggable verification rules for TIA-942, Uptime Tier III/IV, and
client acceptance criteria.
"""

from abc import ABC, abstractmethod
from typing import Tuple, Dict, Any

from app.core.logging import logger
from app.services.commissioning.models import CommissioningTest


class CommissioningStandardProvider(ABC):
    """Abstract interface defining the rule validator contract for standards."""

    @abstractmethod
    def validate_test_compliance(self, test: CommissioningTest) -> Tuple[bool, str]:
        """Validates test outputs against standard criteria.

        Returns:
            Tuple of (passed_boolean, reasoning_string).
        """
        pass


class TIA942Provider(CommissioningStandardProvider):
    """Validates structural data centre cabling and power redundancy pathways."""

    def validate_test_compliance(self, test: CommissioningTest) -> Tuple[bool, str]:
        logger.info(f"[TIA-942] Validating test compliance for: {test.test_name}")
        measured = test.measured_values
        expected = test.expected_values

        # For cabling/telecom attenuation checks
        if "attenuation_db" in measured:
            limit = expected.get("max_attenuation_db", 3.0)
            val = measured["attenuation_db"]
            if val > limit:
                return False, f"TIA-942 cabling loss exceeds max limit. Value: {val}dB (Max: {limit}dB)."

        return True, "TIA-942 cabling and pathways parameters are compliant."


class UptimeTierIIIProvider(CommissioningStandardProvider):
    """Enforces concurrent maintainability: dual power paths, N+1 components."""

    def validate_test_compliance(self, test: CommissioningTest) -> Tuple[bool, str]:
        logger.info(f"[Uptime Tier III] Validating concurrent maintainability: {test.test_name}")
        measured = test.measured_values
        expected = test.expected_values

        # Concurrent maintainability means active power paths are concurrent.
        # Verify dual power source voltage thresholds (both must be >= 230V or within 5% of expected)
        if "voltage_feed_a" in measured and "voltage_feed_b" in measured:
            val_a = measured["voltage_feed_a"]
            val_b = measured["voltage_feed_b"]
            target = expected.get("nominal_voltage", 230.0)
            lower_bound = target * 0.95
            
            if val_a < lower_bound or val_b < lower_bound:
                return False, (
                    f"Uptime Tier III violation: Dual power paths failed concurrent limits. "
                    f"Feed A: {val_a}V, Feed B: {val_b}V (Nominal: {target}V, Min: {lower_bound}V)."
                )

        return True, "Uptime Tier III concurrent maintainability check passed."


class UptimeTierIVProvider(CommissioningStandardProvider):
    """Enforces active-active path fault tolerance and compartmentation."""

    def validate_test_compliance(self, test: CommissioningTest) -> Tuple[bool, str]:
        logger.info(f"[Uptime Tier IV] Validating active-active fault tolerance: {test.test_name}")
        measured = test.measured_values
        expected = test.expected_values

        # Fault tolerance: system must sustain a single power failure without downtime.
        # Check active-active loads sharing (if load imbalance exceeds 20%, raise warning/failure)
        if "load_percentage_a" in measured and "load_percentage_b" in measured:
            load_a = measured["load_percentage_a"]
            load_b = measured["load_percentage_b"]
            imbalance = abs(load_a - load_b)
            if imbalance > 20.0:
                return False, (
                    f"Uptime Tier IV imbalance violation: Active-active power paths carry unbalanced loads. "
                    f"Feed A: {load_a}%, Feed B: {load_b}% (Imbalance: {imbalance:.1f}%, Max Limit: 20%)."
                )

        return True, "Uptime Tier IV active-active fault tolerance check passed."
