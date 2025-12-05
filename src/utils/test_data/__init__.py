"""
Test Data Package

Provides modular test data management with specialized managers.
"""

from .managers import TestDataManager

# Create singleton instance for easy import
test_data_manager = TestDataManager()

__all__ = ["TestDataManager", "test_data_manager"]
