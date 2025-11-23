"""
Schema generator using domain templates.
"""

from typing import Dict, List, Any
from dataclasses import dataclass

from logger import setup_logger
from domain_discovery.domain_templates import DomainTemplates
from utils import sanitize_sql_name
from config import config

logger = setup_logger(__name__)


@dataclass
class TableSchema:
    """Represents a table schema."""
    name: str
    columns: Dict[str, str]  # column_name -> data_type
    foreign_keys: Dict[str, tuple] = None  # column_name -> (ref_table, ref_column)
    
    def __post_init__(self):
        if self.foreign_keys is None:
            self.foreign_keys = {}


class SchemaGenerator:
    """Generate SQL schemas from domain templates."""
    
    def __init__(self):
        """Initialize schema generator."""
        self.include_metadata = config.schema.include_metadata_fields
        logger.info(f"SchemaGenerator initialized (include_metadata={self.include_metadata})")
    
    def generate_schema(self, domain_name: str) -> List[TableSchema]:
        """
        Generate schema for domain.
        
        Args:
            domain_name: Domain name
        
        Returns:
            List of TableSchema objects
        """
        logger.info(f"Generating schema for domain: {domain_name}")
        
        template = DomainTemplates.get_template(domain_name)
        if not template:
            logger.error(f"No template found for domain: {domain_name}")
            return []
        
        tables_def = template.get("tables", {})
        schemas = []
        
        for table_name, table_def in tables_def.items():
            # Sanitize table name
            safe_table_name = sanitize_sql_name(table_name)
            
            # Get columns
            columns = table_def.get("columns", {})
            
            # Get foreign keys
            foreign_keys = table_def.get("foreign_keys", {})
            
            schema = TableSchema(
                name=safe_table_name,
                columns=columns,
                foreign_keys=foreign_keys
            )
            
            schemas.append(schema)
            logger.info(f"  Created schema for table: {safe_table_name} ({len(columns)} columns)")
        
        return schemas


class DDLGenerator:
    """Generate SQL DDL statements."""
    
    def __init__(self, database_type: str = "sqlite"):
        """
        Initialize DDL generator.
        
        Args:
            database_type: Database type (sqlite, postgresql, mysql)
        """
        self.database_type = database_type.lower()
        logger.info(f"DDLGenerator initialized for {self.database_type}")
    
    def generate_create_table(self, schema: TableSchema) -> str:
        """
        Generate CREATE TABLE statement.
        
        Args:
            schema: TableSchema object
        
        Returns:
            SQL CREATE TABLE statement
        """
        lines = [f"CREATE TABLE {schema.name} ("]
        
        # Add columns
        column_defs = []
        for col_name, col_type in schema.columns.items():
            column_defs.append(f"    {col_name} {col_type}")
        
        # Add foreign keys
        for col_name, (ref_table, ref_column) in schema.foreign_keys.items():
            column_defs.append(
                f"    FOREIGN KEY ({col_name}) REFERENCES {ref_table}({ref_column})"
            )
        
        lines.append(",\n".join(column_defs))
        lines.append(");")
        
        return "\n".join(lines)
    
    def generate_all_tables(self, schemas: List[TableSchema]) -> str:
        """
        Generate CREATE TABLE statements for all schemas.
        
        Args:
            schemas: List of TableSchema objects
        
        Returns:
            Combined SQL statements
        """
        statements = []
        
        for schema in schemas:
            statements.append(f"-- Table: {schema.name}")
            statements.append(self.generate_create_table(schema))
            statements.append("")  # Empty line
        
        return "\n".join(statements)


if __name__ == "__main__":
    # Test schema generation
    generator = SchemaGenerator()
    ddl_gen = DDLGenerator()
    
    # Generate schema for product reviews
    schemas = generator.generate_schema("product_reviews")
    
    print("Generated schemas:")
    for schema in schemas:
        print(f"\nTable: {schema.name}")
        print(f"Columns: {list(schema.columns.keys())}")
    
    print("\n" + "=" * 60)
    print("SQL DDL:")
    print("=" * 60)
    print(ddl_gen.generate_all_tables(schemas))
