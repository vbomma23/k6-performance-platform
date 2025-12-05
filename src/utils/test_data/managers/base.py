"""
Base Manager Module

Contains the abstract base manager and common interfaces for all manager classes.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class BaseManager(ABC):
    """Base manager class with common functionality"""

    def __init__(self, data_directory: Path | None = None):
        self.data_directory = data_directory or Path("data/api_test_data")
        self.data_directory.mkdir(parents=True, exist_ok=True)

    @abstractmethod
    def validate(self) -> dict[str, Any]:
        """Validate managed data"""


class CacheableManager(BaseManager):
    """Base class for managers that support caching"""

    def __init__(self, data_directory: Path | None = None):
        super().__init__(data_directory)
        self._cache: dict[str, Any] = {}

    def _get_from_cache(self, key: str) -> Any | None:
        """Get item from cache"""
        return self._cache.get(key)

    def _set_cache(self, key: str, value: Any) -> None:
        """Set item in cache"""
        self._cache[key] = value

    def _clear_cache(self) -> None:
        """Clear all cached items"""
        self._cache.clear()

    def validate(self) -> dict[str, Any]:
        """Validate cache state"""
        return {"cache_size": len(self._cache), "cache_keys": list(self._cache.keys())}
