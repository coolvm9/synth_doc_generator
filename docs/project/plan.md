# Synthetic Document Generator - Project Plan

## Requirements (Finalized)

### Current Understanding
- **Input**: Two types of PDF files with up to 30 data elements:
  1. **Templated PDFs** with placeholders like `{{ssn}}`, `{{name}}`, etc.
  2. **Rasterized PDFs** (image-based) requiring OCR processing
- **Output**: New PDF files with synthetic data replacing placeholders/redacted areas
- **Goal**: Generate realistic synthetic documents for testing/demo purposes

### Confirmed Approach
- **Templated PDFs**: Direct string replacement of `{{placeholder}}` patterns
- **Rasterized PDFs**: GCP Document AI OCR + synthetic data overlay
- **Architecture**: Simple single-file POC approach

## Project Structure
```
├── src/
│   ├── generator.py    # Main script - all functionality
│   └── config.py       # Configuration and data patterns
├── tests/              # Test scripts
├── data/
│   ├── input/          # Redacted/templated PDFs
│   └── output/         # Generated synthetic PDFs
├── docs/project/
│   └── plan.md         # This document
└── Claude.md           # Project instructions
```

## Technical Approach

### For Templated PDFs (Primary)
- **Tools**: PyMuPDF + Faker
- **Process**: Extract text → Replace `{{placeholders}}` → Generate new PDF
- **Pros**: Fast, reliable, maintains formatting
- **Example**: `{{ssn}}` → `123-45-6789`

### For Rasterized PDFs (Secondary)
- **Tools**: GCP Document AI + PyMuPDF + Faker
- **Process**: OCR → Detect text positions → Overlay synthetic data
- **Pros**: Handles complex image-based documents
- **Authentication**: GCP service account credentials required

## Implementation Roadmap

### Phase 1: Basic POC (Recommended Start)
1. Create simple PDF analyzer to detect redacted areas
2. Implement basic synthetic data generators
3. Create text overlay functionality
4. Test with sample redacted PDF

### Phase 2: Enhanced Features
1. Improve redaction detection accuracy
2. Add more sophisticated data types
3. Implement batch processing
4. Add configuration options

### Phase 3: Production Ready
1. Error handling and validation
2. Performance optimization
3. Documentation and usage examples
4. Testing suite

## Data Generation Strategy

### Common Synthetic Data Types
- **Personal**: Names, addresses, phone numbers, emails
- **Financial**: Account numbers, amounts, transaction IDs
- **Dates**: Birth dates, transaction dates, expiry dates
- **Identifiers**: SSNs, license numbers, case numbers
- **Business**: Company names, addresses, tax IDs

### Data Consistency Rules
- Related fields should be logically consistent
- Geographic data should match (city/state/zip)
- Dates should be reasonable and in proper sequence

## Success Criteria
- [ ] Successfully detect redacted areas in sample PDFs
- [ ] Generate realistic synthetic data for common field types
- [ ] Replace redacted content while maintaining readability
- [ ] Process multiple PDFs in batch
- [ ] Output quality suitable for testing/demo purposes

## Next Steps
1. **Clarify requirements** based on questions above
2. **Choose technical approach** based on PDF samples
3. **Create sample input** - provide redacted PDF for testing
4. **Start with simplest solution** that works
5. **Iterate and improve** based on results

## Technical Dependencies
```bash
# Core dependencies
pip install PyMuPDF faker

# GCP Document AI (for rasterized PDFs)
pip install google-cloud-documentai

# Optional utilities
pip install click  # for CLI interface
```

## Implementation Files

### src/generator.py
Single-file script containing:
- CLI argument parsing
- PDF type detection (templated vs rasterized)
- Templated PDF processing (string replacement)
- Rasterized PDF processing (GCP OCR + overlay)
- Synthetic data generation (Faker)
- Batch processing logic
- File I/O operations

### src/config.py
Configuration file containing:
- Placeholder mapping patterns
- GCP Document AI settings
- Synthetic data generation rules
- File path configurations
- Data type definitions

### tests/
- Test scripts for both PDF types
- Sample input/output validation
- Unit tests for data generation

---

*This is a living document - please update as we refine requirements and approach*