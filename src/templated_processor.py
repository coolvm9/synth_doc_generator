"""
Templated PDF processor
Handles PDFs with {{placeholder}} patterns
"""

import logging
import re
from pathlib import Path
from typing import Set

import fitz

import config
from synthetic_data import SyntheticDataGenerator

logger = logging.getLogger(__name__)

class TemplatedProcessor:
    def __init__(self):
        self.data_generator = SyntheticDataGenerator()
        logger.info("TemplatedProcessor initialized")
    
    def find_placeholders(self, text: str) -> Set[str]:
        """Find all unique placeholders in text"""
        logger.debug("Finding placeholders in text")
        placeholders = set(re.findall(r'\{\{[^}]+\}\}', text))
        logger.debug(f"Found {len(placeholders)} unique placeholders")
        return placeholders
    
    def process_pdf(self, input_path: Path, output_path: Path) -> bool:
        """Process PDF with {{placeholder}} patterns"""
        logger.info(f"Processing templated PDF: {input_path} -> {output_path}")
        try:
            doc = fitz.open(input_path)
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                
                # Find all placeholders on this page
                placeholders = self.find_placeholders(text)
                logger.debug(f"Page {page_num + 1}: found {len(placeholders)} placeholders")
                
                for placeholder in placeholders:
                    if placeholder in config.PLACEHOLDER_PATTERNS:
                        data_type = config.PLACEHOLDER_PATTERNS[placeholder]
                        synthetic_value = self.data_generator.generate(data_type)
                        logger.debug(f"Replacing {placeholder} with {synthetic_value}")
                        
                        # Replace all instances of this placeholder on the page
                        text_instances = page.search_for(placeholder)
                        for inst in text_instances:
                            # Add redaction annotation to remove original text
                            page.add_redact_annot(inst)
                            page.apply_redactions()
                            
                            # Add synthetic text
                            page.insert_text(
                                inst.tl,  # top-left corner
                                synthetic_value,
                                fontsize=config.FONT_SIZE,
                                color=config.FONT_COLOR
                            )
                    else:
                        logger.warning(f"Unknown placeholder '{placeholder}' found")
                        print(f"Warning: Unknown placeholder '{placeholder}' found")
            
            doc.save(output_path)
            doc.close()
            logger.info(f"Successfully processed templated PDF: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error processing templated PDF {input_path}: {e}")
            print(f"Error processing templated PDF {input_path}: {e}")
            return False
    
    def preview_replacements(self, input_path: Path) -> dict:
        """Preview what replacements would be made without saving"""
        logger.info(f"Previewing replacements for: {input_path}")
        try:
            doc = fitz.open(input_path)
            replacements = {}
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                placeholders = self.find_placeholders(text)
                
                for placeholder in placeholders:
                    if placeholder in config.PLACEHOLDER_PATTERNS:
                        data_type = config.PLACEHOLDER_PATTERNS[placeholder]
                        if placeholder not in replacements:
                            replacements[placeholder] = {
                                "data_type": data_type,
                                "sample_value": self.data_generator.generate(data_type),
                                "count": 0
                            }
                        replacements[placeholder]["count"] += len(page.search_for(placeholder))
            
            doc.close()
            return replacements
            
        except Exception as e:
            logger.error(f"Error previewing PDF {input_path}: {e}")
            print(f"Error previewing PDF {input_path}: {e}")
            return {}