from abc import ABCMeta
from collections.abc import Callable
import time
from typing import cast

from locust import TaskSet

from src.users.drc_user import DRCUsers
from src.utils.http_status_codes import HTTPStatus
from src.utils.logger import LoggerFactory
from src.utils.monitoring.performance_metrics import track_business_transaction
from src.utils.test_data import test_data_manager
from src.utils.test_data.models import HTTPMethod

logger = LoggerFactory.get_logger(__name__)

# Constants
LOG_TEXT_LIMIT = 100


# Create a new metaclass that inherits from the metaclasses of both base classes
# to resolve the metaclass conflict.
class TaskSetMeta(type(TaskSet), ABCMeta):
    pass


class BaseTaskSet(TaskSet, metaclass=TaskSetMeta):
    """
    Base task set with common functionality for API operations
    """

    @property
    def user(self) -> DRCUsers:
        return cast(DRCUsers, super().user)

    def execute_get_request(
        self, endpoint: str, transaction_name: str, response_handler: Callable, **kwargs
    ):
        """Generic GET request execution with standardized error handling"""
        start_time = time.time()

        try:
            self.user.refresh_token_if_needed()

            # Get API data using the new unified approach
            api_data = test_data_manager.get_api_data(endpoint, HTTPMethod.GET)

            # Use provided parameters or fall back to API data
            query_params = kwargs.get("query_params") or api_data.query_params
            headers = kwargs.get("headers") or api_data.headers or {}
            locust_name = kwargs.get("locust_name", endpoint)

            with self.client.get(
                endpoint,
                name=locust_name,
                params=query_params,
                headers=headers,
                catch_response=True,
            ) as response:
                duration = (time.time() - start_time) * 1000
                success = response_handler(response, duration, **kwargs)
                self._track_transaction(
                    transaction_name, duration, success, "GET", endpoint, response.status_code
                )

        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self._track_transaction(
                transaction_name, duration, False, "GET", endpoint, error=str(e)
            )

    def execute_post_request(
        self, endpoint: str, transaction_name: str, response_handler: Callable, **kwargs
    ):
        """Generic POST request execution with standardized error handling"""
        start_time = time.time()

        try:
            self.user.refresh_token_if_needed()

            # Get API data using the new unified approach
            api_data = test_data_manager.get_api_data(endpoint, HTTPMethod.POST)

            # Use provided parameters or fall back to API data
            request_body = kwargs.get("request_body") or api_data.request_body
            headers = kwargs.get("headers") or api_data.headers
            locust_name = kwargs.get("locust_name", endpoint)

            with self.client.post(
                endpoint,
                name=locust_name,
                json=request_body,
                headers=headers,
                catch_response=True,
            ) as response:
                duration = (time.time() - start_time) * 1000
                success = response_handler(response, duration, **kwargs)

                self._track_transaction(
                    transaction_name, duration, success, "POST", endpoint, response.status_code
                )

        except Exception as e:
            duration = (time.time() - start_time) * 1000
            logger.exception("Exception in %s", transaction_name)
            self._track_transaction(
                transaction_name, duration, False, "POST", endpoint, error=str(e)
            )

    def execute_put_request(
        self, endpoint: str, transaction_name: str, response_handler: Callable, **kwargs
    ):
        """Generic PUT request execution with standardized error handling"""
        start_time = time.time()

        try:
            self.user.refresh_token_if_needed()

            # Get API data using the new unified approach
            api_data = test_data_manager.get_api_data(endpoint, HTTPMethod.PUT)

            # Use provided parameters or fall back to API data
            request_body = kwargs.get("request_body") or api_data.request_body
            headers = kwargs.get("headers") or api_data.headers
            locust_name = kwargs.get("locust_name", endpoint)

            with self.client.put(
                endpoint,
                name=locust_name,
                json=request_body,
                headers=headers,
                catch_response=True,
            ) as response:
                duration = (time.time() - start_time) * 1000
                success = response_handler(response, duration, **kwargs)

                self._track_transaction(
                    transaction_name, duration, success, "PUT", endpoint, response.status_code
                )

        except Exception as e:
            duration = (time.time() - start_time) * 1000
            logger.exception("Exception in %s", transaction_name)
            self._track_transaction(
                transaction_name, duration, False, "PUT", endpoint, error=str(e)
            )

    def execute_delete_request(
        self, endpoint: str, transaction_name: str, response_handler: Callable, **kwargs
    ):
        """Generic DELETE request execution with standardized error handling"""
        start_time = time.time()

        try:
            self.user.refresh_token_if_needed()

            # Get API data using the new unified approach
            api_data = test_data_manager.get_api_data(endpoint, HTTPMethod.DELETE)

            # Use provided parameters or fall back to API data
            headers = kwargs.get("headers") or api_data.headers
            locust_name = kwargs.get("locust_name", endpoint)

            with self.client.delete(
                endpoint,
                name=locust_name,
                headers=headers,
                catch_response=True,
            ) as response:
                duration = (time.time() - start_time) * 1000
                success = response_handler(response, duration, **kwargs)

                self._track_transaction(
                    transaction_name, duration, success, "DELETE", endpoint, response.status_code
                )

        except Exception as e:
            duration = (time.time() - start_time) * 1000
            logger.exception("Exception in %s", transaction_name)
            self._track_transaction(
                transaction_name, duration, False, "DELETE", endpoint, error=str(e)
            )

    def handle_validated_response(
        self, response, duration: float, expected_status: int = HTTPStatus.OK, **kwargs
    ) -> bool:
        """Handle response with validation"""
        if response.status_code == expected_status:
            response.success()
            return True
        response.failure(f"Expected {expected_status}, got {response.status_code}")
        return False

    def handle_standard_response(
        self, response, duration: float, success_status: int = HTTPStatus.OK, **kwargs
    ) -> bool:
        """Standard response handler with basic validation"""
        if response.status_code == success_status:
            response.success()
            return True
        return self._handle_error_response(response, kwargs.get("operation", "API call"))

    def _handle_error_response(self, response, operation: str) -> bool:
        """Handle error responses with appropriate logging"""
        error_msg = f"{operation} failed: {response.status_code}"
        if hasattr(response, "text"):
            error_msg += f" - {response.text[:LOG_TEXT_LIMIT]}"

        response.failure(error_msg)
        logger.warning("Error in %s: %s", operation, error_msg)
        return False

    @staticmethod
    def validate_required_fields(data: dict, required_fields: list[str]) -> tuple[bool, str]:
        """Validate that required fields are present in response data"""
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return False, f"Missing required fields: {missing_fields}"
        return True, ""

    @staticmethod
    def generic_success_message(entity: str, count: int, duration: float) -> str:
        """Generate a generic success message"""
        return f"Successfully processed {count} {entity}(s) in {duration:.2f}ms"

    def _track_transaction(
        self,
        transaction_name: str,
        duration: float,
        success: bool,
        method: str,
        endpoint: str,
        status_code: int | None = None,
        error: str | None = None,
    ):
        """Track business transaction with comprehensive metrics"""
        track_business_transaction(
            transaction_name,
            duration,
            success=success,
            user_type=self.user.__class__.__name__,
            method=method,
            endpoint=endpoint,
            status_code=status_code,
            error=error,
        )
