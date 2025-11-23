"""
Custom exceptions for unstructured2sql system.
"""


class Unstructured2SQLException(Exception):
    """Base exception for all unstructured2sql errors."""
    pass


class DocumentProcessingError(Unstructured2SQLException):
    """Error during document processing."""
    pass


class UnsupportedFormatError(DocumentProcessingError):
    """Unsupported document format."""
    pass


class ParseError(DocumentProcessingError):
    """Error parsing document."""
    pass


class DomainClassificationError(Unstructured2SQLException):
    """Error during domain classification."""
    pass


class LowConfidenceError(DomainClassificationError):
    """Domain classification confidence too low."""
    pass


class SchemaGenerationError(Unstructured2SQLException):
    """Error generating database schema."""
    pass


class InvalidSchemaError(SchemaGenerationError):
    """Generated schema is invalid."""
    pass


class DataExtractionError(Unstructured2SQLException):
    """Error extracting data from documents."""
    pass


class ValidationError(Unstructured2SQLException):
    """Data validation error."""
    pass


class DuplicateRecordError(Unstructured2SQLException):
    """Duplicate record detected."""
    pass


class DatabaseError(Unstructured2SQLException):
    """Database operation error."""
    pass


class ConnectionError(DatabaseError):
    """Database connection error."""
    pass


class MigrationError(DatabaseError):
    """Schema migration error."""
    pass


class ConfigurationError(Unstructured2SQLException):
    """Configuration error."""
    pass


class WorkflowError(Unstructured2SQLException):
    """Workflow execution error."""
    pass
