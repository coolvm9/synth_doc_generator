"""
PDF processing utilities
Handles PDF type detection and basic operations
"""

import logging
import re
from pathlib import Path
from typing import Literal

import fitz

logger = logging.getLogger(__name__)

PDFType = Literal["templated", "text", "rasterized", "unknown"]

class PDFProcessor:
    @staticmethod
    def detect_pdf_type(pdf_path: Path) -> PDFType:
        """Detect if PDF is templated (has {{placeholders}}) or rasterized"""
        logger.info(f"Detecting PDF type for: {pdf_path}")
        try:
            doc = fitz.open(pdf_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            
            # Check for placeholder patterns
            if re.search(r'\{\{[^}]+\}\}', text):
                logger.info(f"PDF {pdf_path.name} detected as templated")
                return "templated"
            elif text.strip():  # Has extractable text but no placeholders
                logger.info(f"PDF {pdf_path.name} detected as text")
                return "text"
            else:  # No extractable text - likely rasterized
                logger.info(f"PDF {pdf_path.name} detected as rasterized")
                return "rasterized"
                
        except Exception as e:
            logger.error(f"Error detecting PDF type for {pdf_path}: {e}")
            print(f"Error detecting PDF type for {pdf_path}: {e}")
            return "unknown"
    
    @staticmethod
    def validate_pdf(pdf_path: Path) -> bool:
        """Check if file is a valid PDF"""
        logger.debug(f"Validating PDF: {pdf_path}")
        try:
            doc = fitz.open(pdf_path)
            doc.close()
            logger.debug(f"PDF {pdf_path.name} is valid")
            return True
        except Exception as e:
            logger.warning(f"PDF {pdf_path.name} is invalid: {e}")
            return False
    
    @staticmethod
    def get_pdf_info(pdf_path: Path) -> dict:
        """Get basic PDF information"""
        logger.debug(f"Getting PDF info for: {pdf_path}")
        try:
            doc = fitz.open(pdf_path)
            info = {
                "page_count": len(doc),
                "metadata": doc.metadata,
                "pdf_type": PDFProcessor.detect_pdf_type(pdf_path)
            }
            doc.close()
            return info
        except Exception as e:
            logger.error(f"Error getting PDF info for {pdf_path}: {e}")
            return {"error": str(e)}