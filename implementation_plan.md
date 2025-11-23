# Implementation Plan: Unstructured2SQL System

## Executive Summary

Build a system that automatically analyzes unstructured document collections, identifies business domains, generates appropriate SQL schemas, and extracts structured data - all without pre-configuration.

## System Architecture Overview

### High-Level Design

The system is divided into 8 major subsystems:

1. **Document Processing** - Handles file uploads, parsing, and text extraction
2. **Domain Discovery** - Analyzes content to identify business domain
3. **Schema Generation** - Creates SQL table schemas based on domain
4. **Data Extraction** - Extracts and structures data from documents
5. **Schema Validation** - User review and refinement interface
6. **Database Interface** - Manages SQL database operations
7. **Reporting & Analytics** - Provides insights and exports
8. **Orchestration** - Coordinates workflow and job management

---

## Technology Stack

> [!IMPORTANT]
> **Core Framework & Language**
> - **Language**: Python 3.10+
> - **Async Framework**: asyncio for parallel processing
> - **CLI Framework**: Click or argparse
> - **Web Framework** (optional): FastAPI for REST API

> [!IMPORTANT]
> **AI/ML Components**
> - **NLP**: spaCy with pre-trained models
> - **NER**: spaCy's Named Entity Recognition
> - **Classification**: scikit-learn or transformers (BERT-based)
> - **LLM Integration**: OpenAI/Anthropic for schema generation and entity extraction
> - **Embeddings**: sentence-transformers for domain similarity

> [!IMPORTANT]
> **Database Support**
> - **SQLite**: For local/testing
> - **PostgreSQL**: Primary production database
> - **MySQL**: Optional support
> - **SQLAlchemy**: ORM and connection management

> [!IMPORTANT]
> **Document Processing**
> - **PDF**: pypdf or pdfplumber
> - **DOCX**: python-docx
> - **CSV**: pandas
> - **JSON**: built-in json module
> - **HTML**: BeautifulSoup4

---

## Proposed Changes

### Subsystem 1: Document Processing

#### [NEW] [document_loader.py](file:///c:/projects/unstructured2sql/document_loader.py)

Document upload and validation handler:
- File format validation
- Size limits enforcement (50MB per file, 5GB batch)
- Batch management (1-10,000 documents)
- Metadata extraction (filename, size, type, upload time)

#### [NEW] [parsers/base_parser.py](file:///c:/projects/unstructured2sql/parsers/base_parser.py)

Abstract base class for document parsers with standard interface.

#### [NEW] [parsers/pdf_parser.py](file:///c:/projects/unstructured2sql/parsers/pdf_parser.py)

PDF text extraction using pypdf or pdfplumber with table detection.

#### [NEW] [parsers/docx_parser.py](file:///c:/projects/unstructured2sql/parsers/docx_parser.py)

DOCX document parsing preserving structure and tables.

#### [NEW] [parsers/csv_parser.py](file:///c:/projects/unstructured2sql/parsers/csv_parser.py)

CSV file parsing with delimiter detection and header inference.

#### [NEW] [parsers/json_parser.py](file:///c:/projects/unstructured2sql/parsers/json_parser.py)

JSON document flattening and structure analysis.

#### [NEW] [parsers/html_parser.py](file:///c:/projects/unstructured2sql/parsers/html_parser.py)

HTML parsing with text extraction and table detection.

#### [NEW] [text_processor.py](file:///c:/projects/unstructured2sql/text_processor.py)

Text cleaning, normalization, and encoding detection.

---

### Subsystem 2: Domain Discovery

#### [NEW] [domain_classifier.py](file:///c:/projects/unstructured2sql/domain_classifier.py)

Main domain classification engine:
- Multi-document content aggregation
- Feature extraction (keywords, entities, patterns)
- Domain classification with confidence scores
- Support for domains: reviews, invoices, contracts, HR records, emails, etc.
- Manual override capability

#### [NEW] [entity_extractor.py](file:///c:/projects/unstructured2sql/entity_extractor.py)

Named Entity Recognition using spaCy:
- Extract persons, organizations, dates, money, locations
- Custom entity types per domain
- Entity frequency analysis
- Entity relationship detection

#### [NEW] [pattern_detector.py](file:///c:/projects/unstructured2sql/pattern_detector.py)

Pattern recognition for domain-specific structures:
- Invoice patterns (totals, line items, dates)
- Review patterns (ratings, product names)
- Contract patterns (parties, terms, dates)
- Email patterns (sender, recipient, subject)

#### [NEW] [domain_templates.py](file:///c:/projects/unstructured2sql/domain_templates.py)

Pre-defined domain templates with common schemas:
- Product Reviews template
- Invoices template
- Contracts template
- HR Records template
- Email/Communication template
- Survey Responses template

---

### Subsystem 3: Schema Generation

#### [NEW] [schema_generator.py](file:///c:/projects/unstructured2sql/schema_generator.py)

Main schema generation orchestrator:
- Entity-to-table mapping
- Field identification from extracted entities
- Data type inference
- Relationship detection (one-to-many, many-to-many)
- SQL DDL generation with comments

#### [NEW] [type_inferrer.py](file:///c:/projects/unstructured2sql/type_inferrer.py)

Intelligent data type inference:
- Analyze sample values to determine types
- Support for: TEXT, INTEGER, DECIMAL, DATE, DATETIME, BOOLEAN, JSON
- Handle nullable vs non-nullable
- Suggest appropriate precision for DECIMAL
- Detect enumerated types

#### [NEW] [relationship_detector.py](file:///c:/projects/unstructured2sql/relationship_detector.py)

Detect relationships between entities:
- Identify parent-child relationships (e.g., invoice → line items)
- Suggest foreign keys
- Detect many-to-many relationships requiring junction tables
- Name junction tables appropriately

#### [NEW] [naming_convention.py](file:///c:/projects/unstructured2sql/naming_convention.py)

Enforce SQL naming conventions:
- Snake_case for table and column names
- Singular vs plural table names
- Standard metadata fields (id, created_at, updated_at, source_document)
- Index naming conventions

#### [NEW] [ddl_generator.py](file:///c:/projects/unstructured2sql/ddl_generator.py)

Generate SQL CREATE TABLE statements:
- Support SQLite, PostgreSQL, MySQL syntax
- Add PRIMARY KEY, FOREIGN KEY, INDEX
- Include helpful comments
- Generate ALTER TABLE for relationships

---

### Subsystem 4: Data Extraction

#### [NEW] [field_extractor.py](file:///c:/projects/unstructured2sql/field_extractor.py)

Extract field values from documents:
- Use domain-specific extraction patterns
- LLM-based extraction for unstructured fields
- Handle multi-value fields
- Extract nested/hierarchical data

#### [NEW] [data_normalizer.py](file:///c:/projects/unstructured2sql/data_normalizer.py)

Normalize and clean extracted data:
- Date parsing and standardization
- Number formatting
- Text cleaning (trim, case normalization)
- Boolean value normalization
- Handle currency symbols and units

#### [NEW] [data_validator.py](file:///c:/projects/unstructured2sql/data_validator.py)

Validate data before insertion:
- Type checking
- Format validation (emails, phone numbers, dates)
- Range validation
- Required field checking
- Custom validation rules per domain

#### [NEW] [duplicate_detector.py](file:///c:/projects/unstructured2sql/duplicate_detector.py)

Detect and handle duplicate records:
- Fuzzy matching for text fields
- Exact matching for IDs
- Configurable duplicate resolution (skip, update, create version)
- Deduplication reports

#### [NEW] [missing_data_handler.py](file:///c:/projects/unstructured2sql/missing_data_handler.py)

Handle missing or incomplete data:
- Default value strategies
- Nullable field handling
- Partial record insertion
- Missing data reports

---

### Subsystem 5: Schema Validation & Refinement

#### [NEW] [schema_editor.py](file:///c:/projects/unstructured2sql/schema_editor.py)

Interactive schema editing interface:
- Display schema in readable format
- Allow field add/remove/modify
- Update data types
- Modify constraints
- Rename tables/columns

#### [NEW] [schema_validator.py](file:///c:/projects/unstructured2sql/schema_validator.py)

Validate schemas against SQL standards:
- Check naming conventions
- Validate data types
- Ensure primary keys exist
- Validate foreign key references
- Check for SQL reserved words

#### [NEW] [sample_data_previewer.py](file:///c:/projects/unstructured2sql/sample_data_previewer.py)

Preview sample data in proposed schema:
- Show first N records in each table
- Highlight data quality issues
- Display field population rates
- Show data type mismatches

#### [NEW] [suggestion_engine.py](file:///c:/projects/unstructured2sql/suggestion_engine.py)

Suggest schema improvements:
- Recommend indexes based on data patterns
- Suggest additional fields
- Identify redundant fields
- Propose normalization improvements

---

### Subsystem 6: Database Interface

#### [NEW] [db_connector.py](file:///c:/projects/unstructured2sql/db_connector.py)

Database connection manager:
- Support SQLite, PostgreSQL, MySQL
- Connection pooling
- Transaction management
- Error handling and retries

#### [NEW] [schema_migrator.py](file:///c:/projects/unstructured2sql/schema_migrator.py)

Handle schema versioning and migrations:
- Track schema versions
- Generate migration scripts
- Apply migrations
- Rollback support

#### [NEW] [data_inserter.py](file:///c:/projects/unstructured2sql/data_inserter.py)

Bulk data insertion with transactions:
- Batch insert optimization
- Transaction support for consistency
- Error handling per record
- Incremental updates
- Upsert support

#### [NEW] [backup_manager.py](file:///c:/projects/unstructured2sql/backup_manager.py)

Backup and rollback capabilities:
- Pre-operation backups
- Point-in-time recovery
- Backup to file
- Restore from backup

---

### Subsystem 7: Reporting & Analytics

#### [NEW] [metrics_collector.py](file:///c:/projects/unstructured2sql/metrics_collector.py)

Collect processing metrics:
- Documents processed count
- Processing time statistics
- Success/failure rates
- Domain detection accuracy
- Extraction accuracy estimates

#### [NEW] [quality_analyzer.py](file:///c:/projects/unstructured2sql/quality_analyzer.py)

Analyze data quality:
- Field population rates
- Null value analysis
- Data type consistency
- Outlier detection
- Completeness scores

#### [NEW] [export_engine.py](file:///c:/projects/unstructured2sql/export_engine.py)

Export data in various formats:
- CSV export
- JSON export
- SQL dump export
- Excel export (optional)
- Filtered exports

#### [NEW] [report_generator.py](file:///c:/projects/unstructured2sql/report_generator.py)

Generate processing reports:
- Summary statistics
- Error logs
- Warnings and recommendations
- Field mapping reports
- Quality assessment reports

---

### Subsystem 8: Orchestration Layer

#### [NEW] [workflow_coordinator.py](file:///c:/projects/unstructured2sql/workflow_coordinator.py)

Main workflow orchestrator:
- Coordinate all subsystems
- Implement 5-step user workflow
- Error recovery and retry logic
- State management

#### [NEW] [job_manager.py](file:///c:/projects/unstructured2sql/job_manager.py)

Job queue and processing:
- Async job processing
- Job status tracking
- Progress updates
- Job cancellation
- Resumable jobs

#### [NEW] [progress_tracker.py](file:///c:/projects/unstructured2sql/progress_tracker.py)

Real-time progress tracking:
- Step-by-step progress
- Percentage completion
- ETA calculation
- Detailed status messages

---

### Core Infrastructure

#### [NEW] [config.py](file:///c:/projects/unstructured2sql/config.py)

Configuration management:
- Database connection settings
- File size limits
- Batch size limits
- AI/ML model configurations
- Logging levels
- Export settings

#### [NEW] [logger.py](file:///c:/projects/unstructured2sql/logger.py)

Centralized logging:
- Structured logging
- Different log levels per module
- Log to file and console
- Audit trail logging

#### [NEW] [exceptions.py](file:///c:/projects/unstructured2sql/exceptions.py)

Custom exception classes:
- DocumentProcessingError
- DomainClassificationError
- SchemaGenerationError
- DataExtractionError
- ValidationError
- DatabaseError

#### [NEW] [utils.py](file:///c:/projects/unstructured2sql/utils.py)

Utility functions:
- File handling helpers
- Text processing utilities
- Date/time utilities
- String manipulation

---

### User Interfaces

#### [NEW] [cli.py](file:///c:/projects/unstructured2sql/cli.py)

Command-line interface:
- Upload documents command
- Process documents command
- View schema command
- Edit schema command
- Extract data command
- Export data command
- System status command

#### [NEW] [api.py](file:///c:/projects/unstructured2sql/api.py) (Optional)

REST API using FastAPI:
- Upload endpoints
- Processing endpoints
- Schema endpoints
- Data export endpoints
- Status endpoints

---

### Configuration Files

#### [NEW] [requirements.txt](file:///c:/projects/unstructured2sql/requirements.txt)

Python dependencies including spaCy, SQLAlchemy, pandas, pypdf, etc.

#### [NEW] [.env.example](file:///c:/projects/unstructured2sql/.env.example)

Environment variables template for API keys and database connections.

#### [NEW] [pyproject.toml](file:///c:/projects/unstructured2sql/pyproject.toml)

Project metadata and build configuration.

---

## Testing Strategy

### Unit Tests

Create tests for each module:

#### [NEW] [tests/test_parsers.py](file:///c:/projects/unstructured2sql/tests/test_parsers.py)
- Test each document parser with sample files
- Verify text extraction accuracy
- Test error handling

#### [NEW] [tests/test_domain_classifier.py](file:///c:/projects/unstructured2sql/tests/test_domain_classifier.py)
- Test domain detection with labeled samples
- Verify confidence scores
- Test edge cases

#### [NEW] [tests/test_schema_generator.py](file:///c:/projects/unstructured2sql/tests/test_schema_generator.py)
- Test schema generation for each domain
- Verify data type inference
- Test relationship detection

#### [NEW] [tests/test_field_extractor.py](file:///c:/projects/unstructured2sql/tests/test_field_extractor.py)
- Test field extraction accuracy
- Test with incomplete data
- Test normalization

#### [NEW] [tests/test_db_operations.py](file:///c:/projects/unstructured2sql/tests/test_db_operations.py)
- Test database connections
- Test insert/update operations
- Test transaction rollback

### Integration Tests

#### [NEW] [tests/test_end_to_end.py](file:///c:/projects/unstructured2sql/tests/test_end_to_end.py)
- Complete workflow test: upload → domain detection → schema generation → extraction → database
- Test with multiple domains
- Test batch processing

### Performance Tests

#### [NEW] [tests/test_performance.py](file:///c:/projects/unstructured2sql/tests/test_performance.py)
- Test 100 document processing time (<5 minutes)
- Test schema generation speed (<30 seconds)
- Test large file handling (50MB)
- Test concurrent job processing

### Accuracy Tests

#### [NEW] [tests/test_accuracy.py](file:///c:/projects/unstructured2sql/tests/test_accuracy.py)
- Domain detection accuracy (target: >90%)
- Schema field relevance (target: >90%)
- Data extraction accuracy (target: >85%)
- Use labeled test datasets

---

## Documentation

#### [NEW] [ARCHITECTURE.md](file:///c:/projects/unstructured2sql/ARCHITECTURE.md)

System architecture with diagrams showing:
- System overview diagram
- Subsystem interaction diagram
- Data flow diagrams
- Component deployment diagram

#### [NEW] [API_DOCS.md](file:///c:/projects/unstructured2sql/API_DOCS.md)

API documentation (if API built):
- Endpoint reference
- Request/response examples
- Authentication
- Error codes

#### [NEW] [USER_GUIDE.md](file:///c:/projects/unstructured2sql/USER_GUIDE.md)

User documentation:
- Getting started guide
- Step-by-step workflows
- Examples for each use case
- Troubleshooting

#### [NEW] [DEVELOPER_GUIDE.md](file:///c:/projects/unstructured2sql/DEVELOPER_GUIDE.md)

Developer documentation:
- Setup instructions
- Architecture overview
- Module descriptions
- Extension points
- Contributing guidelines

#### [NEW] [README.md](file:///c:/projects/unstructured2sql/README.md)

Project overview and quick start.

---

## Development Phases

### Phase 1: Core Pipeline (Weeks 1-3)
1. Set up project structure and dependencies
2. Implement document parsers (PDF, TXT, DOCX, CSV)
3. Implement basic domain classifier
4. Implement schema generator for 2-3 domains
5. Implement basic field extractor
6. Implement SQLite database interface
7. Create end-to-end CLI workflow

### Phase 2: Advanced Features (Weeks 4-6)
1. Enhance domain classifier with more domains
2. Implement relationship detection
3. Add schema validation and editing
4. Implement data normalizer and validator
5. Add duplicate detection
6. Implement PostgreSQL/MySQL support
7. Add reporting and analytics

### Phase 3: Polish & Testing (Weeks 7-8)
1. Comprehensive testing (unit, integration, performance)
2. Documentation completion
3. Performance optimization
4. Error handling improvements
5. User feedback integration
6. Beta testing

### Phase 4: Production Ready (Week 9)
1. Security hardening
2. Deployment guide
3. Production database setup
4. Monitoring and logging
5. Final documentation

---

## Verification Plan

### Automated Tests
```bash
# Run all tests
pytest tests/ -v

# Run specific test suites
pytest tests/test_accuracy.py -v
pytest tests/test_performance.py -v
pytest tests/test_end_to_end.py -v
```

### Manual Verification

1. **Domain Detection Test**:
   - Prepare 50 documents from 5 different domains
   - Run domain classification
   - Verify >90% accuracy

2. **Schema Generation Test**:
   - Generate schemas for each domain
   - Manually review field relevance
   - Verify >90% fields are relevant

3. **Data Extraction Test**:
   - Extract data from labeleddataset
   - Compare with ground truth
   - Verify >85% extraction accuracy

4. **Performance Test**:
   - Process 100 documents
   - Measure time (<5 minutes target)
   - Measure schema generation time (<30 seconds)

5. **End-to-End Workflow**:
   - Complete workflow from upload to export
   - Verify all steps work smoothly
   - Check data quality in final database

---

## Success Metrics

| Metric | Target | Measurement Method |
|--------|--------|-------------------|
| Domain Detection Accuracy | >90% | Labeled test set |
| Schema Field Relevance | >90% | Manual review |
| Data Extraction Accuracy | >85% | Ground truth comparison |
| 100 Doc Processing Time | <5 min | Performance test |
| Schema Generation Time | <30 sec | Performance test |
| User Schema Modification Rate | <10% | Usage analytics |

---

## Risks & Mitigation

| Risk | Mitigation |
|------|------------|
| Inaccurate domain detection | Implement confidence thresholds + manual override |
| Poor extraction quality | Multi-stage validation + user review |
| Performance issues | Parallel processing + async operations |
| Complex schema needs | Interactive refinement interface |
| Data privacy | Encryption + local processing option |

---

## Next Steps After Approval

1. Set up project structure
2. Install dependencies and configure environment
3. Implement Phase 1: Core Pipeline
4. Create test datasets for 5 domains
5. Build and test document parsers
6. Implement domain classifier
7. Build schema generator
8. Create end-to-end workflow
