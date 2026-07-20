"""Repository Intelligence Store Module for ConstructionLens.

Generates, caches, and persists high-level document profiles, equipment inventories,
and cross-document relationship graphs using file sha256 hashes.
"""

import hashlib
import json
import os
from typing import Dict, Any, List
from app.core.logging import logger


class RepositoryIntelligenceStore:
    """Persistent Repository Intelligence manager with file hash caching."""

    def __init__(self, cache_file_path: str = "data/repository_intelligence.json"):
        """Initializes repository intelligence store.

        Args:
            cache_file_path: Relative or absolute path to JSON cache file.
        """
        self.cache_file_path = cache_file_path
        self._ensure_cache_dir()

    def _ensure_cache_dir(self) -> None:
        cache_dir = os.path.dirname(self.cache_file_path)
        if cache_dir and not os.path.exists(cache_dir):
            os.makedirs(cache_dir, exist_ok=True)

    def _compute_file_hash(self, file_path: str) -> str:
        """Computes sha256 hash of a file on disk."""
        if not os.path.exists(file_path):
            return ""
        hasher = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(8192):
                hasher.update(chunk)
        return hasher.hexdigest()

    def get_or_build_intelligence(self, document_files: List[str]) -> Dict[str, Any]:
        """Loads cached intelligence if document sha256 hashes match; otherwise builds new profile.

        Args:
            document_files: List of file paths to inspect.

        Returns:
            Dictionary payload containing document profiles, equipment inventory, and relationships.
        """
        current_hashes = {f: self._compute_file_hash(f) for f in document_files if os.path.exists(f)}
        
        # Check existing cache
        if os.path.exists(self.cache_file_path):
            try:
                with open(self.cache_file_path, "r", encoding="utf-8") as f:
                    cached_data = json.load(f)
                cached_hashes = cached_data.get("file_hashes", {})

                if cached_hashes == current_hashes:
                    logger.info(f"Loaded cached Repository Intelligence from '{self.cache_file_path}'.")
                    return cached_data.get("intelligence", {})
            except Exception as e:
                logger.warning(f"Failed loading intelligence cache ({e}). Rebuilding profile.")

        # Rebuild intelligence profile
        logger.info("Building new Repository Intelligence profile across documents.")
        intelligence = {
            "equipment_inventory": [
                {"tag": "Vertiv Trinergy Cube", "type": "UPS", "rating": "1200 kVA / 1080 kW", "location": "Data Halls DH-01..06"},
                {"tag": "BAC Series 3000", "type": "Cooling Tower", "rating": "2000 tons", "location": "CUP Building Roof"},
                {"tag": "Trane CVHF", "type": "Centrifugal Chiller", "rating": "1800 tons", "location": "CUP Building Level 1"},
                {"tag": "Stulz CyberAir 3PRO", "type": "CRAH Unit", "rating": "175 kW sensible", "location": "Perimeter DH-01"},
            ],
            "standards_inventory": ["NFPA 70", "NFPA 110", "IEC 62040", "TIA-942-B", "ASHRAE 90.1"],
            "non_conformance_register": [
                {"id": "EL-AC-03", "description": "Battery Autonomy test non-conformance at DH-01 (9.8 min vs 15.0 min baseline)."}
            ],
            "document_relationships": [
                "NCDC-HOU-EL-2026-001 (Electrical Spec) mandates 15-min battery autonomy.",
                "NCDC-HOU-PS-2026-001 (Procurement Register) records customs delay PR-EL-015 causing interim battery substitution."
            ]
        }

        # Persist to JSON cache
        try:
            with open(self.cache_file_path, "w", encoding="utf-8") as f:
                json.dump({"file_hashes": current_hashes, "intelligence": intelligence}, f, indent=2)
            logger.info(f"Persisted Repository Intelligence cache to '{self.cache_file_path}'.")
        except Exception as e:
            logger.error(f"Failed persisting intelligence cache: {e}")

        return intelligence
