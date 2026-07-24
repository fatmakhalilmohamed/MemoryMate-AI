from datetime import datetime
import re


class Helpers:
    """
    Common helper methods used across the MemoryMate AI project.
    """

    @staticmethod
    def current_datetime() -> str:
        """
        Return the current date and time.
        """
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def current_date() -> str:
        """
        Return today's date.
        """
        return datetime.now().strftime("%Y-%m-%d")

    @staticmethod
    def current_time() -> str:
        """
        Return the current time.
        """
        return datetime.now().strftime("%H:%M")

    @staticmethod
    def clean_text(text: str) -> str:
        """
        Remove extra spaces and line breaks.
        """
        if not text:
            return ""

        text = re.sub(r"\s+", " ", text)
        return text.strip()

    @staticmethod
    def capitalize_words(text: str) -> str:
        """
        Capitalize every word.
        """
        if not text:
            return ""

        return text.title()

    @staticmethod
    def is_empty(value) -> bool:
        """
        Check if a value is empty.
        """
        return value is None or str(value).strip() == ""

    @staticmethod
    def validate_age(age) -> bool:
        """
        Validate patient age.
        """
        try:
            age = int(age)
            return 0 < age <= 120
        except (TypeError, ValueError):
            return False

    @staticmethod
    def validate_phone(phone: str) -> bool:
        """
        Basic phone number validation.
        """
        phone = phone.replace(" ", "").replace("-", "")
        return phone.isdigit() and 8 <= len(phone) <= 15

    @staticmethod
    def truncate_text(text: str, max_length: int = 100) -> str:
        """
        Shorten long text.
        """
        if len(text) <= max_length:
            return text

        return text[:max_length] + "..."

    @staticmethod
    def format_medicine(name: str, dosage: str, time: str) -> str:
        """
        Format medicine information.
        """
        return f"{name} ({dosage}) - {time}"