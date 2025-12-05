"""
Appointment Service

This module provides the AppointmentService, which encapsulates the business logic
for appointment-related operations. It serves as a crucial layer in the application's
architecture, decoupling the core logic from the API interaction layer (e.g., Locust tasks).

The primary responsibilities of this service are:
1.  **Payload Creation**: Transforming the `Appointment` data model into a dictionary
    format suitable for API request payloads (e.g., for creating new appointments).
2.  **Response Validation**: Offering methods to validate the structure and content
    of API responses, ensuring that the data received from the server is consistent
    and contains all necessary fields.

By centralizing this logic, the service promotes code reusability, simplifies the
task definitions, and makes the overall system easier to maintain and test.
"""

import dataclasses
from datetime import datetime
from typing import Any

from src.core.models.appointment import Appointment


class AppointmentService:
    """Service class for appointment business logic"""

    @staticmethod
    def create_appointment_payload(appointment: Appointment) -> dict[str, Any]:
        """
        Create API payload from appointment model.

        Converts the Appointment dataclass to a dictionary, filtering out any
        fields that are `None` and the `id` field, which is not needed for
        creation payloads. It also correctly formats the `scheduled_time`.
        """
        # Convert dataclass to dict, excluding 'id' and fields with None values
        payload = {
            field.name: getattr(appointment, field.name)
            for field in dataclasses.fields(appointment)
            if getattr(appointment, field.name) is not None and field.name != "id"
        }

        # Handle special formatting for datetime
        if "scheduled_time" in payload and isinstance(payload["scheduled_time"], datetime):
            payload["scheduled_time"] = payload["scheduled_time"].isoformat()

        return payload

    @staticmethod
    def validate_appointment_response(response_data: dict[str, Any]) -> bool:
        """Validate appointment API response"""
        required_fields = ["id", "patient", "doctor", "scheduled_time", "exam_room", "office"]
        return all(field in response_data for field in required_fields)
