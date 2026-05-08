"""
Input validation utilities for InboxIQ.
"""

import re
from typing import Tuple


def validate_email(email: str) -> Tuple[bool, str]:
    """Validate Gmail address format."""
    if not email:
        return False, "Email address cannot be empty."
    email = email.strip()
    pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
    if not re.match(pattern, email):
        return False, "Please enter a valid email address."
    if not email.endswith("@gmail.com"):
        return False, "InboxIQ currently supports Gmail addresses only."
    return True, ""


def validate_app_password(password: str) -> Tuple[bool, str]:
    """Validate Gmail app password format."""
    if not password:
        return False, "App password cannot be empty."
    # Remove spaces (Google formats them in groups of 4)
    clean = password.replace(" ", "")
    if len(clean) < 16:
        return False, "App password should be 16 characters. Make sure you're using a Gmail App Password, not your regular Gmail password."
    if not re.match(r"^[a-zA-Z0-9 ]+$", password):
        return False, "App password contains invalid characters."
    return True, ""


def validate_email_count(count: int) -> Tuple[bool, str]:
    """Validate the number of emails to fetch."""
    if count < 1:
        return False, "Must fetch at least 1 email."
    if count > 100:
        return False, "Maximum 100 emails can be fetched at once."
    return True, ""
