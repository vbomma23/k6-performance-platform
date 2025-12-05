"""
Mock Response Fixtures

Mock API responses for testing and development purposes.
"""

from typing import Any


class MockResponses:
    """Mock API responses for testing"""

    @staticmethod
    def appointment_list_response() -> dict[str, Any]:
        """Mock response for appointment list API"""
        return {
            "count": 2,
            "next": None,
            "previous": None,
            "results": [
                {
                    "id": "123456",
                    "patient": "78901",
                    "doctor": "45678",
                    "scheduled_time": "2025-08-15T10:00:00",
                    "duration": 30,
                    "office": "1",
                    "appointment_type": "Consultation",
                    "status": "Scheduled",
                    "reason": "Follow-up visit",
                },
                {
                    "id": "123457",
                    "patient": "78902",
                    "doctor": "45679",
                    "scheduled_time": "2025-08-15T11:00:00",
                    "duration": 45,
                    "office": "2",
                    "appointment_type": "Physical Exam",
                    "status": "Confirmed",
                    "reason": "Annual checkup",
                },
            ],
        }

    @staticmethod
    def appointment_detail_response() -> dict[str, Any]:
        """Mock response for appointment detail API"""
        return {
            "id": "123456",
            "patient": "78901",
            "doctor": "45678",
            "scheduled_time": "2025-08-15T10:00:00",
            "duration": 30,
            "office": "1",
            "appointment_type": "Consultation",
            "status": "Scheduled",
            "reason": "Follow-up visit",
            "notes": "Patient reported improvement in symptoms",
            "created_at": "2025-08-01T09:00:00",
            "updated_at": "2025-08-05T14:30:00",
        }

    @staticmethod
    def patient_response() -> dict[str, Any]:
        """Mock response for patient API"""
        return {
            "id": "78901",
            "first_name": "John",
            "last_name": "Doe",
            "middle_name": "Michael",
            "date_of_birth": "1980-05-15",
            "gender": "Male",
            "email": "john.doe@example.com",
            "phone": "+1-555-123-4567",
            "address": "123 Main St",
            "city": "Anytown",
            "state": "CA",
            "zip_code": "12345",
        }
