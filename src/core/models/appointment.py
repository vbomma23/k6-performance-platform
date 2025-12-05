"""
Defines the Appointment Domain Model.

This module contains the `Appointment` dataclass, which serves as the core
domain model for representing appointment entities. It provides a structured,
type-safe representation of appointment data, decoupling business logic from
raw API data structures.
"""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class Appointment:
    """
    Represents an appointment, encapsulating all its properties.

    This dataclass models appointment data used throughout the application.
    Fields are optional to flexibly handle different contexts, such as creating
    a new appointment (where `id` is absent) versus reading an existing one.
    """

    id: int | None = None
    doctor: int | None = None
    exam_room: int | None = None
    office: int | None = None
    patient: int | None = None
    scheduled_time: datetime | None = None
    appointment_type: str | None = None
    duration: int | None = None
    reason: str | None = None
    allow_overlapping: bool | None = None

    def is_valid(self) -> bool:
        """
        Checks if the appointment instance contains minimum required fields.

        This validation is a business rule to ensure the appointment has enough
        data to be considered logically complete.

        Returns:
            bool: True if essential fields are populated, otherwise False.
        """
        return (
            self.patient is not None
            and self.doctor is not None
            and self.scheduled_time is not None
            and self.office is not None
            and self.exam_room is not None
        )
