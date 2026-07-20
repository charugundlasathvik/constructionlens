"""Engineering Terminology Dictionary.

Provides search abbreviation expansion heuristics to increase vector database recall rate.
Maps EPC standard terms (UPS, STS, HVAC) to their full descriptions.
"""

from typing import Dict
import re

from app.core.logging import logger


class EngineeringDictionary:
    """Configures and expands engineering acronyms and terms within queries."""

    def __init__(self, custom_terms: Dict[str, str] | None = None):
        """Initializes dictionary with standard terminology mappings."""
        self.dictionary: Dict[str, str] = {
            "UPS": "UPS (Uninterruptible Power Supply)",
            "CRAH": "CRAH (Computer Room Air Handler)",
            "CHW": "CHW (Chilled Water)",
            "VRLA": "VRLA (Valve-Regulated Lead-Acid Battery)",
            "PUE": "PUE (Power Usage Effectiveness)",
            "BMS": "BMS (Building Management System)",
            "GPM": "GPM (Gallons Per Minute)",
            "gpm": "gpm (Gallons Per Minute)",
            "kVA": "kVA (Kilovolt-Amperes)",
            "MVA": "MVA (Megavolt-Amperes)",
            "SWG": "SWG (Switchgear)",
            "STS": "STS (Static Transfer Switch)",
            "PDU": "PDU (Power Distribution Unit)",
            "AHU": "AHU (Air Handling Unit)",
            "HVAC": "HVAC (Heating, Ventilation, and Air Conditioning)",
            "RFI": "RFI (Request for Information)",
            "N+1": "N+1 Redundancy",
            "2N": "2N Redundancy",
            "Tier III": "Tier III Reliability Standard",
            "Tier IV": "Tier IV Reliability Standard",
            "TIA-942": "TIA-942 Telecommunications Infrastructure Standard",
            "BICSI": "BICSI Cabling Standard",
        }
        if custom_terms:
            self.dictionary.update(custom_terms)

    def expand_query(self, query: str) -> str:
        """Finds acronyms and expands them inline.

        Example:
            "HVAC systems for UPS room" ->
            "HVAC (Heating, Ventilation, and Air Conditioning) systems for UPS (Uninterruptible Power Supply) room"

        Args:
            query: User search query text.

        Returns:
            The expanded query text.
        """
        if not query:
            return ""

        expanded = query
        logger.debug("Running engineering dictionary acronym expansions check.")

        # Iterate through terms sorted by length descending to prevent partial match conflicts
        # (e.g. expanding 'Tier III' before 'Tier')
        sorted_terms = sorted(self.dictionary.keys(), key=len, reverse=True)

        for term in sorted_terms:
            # Match word boundaries. Special handling for terms containing symbols like '+'
            escaped_term = re.escape(term)
            pattern = re.compile(rf"\b{escaped_term}\b", re.IGNORECASE)
            
            # Avoid duplicate expansions (e.g. if the user already typed "UPS (Uninterruptible Power Supply)")
            expansion_val = self.dictionary[term]
            if pattern.search(expanded) and expansion_val.lower() not in expanded.lower():
                expanded = pattern.sub(expansion_val, expanded)
                logger.info(f"Expanded abbreviation mapping: '{term}' -> '{expansion_val}'")

        return expanded
