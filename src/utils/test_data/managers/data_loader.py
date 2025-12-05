"""
Data Loading Manager

Handles loading and managing test data from JSON files with lazy loading capabilities.
"""

import json
from pathlib import Path
from typing import Any

from src.utils.logger import LoggerFactory

from ..models import APICategory, APITestData, HTTPMethod, Priority
from .base import CacheableManager

logger = LoggerFactory.get_logger(__name__)


class DataLoadingManager(CacheableManager):
    """Manages loading of test data from JSON files with lazy loading"""

    def __init__(self, data_directory: Path | None = None):
        super().__init__(data_directory)
        self._categories: dict[str, APICategory] = {}
        self._loaded_categories: set[str] = set()
        self._category_index: dict[str, Any] = {}
        self._load_category_index()

    def _load_category_index(self) -> None:
        """Load lightweight category index for lazy loading"""
        index_file = self.data_directory / "config" / "category_index.json"
        if index_file.exists():
            try:
                with index_file.open() as f:
                    self._category_index = json.load(f)
                logger.info(f"Loaded category index with {len(self._category_index)} categories")
            except Exception as e:
                logger.warning(f"Failed to load category index: {e}")
                self._category_index = {}
        else:
            logger.info("No category index found, will use default categorization")
            self._category_index = {}

    def get_category_data(self, category: str) -> APICategory | None:
        """Get category data, loading if necessary"""
        if category not in self._loaded_categories:
            self._load_category_data(category)

        return self._categories.get(category)

    def find_api_data(self, endpoint: str, method: HTTPMethod) -> APITestData | None:
        """Find API data across all categories"""
        # Try to determine category first
        category = self._categorize_endpoint(endpoint)

        # Load category if not already loaded
        if category not in self._loaded_categories:
            self._load_category_data(category)

        # Search in specific category first
        if category in self._categories:
            for api in self._categories[category].apis:
                if api.endpoint == endpoint and api.method == method:
                    return api

        # Search all loaded categories as fallback
        for cat_obj in self._categories.values():
            for api in cat_obj.apis:
                if api.endpoint == endpoint and api.method == method:
                    return api

        return None

    def _load_category_data(self, category: str) -> None:
        """Load data for a specific category"""
        category_files = {
            "appointments": "core_apis/appointments.json",
            "patients": "core_apis/patients.json",
            "doctors": "core_apis/doctors.json",
            "billing": "business_apis/billing.json",
            "authentication": "support_apis/authentication.json",
        }

        if category in category_files:
            file_path = self.data_directory / category_files[category]
            if file_path.exists():
                try:
                    with file_path.open() as f:
                        data = json.load(f)

                    # Create category object
                    cat_obj = APICategory(
                        name=category,
                        description=data.get("description", f"{category} APIs"),
                        priority=Priority(data.get("priority", 2)),
                        apis=[],
                    )

                    # Load APIs for this category
                    if "apis" in data:
                        for api_data in data["apis"]:
                            try:
                                api = APITestData.from_dict(api_data)
                                cat_obj.apis.append(api)
                            except Exception as e:
                                logger.warning(f"Failed to load API data: {e}")

                    self._categories[category] = cat_obj
                    self._loaded_categories.add(category)
                    logger.info(f"Loaded category '{category}' with {len(cat_obj.apis)} APIs")

                except Exception as e:
                    logger.error(f"Failed to load category data from {file_path}: {e}")

    def _categorize_endpoint(self, endpoint: str) -> str:
        """Categorize endpoint based on URL patterns"""
        endpoint = endpoint.lower()

        if any(term in endpoint for term in ["appointment", "schedule"]):
            return "appointments"
        if "patient" in endpoint:
            return "patients"
        if "doctor" in endpoint:
            return "doctors"
        if any(term in endpoint for term in ["bill", "payment", "insurance"]):
            return "billing"
        if any(term in endpoint for term in ["auth", "token", "login"]):
            return "authentication"
        return "general"

    def get_loaded_categories(self) -> list[str]:
        """Get list of currently loaded categories"""
        return list(self._loaded_categories)

    def validate(self) -> dict[str, Any]:
        """Validate data loading state"""
        base_validation = super().validate()
        return {
            **base_validation,
            "loaded_categories": len(self._loaded_categories),
            "total_categories": len(self._categories),
            "total_apis": sum(len(cat.apis) for cat in self._categories.values()),
            "category_index_loaded": bool(self._category_index),
        }
