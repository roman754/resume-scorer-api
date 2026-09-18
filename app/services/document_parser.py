"""
Document parser with support for PDF and TXT files.
Includes robust error handling for unparseable documents.
"""

import io
from typing import Tuple, Optional
from pathlib import Path

import PyPDF2
import pdfplumber

from app.core.logging import get_logger

logger = get_logger(__name__)


class DocumentParseError(Exception):
    """Raised when a document cannot be parsed."""
    pass


class DocumentParser:
    """
    Parses documents (PDF, TXT) and extracts text content.
    Uses multiple parsing strategies with fallbacks.
    """
    
    def __init__(self):
        self.supported_formats = {'.pdf', '.txt'}
    
    def parse_file(self, file_content: bytes, filename: str) -> Tuple[str, dict]:
        """
        Parse a document file and extract text.
        
        Args:
            file_content: Raw file bytes
            filename: Original filename
        
        Returns:
            Tuple of (extracted_text, metadata)
        
        Raises:
            DocumentParseError: If the document cannot be parsed
        """
        file_ext = Path(filename).suffix.lower()
        
        if file_ext not in self.supported_formats:
            raise DocumentParseError(
                f"Unsupported file format: {file_ext}. "
                f"Supported formats: {', '.join(self.supported_formats)}"
            )
        
        logger.info(f"Parsing document: {filename} (format: {file_ext})")
        
        try:
            if file_ext == '.pdf':
                text, metadata = self._parse_pdf(file_content, filename)
            elif file_ext == '.txt':
                text, metadata = self._parse_txt(file_content, filename)
            else:
                raise DocumentParseError(f"Unsupported format: {file_ext}")
            
            # Validate extraction
            if not text or len(text.strip()) < 50:
                raise DocumentParseError(
                    f"Document appears empty or too short. "
                    f"Extracted only {len(text)} characters. "
                    f"The file may be corrupted, image-only, or protected."
                )
            
            logger.info(
                f"Successfully parsed {filename}: "
                f"{len(text)} chars, {metadata.get('pages', 'N/A')} pages"
            )
            
            return text, metadata
            
        except DocumentParseError:
            raise
        except Exception as e:
            logger.error(f"Unexpected error parsing {filename}: {e}", exc_info=True)
            raise DocumentParseError(
                f"Failed to parse document: {str(e)}. "
                f"The file may be corrupted, password-protected, or in an incompatible format."
            )
    
    def _parse_pdf(self, file_content: bytes, filename: str) -> Tuple[str, dict]:
        """
        Parse PDF using multiple strategies with fallbacks.
        
        Strategy 1: pdfplumber (better text extraction)
        Strategy 2: PyPDF2 (fallback)
        """
        file_stream = io.BytesIO(file_content)
        
        # Strategy 1: Try pdfplumber first (better for complex layouts)
        try:
            text_parts = []
            with pdfplumber.open(file_stream) as pdf:
                num_pages = len(pdf.pages)
                
                for page_num, page in enumerate(pdf.pages, start=1):
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                
                text = "\n\n".join(text_parts)
                
                if text and len(text.strip()) >= 50:
                    logger.debug(f"Successfully parsed PDF with pdfplumber: {filename}")
                    return text, {
                        'pages': num_pages,
                        'parser': 'pdfplumber',
                        'size_bytes': len(file_content)
                    }
        except Exception as e:
            logger.warning(f"pdfplumber failed for {filename}: {e}")
        
        # Strategy 2: Fallback to PyPDF2
        try:
            file_stream.seek(0)  # Reset stream
            text_parts = []
            
            pdf_reader = PyPDF2.PdfReader(file_stream)
            num_pages = len(pdf_reader.pages)
            
            for page_num in range(num_pages):
                page = pdf_reader.pages[page_num]
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
            
            text = "\n\n".join(text_parts)
            
            if text and len(text.strip()) >= 50:
                logger.debug(f"Successfully parsed PDF with PyPDF2: {filename}")
                return text, {
                    'pages': num_pages,
                    'parser': 'PyPDF2',
                    'size_bytes': len(file_content)
                }
        except Exception as e:
            logger.warning(f"PyPDF2 failed for {filename}: {e}")
        
        # Both strategies failed
        raise DocumentParseError(
            f"Could not extract text from PDF '{filename}'. "
            f"The PDF may be scanned (image-only), encrypted, or corrupted. "
            f"Consider converting to text format or using OCR."
        )
    
    def _parse_txt(self, file_content: bytes, filename: str) -> Tuple[str, dict]:
        """
        Parse plain text file with encoding detection.
        """
        # Try multiple encodings
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                text = file_content.decode(encoding)
                logger.debug(f"Successfully decoded {filename} with {encoding}")
                
                return text, {
                    'encoding': encoding,
                    'size_bytes': len(file_content),
                    'parser': 'text'
                }
            except UnicodeDecodeError:
                continue
        
        raise DocumentParseError(
            f"Could not decode text file '{filename}'. "
            f"Tried encodings: {', '.join(encodings)}"
        )
    
    def validate_file_size(self, file_content: bytes, max_size_mb: int = 10) -> None:
        """
        Validate file size is within limits.
        
        Args:
            file_content: File bytes
            max_size_mb: Maximum size in megabytes
        
        Raises:
            DocumentParseError: If file is too large
        """
        size_bytes = len(file_content)
        size_mb = size_bytes / (1024 * 1024)
        
        if size_mb > max_size_mb:
            raise DocumentParseError(
                f"File too large: {size_mb:.2f}MB. Maximum allowed: {max_size_mb}MB"
            )


# Global parser instance
document_parser = DocumentParser()
