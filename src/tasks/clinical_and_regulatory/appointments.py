"""
Appointment Management Tasks for Clinical Operations
Handles appointment CRUD operations with comprehensive error handling
"""

from locust import task

from src.tasks.base_task import BaseTaskSet
from src.utils.http_status_codes import HTTPStatus
from src.utils.logger import LoggerFactory
from src.utils.test_data import test_data_manager

logger = LoggerFactory.get_logger(__name__)


class AppointmentTasks(BaseTaskSet):
    """Task set for appointment management operations"""

    @task(3)
    def get_appointments(self):
        """Retrieve appointments list with pagination"""
        endpoint = "/api/appointments"

        self.execute_get_request(
            endpoint=endpoint,
            transaction_name="Get Appointments",
            response_handler=self.handle_appointments_response,
            operation="get_appointments",
        )

    @task(2)
    def get_appointment_by_id(self):
        """Retrieve specific appointment details"""
        appointment_id = test_data_manager.get_test_id("appointment")
        endpoint = f"/api/appointments/{appointment_id}"

        self.execute_get_request(
            endpoint=endpoint,
            transaction_name="Get Appointment Details",
            response_handler=self.handle_appointment_detail_response,
            operation="get_appointment_detail",
            locust_name="/api/appointments/{id}",
        )

    def handle_appointments_response(self, response, duration: float, **kwargs) -> bool:
        """Handle appointments list response"""
        if response.status_code == HTTPStatus.OK:
            try:
                data = response.json()
                appointments = data.get("results", [])

                if isinstance(appointments, list):
                    response.success()

                    msg = "Fetched %d appointments on this page in %.2fms."
                    if data.get("next"):
                        msg = f"{msg} More pages available (pagination in effects)."

                    logger.info(
                        msg,
                        len(appointments),
                        duration,
                    )

                    return True
                response.failure("Invalid appointments data format")
                return False

            except ValueError:
                response.failure("Invalid JSON response")
                return False
        else:
            return self._handle_error_response(
                response, kwargs.get("operation", "get_appointments")
            )

    def handle_appointment_detail_response(self, response, duration: float, **kwargs) -> bool:
        """Handle single appointment detail response"""
        if response.status_code == HTTPStatus.OK:
            try:
                appointment = response.json()
                required_fields = [
                    "id",
                    "patient",
                    "doctor",
                    "scheduled_time",
                    "exam_room",
                    "office",
                ]

                is_valid, error_msg = self.validate_required_fields(appointment, required_fields)
                if is_valid:
                    response.success()
                    logger.info(
                        "Retrieved appointment %s in %.2fms", appointment.get("id"), duration
                    )
                    return True
                response.failure(f"Appointment validation failed: {error_msg}")
                return False

            except ValueError:
                response.failure("Invalid JSON response")
                return False
        else:
            return self._handle_error_response(
                response, kwargs.get("operation", "get_appointment_detail")
            )
