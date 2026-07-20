"""Integrated System Testing (IST) Engine.

Validates complete sequence tests across multiple interconnected systems.
"""

from typing import List, Dict, Any, Tuple

from app.core.logging import logger


class ISTStep:
    """Represents a single step in an Integrated System Test sequence."""

    def __init__(self, step_id: str, description: str, target_system: str, expected_state: str):
        self.step_id = step_id
        self.description = description
        self.target_system = target_system
        self.expected_state = expected_state


class ISTSequence:
    """Represents a full multi-system commissioning sequence scenario."""

    def __init__(self, sequence_id: str, name: str):
        self.sequence_id = sequence_id
        self.name = name
        self.steps: List[ISTStep] = []

    def add_step(self, step: ISTStep) -> None:
        self.steps.append(step)


class ISTEngine:
    """Validates sequence state transitions across interconnected subsystems."""

    def validate_sequence_run(
        self, sequence: ISTSequence, measured_states: Dict[str, str]
    ) -> Tuple[bool, List[str]]:
        """Verifies if measured system states match the expected IST sequence.

        Args:
            sequence: Target ISTSequence.
            measured_states: Dictionary mapping target system ID -> measured state string.

        Returns:
            Tuple of (sequence_passed_bool, list_of_error_messages).
        """
        logger.info(f"Starting IST validation run for sequence '{sequence.name}'.")
        errors = []
        passed = True

        for step in sequence.steps:
            actual = measured_states.get(step.target_system)
            if not actual:
                passed = False
                err = f"IST Step failed: '{step.description}'. System '{step.target_system}' has no state data."
                errors.append(err)
                logger.error(err)
            elif actual.upper() != step.expected_state.upper():
                passed = False
                err = (
                    f"IST Step failed: '{step.description}'. "
                    f"System '{step.target_system}' expected state '{step.expected_state}', "
                    f"but measured state was '{actual}'."
                )
                errors.append(err)
                logger.error(err)

        logger.info(f"IST Validation finished. Result: {'PASSED' if passed else 'FAILED'}.")
        return passed, errors
