"""
Managers Package - Modular Test Data Management

This package provides specialized managers following the Single Responsibility Principle:

- BaseManager: Abstract base with common functionality
- CacheableManager: Base class with caching capabilities
- DataLoadingManager: Handles JSON file loading and lazy loading
- DynamicDataManager: Generates dynamic test data
- EnvironmentEnhancerManager: Applies environment-specific enhancements
- TestDataManager: Facade that orchestrates all managers

Usage:
    from src.utils.test_data.managers import TestDataManager

    manager = TestDataManager()
    api_data = manager.get_api_data("/api/appointments", HTTPMethod.GET)
"""

from .base import BaseManager, CacheableManager
from .data_loader import DataLoadingManager
from .dynamic_generator import DynamicDataManager
from .environment_enhancer import EnvironmentEnhancerManager
from .test_data_manager import TestDataManager

__all__ = [
    "BaseManager",
    "CacheableManager",
    "DataLoadingManager",
    "DynamicDataManager",
    "EnvironmentEnhancerManager",
    "TestDataManager",
]
