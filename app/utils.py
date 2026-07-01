"""Utility functions for the Task Manager application."""

import re
from datetime import datetime, timezone
from typing import Optional


def format_datetime(dt: Optional[datetime], fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    """Format a datetime object to string.

    Args:
        dt: The datetime object to format. Returns empty string if None.
        fmt: The format string to use.

    Returns:
        Formatted datetime string.
    """
    if dt is None:
        return ""
    return dt.strftime(fmt)


def parse_iso_datetime(date_string: str) -> Optional[datetime]:
    """Parse an ISO format datetime string.

    Args:
        date_string: The ISO format string to parse.

    Returns:
        Parsed datetime object, or None if parsing fails.
    """
    if not date_string:
        return None
    try:
        dt = datetime.fromisoformat(date_string)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except (ValueError, TypeError):
        return None


def slugify(text: str) -> str:
    """Convert text to a URL-friendly slug.

    Args:
        text: The text to slugify.

    Returns:
        A lowercase, hyphen-separated slug string.
    """
    if not text:
        return ""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    text = text.strip("-")
    return text


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate text to a maximum length with a suffix.

    Args:
        text: The text to truncate.
        max_length: Maximum length including suffix.
        suffix: The suffix to append when truncating.

    Returns:
        The truncated text.
    """
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def calculate_days_until(target_date: Optional[datetime]) -> Optional[int]:
    """Calculate the number of days until a target date.

    Args:
        target_date: The target datetime.

    Returns:
        Number of days until the target date, or None if no date provided.
        Negative values mean the date has passed.
    """
    if target_date is None:
        return None
    now = datetime.now(timezone.utc)
    if target_date.tzinfo is None:
        target_date = target_date.replace(tzinfo=timezone.utc)
    delta = target_date - now
    return delta.days


def generate_task_summary(tasks: list) -> dict:
    """Generate a summary of tasks by status and priority.

    Args:
        tasks: List of Task objects.

    Returns:
        Dictionary with summary statistics.
    """
    from app.models import TaskPriority, TaskStatus

    summary = {
        "total": len(tasks),
        "by_status": {},
        "by_priority": {},
        "overdue": 0,
    }

    for status in TaskStatus:
        summary["by_status"][status.value] = 0

    for priority in TaskPriority:
        summary["by_priority"][priority.value] = 0

    for task in tasks:
        summary["by_status"][task.status.value] += 1
        summary["by_priority"][task.priority.value] += 1
        if task.is_overdue():
            summary["overdue"] += 1

    return summary
