# Unstructured2SQL - System Architecture

## Table of Contents
- [System Overview](#system-overview)
- [Architecture Diagrams](#architecture-diagrams)
- [Subsystems](#subsystems)
- [Data Flow](#data-flow)
- [Component Details](#component-details)
- [Testing Strategy](#testing-strategy)
- [Deployment](#deployment)

---

## System Overview

Unstructured2SQL automatically analyzes unstructured document collections, discovers their business domain, generates appropriate SQL database schemas, and extracts structured data.

### Key Capabilities

- **Domain Discovery**: Automatically identifies business domain (reviews, invoices, contracts, HR, etc.)
- **Schema Generation**: Creates optimized SQL table structures with relationships
- **Data Extraction**: Extracts and populates structured data from unstructured documents
- **Multi-Format Support**: PDF, DOCX, TXT, CSV, JSON, HTML
- **Multi-Database Support**: SQLite, PostgreSQL, MySQL

---

## Architecture Diagrams

### System Architecture Overview

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI[CLI Interface]
        API[REST API optional]
        WEB[Web UI optional]
    end
    
    subgraph "Orchestration Layer"
        WF[Workflow Coordinator]
        JM[Job Manager]
        PT[Progress Tracker]
    end
    
    subgraph "Core Processing Layer"
        DP[Document Processing]
        DD[Domain Discovery]
        SG[Schema Generation]
        DE[Data Extraction]
        SV[Schema Validation]
    end
    
    subgraph "Data Layer"
        DBC[DB Connector]
        SM[Schema Migrator]
        DI[Data Inserter]
        BM[Backup Manager]
    end
    
    subgraph "Analytics Layer"
        MC[Metrics Collector]
        QA[Quality Analyzer]
        EE[Export Engine]
        RG[Report Generator]
    end
    
    subgraph "External Storage"
        SQLITE[(SQLite)]
        POSTGRES[(PostgreSQL)]
        MYSQL[(MySQL)]
    end
    
    CLI --> WF
    API --> WF
    WEB --> WF
    
    WF --> DP
    WF --> DD
    WF --> SG
    WF --> DE
    WF --> SV
    
    WF --> JM
    WF --> PT
    
    DE --> DBC
    SV --> DBC
    DBC --> SM
    DBC --> DI
    DBC --> BM
    
    DBC --> SQLITE
    DBC --> POSTGRES
    DBC --> MYSQL
    
    WF --> MC
    WF --> QA
    QA --> EE
    MC --> RG
    
    style WF fill:#4285f4,color:#fff
    style DBC fill:#34a853,color:#fff
    style DD fill:#fbbc04
```

### 5-Step User Workflow

```mermaid
sequenceDiagram
    participant U as User
    participant S as System
    participant DP as Document Processing
    participant DD as Domain Discovery
    participant SG as Schema Generator
    participant DE as Data Extractor
    participant DB as Database
    
    Note over U,DB: Step 1: Upload Documents
    U->>S: Upload document batch
    S->>DP: Validate & parse files
    DP->>DP: Extract text from all formats
    DP-->>S: Parsed documents ready
    S-->>U: Upload successful
    
    Note over U,DB: Step 2: Domain Discovery
    S->>DD: Analyze documents
    DD->>DD: Extract entities & patterns
    DD->>DD: Classify domain
    DD-->>S: Domain + confidence score
    S-->>U: Present domain classification
    U->>S: Confirm or override domain
    
    Note over U,DB: Step 3: Schema Generation
    S->>SG: Generate schema for domain
    SG->>SG: Map entities to tables
    SG->>SG: Infer data types
    SG->>SG: Detect relationships
    SG-->>S: Proposed SQL schema
    S-->>U: Present schema
    U->>S: Review & modify schema
    U->>S: Approve schema
    
    Note over U,DB: Step 4: Data Extraction
    S->>DE: Extract data from documents
    DE->>DE: Parse fields per document
    DE->>DE: Normalize & validate
    DE->>DE: Detect duplicates
    DE->>DB: Bulk insert data
    DB-->>DE: Insert complete
    DE-->>S: Extraction logs
    S-->>U: Real-time progress updates
    
    Note over U,DB: Step 5: Validation & Export
    S->>S: Calculate quality metrics
    S-->>U: Show data quality report
    U->>S: Request export
    S-->>U: Export data (CSV/JSON/SQL)
```

### Subsystem Architecture

```mermaid
graph LR
    subgraph "1. Document Processing"
        DL[Document Loader]
        PP[Parser Factory]
        PDF[PDF Parser]
        DOCX[DOCX Parser]
        CSV[CSV Parser]
        TP[Text Processor]
        
        DL --> PP
        PP --> PDF
        PP --> DOCX
        PP --> CSV
        PDF --> TP
        DOCX --> TP
        CSV --> TP
    end
    
    subgraph "2. Domain Discovery"
        DC[Domain Classifier]
        EE[Entity Extractor]
        PD[Pattern Detector]
        DT[Domain Templates]
        
        DC --> EE
        DC --> PD
        DC --> DT
    end
    
    subgraph "3. Schema Generation"
        SGC[Schema Generator]
        TI[Type Inferrer]
        RD[Relationship Detector]
        NC[Naming Convention]
        DDL[DDL Generator]
        
        SGC --> TI
        SGC --> RD
        SGC --> NC
        SGC --> DDL
    end
    
    subgraph "4. Data Extraction"
        FE[Field Extractor]
        DN[Data Normalizer]
        DV[Data Validator]
        DupD[Duplicate Detector]
        MDH[Missing Data Handler]
        
        FE --> DN
        DN --> DV
        DV --> DupD
        DupD --> MDH
    end
    
    TP -.-> DC
    DDL -.-> FE
    
    style DC fill:#bbdefb
    style SGC fill:#c5e1a5
    style FE fill:#ffccbc
```

---

## Subsystems

### 1. Document Processing Subsystem

**Purpose**: Handle document uploads, validate formats, and extract text.

```mermaid
graph TD
    A[Upload Documents] --> B{Validate Format}
    B -->|Valid| C[Parse Document]
    B -->|Invalid| Z[Error: Unsupported Format]
    
    C --> D{Document Type}
    D -->|PDF| E[PDF Parser]
    D -->|DOCX| F[DOCX Parser]
    D -->|CSV| G[CSV Parser]
    D -->|JSON| H[JSON Parser]
    D -->|HTML| I[HTML Parser]
    D -->|TXT| J[Text Parser]
    
    E --> K[Text Extraction]
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L[Encoding Detection]
    L --> M[Text Normalization]
    M --> N[Metadata Extraction]
    N --> O[Document Ready]
    
    style C fill:#90caf9
    style O fill:#c8e6c9
```

**Key Components:**
- `document_loader.py` - File upload and validation
- `parsers/*.py` - Format-specific parsers
- `text_processor.py` - Text cleaning and normalization

### 2. Domain Discovery Subsystem

**Purpose**: Analyze documents to identify business domain.

```mermaid
graph TD
    A[Parsed Documents] --> B[Content Aggregation]
    B --> C[Entity Extraction NER]
    B --> D[Pattern Detection]
    
    C --> E[Entity Frequency Analysis]
    D --> F[Structural Pattern Analysis]
    
   E --> G[Feature Vector Creation]
    F --> G
    
    G --> H{Classification Model}
    H -->|Reviews| I1[Product Reviews Domain]
    H -->|Invoices| I2[Financial/Invoices Domain]
    H -->|Contracts| I3[Legal/Contracts Domain]
    H -->|HR| I4[HR Records Domain]
    H -->|Emails| I5[Communication Domain]
    H -->|Other| I6[Generic Domain]
    
    I1 --> J[Confidence Score]
    I2 --> J
    I3 --> J
    I4 --> J
    I5 --> J
    I6 --> J
    
    J --> K{Confidence > 70%}
    K -->|Yes| L[Automatic Classification]
    K -->|No| M[Manual Override Required]
    
    style H fill:#bbdefb
    style L fill:#c8e6c9
    style M fill:#ffccbc
```

**Key Components:**
- `domain_classifier.py` - ML-based classification
- `entity_extractor.py` - Named Entity Recognition
- `pattern_detector.py` - Pattern matching
- `domain_templates.py` - Pre-defined domain schemas

**Domain Templates:**
1. **Product Reviews**: rating, product_name, reviewer, review_text, date
2. **Invoices**: invoice_id, vendor, amounts, line_items, dates
3. **Contracts**: parties, terms, dates, amounts, clauses
4. **HR Records**: employee_id, name, department, salary, dates
5. **Emails**: sender, recipient, subject, body, date, attachments

### 3. Schema Generation Subsystem

**Purpose**: Create SQL table schemas based on identified domain.

```mermaid
graph TD
    A[Domain + Entities] --> B[Entity-to-Table Mapping]
    
    B --> C[Identify Core Tables]
    C --> D[Identify Relationship Tables]
    
    D --> E[Field Identification]
    E --> F[Sample Data Analysis]
    
    F --> G[Data Type Inference]
    G --> H{Field Type}
    H -->|Numeric| I1[INTEGER/DECIMAL]
    H -->|Text| I2[TEXT/VARCHAR]
    H -->|Date| I3[DATE/DATETIME]
    H -->|Boolean| I4[BOOLEAN]
    H -->|Enum| I5[VARCHAR + CHECK]
    
    I1 --> J[Field Definition]
    I2 --> J
    I3 --> J
    I4 --> J
    I5 --> J
    
    J --> K[Relationship Detection]
    K --> L{Relationship Type}
    L -->|1-to-many| M1[Foreign Key]
    L -->|many-to-many| M2[Junction Table]
    L -->|1-to-1| M3[Foreign Key + Unique]
    
    M1 --> N[Constraint Definition]
    M2 --> N
    M3 --> N
    
    N --> O[Index Suggestions]
    O --> P[Naming Convention Apply]
    P --> Q[DDL Generation]
    
    Q --> R[SQL CREATE TABLE]
    
    style B fill:#90caf9
    style G fill:#ffccbc
    style Q fill:#c8e6c9
```

**Key Components:**
- `schema_generator.py` - Main orchestrator
- `type_inferrer.py` - Intelligent type detection
- `relationship_detector.py` - FK and relationship discovery
- `naming_convention.py` - SQL naming standards
- `ddl_generator.py` - SQL DDL creation

**Data Type Inference Logic:**
```
Sample Values → Analysis → Type Decision
----------------
"123", "456" → All numeric → INTEGER
"12.99", "45.50" → Decimal → DECIMAL(10,2)
"2024-01-15" → Date format → DATE
"true", "false" → Boolean → BOOLEAN
"pending", "approved" → Enum → VARCHAR with CHECK
```

### 4. Data Extraction Subsystem

**Purpose**: Extract structured data from documents and populate tables.

```mermaid
graph TD
    A[Documents + Schema] --> B{Field Extraction Strategy}
    
    B -->|Structured| C1[Pattern-Based Extraction]
    B -->|Unstructured| C2[LLM-Based Extraction]
    
    C1 --> D[Raw Field Values]
    C2 --> D
    
    D --> E[Data Normalization]
    E --> F{Normalize Type}
    F -->|Date| F1[Parse & Standardize]
    F -->|Number| F2[Remove Formatting]
    F -->|Text| F3[Trim & Clean]
    F -->|Boolean| F4[Standardize True/False]
    
    F1 --> G[Validation]
    F2 --> G
    F3 --> G
    F4 --> G
    
    G --> H{Valid?}
    H -->|No| I[Error Log]
    H -->|Yes| J[Duplicate Check]
    
    J --> K{Duplicate?}
    K -->|Yes| L{Resolution Strategy}
    L -->|Skip| M[Skip Record]
    L -->|Update| N[Update Existing]
    L -->|Version| O[Create Version]
    
    K -->|No| P[Missing Data Check]
    
    P --> Q{Has Nulls?}
    Q -->|Yes| R[Apply Defaults]
    Q -->|No| S[Ready for Insert]
    R --> S
    
    N --> S
    O --> S
    
    S --> T[Batch Insert Queue]
    
    style D fill:#90caf9
    style G fill:#ffccbc
    style S fill:#c8e6c9
```

**Key Components:**
- `field_extractor.py` - Multi-strategy extraction
- `data_normalizer.py` - Format standardization
- `data_validator.py` - Type and format validation
- `duplicate_detector.py` - Fuzzy and exact matching
- `missing_data_handler.py` - Default value strategies

### 5. Schema Validation & Refinement Subsystem

**Purpose**: Allow users to review and refine generated schemas.

```mermaid
graph LR
    A[Generated Schema] --> B[Schema Viewer]
    B --> C{User Action}
    
    C -->|Add Field| D1[Add Column]
    C -->|Remove Field| D2[Remove Column]
    C -->|Modify Type| D3[Change Data Type]
    C -->|Rename| D4[Rename Table/Column]
    C -->|Add Constraint| D5[Add PK/FK/Index]
    C -->|Approve| E[Finalize Schema]
    
    D1 --> F[Validation]
    D2 --> F
    D3 --> F
    D4 --> F
    D5 --> F
    
    F --> G{Valid?}
    G -->|No| H[Show Error]
    H --> B
    G -->|Yes| I[Update Schema]
    I --> B
    
    E --> J[Sample Data Preview]
    J --> K{Looks Good?}
    K -->|No| B
    K -->|Yes| L[Schema Approved]
    
    style B fill:#90caf9
    style L fill:#c8e6c9
```

**Key Components:**
- `schema_editor.py` - Interactive editing interface
- `schema_validator.py` - SQL standards validation
- `sample_data_previewer.py` - Data preview
- `suggestion_engine.py` - Improvement suggestions

### 6. Database Interface Subsystem

**Purpose**: Manage database connections and operations.

```mermaid
graph TD
    A[Database Operations] --> B{Database Type}
    
    B -->|SQLite| C1[SQLite Connector]
    B -->|PostgreSQL| C2[PostgreSQL Connector]
    B -->|MySQL| C3[MySQL Connector]
    
    C1 --> D[Connection Pool]
    C2 --> D
    C3 --> D
    
    D --> E{Operation}
    
    E -->|Schema Creation| F1[Create Tables]
    E -->|Data Insert| F2[Bulk Insert]
    E -->|Schema Update| F3[ALTER TABLE]
    E -->|Backup| F4[Export/Dump]
    E -->|Restore| F5[Import/Restore]
    
    F1 --> G[Transaction Manager]
    F2 --> G
    F3 --> G
    
    G --> H{Success?}
    H -->|No| I[Rollback]
    H -->|Yes| J[Commit]
    
    I --> K[Error Handling]
    J --> L[Operation Complete]
    
    F4 --> M[Backup File]
    F5 --> N[Restore from File]
    
    style D fill:#90caf9
    style J fill:#c8e6c9
    style I fill:#ffccbc
```

**Key Components:**
- `db_connector.py` - Multi-database support
- `schema_migrator.py` - Version control for schemas
- `data_inserter.py` - Optimized bulk operations
- `backup_manager.py` - Backup and restore

### 7. Reporting & Analytics Subsystem

**Purpose**: Provide insights and export capabilities.

```mermaid
graph TD
    A[Processing Complete] --> B[Metrics Collection]
    
    B --> C[Processing Statistics]
    C --> C1[Documents Processed]
    C --> C2[Processing Time]
    C --> C3[Success/Failure Rates]
    
    B --> D[Quality Analysis]
    D --> D1[Field Population %]
    D --> D2[Null Value Analysis]
    D --> D3[Data Type Consistency]
    D --> D4[Outlier Detection]
    
    C1 --> E[Report Generation]
    C2 --> E
    C3 --> E
    D1 --> E
    D2 --> E
    D3 --> E
    D4 --> E
    
    E --> F[Summary Report]
    F --> G{Export Format}
    
    G -->|CSV| H1[CSV Export]
    G -->|JSON| H2[JSON Export]
    G -->|SQL Dump| H3[SQL Export]
    G -->|Excel| H4[Excel Export]
    
    B --> I[Error Logging]
    I --> J[Error Report]
    
    style E fill:#90caf9
    style F fill:#c8e6c9
```

**Key Components:**
- `metrics_collector.py` - Statistics tracking
- `quality_analyzer.py` - Data quality assessment
- `export_engine.py` - Multi-format export
- `report_generator.py` - Report creation

### 8. Orchestration Layer

**Purpose**: Coordinate all subsystems and manage workflow.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Uploading: User uploads docs
    
    Uploading --> Parsing: Files validated
    Parsing --> DomainDiscovery: Text extracted
    
    DomainDiscovery --> AwaitingDomainConfirmation: Domain detected
    AwaitingDomainConfirmation --> SchemaGeneration: Domain confirmed
    
    SchemaGeneration --> AwaitingSchemaApproval: Schema generated
    AwaitingSchemaApproval --> SchemaGeneration: User modifies
    AwaitingSchemaApproval --> DataExtraction: Schema approved
    
    DataExtraction --> QualityAnalysis: Data extracted
    QualityAnalysis --> Complete: Analysis done
    
    Complete --> Exporting: Export requested
    Exporting --> [*]
    
    Uploading --> Error: Validation failed
    Parsing --> Error: Parse error
    DomainDiscovery --> Error: Classification failed
    DataExtraction --> Error: Extraction failed
    
    Error --> Idle: Reset
```

**Key Components:**
- `workflow_coordinator.py` - State machine implementation
- `job_manager.py` - Async job processing
- `progress_tracker.py` - Real-time updates

---

## Data Flow

### Complete Data Flow Diagram

```mermaid
flowchart TD
    START([User Uploads Documents]) --> VALIDATE{Validate Files}
    VALIDATE -->|Invalid| ERR1[Error: Invalid Format]
    VALIDATE -->|Valid| PARSE[Parse All Documents]
    
    PARSE --> EXTRACT[Extract Text & Metadata]
    EXTRACT --> AGGREGATE[Aggregate Content]
    
    AGGREGATE --> NER[Named Entity Recognition]
    AGGREGATE --> PATTERN[Pattern Detection]
    
    NER --> CLASSIFY{Domain Classification}
    PATTERN --> CLASSIFY
    
    CLASSIFY --> CONF{Confidence > 70%}
    CONF -->|No| MANUAL[Manual Domain Selection]
    CONF -->|Yes| AUTO[Automatic Selection]
    
    MANUAL --> DOMAIN[Domain Confirmed]
    AUTO --> DOMAIN
    
    DOMAIN --> ENTITY_MAP[Map Entities to Tables]
    ENTITY_MAP --> TYPE_INF[Infer Data Types]
    TYPE_INF --> REL_DET[Detect Relationships]
    REL_DET --> GEN_DDL[Generate SQL DDL]
    
    GEN_DDL --> SHOW_SCHEMA[Show Schema to User]
    SHOW_SCHEMA --> USER_REVIEW{User Approves?}
    
    USER_REVIEW -->|No| EDIT[Edit Schema]
    EDIT --> SHOW_SCHEMA
    USER_REVIEW -->|Yes| CREATE_TABLES[Create Tables in DB]
    
    CREATE_TABLES --> EXTRACT_LOOP[For Each Document]
    EXTRACT_LOOP --> EXTRACT_FIELDS[Extract Field Values]
    EXTRACT_FIELDS --> NORMALIZE[Normalize Data]
    NORMALIZE --> VALIDATE_DATA{Validate Data}
    
    VALIDATE_DATA -->|Invalid| LOG_ERROR[Log Error]
    VALIDATE_DATA -->|Valid| CHECK_DUP{Check Duplicate}
    
    CHECK_DUP -->|Duplicate| HANDLE_DUP[Handle Duplicate]
    CHECK_DUP -->|Unique| INSERT[Insert into Database]
    
    HANDLE_DUP --> NEXT_DOC{More Docs?}
    INSERT --> NEXT_DOC
    LOG_ERROR --> NEXT_DOC
    
    NEXT_DOC -->|Yes| EXTRACT_LOOP
    NEXT_DOC -->|No| QUALITY[Calculate Quality Metrics]
    
    QUALITY --> REPORT[Generate Report]
    REPORT --> EXPORT{Export Requested?}
    
    EXPORT -->|Yes| EXPORT_DATA[Export Data]
    EXPORT -->|No| END([Complete])
    EXPORT_DATA --> END
    
    style DOMAIN fill:#c8e6c9
    style CREATE_TABLES fill:#90caf9
    style INSERT fill:#c8e6c9
    style END fill:#66bb6a,color:#fff
```

---

## Component Details

### Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| Language | Python 3.10+ | Main implementation |
| NLP | spaCy | Entity extraction, NER |
| ML | scikit-learn | Domain classification |
| LLM | OpenAI/Anthropic | Schema generation, extraction |
| Database ORM | SQLAlchemy | Multi-database support |
| PDF | pypdf/pdfplumber | PDF parsing |
| DOCX | python-docx | DOCX parsing |
| Data | pandas | CSV and data manipulation |
| Web Framework | FastAPI (optional) | REST API |
| CLI | Click | Command-line interface |
| Testing | pytest | Unit and integration tests |
| Async | asyncio | Parallel processing |

### Module Breakdown

```
unstructured2sql/
├── __init__.py
├── config.py                    # Configuration
├── exceptions.py                # Custom exceptions
├── logger.py                    # Logging
├── utils.py                     # Utilities
│
├── document_processing/         # Subsystem 1
│   ├── __init__.py
│   ├── document_loader.py
│   ├── text_processor.py
│   └── parsers/
│       ├── base_parser.py
│       ├── pdf_parser.py
│       ├── docx_parser.py
│       ├── csv_parser.py
│       ├── json_parser.py
│       └── html_parser.py
│
├── domain_discovery/            # Subsystem 2
│   ├── __init__.py
│   ├── domain_classifier.py
│   ├── entity_extractor.py
│   ├── pattern_detector.py
│   └── domain_templates.py
│
├── schema_generation/           # Subsystem 3
│   ├── __init__.py
│   ├── schema_generator.py
│   ├── type_inferrer.py
│   ├── relationship_detector.py
│   ├── naming_convention.py
│   └── ddl_generator.py
│
├── data_extraction/             # Subsystem 4
│   ├── __init__.py
│   ├── field_extractor.py
│   ├── data_normalizer.py
│   ├── data_validator.py
│   ├── duplicate_detector.py
│   └── missing_data_handler.py
│
├── schema_validation/           # Subsystem 5
│   ├── __init__.py
│   ├── schema_editor.py
│   ├── schema_validator.py
│   ├── sample_data_previewer.py
│   └── suggestion_engine.py
│
├── database/                    # Subsystem 6
│   ├── __init__.py
│   ├── db_connector.py
│   ├── schema_migrator.py
│   ├── data_inserter.py
│   └── backup_manager.py
│
├── reporting/                   # Subsystem 7
│   ├── __init__.py
│   ├── metrics_collector.py
│   ├── quality_analyzer.py
│   ├── export_engine.py
│   └── report_generator.py
│
├── orchestration/               # Subsystem 8
│   ├── __init__.py
│   ├── workflow_coordinator.py
│   ├── job_manager.py
│   └── progress_tracker.py
│
├── cli.py                       # CLI interface
├── api.py                       # REST API (optional)
│
└── tests/
    ├── test_parsers.py
    ├── test_domain_classifier.py
    ├── test_schema_generator.py
    ├── test_field_extractor.py
    ├── test_db_operations.py
    ├── test_end_to_end.py
    ├── test_performance.py
    └── test_accuracy.py
```

---

## Testing Strategy

### Test Pyramid

```mermaid
graph TD
    A[Test Pyramid] --> B[E2E Tests 10%]
    A --> C[Integration Tests 30%]
    A --> D[Unit Tests 60%]
    
    B --> B1[Full workflow tests]
    B --> B2[Multi-domain tests]
    
    C --> C1[Subsystem integration]
    C --> C2[Database operations]
    C --> C3[Extraction pipeline]
    
    D --> D1[Parser tests]
    D --> D2[Classifier tests]
    D --> D3[Validator tests]
    D --> D4[Utility tests]
    
    style B fill:#ffccbc
    style C fill:#fff9c4
    style D fill:#c8e6c9
```

### Test Coverage by Subsystem

| Subsystem | Unit Tests | Integration Tests | E2E Tests |
|-----------|------------|-------------------|-----------|
| Document Processing | ✅ All parsers | ✅ Multi-format batch | ✅ Included |
| Domain Discovery | ✅ Classifier, NER | ✅ End-to-end classification | ✅ Included |
| Schema Generation | ✅ Type inference, DDL | ✅ Multi-table schemas | ✅ Included |
| Data Extraction | ✅ Extractors, validators | ✅ Extraction pipeline | ✅ Included |
| Database | ✅ Connectors, migrations | ✅ Multi-DB operations | ✅ Included |

### Performance Test Matrix

| Test Case | Target | Measurement |
|-----------|--------|-------------|
| 100 doc processing | <5 min | End-to-end time |
| Schema generation | <30 sec | Generation only |
| Single doc | <3 sec | Parse + extract |
| Database insert (1000 rows) | <10 sec | Bulk insert |
| Concurrent jobs (5) | No degradation | Parallel processing |

### Accuracy Test Datasets

```mermaid
graph LR
    A[Test Datasets] --> B[Product Reviews 100 docs]
    A --> C[Invoices 100 docs]
    A --> D[Contracts 50 docs]
    A --> E[HR Records 50 docs]
    A --> F[Emails 100 docs]
    
    B --> G[Ground Truth Labels]
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H[Accuracy Metrics]
    H --> I[Domain Detection: >90%]
    H --> J[Schema Relevance: >90%]
    H --> K[Extraction Accuracy: >85%]
    
    style G fill:#90caf9
    style I fill:#c8e6c9
    style J fill:#c8e6c9
    style K fill:#c8e6c9
```

---

## Deployment

### Deployment Architecture

```mermaid
graph TB
    subgraph "Client Tier"
        WEB[Web Browser]
        CLI[CLI Client]
    end
    
    subgraph "Application Tier"
        API[FastAPI Server]
        WORKER[Background Workers]
        QUEUE[Job Queue]
    end
    
    subgraph "Processing Tier"
        APP[Unstructured2SQL Core]
        NLP[spaCy NLP]
        LLM[LLM API OpenAI/Anthropic]
    end
    
    subgraph "Data Tier"
        CACHE[(Redis Cache)]
        DB[(PostgreSQL)]
        STORAGE[File Storage]
    end
    
    WEB --> API
    CLI --> APP
    API --> QUEUE
    QUEUE --> WORKER
    WORKER --> APP
    
    APP --> NLP
    APP --> LLM
    APP --> DB
    APP --> STORAGE
    API --> CACHE
    
    style API fill:#4285f4,color:#fff
    style APP fill:#34a853,color:#fff
    style DB fill:#fbbc04
```

### Deployment Options

**Option 1: Local/Development**
- SQLite database
- Local file storage
- Single-threaded processing
- Suitable for: Testing, small batches

**Option 2: Cloud/Production**
- PostgreSQL/MySQL database
- Cloud storage (S3/GCS)
- Multi-worker processing
- Redis for job queue
- Suitable for: Production, large scale

---

## Performance Optimization

### Optimization Strategies

```mermaid
graph TD
    A[Performance Optimization] --> B[Parallel Processing]
    A --> C[Caching]
    A --> D[Batch Operations]
    A --> E[Database Optimization]
    
    B --> B1[Asyncio for I/O]
    B --> B2[Multiprocessing for CPU]
    B --> B3[Thread pool for parsers]
    
    C --> C1[spaCy model caching]
    C --> C2[LLM response caching]
    C --> C3[Database query caching]
    
    D --> D1[Bulk database inserts]
    D --> D2[Batch LLM requests]
    D --> D3[Chunked file processing]
    
    E --> E1[Indexes on foreign keys]
    E --> E2[Connection pooling]
    E --> E3[Transaction batching]
    
    style A fill:#90caf9
    style B fill:#c8e6c9
    style C fill:#c8e6c9
    style D fill:#c8e6c9
    style E fill:#c8e6c9
```

---

## Security Considerations

**Data Protection:**
- Encryption at rest for uploaded documents
- Encryption in transit (HTTPS/TLS)
- Secure credential storage (environment variables, secrets manager)
- Database connection encryption

**Access Control:**
- User authentication (if web-based)
- Role-based authorization
- API key management
- Audit logging for all operations

**Data Privacy:**
- Option for local processing (no cloud LLM)
- Data retention policies
- PII detection and handling
- GDPR compliance considerations

---

## Monitoring & Observability

**Key Metrics:**
- Documents processed per hour
- Average processing time per document
- Domain classification accuracy
- Schema generation success rate
- Data extraction success rate
- Database operation latency
- Error rates by subsystem
- Job queue length

**Logging:**
- Structured logging (JSON format)
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Separate logs per subsystem
- Audit trail for user actions
- Performance metrics logging

---

## Future Enhancements Roadmap

```mermaid
timeline
    title Development Phases
    
    Phase 1 Core MVP : Document parsing
                     : Domain classification
                     : Basic schema generation
                     : SQLite support
    
    Phase 2 Advanced Features : Multi-database support
                              : Schema refinement UI
                              : Advanced extraction
                              : Reporting
    
    Phase 3 Production Ready : Performance optimization
                             : Comprehensive testing
                             : Security hardening
                             : Documentation
    
    Phase 4 Future : OCR for images
                   : Multi-language support
                   : Real-time streaming
                   : BI tool integration
```

---

**Document Version:** 1.0  
**Last Updated:** 2024-11-22  
**Status:** Planning Phase
