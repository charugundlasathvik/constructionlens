"""Document Processing Pipeline Service for ConstructionLens.

Orchestrates the flow from raw text to cleaned, chunked, and metadata-enriched segments.
This is the primary service invoked during document ingestion.
"""

from typing import List, Optional
import uuid

from app.core.logging import logger
from app.core.exceptions import DocumentProcessingError
from app.services.document.models import (
    RawDocument,
    CleanDocument,
    DocumentChunk,
    DocumentProcessingConfig,
)
from app.services.document.cleaner import TextCleaner
from app.services.document.chunker import RecursiveTokenChunker, TiktokenCounter, TokenCounter
from app.services.document.metadata import MetadataExtractor


class DocumentProcessingService:
    """Orchestrator coordinating text cleaning, token-based chunking, and metadata mapping."""

    def __init__(self, token_counter: Optional[TokenCounter] = None):
        """Initializes processing service.

        Args:
            token_counter: TokenCounter implementation to count tokens.
                           Defaults to TiktokenCounter (cl100k_base).
        """
        self.token_counter = token_counter or TiktokenCounter()
        self.cleaner = TextCleaner()
        self.chunker = RecursiveTokenChunker(self.token_counter)

    def process_document(
        self,
        raw_doc: RawDocument,
        config: Optional[DocumentProcessingConfig] = None,
        document_id: Optional[str] = None,
    ) -> List[DocumentChunk]:
        """Cleans, chunks, and enriches raw document text with metadata.

        Pipeline stages:
            Raw Text -> Cleaning -> Chunking -> Metadata enrichment -> Document Chunks

        Args:
            raw_doc: Raw document container with text and file metadata.
            config: Optional override configuration for chunk sizes, overlap, etc.
            document_id: Optional document identifier. If omitted, generates a random UUID.

        Returns:
            List of DocumentChunk elements containing chunk text and citation-ready metadata.

        Raises:
            DocumentProcessingError: If any pipeline stage encounters an error.
        """
        config = config or DocumentProcessingConfig()
        doc_id = document_id or raw_doc.metadata.get("document_id") or str(uuid.uuid4())
        source_name = raw_doc.metadata.get("source_document") or raw_doc.metadata.get("filename") or "unknown_source"
        
        logger.info(f"Starting processing pipeline for document: '{source_name}' (ID: {doc_id})")

        # 1. Clean the raw text
        try:
            logger.info("Executing text cleaning pipeline.")
            cleaned_text = self.cleaner.clean(raw_doc.content)
            clean_doc = CleanDocument(content=cleaned_text, metadata=raw_doc.metadata)
        except Exception as e:
            logger.error(f"Failed cleaning stage for document {doc_id}: {e}")
            raise DocumentProcessingError(
                message=f"Text cleaning pipeline failed: {e}",
                details={"document_id": doc_id}
            ) from e

        # 2. Segment clean text into token chunks
        try:
            logger.info(f"Segmenting text (target chunk size: {config.chunk_size} tokens, overlap: {config.chunk_overlap}).")
            chunk_texts = self.chunker.chunk_text(cleaned_text, config)
            logger.info(f"Generated {len(chunk_texts)} raw chunks.")
        except Exception as e:
            logger.error(f"Failed chunking stage for document {doc_id}: {e}")
            raise DocumentProcessingError(
                message=f"Token chunking pipeline failed: {e}",
                details={"document_id": doc_id}
            ) from e

        # 3. Extract metadata and pair with chunks
        try:
            logger.info("Extracting layout offsets and compiling metadata.")
            extractor = MetadataExtractor(cleaned_text)
            processed_chunks: List[DocumentChunk] = []
            
            search_offset = 0
            for idx, chunk_text in enumerate(chunk_texts):
                # Extract metadata and get the updated search pointer
                metadata, search_offset = extractor.extract_metadata(
                    chunk_text=chunk_text,
                    chunk_index=idx,
                    start_search_offset=search_offset,
                    token_counter=self.token_counter,
                    document_id=doc_id,
                    source_document=source_name,
                )
                
                processed_chunks.append(
                    DocumentChunk(content=chunk_text, metadata=metadata)
                )
                
            logger.info(f"Successfully processed document {doc_id}. Returning {len(processed_chunks)} chunks.")
            return processed_chunks
            
        except Exception as e:
            logger.error(f"Failed metadata compilation stage for document {doc_id}: {e}")
            raise DocumentProcessingError(
                message=f"Chunk metadata extraction failed: {e}",
                details={"document_id": doc_id}
            ) from e
