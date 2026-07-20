"""Seed Document Loader Service for ConstructionLens.

Scans the backend/data/seed_documents/ directory on startup and submits any
found PDF, DOCX, or TXT project files directly to the existing document ingestion pipeline.
"""

from pathlib import Path
from typing import List, Dict, Any, Optional
import uuid

from app.core.logging import logger
from app.api.v1.routes.documents import process_ingestion_pipeline, _in_memory_docs
from app.dependencies import (
    get_document_service,
    get_embedding_service,
    get_vector_store_service,
)


def get_seed_documents_directory() -> Path:
    """Resolves and ensures the absolute path to the backend/data/seed_documents directory."""
    # Try resolving relative to backend directory structure (app/services/document/seed.py -> 3 parents up -> backend/)
    base_dir = Path(__file__).resolve().parents[3]
    seed_dir = base_dir / "data" / "seed_documents"
    
    if not seed_dir.exists():
        # Fallback check for current working directory
        cwd_seed = Path("data/seed_documents").resolve()
        if cwd_seed.exists():
            return cwd_seed
        seed_dir.mkdir(parents=True, exist_ok=True)
        
    return seed_dir


def ingest_seed_documents(seed_dir: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Discovers and ingests all project files inside backend/data/seed_documents.

    Uses the exact existing process_ingestion_pipeline as the single source of truth.

    Args:
        seed_dir: Optional custom Path override for testing.

    Returns:
        List of ingested document metadata records.
    """
    target_dir = seed_dir or get_seed_documents_directory()
    logger.info(f"Scanning seed documents directory: '{target_dir}'")

    if not target_dir.exists():
        logger.info(f"Seed documents directory '{target_dir}' does not exist.")
        return []

    # Supported file extensions
    allowed_extensions = {".pdf", ".docx", ".txt"}
    
    # Collect valid document files (ignoring hidden files like .gitkeep)
    seed_files = [
        f for f in target_dir.iterdir()
        if f.is_file() and f.suffix.lower() in allowed_extensions and not f.name.startswith(".")
    ]

    if not seed_files:
        logger.info(f"No seed documents found in '{target_dir}'.")
        return []

    logger.info(f"Discovered {len(seed_files)} seed document(s) for startup ingestion.")
    
    document_service = get_document_service()
    embedding_service = get_embedding_service()
    vector_store_service = get_vector_store_service()

    ingested_records = []
    
    for file_path in seed_files:
        filename = file_path.name
        
        # Check if already processed in _in_memory_docs to avoid duplicate processing on uvicorn reload
        already_indexed = any(
            doc.get("filename") == filename and doc.get("status") == "Indexed"
            for doc in _in_memory_docs.values()
        )
        if already_indexed:
            logger.info(f"Seed document '{filename}' is already indexed. Skipping.")
            continue

        try:
            logger.info(f"Reading and submitting seed file '{filename}' to ingestion pipeline.")
            content = file_path.read_bytes()
            
            if len(content) == 0:
                logger.warning(f"Seed file '{filename}' is empty. Skipping.")
                continue

            document_id = f"doc-seed-{uuid.uuid4().hex[:8]}"

            doc_meta = process_ingestion_pipeline(
                document_id=document_id,
                filename=filename,
                content=content,
                document_service=document_service,
                embedding_service=embedding_service,
                vector_store_service=vector_store_service,
            )
            ingested_records.append(doc_meta)
            logger.info(f"Successfully ingested seed document '{filename}' (ID: {document_id}).")

        except Exception as e:
            logger.error(f"Failed ingesting seed document '{filename}': {e}")

    return ingested_records
