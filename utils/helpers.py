"""
Helper utilities for InboxIQ.
"""

import json
import os
from typing import List, Dict


def load_demo_emails() -> List[Dict]:
    """Load demo emails from mock_emails.json."""
    demo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "demo", "mock_emails.json")
    try:
        with open(demo_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []


def format_timestamp(ts: str) -> str:
    """Format a timestamp string for display."""
    import datetime
    try:
        dt = datetime.datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
        return dt.strftime("%b %d, %Y · %I:%M %p")
    except Exception:
        return ts


def truncate_text(text: str, max_len: int = 100) -> str:
    """Truncate text to max_len characters."""
    if not text:
        return ""
    if len(text) <= max_len:
        return text
    return text[:max_len].rstrip() + "..."


def get_sender_initials(sender_name: str) -> str:
    """Get initials from sender name for avatar display."""
    if not sender_name:
        return "?"
    parts = sender_name.strip().split()
    if len(parts) >= 2:
        return (parts[0][0] + parts[-1][0]).upper()
    return sender_name[0].upper() if sender_name else "?"
