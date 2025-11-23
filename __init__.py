"""
Unstructured2SQL - Automatic document analysis and SQL structuring system.
"""

__version__ = "1.0.0"
__author__ = "Unstructured2SQL Team"

from .config import config
from .logger import setup_logger
from .exceptions import *

__all__ = [
    "config",
    "setup_logger",
]
