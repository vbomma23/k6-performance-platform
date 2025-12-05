"""
Environment Data Enhancer Manager

Handles environment-specific data enhancements and transformations.
"""

from typing import Any

from src.config.settings import settings
from src.utils.logger import LoggerFactory

from ..models import APITestData, HTTPMethod
from .base import BaseManager
from .dynamic_generator import DynamicDataManager

logger = LoggerFactory.get_logger(__name__)


class EnvironmentEnhancerManager(BaseManager):
    """Manages environment-specific data enhancements"""

    def __init__(self, data_directory=None):
        super().__init__(data_directory)
        self.dynamic_manager = DynamicDataManager(data_directory)

    def enhance_static_data(
        self, static_data: APITestData, endpoint: str, method: HTTPMethod
    ) -> APITestData:
        """Enhance static API data with environment-specific values"""
        # Create enhanced data with proper attribute initialization
        enhanced_data = APITestData(
            endpoint=static_data.endpoint,
            method=static_data.method,
            category=static_data.category,
            priority=static_data.priority,
            query_params=static_data.query_params.copy() if static_data.query_params else {},
            request_body=static_data.request_body.copy() if static_data.request_body else {},
            headers=static_data.headers.copy() if static_data.headers else {},
            description=getattr(static_data, "description", ""),
            data_type=getattr(static_data, "data_type", static_data.data_type),
            variations=getattr(static_data, "variations", []).copy()
            if getattr(static_data, "variations", None)
            else [],
            weight=getattr(static_data, "weight", 1),
            expected_status=getattr(
                static_data, "expected_status", self._get_expected_status(method.value)
            ),
        )

        # Add environment-specific enhancements
        if settings.environment.env_type.value in ["staging", "performance"]:
            enhanced_data = self._add_environment_enhancements(enhanced_data, endpoint, method)

        return enhanced_data

    def _add_environment_enhancements(
        self, data: APITestData, endpoint: str, method: HTTPMethod
    ) -> APITestData:
        """Add environment-specific enhancements to data"""
        # Enhance request body with dynamic values
        if data.request_body:
            data.request_body = self._add_dynamic_values(data.request_body, endpoint, method.value)

        # Enhance query params with staging variations
        if data.query_params:
            data.query_params = self._add_staging_variations(
                data.query_params, endpoint, method.value
            )

        # Add environment-specific headers
        env_headers = self._get_environment_headers()
        if env_headers:
            data.headers.update(env_headers)

        return data

    def _add_dynamic_values(
        self, body: dict[str, Any], endpoint: str, method: str
    ) -> dict[str, Any]:
        """Add dynamic values to request body"""
        if not isinstance(body, dict):
            return body

        enhanced_body = body.copy()

        # Add random IDs for staging/performance testing
        for key, value in enhanced_body.items():
            if "id" in key.lower() and isinstance(value, int | str):
                if "doctor" in key.lower():
                    enhanced_body[key] = self.dynamic_manager.get_test_id("doctor")
                elif "patient" in key.lower():
                    enhanced_body[key] = self.dynamic_manager.get_test_id("patient")

        return enhanced_body

    def _add_staging_variations(
        self, params: dict[str, Any], endpoint: str, method: str
    ) -> dict[str, Any]:
        """Add staging-specific parameter variations"""
        if not isinstance(params, dict):
            return params

        enhanced_params = params.copy()

        # Add staging-specific parameters
        if "appointments" in endpoint:
            enhanced_params.update({"verbose": "true", "include_archived": "false"})

        return enhanced_params

    def _get_environment_headers(self) -> dict[str, str]:
        """Get environment-specific headers"""
        env_type = settings.environment.env_type.value

        headers = {
            "X-Environment": env_type,
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

        if env_type in ["staging", "performance"]:
            headers["X-Test-Mode"] = "true"

        return headers

    def _get_expected_status(self, method: str) -> int:
        """Get expected HTTP status code based on method"""
        status_map = {"GET": 200, "POST": 201, "PUT": 200, "PATCH": 200, "DELETE": 204}
        return status_map.get(method, 200)

    def validate(self) -> dict[str, Any]:
        """Validate environment enhancer state"""
        return {
            "environment": settings.environment.env_type.value,
            "dynamic_manager_valid": self.dynamic_manager.validate(),
        }
