"""
Unified Test Data Manager - Facade Pattern

This is the main interface that orchestrates all specialized managers,
providing the same API as the original monolithic TestDataManager but with
better separation of concerns and maintainability.
"""

from pathlib import Path
from typing import Any

from src.utils.logger import LoggerFactory

from ..models import APITestData, HTTPMethod
from .base import CacheableManager
from .data_loader import DataLoadingManager
from .dynamic_generator import DynamicDataManager
from .environment_enhancer import EnvironmentEnhancerManager

logger = LoggerFactory.get_logger(__name__)


class TestDataManager(CacheableManager):
    """
    Unified test data manager combining static JSON loading with dynamic generation.
    Optimized for 314+ API methods across all environments with lazy loading,
    category-based organization, and environment-aware data handling.

    This is a facade that delegates to specialized managers for different concerns.
    """

    def __init__(self, data_directory: Path | None = None):
        super().__init__(data_directory)

        # Initialize specialized managers
        self.data_loader = DataLoadingManager(data_directory)
        self.dynamic_generator = DynamicDataManager(data_directory)
        self.environment_enhancer = EnvironmentEnhancerManager(data_directory)

        logger.info("TestDataManager initialized with specialized managers")

    def get_api_data(self, endpoint: str, method: HTTPMethod) -> APITestData:
        """
        Get comprehensive API test data with static + dynamic fallback.
        Priority: Static JSON -> Dynamic generation -> Sensible defaults
        """
        cache_key = f"api_data_{endpoint}_{method.value}"

        # Check cache first
        cached_data = self._get_from_cache(cache_key)
        if cached_data:
            return cached_data

        # Try to find static data first
        static_api_data = self.data_loader.find_api_data(endpoint, method)

        if static_api_data:
            # Enhance static data with environment-specific values
            enhanced_data = self.environment_enhancer.enhance_static_data(
                static_api_data, endpoint, method
            )
            self._set_cache(cache_key, enhanced_data)
            return enhanced_data

        # Generate dynamic data as fallback
        dynamic_data = self.dynamic_generator.generate_api_data(endpoint, method)
        self._set_cache(cache_key, dynamic_data)
        return dynamic_data

    def get_test_id(self, resource_type: str) -> int | str:
        """Get a random valid test ID for the specified resource type"""
        return self.dynamic_generator.get_test_id(resource_type)

    def get_loaded_categories(self) -> list[str]:
        """Get list of currently loaded categories"""
        return self.data_loader.get_loaded_categories()

    def validate(self) -> dict[str, Any]:
        """Validate all managed components"""
        return {
            "facade_cache": super().validate(),
            "data_loader": self.data_loader.validate(),
            "dynamic_generator": self.dynamic_generator.validate(),
            "environment_enhancer": self.environment_enhancer.validate(),
        }
