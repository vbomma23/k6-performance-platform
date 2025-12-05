"""
String Utilities

Common string manipulation helper functions for the DrChrono EHR performance testing framework.
"""

import random
import string


class StringHelper:
    """Helper class for string operations"""

    @staticmethod
    def generate_random_string(length: int = 10) -> str:
        """Generate a random string of specified length"""
        return "".join(random.choices(string.ascii_letters + string.digits, k=length))

    @staticmethod
    def generate_patient_id() -> str:
        """Generate a realistic patient ID"""
        return f"PT{random.randint(10000, 99999)}"

    @staticmethod
    def generate_doctor_id() -> str:
        """Generate a realistic doctor ID"""
        return f"DR{random.randint(10000, 99999)}"

    @staticmethod
    def generate_appointment_id() -> str:
        """Generate a realistic appointment ID"""
        return f"APT{random.randint(100000, 999999)}"

    @staticmethod
    def mask_sensitive_data(data: str, mask_char: str = "*", visible_chars: int = 4) -> str:
        """Mask sensitive data for logging"""
        if len(data) <= visible_chars:
            return mask_char * len(data)
        return data[:visible_chars] + mask_char * (len(data) - visible_chars)

    @staticmethod
    def truncate_log_text(text: str, max_length: int = 100) -> str:
        """Truncate text for logging purposes"""
        if len(text) <= max_length:
            return text
        return text[:max_length] + "..."
