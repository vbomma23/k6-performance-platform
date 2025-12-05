"""
Date Utilities

Common date and time helper functions for the DrChrono EHR performance testing framework.
"""

from datetime import date, datetime, timedelta
import random


class DateHelper:
    """Helper class for date and time operations"""

    @staticmethod
    def get_current_timestamp() -> str:
        """Get current timestamp in ISO format"""
        return datetime.now().isoformat()

    @staticmethod
    def get_future_date(days: int = 7) -> date:
        """Get a future date by adding specified days"""
        return date.today() + timedelta(days=days)

    @staticmethod
    def get_random_appointment_time() -> datetime:
        """Generate a random appointment time in business hours"""
        base_date = datetime.now() + timedelta(days=random.randint(1, 30))
        # Business hours: 8 AM to 6 PM
        hour = random.randint(8, 17)
        minute = random.choice([0, 15, 30, 45])

        return base_date.replace(hour=hour, minute=minute, second=0, microsecond=0)

    @staticmethod
    def format_appointment_time(dt: datetime) -> str:
        """Format datetime for API requests"""
        return dt.strftime("%Y-%m-%dT%H:%M:%S")

    @staticmethod
    def get_business_days(start_date: date, days: int) -> list[date]:
        """Get list of business days starting from start_date"""
        business_days = []
        current_date = start_date

        while len(business_days) < days:
            if current_date.weekday() < 5:  # Monday to Friday
                business_days.append(current_date)
            current_date += timedelta(days=1)

        return business_days
