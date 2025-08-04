#!/usr/bin/env python3
"""
Synthetic Document Generator - Modular Version
Handles both templated PDFs with {{placeholders}} and rasterized PDFs using GCP OCR
"""

import argparse
import logging
import sys
from pathlib import Path
from typing import Tuple

import config
from pdf_processor import PDFProcessor
from templated_processor import TemplatedProcessor
from rasterized_processor import RasterizedProcessor

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SyntheticDocumentGenerator:
    def __init__(self):
        self.pdf_processor = PDFProcessor()
        self.templated_processor = TemplatedProcessor()
        self.rasterized_processor = RasterizedProcessor()
        logger.info("SyntheticDocumentGenerator initialized")
    
    def process_single_pdf(self, input_path: Path, output_dir: Path) -> bool:
        """Process a single PDF file"""
        logger.info(f"Processing single PDF: {input_path}")
        if not input_path.exists():
            logger.error(f"Input file not found: {input_path}")
            print(f"Input file not found: {input_path}")
            return False
        
        # Validate PDF
        if not self.pdf_processor.validate_pdf(input_path):
            logger.error(f"Invalid PDF file: {input_path}")
            print(f"Invalid PDF file: {input_path}")
            return False
        
        # Detect PDF type
        pdf_type = self.pdf_processor.detect_pdf_type(input_path)
        logger.info(f"Processing {input_path.name} (type: {pdf_type})")
        print(f"Processing {input_path.name} (type: {pdf_type})")
        
        # Generate output filename
        output_path = output_dir / f"synthetic_{input_path.name}"
        
        # Process based on type
        if pdf_type == "templated":
            return self.templated_processor.process_pdf(input_path, output_path)
        elif pdf_type == "rasterized":
            return self.rasterized_processor.process_pdf(input_path, output_path)
        else:
            logger.warning(f"Unsupported PDF type '{pdf_type}' for {input_path.name}")
            print(f"Unsupported PDF type '{pdf_type}' for {input_path.name}")
            return False
    
    def preview_pdf(self, input_path: Path) -> dict:
        """Preview what would be processed without making changes"""
        logger.info(f"Previewing PDF: {input_path}")
        if not input_path.exists():
            return {"error": f"Input file not found: {input_path}"}
        
        pdf_type = self.pdf_processor.detect_pdf_type(input_path)
        result = {
            "file": input_path.name,
            "type": pdf_type,
            "info": self.pdf_processor.get_pdf_info(input_path)
        }
        
        if pdf_type == "templated":
            result["replacements"] = self.templated_processor.preview_replacements(input_path)
        elif pdf_type == "rasterized":
            result["ocr_preview"] = self.rasterized_processor.preview_ocr(input_path)
        
        return result
    
    def process_batch(self, input_dir: Path, output_dir: Path) -> Tuple[int, int]:
        """Process all PDFs in input directory"""
        logger.info(f"Processing batch: {input_dir} -> {output_dir}")
        if not input_dir.exists():
            logger.error(f"Input directory not found: {input_dir}")
            print(f"Input directory not found: {input_dir}")
            return 0, 0
        
        # Ensure output directory exists
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Find all PDF files
        pdf_files = list(input_dir.glob("*.pdf"))
        if not pdf_files:
            logger.warning(f"No PDF files found in {input_dir}")
            print(f"No PDF files found in {input_dir}")
            return 0, 0
        
        logger.info(f"Found {len(pdf_files)} PDF files to process")
        print(f"Found {len(pdf_files)} PDF files to process")
        
        success_count = 0
        total_count = len(pdf_files)
        
        for pdf_file in pdf_files[:config.MAX_FILES_PER_BATCH]:
            if self.process_single_pdf(pdf_file, output_dir):
                success_count += 1
                logger.info(f"Successfully processed {pdf_file.name}")
                print(f"✓ Successfully processed {pdf_file.name}")
            else:
                logger.error(f"Failed to process {pdf_file.name}")
                print(f"✗ Failed to process {pdf_file.name}")
        
        return success_count, total_count

def main():
    logger.info("Starting Synthetic Document Generator")
    parser = argparse.ArgumentParser(description="Generate synthetic documents from templated or rasterized PDFs")
    parser.add_argument("input", nargs="?", default=config.INPUT_DIR, 
                       help="Input PDF file or directory (default: data/input)")
    parser.add_argument("-o", "--output", default=config.OUTPUT_DIR,
                       help="Output directory (default: data/output)")
    parser.add_argument("--single", action="store_true",
                       help="Process single file instead of batch")
    parser.add_argument("--preview", action="store_true",
                       help="Preview what would be processed without making changes")
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    generator = SyntheticDocumentGenerator()
    logger.info("Generator initialized")
    
    if args.preview:
        # Preview mode
        if input_path.is_file():
            result = generator.preview_pdf(input_path)
            print(f"Preview for {result.get('file', 'unknown')}:")
            print(f"  Type: {result.get('type', 'unknown')}")
            if 'replacements' in result:
                print("  Replacements:")
                for placeholder, info in result['replacements'].items():
                    print(f"    {placeholder} -> {info['sample_value']} ({info['count']} instances)")
            return 0
        else:
            print("Preview mode only works with single files")
            return 1
    
    elif args.single or input_path.is_file():
        # Process single file
        if not input_path.is_file():
            logger.error(f"Error: {input_path} is not a file")
            print(f"Error: {input_path} is not a file")
            return 1
        
        output_path.mkdir(parents=True, exist_ok=True)
        success = generator.process_single_pdf(input_path, output_path)
        print(f"Result: {'Success' if success else 'Failed'}")
        return 0 if success else 1
    
    else:
        # Process batch
        success_count, total_count = generator.process_batch(input_path, output_path)
        logger.info(f"Batch processing complete: {success_count}/{total_count} files processed successfully")
        print(f"\nBatch processing complete: {success_count}/{total_count} files processed successfully")
        return 0 if success_count == total_count else 1

if __name__ == "__main__":
    sys.exit(main())