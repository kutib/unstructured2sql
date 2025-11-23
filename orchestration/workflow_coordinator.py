"""
Main workflow coordinator for unstructured2sql.
"""

from typing import List, Optional, Tuple
from enum import Enum
from dataclasses import dataclass

from logger import setup_logger
from document_processing.document_loader import DocumentLoader, DocumentMetadata
from domain_discovery.domain_classifier import DomainClassifier
from schema_generation.schema_generator import SchemaGenerator, DDLGenerator, TableSchema
from exceptions import WorkflowError

logger = setup_logger(__name__)


class WorkflowState(Enum):
    """Workflow states."""
    IDLE = "idle"
    LOADING = "loading"
    CLASSIFYING = "classifying"
    GENERATING_SCHEMA = "generating_schema"
    AWAITING_CONFIRMATION = "awaiting_confirmation"
    COMPLETE = "complete"
    ERROR = "error"


@dataclass
class WorkflowResult:
    """Workflow execution result."""
    state: WorkflowState
    documents: List[DocumentMetadata] = None
    domain: str = None
    confidence: float = 0.0
    schemas: List[TableSchema] = None
    ddl: str = None
    error: Optional[str] = None


class WorkflowCoordinator:
    """Coordinates the complete document-to-SQL workflow."""
    
    def __init__(self):
        """Initialize workflow coordinator."""
        self.document_loader = DocumentLoader()
        self.domain_classifier = DomainClassifier()
        self.schema_generator = SchemaGenerator()
        self.ddl_generator = DDLGenerator()
        
        self.state = WorkflowState.IDLE
        logger.info("WorkflowCoordinator initialized")
    
    def execute_workflow(
        self,
        document_paths: List[str],
        override_domain: Optional[str] = None
    ) -> WorkflowResult:
        """
        Execute complete workflow.
        
        Args:
            document_paths: List of document paths or directories
            override_domain: Manual domain override (optional)
        
        Returns:
            WorkflowResult with all generated artifacts
        """
        try:
            # Step 1: Load and validate documents
            logger.info("Step 1: Loading documents...")
            self.state = WorkflowState.LOADING
            documents = self.document_loader.load_documents(document_paths)
            
            if not documents:
                raise WorkflowError("No valid documents loaded")
            
            logger.info(f"Loaded {len(documents)} documents")
            
            # Step 2: Classify domain
            logger.info("Step 2: Classifying domain...")
            self.state = WorkflowState.CLASSIFYING
            
            if override_domain:
                domain = override_domain
                confidence = 1.0
                logger.info(f"Using manual domain override: {domain}")
            else:
                # For MVP, use simple text-based classification
                # In production, this would parse documents first
                sample_texts = [doc.filename for doc in documents]  # Simplified for MVP
                domain, confidence = self.domain_classifier.classify(sample_texts)
            
            logger.info(f"Domain: {domain} (confidence: {confidence:.2%})")
            
            # Step 3: Generate schema
            logger.info("Step 3: Generating schema...")
            self.state = WorkflowState.GENERATING_SCHEMA
            schemas = self.schema_generator.generate_schema(domain)
            
            if not schemas:
                raise WorkflowError(f"Failed to generate schema for domain: {domain}")
            
            # Step 4: Generate DDL
            logger.info("Step 4: Generating DDL...")
            ddl = self.ddl_generator.generate_all_tables(schemas)
            
            # Complete
            self.state = WorkflowState.COMPLETE
            logger.info("Workflow completed successfully")
            
            return WorkflowResult(
                state=WorkflowState.COMPLETE,
                documents=documents,
                domain=domain,
                confidence=confidence,
                schemas=schemas,
                ddl=ddl
            )
            
        except Exception as e:
            self.state = WorkflowState.ERROR
            logger.error(f"Workflow failed: {e}")
            return WorkflowResult(
                state=WorkflowState.ERROR,
                error=str(e)
            )


if __name__ == "__main__":
    # Test workflow
    coordinator = WorkflowCoordinator()
    
    # Test with current directory (will find project files)
    result = coordinator.execute_workflow(["."], override_domain="product_reviews")
    
    if result.state == WorkflowState.COMPLETE:
        print("✓ Workflow completed successfully")
        print(f"\nDomain: {result.domain}")
        print(f"Confidence: {result.confidence:.2%}")
        print(f"Documents: {len(result.documents)}")
        print(f"Tables: {len(result.schemas)}")
        print("\n" + "=" * 60)
        print("Generated SQL DDL:")
        print("=" * 60)
        print(result.ddl)
    else:
        print(f"✗ Workflow failed: {result.error}")
