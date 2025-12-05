"""
Core Models for Test Data Framework

This module contains all data models and types used throughout the framework.
Following the Model pattern for clean data representation.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

# Cache size threshold constant
CACHE_SIZE_THRESHOLD = 1000


class HTTPMethod(Enum):
    """HTTP methods supported by the framework"""

    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"


class DataType(Enum):
    """Types of test data generation"""

    STATIC = "static"
    DYNAMIC = "dynamic"
    TEMPLATE = "template"


class Priority(Enum):
    """API priority levels for performance testing"""

    HIGH = 1
    MEDIUM = 2
    LOW = 3


@dataclass
class APITestData:
    """Core model for API test data configuration"""

    endpoint: str
    method: HTTPMethod
    category: str = "general"
    priority: Priority = Priority.MEDIUM

    # Test data
    query_params: dict[str, Any] = field(default_factory=dict)
    request_body: dict[str, Any] = field(default_factory=dict)
    headers: dict[str, str] = field(default_factory=dict)

    # Configuration
    data_type: DataType = DataType.STATIC
    variations: list[dict[str, Any]] = field(default_factory=list)
    weight: int = 1
    description: str = ""  # Add this field

    # Performance optimization
    _cache: dict[str, Any] = field(default_factory=dict, init=False)
    expected_status: int = field(default=200)

    def __post_init__(self):
        """Initialize after creation"""
        if isinstance(self.method, str):
            self.method = HTTPMethod(self.method.upper())
        if isinstance(self.priority, int):
            self.priority = Priority(self.priority)

    @property
    def cache_key(self) -> str:
        """Generate cache key for this API"""
        return f"{self.method.value}:{self.endpoint}"

    def get_cached_data(self, variation: int = 0) -> dict[str, Any] | None:
        """Get cached test data if available"""
        cache_key = f"variation_{variation}"
        return self._cache.get(cache_key)

    def cache_data(self, variation: int, data: dict[str, Any]) -> None:
        """Cache test data for performance"""
        if len(str(data)) < CACHE_SIZE_THRESHOLD:  # Only cache small data
            self._cache[f"variation_{variation}"] = data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "APITestData":
        """Create APITestData instance from dictionary"""
        return cls(
            endpoint=data.get("endpoint", ""),
            method=HTTPMethod(data.get("method", "GET").upper()),
            category=data.get("category", "general"),
            priority=Priority(data.get("priority", 2)),
            query_params=data.get("query_params", {}),
            request_body=data.get("request_body", {}),
            headers=data.get("headers", {}),
            data_type=DataType(data.get("data_type", "static")),
            variations=data.get("variations", []),
            weight=data.get("weight", 1),
            description=data.get("description", ""),
            expected_status=data.get("expected_status", 200),
        )


@dataclass
class LoadTestProfile:
    """Model for load testing profiles"""

    name: str
    description: str

    # API selection and weighting
    api_weights: dict[str, int] = field(default_factory=dict)
    method_distribution: dict[str, int] = field(default_factory=dict)

    # User behavior simulation
    think_time_range: dict[str, float] = field(default_factory=lambda: {"min": 1.0, "max": 5.0})
    session_duration: str = "15m"
    ramp_up_time: str = "2m"

    # Performance targets
    target_rps: int = 50
    concurrent_users: int = 10


@dataclass
class APICategory:
    """Model for grouping related APIs"""

    name: str
    description: str
    apis: list[APITestData] = field(default_factory=list)
    priority: Priority = Priority.MEDIUM

    def add_api(self, api: APITestData) -> None:
        """Add API to this category"""
        api.category = self.name
        self.apis.append(api)

    def get_apis_by_method(self, method: HTTPMethod) -> list[APITestData]:
        """Get APIs filtered by HTTP method"""
        return [api for api in self.apis if api.method == method]


@dataclass
class GeneratorConfig:
    """Configuration for data generators"""

    generator_type: str
    config: dict[str, Any] = field(default_factory=dict)
    fallback_value: Any = None
