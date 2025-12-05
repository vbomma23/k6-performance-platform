"""
Data Generators - Simplified and Organized

This module provides data generation capabilities using the Factory pattern
for clean, extensible generator management.
"""

from abc import ABC, abstractmethod
from datetime import UTC, datetime, timedelta
import random
from typing import Any, ClassVar
import uuid

from .models import HTTPMethod


class DataGenerator(ABC):
    """Base class for all data generators"""

    @abstractmethod
    def generate(self, context: dict[str, Any] | None = None) -> Any:
        """Generate data based on context"""


class StaticGenerator(DataGenerator):
    """Generator for static/fixed values"""

    def __init__(self, value: Any):
        self.value = value

    def generate(self, context: dict[str, Any] | None = None) -> Any:  # noqa: ARG002
        return self.value


class RandomGenerator(DataGenerator):
    """Generator for random values"""

    def __init__(self, config: dict[str, Any]):
        self.config = config

    def generate(self, context: dict[str, Any] | None = None) -> Any:  # noqa: ARG002
        generator_type = self.config.get("type", "string")

        if generator_type == "int":
            return random.randint(  # noqa: S311
                self.config.get("min", 1), self.config.get("max", 100)
            )
        if generator_type == "string":
            length = self.config.get("length", 10)
            chars = self.config.get("chars", "abcdefghijklmnopqrstuvwxyz0123456789")
            return "".join(random.choices(chars, k=length))  # noqa: S311
        if generator_type == "choice":
            return random.choice(self.config.get("options", ["default"]))  # noqa: S311

        return f"random_{random.randint(1000, 9999)}"  # noqa: S311


class HealthcareGenerator(DataGenerator):
    """Generator for healthcare-specific data"""

    PATIENT_NAMES: ClassVar[list[str]] = [
        "John",
        "Jane",
        "Michael",
        "Sarah",
        "David",
        "Lisa",
        "Robert",
        "Maria",
    ]
    LAST_NAMES: ClassVar[list[str]] = [
        "Smith",
        "Johnson",
        "Williams",
        "Brown",
        "Davis",
        "Miller",
        "Wilson",
        "Moore",
    ]
    VISIT_REASONS: ClassVar[list[str]] = [
        "Checkup",
        "Follow-up",
        "Consultation",
        "Emergency",
        "Procedure",
    ]
    STATUSES: ClassVar[list[str]] = ["Scheduled", "Confirmed", "Arrived", "Complete", "Cancelled"]

    def __init__(self, data_type: str):
        self.data_type = data_type

    def generate(self, context: dict[str, Any] | None = None) -> Any:  # noqa: ARG002
        """Generate healthcare-specific data based on type"""
        # Consolidate similar return patterns to reduce number of return statements
        id_patterns = {
            "patient_id": lambda: f"PT{random.randint(100000, 999999)}",  # noqa: S311
            "appointment_id": lambda: f"APT{random.randint(100000, 999999)}",  # noqa: S311
            "provider_id": lambda: f"DR{random.randint(10000, 99999)}",  # noqa: S311
        }

        choice_patterns = {
            "patient_name": self.PATIENT_NAMES,
            "visit_reason": self.VISIT_REASONS,
            "status": self.STATUSES,
        }

        if self.data_type in id_patterns:
            return id_patterns[self.data_type]()

        if self.data_type in choice_patterns:
            return random.choice(choice_patterns[self.data_type])  # noqa: S311

        if self.data_type == "email":
            name = random.choice(self.PATIENT_NAMES).lower()  # noqa: S311
            return f"{name}{random.randint(100, 999)}@example.com"  # noqa: S311
        if self.data_type == "phone":
            area = random.randint(100, 999)  # noqa: S311
            exchange = random.randint(1000, 9999)  # noqa: S311
            return f"555-{area}-{exchange}"

        return f"healthcare_{self.data_type}_{random.randint(1000, 9999)}"  # noqa: S311


class DateTimeGenerator(DataGenerator):
    """Generator for date/time values"""

    def __init__(self, config: dict[str, Any]):
        self.config = config

    def generate(self, context: dict[str, Any] | None = None) -> str:  # noqa: ARG002
        format_str = self.config.get("format", "%Y-%m-%dT%H:%M:%SZ")

        # Calculate target date
        if "days_ago" in self.config:
            target_date = datetime.now(UTC) - timedelta(days=self.config["days_ago"])
        elif "days_future" in self.config:
            target_date = datetime.now(UTC) + timedelta(days=self.config["days_future"])
        else:
            # Random date within range
            days_range = self.config.get("days_range", 30)
            offset_days = random.randint(-days_range, days_range)  # noqa: S311
            target_date = datetime.now(UTC) + timedelta(days=offset_days)

        return target_date.strftime(format_str)


class HTTPMethodGenerator(DataGenerator):
    """Generator that creates method-appropriate test data"""

    def __init__(self, method: HTTPMethod, endpoint: str):
        self.method = method
        self.endpoint = endpoint

    def generate(self, context: dict[str, Any] | None = None) -> dict[str, Any]:  # noqa: ARG002
        """Generate appropriate data based on HTTP method"""
        if self.method == HTTPMethod.GET:
            return self._generate_query_params()
        if self.method == HTTPMethod.POST:
            return self._generate_create_body()
        if self.method in [HTTPMethod.PUT, HTTPMethod.PATCH]:
            return self._generate_update_body()
        if self.method == HTTPMethod.DELETE:
            return self._generate_delete_params()

        return {}

    def _generate_query_params(self) -> dict[str, Any]:
        """Generate realistic query parameters"""
        params = {
            "limit": random.randint(10, 100),  # noqa: S311
            "offset": random.randint(0, 500),  # noqa: S311
        }

        # Add endpoint-specific parameters
        if "patient" in self.endpoint.lower():
            params.update(
                {
                    "since": DateTimeGenerator({"days_ago": random.randint(1, 90)}).generate(),  # noqa: S311
                    "status": HealthcareGenerator("status").generate(),
                }
            )
        elif "appointment" in self.endpoint.lower():
            future_days = random.randint(0, 30)  # noqa: S311
            date_gen = DateTimeGenerator({"format": "%Y-%m-%d", "days_future": future_days})
            params.update(
                {
                    "date": date_gen.generate(),
                    "provider": HealthcareGenerator("provider_id").generate(),
                }
            )

        return params

    def _generate_create_body(self) -> dict[str, Any]:
        """Generate body for POST requests"""
        base_body = {"id": str(uuid.uuid4()), "created_at": datetime.now(UTC).isoformat()}

        if "patient" in self.endpoint.lower():
            base_body.update(
                {
                    "first_name": HealthcareGenerator("patient_name").generate(),
                    "last_name": random.choice(HealthcareGenerator.LAST_NAMES),  # noqa: S311
                    "email": HealthcareGenerator("email").generate(),
                    "phone": HealthcareGenerator("phone").generate(),
                }
            )
        elif "appointment" in self.endpoint.lower():
            future_days = random.randint(1, 30)  # noqa: S311
            scheduled_gen = DateTimeGenerator({"days_future": future_days})
            base_body.update(
                {
                    "patient_id": HealthcareGenerator("patient_id").generate(),
                    "provider_id": HealthcareGenerator("provider_id").generate(),
                    "scheduled_time": scheduled_gen.generate(),
                    "reason": HealthcareGenerator("visit_reason").generate(),
                }
            )

        return base_body

    def _generate_update_body(self) -> dict[str, Any]:
        """Generate body for PUT/PATCH requests"""
        return {
            "updated_at": datetime.now(UTC).isoformat(),
            "status": HealthcareGenerator("status").generate(),
        }

    def _generate_delete_params(self) -> dict[str, Any]:
        """Generate parameters for DELETE requests"""
        return {"force": False, "reason": "Test deletion"}


class DataGeneratorFactory:
    """Factory for creating appropriate data generators"""

    _generators: ClassVar[dict[str, type[DataGenerator]]] = {
        "static": StaticGenerator,
        "random": RandomGenerator,
        "healthcare": HealthcareGenerator,
        "datetime": DateTimeGenerator,
        "http_method": HTTPMethodGenerator,
    }

    @classmethod
    def create_generator(cls, generator_type: str, config: Any = None) -> DataGenerator:
        """Create a generator instance"""
        generator_class = cls._generators.get(generator_type)

        if not generator_class:
            msg = f"Unknown generator type: {generator_type}"
            raise ValueError(msg)

        if generator_type == "static":
            return generator_class(config)
        if generator_type in ["random", "datetime"]:
            return generator_class(config or {})
        if generator_type == "healthcare":
            return generator_class(config or "patient_id")
        if generator_type == "http_method":
            method, endpoint = (
                config if isinstance(config, tuple) else (HTTPMethod.GET, "/api/default")
            )
            return generator_class(method, endpoint)

        return generator_class(config or {})

    @classmethod
    def register_generator(cls, name: str, generator_class: type[DataGenerator]):
        """Register a new generator type"""
        cls._generators[name] = generator_class

    @classmethod
    def create_for_api(cls, method: HTTPMethod, endpoint: str) -> DataGenerator:
        """Create appropriate generator for specific API"""
        return cls.create_generator("http_method", (method, endpoint))
