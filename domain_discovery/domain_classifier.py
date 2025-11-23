"""
Domain classifier using keyword matching and pattern detection.
"""

from typing import List, Dict, Tuple
from collections import Counter

from logger import setup_logger
from domain_discovery.domain_templates import DomainTemplates
from exceptions import DomainClassificationError, LowConfidenceError
from config import config

logger = setup_logger(__name__)


class DomainClassifier:
    """Classify document collections into business domains."""
    
    def __init__(self):
        """Initialize domain classifier."""
        self.min_confidence = config.domain.min_confidence_threshold
        logger.info(f"DomainClassifier initialized (min_confidence={self.min_confidence})")
    
    def classify(self, texts: List[str]) -> Tuple[str, float]:
        """
        Classify document collection into domain.
        
        Args:
            texts: List of document texts
        
        Returns:
            Tuple of (domain_name, confidence_score)
        
        Raises:
            DomainClassificationError: If classification fails
            LowConfidenceError: If confidence below threshold
        """
        if not texts:
            raise DomainClassificationError("No texts provided for classification")
        
        logger.info(f"Classifying {len(texts)} documents")
        
        # Aggregate all text
        combined_text = " ".join(texts)
        
        # Get keyword-based scores
        keyword_scores = DomainTemplates.match_domain_by_keywords(combined_text)
        
        # Find best match
        best_domain = max(keyword_scores.items(), key=lambda x: x[1])
        domain_name, confidence = best_domain
        
        logger.info(f"Classification result: {domain_name} (confidence={confidence:.2f})")
        
        # Check confidence threshold
        if confidence < self.min_confidence and not config.domain.enable_manual_override:
            raise LowConfidenceError(
                f"Classification confidence too low: {confidence:.2f} < {self.min_confidence}"
            )
        
        return domain_name, confidence
    
    def get_top_domains(self, texts: List[str], top_n: int = 3) -> List[Tuple[str, float]]:
        """
        Get top N domain matches.
        
        Args:
            texts: List of document texts
            top_n: Number of top domains to return
        
        Returns:
            List of (domain_name, confidence) tuples
        """
        combined_text = " ".join(texts)
        keyword_scores = DomainTemplates.match_domain_by_keywords(combined_text)
        
        # Sort by score descending
        sorted_domains = sorted(keyword_scores.items(), key=lambda x: x[1], reverse=True)
        
        return sorted_domains[:top_n]


if __name__ == "__main__":
    # Test classifier
    classifier = DomainClassifier()
    
    sample_texts = [
        "Customer review: This product is amazing! Rating: 5 stars. Highly recommend.",
        "Product feedback: Great quality, fast shipping. Would buy again.",
        "Review: Excellent product, meets all expectations."
    ]
    
    try:
        domain, confidence = classifier.classify(sample_texts)
        print(f"Classified as: {domain} (confidence: {confidence:.2%})")
        
        print("\nTop 3 domains:")
        for domain, score in classifier.get_top_domains(sample_texts):
            print(f"  {domain}: {score:.2%}")
    except Exception as e:
        print(f"Error: {e}")
