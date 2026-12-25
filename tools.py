"""Local Python functions exposed as callable tools to the AI Agent."""

from datetime import datetime
from zoneinfo import ZoneInfo


def calculator(a: int, b: int) -> int:
    """Return the sum of two integers."""
    return a + b


def get_current_time() -> str:
    """Return the current date and time in India (IST)."""
    return datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%d-%m-%Y %I:%M:%S %p")
