"""
Patient Domain Model

Core domain model for patient entities in the DrChrono EHR system.
"""

from dataclasses import dataclass
from datetime import date


@dataclass
class Patient:
    """Domain model for patient entities"""

    id: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    middle_name: str | None = None
    date_of_birth: date | None = None
    gender: str | None = None
    email: str | None = None
    phone: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    zip_code: str | None = None
    insurance_id: str | None = None

    def is_valid(self) -> bool:
        """Basic validation for patient data"""
        return (
            self.first_name is not None
            and self.last_name is not None
            and self.date_of_birth is not None
        )
