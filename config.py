"""
Configuration management for unstructured2sql system.
"""

import os
from typing import Literal
from pydantic_settings import BaseSettings
from pydantic import Field


class DatabaseConfig(BaseSettings):
    """Database configuration."""
    
    type: Literal["sqlite", "postgresql", "mysql"] = Field(
        default_factory=lambda: os.getenv("DATABASE_TYPE", "sqlite")
    )
    host: str = Field(default_factory=lambda: os.getenv("DATABASE_HOST", "localhost"))
    port: int = Field(default_factory=lambda: int(os.getenv("DATABASE_PORT", "5432")))
    name: str = Field(default_factory=lambda: os.getenv("DATABASE_NAME", "unstructured2sql"))
    user: str = Field(default_factory=lambda: os.getenv("DATABASE_USER", ""))
    password: str = Field(default_factory=lambda: os.getenv("DATABASE_PASSWORD", ""))
    
    @property
    def connection_string(self) -> str:
        """Generate database connection string."""
        if self.type == "sqlite":
            return f"sqlite:///{self.name}.db"
        elif self.type == "postgresql":
            return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"
        elif self.type == "mysql":
            return f"mysql+pymysql://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"
        return ""


class FileProcessingConfig(BaseSettings):
    """File processing configuration."""
    
    max_file_size_mb: int = Field(
        default_factory=lambda: int(os.getenv("MAX_FILE_SIZE_MB", "50"))
    )
    max_batch_size_gb: int = Field(
        default_factory=lambda: int(os.getenv("MAX_BATCH_SIZE_GB", "5"))
    )
    max_documents_per_batch: int = Field(
        default_factory=lambda: int(os.getenv("MAX_DOCUMENTS_PER_BATCH", "10000"))
    )


class LLMConfig(BaseSettings):
    """LLM configuration."""
    
    provider: Literal["openai", "anthropic"] = Field(
        default_factory=lambda: os.getenv("LLM_PROVIDER", "openai")
    )
    openai_api_key: str = Field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    anthropic_api_key: str = Field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY", ""))
    model: str = Field(default_factory=lambda: os.getenv("LLM_MODEL", "gpt-4-turbo-preview"))
    temperature: float = Field(default_factory=lambda: float(os.getenv("LLM_TEMPERATURE", "0.0")))
    max_tokens: int = Field(default_factory=lambda: int(os.getenv("LLM_MAX_TOKENS", "2000")))


class NLPConfig(BaseSettings):
    """NLP configuration."""
    
    spacy_model: str = Field(default_factory=lambda: os.getenv("SPACY_MODEL", "en_core_web_sm"))
    enable_ner: bool = Field(default_factory=lambda: os.getenv("ENABLE_NER", "true").lower() == "true")
    enable_pattern_detection: bool = Field(
        default_factory=lambda: os.getenv("ENABLE_PATTERN_DETECTION", "true").lower() == "true"
    )


class DomainConfig(BaseSettings):
    """Domain classification configuration."""
    
    min_confidence_threshold: float = Field(
        default_factory=lambda: float(os.getenv("MIN_CONFIDENCE_THRESHOLD", "0.7"))
    )
    enable_manual_override: bool = Field(
        default_factory=lambda: os.getenv("ENABLE_MANUAL_OVERRIDE", "true").lower() == "true"
    )


class SchemaConfig(BaseSettings):
    """Schema generation configuration."""
    
    default_primary_key_type: str = Field(
        default_factory=lambda: os.getenv("DEFAULT_PRIMARY_KEY_TYPE", "INTEGER")
    )
    include_metadata_fields: bool = Field(
        default_factory=lambda: os.getenv("INCLUDE_METADATA_FIELDS", "true").lower() == "true"
    )
    enable_relationship_detection: bool = Field(
        default_factory=lambda: os.getenv("ENABLE_RELATIONSHIP_DETECTION", "true").lower() == "true"
    )


class ExtractionConfig(BaseSettings):
    """Data extraction configuration."""
    
    enable_duplicate_detection: bool = Field(
        default_factory=lambda: os.getenv("ENABLE_DUPLICATE_DETECTION", "true").lower() == "true"
    )
    duplicate_similarity_threshold: float = Field(
        default_factory=lambda: float(os.getenv("DUPLICATE_SIMILARITY_THRESHOLD", "0.9"))
    )
    handle_missing_data: bool = Field(
        default_factory=lambda: os.getenv("HANDLE_MISSING_DATA", "true").lower() == "true"
    )
    default_value_strategy: Literal["null", "skip", "default"] = Field(
        default_factory=lambda: os.getenv("DEFAULT_VALUE_STRATEGY", "null")
    )


class ProcessingConfig(BaseSettings):
    """Processing configuration."""
    
    enable_parallel_processing: bool = Field(
        default_factory=lambda: os.getenv("ENABLE_PARALLEL_PROCESSING", "true").lower() == "true"
    )
    max_workers: int = Field(default_factory=lambda: int(os.getenv("MAX_WORKERS", "4")))
    batch_size: int = Field(default_factory=lambda: int(os.getenv("BATCH_SIZE", "100")))


class LoggingConfig(BaseSettings):
    """Logging configuration."""
    
    level: str = Field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))
    log_to_file: bool = Field(default_factory=lambda: os.getenv("LOG_TO_FILE", "true").lower() == "true")
    log_file_path: str = Field(default_factory=lambda: os.getenv("LOG_FILE_PATH", "logs/unstructured2sql.log"))


class Config(BaseSettings):
    """Main configuration aggregating all sub-configs."""
    
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    file_processing: FileProcessingConfig = Field(default_factory=FileProcessingConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    nlp: NLPConfig = Field(default_factory=NLPConfig)
    domain: DomainConfig = Field(default_factory=DomainConfig)
    schema: SchemaConfig = Field(default_factory=SchemaConfig)
    extraction: ExtractionConfig = Field(default_factory=ExtractionConfig)
    processing: ProcessingConfig = Field(default_factory=ProcessingConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)


# Global config instance
config = Config()


if __name__ == "__main__":
    # Test configuration
    print("Unstructured2SQL Configuration:")
    print("=" * 50)
    print(f"Database: {config.database.type}")
    print(f"Connection: {config.database.connection_string}")
    print(f"LLM Provider: {config.llm.provider}")
    print(f"Max File Size: {config.file_processing.max_file_size_mb}MB")
    print(f"Parallel Processing: {config.processing.enable_parallel_processing}")
