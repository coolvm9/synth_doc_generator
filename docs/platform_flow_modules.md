# Multi-Bank Classification Platform - Core Flow Modules

## Module Architecture Overview

The platform follows a **sequential processing flow** where each module has clearly defined inputs, processing logic, and outputs. Each module maintains **bank-specific configurations** while following standardized interfaces.

---

## 1. Categorization Module

### Inputs
- **Primary Input**: Raw customer request text
- **Metadata**: 
  - Bank identifier (tenant_id)
  - Customer type/segment
  - Product type
  - Channel (web, mobile, phone, email)
  - Request timestamp
- **Configuration**:
  - Bank-specific taxonomy (categories, keywords, examples)
  - Prompt templates
  - LLM model settings

### Processing
- **Text Preprocessing**:
  - Remove PII and sensitive data
  - Normalize text formatting
  - Extract key entities and terms
- **LLM Classification**:
  - Generate contextual prompts using bank taxonomy
  - Send requests to Gemini API
  - Parse classification response
- **Confidence Scoring**:
  - Calculate prediction confidence scores
  - Identify multi-category scenarios
  - Flag ambiguous classifications
- **Initial Validation**:
  - Verify response format
  - Check category validity against taxonomy
  - Handle API errors and timeouts

### Outputs
```json
{
  "request_id": "req_123456",
  "tenant_id": "bank_abc",
  "primary_category": {
    "id": "account_mgmt",
    "name": "Account Management",
    "confidence": 0.87
  },
  "secondary_categories": [
    {
      "id": "transactions",
      "confidence": 0.34
    }
  ],
  "processing_metadata": {
    "model_version": "taxonomy_v1.2",
    "processing_time_ms": 245,
    "api_response_time_ms": 180
  }
}
```

---

## 2. Business Rules Module

### Inputs
- **Classification Results**: Output from Categorization Module
- **Request Metadata**: Original request context and customer data
- **Business Rules Configuration**:
  - Bank-specific rule sets
  - Priority hierarchies
  - Confidence thresholds
  - Escalation criteria

### Processing
- **Multi-Category Resolution**:
  - Apply priority hierarchy rules
  - Resolve conflicting classifications
  - Determine primary intent
- **Confidence-Based Routing**:
  - Evaluate confidence thresholds
  - Apply fallback strategies for low confidence
  - Route to human review queues when needed
- **Customer-Specific Logic**:
  - Apply VIP customer rules
  - Handle special account types
  - Consider regulatory requirements
- **Escalation Processing**:
  - Detect urgent keywords and scenarios
  - Apply business priority rules
  - Determine routing and SLA requirements
- **Quality Assurance**:
  - Validate rule application logic
  - Log decision reasoning
  - Handle rule conflicts and exceptions

### Outputs
```json
{
  "request_id": "req_123456",
  "final_classification": {
    "category_id": "account_mgmt",
    "category_name": "Account Management",
    "confidence": 0.87,
    "rule_applied": "primary_intent_priority"
  },
  "routing_decision": {
    "queue": "account_services",
    "priority": "normal",
    "sla_hours": 24,
    "requires_human_review": false
  },
  "business_context": {
    "customer_segment": "retail",
    "urgency_detected": false,
    "escalation_required": false
  },
  "rule_execution_log": [
    {
      "rule_id": "multi_category_handler",
      "executed": true,
      "outcome": "primary_category_selected"
    }
  ]
}
```

---

## 3. Data Validation Module

### Inputs
- **Classification Results**: Final output from Business Rules Module
- **Original Request Data**: Raw request and metadata for validation
- **Validation Configuration**:
  - Quality thresholds and benchmarks
  - Expected category distributions
  - Performance baselines
  - Drift detection parameters

### Processing
- **Classification Quality Validation**:
  - Verify classification completeness
  - Check confidence score ranges
  - Validate category assignment logic
- **Data Quality Checks**:
  - Ensure required fields are populated
  - Validate data format and structure
  - Check for missing or corrupted information
- **Performance Monitoring**:
  - Compare against accuracy benchmarks
  - Track response times and throughput
  - Monitor API usage and costs
- **Drift Detection**:
  - Analyze category distribution patterns
  - Compare against historical baselines
  - Detect unusual request patterns or volumes
- **Anomaly Detection**:
  - Identify outlier classifications
  - Flag unexpected confidence patterns
  - Detect potential taxonomy gaps
- **Metrics Calculation**:
  - Update real-time performance metrics
  - Calculate category usage statistics
  - Generate quality scores and trends

### Outputs
```json
{
  "request_id": "req_123456",
  "validation_status": "passed",
  "quality_metrics": {
    "classification_quality_score": 0.92,
    "data_completeness_score": 1.0,
    "processing_time_score": 0.88
  },
  "validation_checks": [
    {
      "check_name": "confidence_threshold",
      "status": "passed",
      "value": 0.87,
      "threshold": 0.6
    },
    {
      "check_name": "category_validity",
      "status": "passed",
      "details": "Category exists in current taxonomy"
    }
  ],
  "alerts": [],
  "performance_impact": {
    "category_distribution_updated": true,
    "drift_score": 0.02,
    "anomaly_detected": false
  }
}
```

---

## Module Integration Flow

```
Request Input
      ↓
┌─────────────────┐
│ Categorization  │ → Category predictions + confidence
│ Module          │
└─────────────────┘
      ↓
┌─────────────────┐
│ Business Rules  │ → Final classification + routing
│ Module          │
└─────────────────┘
      ↓
┌─────────────────┐
│ Data Validation │ → Validated results + quality metrics
│ Module          │
└─────────────────┘
      ↓
Final Response
```

## Cross-Module Dependencies

### Configuration Dependencies
- **Tenant Configuration**: All modules require bank-specific settings
- **Taxonomy Management**: Categorization and Business Rules modules
- **Performance Baselines**: Data Validation module

### Data Flow Dependencies
- **Sequential Processing**: Each module depends on the previous module's output
- **Feedback Loops**: Data Validation feeds back to improve Categorization accuracy
- **Monitoring Integration**: All modules contribute to platform-wide monitoring

## Benefits of This Modular Approach

### Scalability
- **Independent scaling** of each processing stage
- **Bank-specific optimization** without affecting other tenants
- **Easy addition** of new processing steps

### Maintainability
- **Clear separation** of concerns and responsibilities
- **Isolated testing** and deployment of individual modules
- **Standardized interfaces** between modules

### Flexibility
- **Configurable processing** based on bank requirements
- **Optional module bypass** for specific scenarios
- **Easy integration** of new business logic or validation rules