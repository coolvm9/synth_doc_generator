# Bank Customer Request Classification System
## Design Time Solution Document

## 1. Design Time Overview
Design time encompasses all activities needed to establish the category taxonomy and prepare the classification system before processing live requests.

## 2. Design Time Objectives
- Discover optimal category taxonomy (8-12 categories)
- Define clear category boundaries and definitions
- Create classification rules and examples
- Validate taxonomy coverage and accuracy
- Prepare system for runtime deployment

## 3. Design Time Data Requirements

### 3.1 Historical Request Data
- **Volume**: 1,000+ historical customer requests (minimum)
- **Quality**: Representative sample across time periods, products, channels
- **Format**: Raw request text + any existing metadata
- **Timeframe**: Last 6-12 months for relevance

### 3.2 Existing Categorization (If Available)
- Current category labels and definitions
- Category usage frequency and distribution
- Known gaps or issues with existing taxonomy
- Business rules or special cases

## 4. Category Discovery Process (Design Time)

### 4.1 Data Preparation Phase
- **Sample Selection**: Extract 300-500 representative requests
- **Data Cleaning**: Remove PII, standardize format
- **Metadata Enrichment**: Add product type, customer segment, channel
- **Quality Check**: Ensure sample represents full request diversity

### 4.2 Automated Category Discovery
**Batch Analysis Approach:**
- Divide sample into 3-4 batches (75-125 requests each)
- Send each batch to Gemini with discovery prompts
- Include historical categories as reference context
- Request 8-12 categories with descriptions and keywords

**Consolidation Process:**
- Collect category suggestions from all batches
- Use Gemini to merge and rationalize overlapping categories
- Create unified taxonomy with clear definitions
- Validate against original sample for coverage

### 4.3 Category Validation & Refinement
- **Coverage Analysis**: Ensure 85%+ of sample fits categories
- **Boundary Testing**: Check for overlapping or ambiguous cases
- **Business Validation**: Review with domain experts
- **Edge Case Handling**: Define rules for unusual requests

## 5. Design Time Outputs

### 5.1 Final Category Taxonomy
- 8-12 well-defined categories with:
  - Clear name and description
  - Specific inclusion/exclusion criteria
  - Example requests for each category
  - Keywords and phrases associated with each

### 5.2 Classification Guidelines
- Decision rules for ambiguous cases
- Hierarchy for multi-category requests
- Confidence thresholds and fallback procedures
- Special handling rules for edge cases

### 5.3 Validation Results
- Category coverage statistics
- Inter-category confusion analysis
- Sample classification accuracy metrics
- Business stakeholder approval

## 6. Design Time Timeline

**Week 1: Data Preparation**
- Extract and clean historical request sample
- Prepare historical category reference data
- Set up Gemini API integration

**Week 2: Category Discovery**
- Run batch analysis process
- Consolidate category suggestions
- Initial taxonomy creation

**Week 3: Validation & Refinement**
- Test taxonomy against full sample
- Refine category definitions
- Business stakeholder review

**Week 4: Documentation & Handoff**
- Create classification guidelines
- Document edge cases and rules
- Prepare for runtime implementation

## 7. Design Time Success Criteria
- **Taxonomy Quality**: 8-12 mutually exclusive, comprehensive categories
- **Coverage**: 85%+ of requests clearly fit into categories
- **Business Alignment**: Categories map to operational workflows
- **Clarity**: Each category has unambiguous definition and examples
- **Scalability**: Taxonomy can handle future request types

## 8. Design Time Risks & Mitigation
- **Risk**: Historical data not representative → **Mitigation**: Multi-period sampling
- **Risk**: Gemini discovers too many/few categories → **Mitigation**: Iterative refinement
- **Risk**: Categories don't align with business → **Mitigation**: Early stakeholder involvement
- **Risk**: Edge cases create ambiguity → **Mitigation**: Clear decision rules