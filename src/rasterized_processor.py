"""
Rasterized PDF processor
Handles image-based PDFs using GCP Document AI OCR
"""

import logging
import shutil
from pathlib import Path
from typing import Optional

import config
from synthetic_data import SyntheticDataGenerator

logger = logging.getLogger(__name__)

class RasterizedProcessor:
    def __init__(self):
        self.data_generator = SyntheticDataGenerator()
        self.gcp_client = None
        logger.info("RasterizedProcessor initialized")
    
    def init_gcp_client(self) -> bool:
        """Initialize GCP Document AI client"""
        logger.debug("Initializing GCP Document AI client")
        if self.gcp_client is None:
            try:
                from google.cloud import documentai
                self.gcp_client = documentai.DocumentProcessorServiceClient()
                logger.info("GCP Document AI client initialized")
                print("GCP Document AI client initialized")
                return True
            except ImportError:
                logger.error("GCP Document AI not available. Install: pip install google-cloud-documentai")
                print("GCP Document AI not available. Install: pip install google-cloud-documentai")
                return False
            except Exception as e:
                logger.error(f"Error initializing GCP client: {e}")
                print(f"Error initializing GCP client: {e}")
                return False
        return True
    
    def validate_gcp_config(self) -> bool:
        """Check if GCP configuration is valid"""
        logger.debug("Validating GCP configuration")
        required_vars = [config.GCP_PROJECT_ID, config.GCP_PROCESSOR_ID]
        if not all(required_vars):
            logger.error("GCP_PROJECT_ID and GCP_PROCESSOR_ID must be set for rasterized PDFs")
            print("GCP_PROJECT_ID and GCP_PROCESSOR_ID must be set for rasterized PDFs")
            return False
        return True
    
    def extract_text_with_positions(self, pdf_content: bytes) -> Optional[dict]:
        """Extract text and positions using GCP Document AI"""
        logger.debug("Extracting text with GCP Document AI")
        if not self.init_gcp_client() or not self.validate_gcp_config():
            return None
        
        try:
            from google.cloud import documentai
            
            # Construct the full processor name
            processor_name = f"projects/{config.GCP_PROJECT_ID}/locations/{config.GCP_LOCATION}/processors/{config.GCP_PROCESSOR_ID}"
            
            # Create the document request
            document = documentai.RawDocument(
                content=pdf_content,
                mime_type="application/pdf"
            )
            
            request = documentai.ProcessRequest(
                name=processor_name,
                raw_document=document
            )
            
            # Process the document
            logger.info(f"Processing document with GCP Document AI processor: {processor_name}")
            result = self.gcp_client.process_document(request=request)
            document_response = result.document
            
            # Extract text and positions
            extracted_data = {
                "full_text": document_response.text,
                "pages": [],
                "entities": []
            }
            
            # Process each page
            for page in document_response.pages:
                page_data = {
                    "page_number": page.page_number,
                    "text_blocks": []
                }
                
                # Extract text blocks with positions
                for block in page.blocks:
                    if block.layout and block.layout.bounding_poly:
                        vertices = block.layout.bounding_poly.normalized_vertices
                        if vertices:
                            # Get bounding box coordinates (normalized 0-1)
                            bbox = {
                                "x1": min(v.x for v in vertices),
                                "y1": min(v.y for v in vertices), 
                                "x2": max(v.x for v in vertices),
                                "y2": max(v.y for v in vertices)
                            }
                            
                            # Extract text from this block
                            text_start = block.layout.text_anchor.text_segments[0].start_index if block.layout.text_anchor and block.layout.text_anchor.text_segments else 0
                            text_end = block.layout.text_anchor.text_segments[0].end_index if block.layout.text_anchor and block.layout.text_anchor.text_segments else text_start
                            block_text = document_response.text[text_start:text_end].strip()
                            
                            if block_text:
                                page_data["text_blocks"].append({
                                    "text": block_text,
                                    "bbox": bbox
                                })
                
                extracted_data["pages"].append(page_data)
            
            # Extract entities (PII)
            for entity in document_response.entities:
                extracted_data["entities"].append({
                    "type": entity.type_,
                    "text": entity.mention_text,
                    "confidence": entity.confidence
                })
            
            logger.info(f"Successfully extracted {len(extracted_data['pages'])} pages and {len(extracted_data['entities'])} entities")
            return extracted_data
            
        except Exception as e:
            logger.error(f"Error in GCP Document AI processing: {e}")
            print(f"Error in GCP Document AI processing: {e}")
            return None
    
    def identify_pii_blocks(self, ocr_result: dict) -> list:
        """Identify text blocks that likely contain PII to replace"""
        pii_blocks = []
        
        # Simple PII patterns (keeping it basic)
        import re
        pii_patterns = {
            "ssn": r'\b\d{3}-?\d{2}-?\d{4}\b',
            "phone": r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            "name": r'\b[A-Z][a-z]+ [A-Z][a-z]+\b'  # Simple first last name pattern
        }
        
        for page in ocr_result.get("pages", []):
            for block in page.get("text_blocks", []):
                text = block["text"]
                bbox = block["bbox"]
                
                # Check if this block matches any PII pattern
                for pii_type, pattern in pii_patterns.items():
                    if re.search(pattern, text):
                        pii_blocks.append({
                            "page": page["page_number"],
                            "original_text": text,
                            "bbox": bbox,
                            "pii_type": pii_type
                        })
                        logger.debug(f"Found {pii_type} in text: {text}")
                        break
        
        # Also use detected entities from GCP Document AI
        for entity in ocr_result.get("entities", []):
            if entity["confidence"] > 0.7:  # Only high confidence entities
                pii_blocks.append({
                    "page": 1,  # GCP entities don't have page info in simple case
                    "original_text": entity["text"],
                    "bbox": None,  # Would need more complex extraction
                    "pii_type": entity["type"].lower()
                })
        
        logger.info(f"Identified {len(pii_blocks)} PII blocks for replacement")
        return pii_blocks

    def process_pdf(self, input_path: Path, output_path: Path) -> bool:
        """Process rasterized PDF using GCP Document AI OCR"""
        logger.info(f"Processing rasterized PDF: {input_path} -> {output_path}")
        if not self.init_gcp_client() or not self.validate_gcp_config():
            logger.warning("Cannot process rasterized PDF without proper GCP setup")
            print("Cannot process rasterized PDF without proper GCP setup")
            # Fallback: copy the file
            try:
                shutil.copy2(input_path, output_path)
                logger.info(f"Copied {input_path.name} (OCR processing not available)")
                print(f"Copied {input_path.name} (OCR processing not available)")
                return True
            except Exception as e:
                logger.error(f"Error copying file: {e}")
                print(f"Error copying file: {e}")
                return False
        
        try:
            # Read PDF file
            with open(input_path, "rb") as pdf_file:
                pdf_content = pdf_file.read()
            
            # Extract text and positions
            ocr_result = self.extract_text_with_positions(pdf_content)
            
            if ocr_result is None:
                logger.error("OCR extraction failed")
                print("OCR extraction failed")
                return False
            
            # Identify PII blocks to replace
            pii_blocks = self.identify_pii_blocks(ocr_result)
            
            if not pii_blocks:
                logger.info("No PII found to replace, copying original file")
                shutil.copy2(input_path, output_path)
                return True
            
            # Create output PDF with synthetic data
            import fitz  # PyMuPDF
            doc = fitz.open(input_path)
            
            for pii_block in pii_blocks:
                page_num = pii_block["page"] - 1  # Convert to 0-based
                if page_num >= len(doc):
                    continue
                    
                page = doc[page_num]
                original_text = pii_block["original_text"]
                pii_type = pii_block["pii_type"]
                bbox = pii_block["bbox"]
                
                # Generate synthetic replacement
                synthetic_value = self.data_generator.generate(pii_type)
                
                if bbox:
                    # Convert normalized coordinates to page coordinates
                    page_rect = page.rect
                    actual_bbox = fitz.Rect(
                        bbox["x1"] * page_rect.width,
                        bbox["y1"] * page_rect.height,
                        bbox["x2"] * page_rect.width,
                        bbox["y2"] * page_rect.height
                    )
                    
                    # Redact original text
                    page.add_redact_annot(actual_bbox)
                    page.apply_redactions()
                    
                    # Add synthetic text
                    page.insert_text(
                        actual_bbox.tl,
                        synthetic_value,
                        fontsize=config.FONT_SIZE,
                        color=config.FONT_COLOR
                    )
                    
                    logger.debug(f"Replaced '{original_text}' with '{synthetic_value}'")
                else:
                    # Fallback: search and replace text without position info
                    text_instances = page.search_for(original_text)
                    for inst in text_instances:
                        page.add_redact_annot(inst)
                        page.apply_redactions()
                        page.insert_text(
                            inst.tl,
                            synthetic_value,
                            fontsize=config.FONT_SIZE,
                            color=config.FONT_COLOR
                        )
                        logger.debug(f"Replaced '{original_text}' with '{synthetic_value}'")
                        break  # Only replace first instance
            
            # Save the processed PDF
            doc.save(output_path)
            doc.close()
            
            logger.info(f"Successfully processed rasterized PDF with {len(pii_blocks)} replacements")
            print(f"✓ Processed {input_path.name} with {len(pii_blocks)} PII replacements")
            return True
            
        except Exception as e:
            logger.error(f"Error processing rasterized PDF {input_path}: {e}")
            print(f"Error processing rasterized PDF {input_path}: {e}")
            return False
    
    def preview_ocr(self, input_path: Path) -> Optional[dict]:
        """Preview OCR results without processing"""
        logger.info(f"Previewing OCR for: {input_path}")
        try:
            with open(input_path, "rb") as pdf_file:
                pdf_content = pdf_file.read()
            
            return self.extract_text_with_positions(pdf_content)
            
        except Exception as e:
            logger.error(f"Error previewing OCR for {input_path}: {e}")
            print(f"Error previewing OCR for {input_path}: {e}")
            return None