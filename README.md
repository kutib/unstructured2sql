# Unstructured2SQL

Automatically analyze unstructured document collections, discover their business domain, and create appropriate SQL database schemas with structured data extraction.

## Features

- **Automatic Domain Detection**: Identifies business domain from document content (reviews, invoices, contracts, HR, emails, surveys)
- **Schema Generation**: Creates optimized SQL table structures automatically
- **6 Pre-defined Domain Templates**: Production-ready schemas for common use cases
- **Multi-Format Support**: PDF, DOCX, TXT, CSV, JSON, HTML, Markdown
- **CLI Interface**: Easy-to-use command-line interface
- **Configurable**: Extensive configuration via environment variables

## Quick Start

### Installation

```bash
cd c:\projects\unstructured2sql
pip install -r requirements.txt
```

### Configure

```bash
cp .env.example .env
# Edit .env if needed (optional for basic usage)
```

### Process Documents

```bash
# Process documents in a directory
python cli.py process ./my_documents

# Manually specify domain
python cli.py process ./reviews --domain product_reviews

# Save SQL to file
python cli.py process ./docs --output schema.sql
```

## Available Domains

| Domain | Description | Tables |
|--------|-------------|--------|
| `product_reviews` | Customer reviews and feedback | 1 |
| `invoices` | Financial invoices and billing | 2 |
| `contracts` | Legal contracts and agreements | 1 |
| `hr_records` | HR and employee records | 1 |
| `emails` | Email communications | 1 |
| `survey_responses` | Survey responses | 2 |

### View Domain Templates

```bash
# List all domains
python cli.py list-domains

# Show specific domain template
python cli.py show-template product_reviews
```

## Usage Examples

### Example 1: Process Product Reviews

```bash
# Process review documents
python cli.py process ./reviews --domain product_reviews --output reviews_schema.sql
```

Sample output:
```sql
-- Table: product_reviews
CREATE TABLE product_reviews (
    review_id INTEGER PRIMARY KEY,
    product_name TEXT,
    reviewer_name TEXT,
    rating INTEGER,
    review_text TEXT,
    review_date DATE,
    verified_purchase BOOLEAN,
    source_document TEXT
);
```

### Example 2: Process Invoices

```bash
python cli.py process ./invoices --domain invoices
```

Generates two tables: `invoices` and `invoice_items` with proper relationships.

### Example 3: Auto-Detect Domain

```bash
# Let the system detect the domain automatically
python cli.py process ./documents
```

## CLI Commands

### `process`
Process documents and generate SQL schema.

```bash
python cli.py process [OPTIONS] PATHS...

Options:
  -d, --domain TEXT     Manually specify domain
  -o, --output PATH     Output SQL file path
```

### `list-domains`
List available domain templates.

```bash
python cli.py list-domains
```

### `show-template`
Show schema details for a specific domain.

```bash
python cli.py show-template <domain_name>
```

## Configuration

Edit `.env` file to configure:

```env
# Database type for future data extraction
DATABASE_TYPE=sqlite  # sqlite, postgresql, mysql

# File processing limits
MAX_FILE_SIZE_MB=50
MAX_BATCH_SIZE_GB=5
MAX_DOCUMENTS_PER_BATCH=10000

# Domain classification
MIN_CONFIDENCE_THRESHOLD=0.7
ENABLE_MANUAL_OVERRIDE=true

# Logging
LOG_LEVEL=INFO
LOG_TO_FILE=true
```

## Project Structure

```
unstructured2sql/
├── config.py                    # Configuration management
├── logger.py                    # Logging setup
├── exceptions.py                # Custom exceptions
├── utils.py                     # Utility functions
├── cli.py                       # CLI interface
│
├── document_processing/         # Document handling
│   ├── document_loader.py       # File loading and validation
│   └── parsers/                 # Format-specific parsers
│
├── domain_discovery/            # Domain classification
│   ├── domain_classifier.py     # Classifier
│   └── domain_templates.py      # Pre-defined templates
│
├── schema_generation/           # Schema generation
│   └── schema_generator.py      # Schema and DDL generation
│
└── orchestration/               # Workflow coordination
    └── workflow_coordinator.py  # Main workflow
```

## How It Works

```
Documents → Load & Validate → Domain Classification → Schema Generation → SQL DDL
```

1. **Document Loading**: Validates formats and sizes
2. **Domain Classification**: Analyzes content to identify business domain
3. **Schema Generation**: Uses domain templates to create table structures
4. **DDL Generation**: Produces SQL CREATE TABLE statements

## Domain Templates

### Product Reviews
Perfect for customer feedback, app reviews, product ratings.

**Fields**: review_id, product_name, reviewer_name, rating, review_text, review_date, verified_purchase

### Invoices
Complete invoice processing with line items.

**Tables**: 
- `invoices`: invoice_id, vendor, dates, amounts
- `invoice_items`: line items with quantities and prices

### Contracts
Legal contracts and agreements.

**Fields**: contract_id, contract_type, parties, dates, amount, status

### HR Records
Employee information and records.

**Fields**: employee_id, name, department, position, hire_date, salary, manager

### Emails
Email communications and messages.

**Fields**: sender, recipient, subject, body, date, attachments

### Survey Responses
Survey and questionnaire data.

**Tables**:
- `surveys`: response metadata
- `survey_answers`: individual question responses

## Development

### Running Tests

```bash
# Test configuration
python config.py

# Test domain classifier
python domain_discovery\domain_classifier.py

# Test schema generator
python schema_generation\schema_generator.py

# Test full workflow
python orchestration\workflow_coordinator.py
```

### Adding New Domain Templates

Edit `domain_discovery/domain_templates.py`:

```python
"your_domain": {
    "description": "Description of domain",
    "tables": {
        "table_name": {
            "columns": {
                "column_name": "DATA_TYPE",
                # ...
            }
        }
    },
    "keywords": ["keyword1", "keyword2"]
}
```

## Future Enhancements

- [ ] Actual document parsing (PDF, DOCX text extraction)
- [ ] LLM-based schema refinement
- [ ] Data extraction and population
- [ ] Advanced NER for entity extraction
- [ ] Interactive schema editing
- [ ] Database creation and data insertion
- [ ] Web UI
- [ ] OCR for scanned documents
- [ ] Multi-language support

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed system design.

## Troubleshooting

### "No valid documents loaded"
- Check file formats are supported (PDF, DOCX, TXT, CSV, JSON, HTML, MD)
- Verify file sizes are under 50MB

### "Classification confidence too low"
- Use manual domain override: `--domain <domain_name>`
- Ensure documents actually match a known domain

### "Unknown domain"
- Run `python cli.py list-domains` to see available domains
- Check spelling of domain name

## License

MIT

## Contributing

Contributions welcome! Areas of interest:
- Additional domain templates
- Document parsers
- Data extraction algorithms
- Database integrations

---

**Version**: 1.0.0 (MVP)  
**Status**: Core infrastructure complete, ready for extension
