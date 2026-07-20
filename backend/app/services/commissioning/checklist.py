"""Checklist Engine for Commissioning QA Copilot.

Determines required commissioning tests based on system discipline.
"""

from typing import List

from app.core.logging import logger


class ChecklistEngine:
    """Dynamically resolves required test checklists by engineering discipline."""

    def resolve_required_tests(self, discipline: str) -> List[str]:
        """Returns mandatory test names for the specified engineering discipline.

        Disciplines: Electrical, Mechanical, HVAC, Fire Protection, Network, Controls.

        Args:
            discipline: Target engineering discipline.

        Returns:
            List of required test names.
        """
        disc_upper = discipline.upper()
        logger.info(f"Resolving required checklist tests for discipline: '{discipline}'")

        if "ELECTRICAL" in disc_upper:
            return [
                "Insulation Resistance Test (Megger)",
                "Switchgear Energization & Load Balancing",
                "UPS Load Bank Testing & Battery Discharge",
                "Automatic Transfer Switch (ATS) Functional Check",
            ]
        elif "HVAC" in disc_upper or "MECHANICAL" in disc_upper:
            return [
                "Hydrostatic Piping Pressure Test",
                "Chiller Thermal Performance & Load Shed",
                "Airflow Balancing & Duct Leakage Check",
                "Vibration & Noise Isolation Test",
            ]
        elif "FIRE" in disc_upper:
            return [
                "Smoke Detector Sensitivity Test",
                "Sprinkler Hydrostatic Pressure Verification",
                "Clean Agent Discharge Simulation",
            ]
        elif "NET" in disc_upper or "TELECOM" in disc_upper:
            return [
                "Fiber Optic OTDR Loss Test",
                "Structured Cabling Category 6A Attenuation",
                "Network Redundancy & Failover Check",
            ]
        elif "CONTROLS" in disc_upper or "BMS" in disc_upper:
            return [
                "Sensor Input/Output Loop Calibration",
                "BMS Sequence of Operation Validation",
                "Alarm Management & Event Logging Verification",
            ]

        # General generic fallback checklist
        return [
            "Visual Inspection & Mechanical Integrity",
            "Functional Performance Check",
            "Emergency Stop Verification",
        ]
