"""Document Parser Implementations for ConstructionLens.

Provides concrete document text extractors for PDF, DOCX, and TXT files.
"""

import io
import zipfile
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from typing import Dict, Any
from pypdf import PdfReader
from app.services.document.models import RawDocument


class BaseDocumentParser(ABC):
    """Abstract Base Class defining the contract for all document parser engines."""

    @abstractmethod
    def parse(self, content: bytes, metadata: Dict[str, Any] | None = None, **kwargs) -> RawDocument:
        """Extracts plain text and basic metadata from raw document binary content."""
        pass


class PDFDocumentParser(BaseDocumentParser):
    """Concrete parser for PDF documents using pypdf."""

    def parse(self, content: bytes, metadata: Dict[str, Any] | None = None, **kwargs) -> RawDocument:
        metadata = metadata or {}
        try:
            reader = PdfReader(io.BytesIO(content))
            pages_text = []
            for page_num, page in enumerate(reader.pages):
                text = page.extract_text() or ""
                pages_text.append(f"[Page {page_num + 1}]\n{text}")
            
            full_text = "\n\n".join(pages_text)
            metadata["page_count"] = len(reader.pages)
            return RawDocument(content=full_text, metadata=metadata)
        except Exception as e:
            raise ValueError(f"Failed to parse PDF document: {e}")


class DOCXDocumentParser(BaseDocumentParser):
    """Concrete parser for DOCX documents using zipfile and xml parsing."""

    def parse(self, content: bytes, metadata: Dict[str, Any] | None = None, **kwargs) -> RawDocument:
        metadata = metadata or {}
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as docx:
                xml_content = docx.read('word/document.xml')
                root = ET.fromstring(xml_content)
                
                ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
                
                paragraphs = []
                for p in root.findall('.//w:p', ns):
                    texts = [t.text for t in p.findall('.//w:t', ns) if t.text]
                    if texts:
                        paragraphs.append("".join(texts))
                
                full_text = "\n".join(paragraphs)
                metadata["paragraph_count"] = len(paragraphs)
                return RawDocument(content=full_text, metadata=metadata)
        except Exception as e:
            raise ValueError(f"Failed to parse DOCX document: {e}")


class TextDocumentParser(BaseDocumentParser):
    """Concrete parser for plain text documents."""

    def parse(self, content: bytes, metadata: Dict[str, Any] | None = None, **kwargs) -> RawDocument:
        metadata = metadata or {}
        try:
            full_text = content.decode("utf-8", errors="ignore")
            return RawDocument(content=full_text, metadata=metadata)
        except Exception as e:
            raise ValueError(f"Failed to parse text document: {e}")


def get_parser_for_extension(ext: str) -> BaseDocumentParser:
    """Returns the appropriate parser instance for a given file extension."""
    ext = ext.lower().strip('.')
    if ext == "pdf":
        return PDFDocumentParser()
    elif ext == "docx":
        return DOCXDocumentParser()
    elif ext in ["txt", "text"]:
        return TextDocumentParser()
    else:
        raise ValueError(f"Unsupported file format: {ext}")

