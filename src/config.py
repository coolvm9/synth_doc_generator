"""
Configuration file for synthetic document generator
Simple POC approach - hardcoded values that work
"""

import logging
import os
from pathlib import Path
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Load environment variables from .env file
load_dotenv()
logger.info("Configuration loaded")

# File paths
PROJECT_ROOT = Path(__file__).parent.parent
INPUT_DIR = PROJECT_ROOT / "data" / "input"
OUTPUT_DIR = PROJECT_ROOT / "data" / "output"

# GCP Document AI settings
GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID")
GCP_LOCATION = os.getenv("GCP_LOCATION", "us")
GCP_PROCESSOR_ID = os.getenv("GCP_PROCESSOR_ID")

# Placeholder patterns for templated PDFs
PLACEHOLDER_PATTERNS = {
    "{{ssn}}": "ssn",
    "{{name}}": "name", 
    "{{first_name}}": "first_name",
    "{{last_name}}": "last_name",
    "{{address}}": "address",
    "{{street_address}}": "street_address",
    "{{city}}": "city",
    "{{state}}": "state",
    "{{zip}}": "zipcode",
    "{{phone}}": "phone_number",
    "{{email}}": "email",
    "{{date}}": "date",
    "{{birth_date}}": "birth_date",
    "{{company}}": "company",
    "{{job_title}}": "job",
    "{{account_number}}": "account_number",
    "{{amount}}": "currency",
    "{{transaction_id}}": "uuid4",
    "{{license_number}}": "license_plate",
    "{{case_number}}": "case_number"
}

# Faker locale
FAKER_LOCALE = "en_US"

# PDF processing settings
PDF_QUALITY = 95
FONT_SIZE = 10
FONT_COLOR = (0, 0, 0)  # Black

# Batch processing
MAX_FILES_PER_BATCH = 10