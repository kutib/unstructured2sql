"""
Document loader and validator.
"""

import os
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass

from config import config
from logger import setup_logger
from exceptions import DocumentProcessingError, UnsupportedFormatError

logger = setup_logger(__name__)


@dataclass
class DocumentMetadata:
    """Document metadata."""
    filename: str
    file_path: str
    file_size: int
    file_type: str
    encoding: str = "utf-8"


class DocumentLoader:
    """Handles document upload and validation."""
    
    SUPPORTED_FORMATS = {'.pdf', '.txt', '.docx', '.csv', '.json', '.html', '.md'}
    
    def __init__(self):
        """Initialize document loader."""
        self.max_file_size = config.file_processing.max_file_size_mb * 1024 * 1024
        self.max_batch_size = config.file_processing.max_batch_size_gb * 1024 * 1024 * 1024
        self.max_documents = config.file_processing.max_documents_per_batch
        
        logger.info(f"DocumentLoader initialized: max_file={config.file_processing.max_file_size_mb}MB, "
                   f"max_batch={config.file_processing.max_batch_size_gb}GB")
    
    def load_documents(self, paths: List[str]) -> List[DocumentMetadata]:
        """
        Load and validate documents.
        
        Args:
            paths: List of file paths or directories
        
        Returns:
            List of validated document metadata
        
        Raises:
            DocumentProcessingError: If validation fails
        """
        documents = []
        total_size = 0
        
        for path_str in paths:
            path = Path(path_str)
            
            if path.is_dir():
                # Process all files in directory
                for file_path in path.rglob('*'):
                    if file_path.is_file():
                        doc = self._validate_file(file_path)
                        if doc:
                            documents.append(doc)
                            total_size += doc.file_size
            elif path.is_file():
                # Process single file
                doc = self._validate_file(path)
                if doc:
                    documents.append(doc)
                    total_size += doc.file_size
            else:
                logger.warning(f"Path not found: {path}")
        
        # Validate batch constraints
        if len(documents) > self.max_documents:
            raise DocumentProcessingError(
                f"Batch size exceeds maximum: {len(documents)} > {self.max_documents}"
            )
        
        if total_size > self.max_batch_size:
            raise DocumentProcessingError(
                f"Total batch size exceeds maximum: {total_size / (1024**3):.2f}GB > "
                f"{config.file_processing.max_batch_size_gb}GB"
            )
        
        logger.info(f"Loaded {len(documents)} documents ({total_size / (1024**2):.2f}MB)")
        return documents
    
    def _validate_file(self, file_path: Path) -> DocumentMetadata:
        """
        Validate single file.
        
        Args:
            file_path: Path to file
        
        Returns:
            DocumentMetadata if valid
        
        Raises:
            UnsupportedFormatError: If format not supported
            DocumentProcessingError: If file too large
        """
        # Check format
        if file_path.suffix.lower() not in self.SUPPORTED_FORMATS:
            logger.warning(f"Unsupported format: {file_path.suffix} ({file_path.name})")
            return None
        
        # Check size
        file_size = file_path.stat().st_size
        if file_size > self.max_file_size:
            raise DocumentProcessingError(
                f"File too large: {file_path.name} ({file_size / (1024**2):.2f}MB > "
                f"{config.file_processing.max_file_size_mb}MB)"
            )
        
        # Detect encoding for text files
        from utils import detect_encoding
        encoding = "utf-8"
        if file_path.suffix.lower() in {'.txt', '.csv', '.md', '.html'}:
            try:
                encoding = detect_encoding(str(file_path))
            except Exception as e:
                logger.warning(f"Could not detect encoding for {file_path.name}: {e}")
        
        return DocumentMetadata(
            filename=file_path.name,
            file_path=str(file_path),
            file_size=file_size,
            file_type=file_path.suffix.lower()[1:],  # Remove leading dot
            encoding=encoding
        )


if __name__ == "__main__":
    # Test document loader
    loader = DocumentLoader()
    
    # Test with sample files
    try:
        docs = loader.load_documents(["."])
        print(f"Loaded {len(docs)} documents")
        for doc in docs[:5]:
            print(f"  - {doc.filename} ({doc.file_type}, {doc.file_size} bytes)")
    except Exception as e:
        print(f"Error: {e}")
