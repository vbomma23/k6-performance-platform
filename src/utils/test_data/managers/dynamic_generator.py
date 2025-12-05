"""
Dynamic Data Generator Manager

Handles dynamic generation of test data when static data is not available.
"""

import random
from typing import Any

from src.config.settings import settings
from src.utils.logger import LoggerFactory

from ..models import APITestData, DataType, HTTPMethod, Priority
from .base import BaseManager

logger = LoggerFactory.get_logger(__name__)


class DynamicDataManager(BaseManager):
    """Manages dynamic generation of API test data"""

    def __init__(self, data_directory=None):
        super().__init__(data_directory)
        self._valid_ids: dict[str, list[int | str]] = {}
        self._load_valid_test_ids()

    def _load_valid_test_ids(self) -> None:
        """Load environment-specific valid test IDs"""
        environment = settings.environment.env_type.value

        if environment in ["staging", "performance"]:
            self._valid_ids = {
                "doctor": [1, 2, 3, 4, 5, 100, 101, 102],
                "patient": [1, 2, 3, 4, 5, 200, 201, 202],
                "office": [1, 2, 3],
                "appointment": [
                    243986133,
                    243986085,
                    243986081,
                    243986121,
                    243986106,
                    243986130,
                    243986103,
                    243986126,
                ],
            }
        else:
            self._valid_ids = {"doctor": [1], "patient": [1], "office": [1], "appointment": [1]}

        logger.info(f"Loaded valid test IDs for {environment} environment")

    def generate_api_data(self, endpoint: str, method: HTTPMethod) -> APITestData:
        """Generate dynamic API test data when static data is not available"""
        query_params = self._get_method_specific_params(endpoint, method.value)
        request_body = {}

        if method in [HTTPMethod.POST, HTTPMethod.PUT, HTTPMethod.PATCH]:
            request_body = self._generate_default_body(endpoint, method.value)

        headers = self._get_dynamic_headers(endpoint, method.value)

        return APITestData(
            endpoint=endpoint,
            method=method,
            category=self._categorize_endpoint(endpoint),
            priority=Priority.MEDIUM,
            query_params=query_params,
            request_body=request_body,
            headers=headers,
            description=f"Dynamic data for {method.value} {endpoint}",
            data_type=DataType.DYNAMIC,
            variations=[],
            weight=1,
            expected_status=self._get_expected_status(method.value),
        )

    def _get_method_specific_params(self, endpoint: str, method: str) -> dict[str, Any]:
        """Generate method-specific query parameters"""
        base_params = {}

        if method == "GET":
            if "appointments" in endpoint:
                base_params.update(
                    {
                        "since": "2021-06-04",
                    }
                )
            elif "patients" in endpoint:
                base_params.update({"date_of_birth": "1990-01-01", "gender": "Male"})
            elif "doctors" in endpoint:
                base_params.update({"is_active": "true"})

        return base_params

    def _generate_default_body(self, endpoint: str, method: str) -> dict[str, Any]:
        """Generate default request body based on endpoint and method"""
        body = {}

        if method in ["POST", "PUT", "PATCH"]:
            if "appointments" in endpoint:
                body = {
                    "doctor": self.get_test_id("doctor"),
                    "patient": self.get_test_id("patient"),
                    "exam_room": 1,
                    "office": self.get_test_id("office"),
                    "duration": 30,
                    "date": "2024-12-01",
                    "time": "09:00:00",
                }
            elif "patients" in endpoint:
                body = {
                    "first_name": "Test",
                    "last_name": "Patient",
                    "gender": "Male",
                    "date_of_birth": "1990-01-01",
                }

        return body

    def _get_dynamic_headers(self, endpoint: str, method: str) -> dict[str, str]:
        """Generate dynamic headers based on endpoint and method"""
        headers = {"Accept": "application/json", "User-Agent": "DrChrono-Performance-Test/1.0"}

        if method in ["POST", "PUT", "PATCH"]:
            headers["Content-Type"] = "application/json"

        return headers

    def get_test_id(self, resource_type: str) -> int | str:
        """Get a random valid test ID for the specified resource type"""
        if resource_type in self._valid_ids:
            return random.choice(self._valid_ids[resource_type])
        return 1  # Default fallback

    def _get_expected_status(self, method: str) -> int:
        """Get expected HTTP status code based on method"""
        status_map = {"GET": 200, "POST": 201, "PUT": 200, "PATCH": 200, "DELETE": 204}
        return status_map.get(method, 200)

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

    def validate(self) -> dict[str, Any]:
        """Validate dynamic data generator state"""
        return {
            "valid_ids_count": len(self._valid_ids),
            "environment": settings.environment.env_type.value,
            "total_test_ids": sum(len(ids) for ids in self._valid_ids.values()),
        }
