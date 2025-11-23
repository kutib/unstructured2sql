"""
Utility functions for unstructured2sql.
"""

import re
from typing import Optional, List
from datetime import datetime
import chardet


def detect_encoding(file_path: str) -> str:
    """
    Detect file encoding.
    
    Args:
        file_path: Path to file
    
    Returns:
        Detected encoding (e.g., 'utf-8', 'latin-1')
    """
    with open(file_path, 'rb') as f:
        raw_data = f.read(10000)  # Read first 10KB
        result = chardet.detect(raw_data)
        return result['encoding'] or 'utf-8'


def clean_text(text: str) -> str:
    """
    Clean and normalize text.
    
    Args:
        text: Text to clean
    
    Returns:
        Cleaned text
    """
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters
    text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    
    # Strip
    text = text.strip()
    
    return text


def extract_numbers(text: str) -> List[float]:
    """
    Extract all numbers from text.
    
    Args:
        text: Text to search
    
    Returns:
        List of extracted numbers
    """
    # Pattern for numbers (including decimals and currency)
    pattern = r'[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?'
    matches = re.findall(pattern, text)
    return [float(m) for m in matches]


def extract_dates(text: str) -> List[str]:
    """
    Extract date strings from text.
    
    Args:
        text: Text to search
    
    Returns:
        List of potential date strings
    """
    # Common date patterns
    patterns = [
        r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
        r'\d{2}/\d{2}/\d{4}',  # MM/DD/YYYY
        r'\d{2}-\d{2}-\d{4}',  # MM-DD-YYYY
        r'\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}',  # DD Month YYYY
    ]
    
    dates = []
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        dates.extend(matches)
    
    return dates


def parse_date(date_str: str) -> Optional[datetime]:
    """
    Parse date string into datetime object.
    
    Args:
        date_str: Date string
    
    Returns:
        datetime object or None if parsing fails
    """
    from dateutil import parser
    
    try:
        return parser.parse(date_str)
    except:
        return None


def sanitize_sql_name(name: str) -> str:
    """
    Sanitize string for use as SQL table/column name.
    
    Args:
        name: Original name
    
    Returns:
        Sanitized SQL-safe name
    """
    # Convert to lowercase
    name = name.lower()
    
    # Replace spaces and special chars with underscores
    name = re.sub(r'[^\w]+', '_', name)
    
    # Remove leading/trailing underscores
    name = name.strip('_')
    
    # Ensure doesn't start with number
    if name and name[0].isdigit():
        name = f"field_{name}"
    
    # Handle SQL reserved words
    sql_reserved = {'select', 'from', 'where', 'table', 'order', 'group', 'by', 'join', 'user', 'index'}
    if name in sql_reserved:
        name = name + '_field'
    
    return name


def truncate_text(text: str, max_length: int = 100) -> str:
    """
    Truncate text to maximum length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
    
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable form.
    
    Args:
        size_bytes: Size in bytes
    
    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


if __name__ == "__main__":
    # Test utilities
    print(sanitize_sql_name("Product Name"))  # product_name
    print(sanitize_sql_name("123 Field"))  # field_123_field
    print(sanitize_sql_name("User"))  # user_field
    
    print(extract_numbers("Price: $99.99, Quantity: 5"))  # [99.99, 5.0]
    print(extract_dates("Date: 2024-01-15 and 12/31/2024"))  # ['2024-01-15', '12/31/2024']
