"""
Domain templates with pre-defined schemas.
"""

from typing import Dict, List, Any


class DomainTemplates:
    """Pre-defined domain templates with common schemas."""
    
    TEMPLATES = {
        "product_reviews": {
            "description": "Product reviews and customer feedback",
            "tables": {
                "product_reviews": {
                    "columns": {
                        "review_id": "INTEGER PRIMARY KEY",
                        "product_name": "TEXT",
                        "reviewer_name": "TEXT",
                        "rating": "INTEGER",
                        "review_text": "TEXT",
                        "review_date": "DATE",
                        "verified_purchase": "BOOLEAN",
                        "source_document": "TEXT"
                    }
                }
            },
            "keywords": ["review", "rating", "product", "customer", "feedback", "stars", "recommend"]
        },
        
        "invoices": {
            "description": "Financial invoices and billing",
            "tables": {
                "invoices": {
                    "columns": {
                        "invoice_id": "TEXT PRIMARY KEY",
                        "vendor_name": "TEXT",
                        "invoice_date": "DATE",
                        "due_date": "DATE",
                        "total_amount": "DECIMAL(10,2)",
                        "currency": "TEXT",
                        "status": "TEXT",
                        "source_document": "TEXT"
                    }
                },
                "invoice_items": {
                    "columns": {
                        "item_id": "INTEGER PRIMARY KEY",
                        "invoice_id": "TEXT",
                        "description": "TEXT",
                        "quantity": "INTEGER",
                        "unit_price": "DECIMAL(10,2)",
                        "line_total": "DECIMAL(10,2)"
                    },
                    "foreign_keys": {
                        "invoice_id": ("invoices", "invoice_id")
                    }
                }
            },
            "keywords": ["invoice", "bill", "payment", "amount", "total", "due", "vendor", "supplier"]
        },
        
        "contracts": {
            "description": "Legal contracts and agreements",
            "tables": {
                "contracts": {
                    "columns": {
                        "contract_id": "TEXT PRIMARY KEY",
                        "contract_type": "TEXT",
                        "party_a": "TEXT",
                        "party_b": "TEXT",
                        "start_date": "DATE",
                        "end_date": "DATE",
                        "amount": "DECIMAL(15,2)",
                        "status": "TEXT",
                        "source_document": "TEXT"
                    }
                }
            },
            "keywords": ["contract", "agreement", "party", "term", "clause", "section", "obligation"]
        },
        
        "hr_records": {
            "description": "Human resources and employee records",
            "tables": {
                "employees": {
                    "columns": {
                        "employee_id": "TEXT PRIMARY KEY",
                        "full_name": "TEXT",
                        "department": "TEXT",
                        "position": "TEXT",
                        "hire_date": "DATE",
                        "salary": "DECIMAL(10,2)",
                        "manager": "TEXT",
                        "status": "TEXT",
                        "source_document": "TEXT"
                    }
                }
            },
            "keywords": ["employee", "staff", "department", "position", "salary", "hire", "manager"]
        },
        
        "emails": {
            "description": "Email communications and messages",
            "tables": {
                "emails": {
                    "columns": {
                        "email_id": "INTEGER PRIMARY KEY",
                        "sender": "TEXT",
                        "recipient": "TEXT",
                        "subject": "TEXT",
                        "body": "TEXT",
                        "date": "DATETIME",
                        "has_attachments": "BOOLEAN",
                        "source_document": "TEXT"
                    }
                }
            },
            "keywords": ["from", "to", "subject", "email", "message", "sent", "received"]
        },
        
        "survey_responses": {
            "description": "Survey and questionnaire responses",
            "tables": {
                "surveys": {
                    "columns": {
                        "response_id": "INTEGER PRIMARY KEY",
                        "respondent_id": "TEXT",
                        "survey_name": "TEXT",
                        "completion_date": "DATE",
                        "overall_rating": "INTEGER",
                        "source_document": "TEXT"
                    }
                },
                "survey_answers": {
                    "columns": {
                        "answer_id": "INTEGER PRIMARY KEY",
                        "response_id": "INTEGER",
                        "question": "TEXT",
                        "answer": "TEXT",
                        "question_type": "TEXT"
                    },
                    "foreign_keys": {
                        "response_id": ("surveys", "response_id")
                    }
                }
            },
            "keywords": ["survey", "question", "answer", "response", "rating", "questionnaire"]
        }
    }
    
    @classmethod
    def get_template(cls, domain_name: str) -> Dict[str, Any]:
        """Get template for domain."""
        return cls.TEMPLATES.get(domain_name, {})
    
    @classmethod
    def list_domains(cls) -> List[str]:
        """List available domain templates."""
        return list(cls.TEMPLATES.keys())
    
    @classmethod
    def get_keywords(cls, domain_name: str) -> List[str]:
        """Get keywords for domain."""
        template = cls.get_template(domain_name)
        return template.get("keywords", [])
    
    @classmethod
    def match_domain_by_keywords(cls, text: str) -> Dict[str, float]:
        """
        Match domain by keyword frequency.
        
        Args:
            text: Text to analyze
        
        Returns:
            Dictionary of domain names to match scores
        """
        text_lower = text.lower()
        scores = {}
        
        for domain_name in cls.list_domains():
            keywords = cls.get_keywords(domain_name)
            matches = sum(1 for keyword in keywords if keyword in text_lower)
            score = matches / len(keywords) if keywords else 0.0
            scores[domain_name] = score
        
        return scores


if __name__ == "__main__":
    # Test domain templates
    print("Available domains:", DomainTemplates.list_domains())
    print("\nProduct Reviews template:")
    print(DomainTemplates.get_template("product_reviews"))
    
    # Test keyword matching
    sample_text = "This is a customer review of the product. Rating: 5 stars. Great quality!"
    scores = DomainTemplates.match_domain_by_keywords(sample_text)
    print("\nKeyword matches:")
    for domain, score in sorted(scores.items(), key=lambda x: x[1], reverse=True):
        print(f"  {domain}: {score:.2f}")
