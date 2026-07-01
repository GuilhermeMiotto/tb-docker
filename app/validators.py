"""Input validation for the Task Manager application."""

from datetime import datetime, timezone
from typing import Any

from app.models import TaskPriority, TaskStatus


class ValidationError(Exception):
    """Raised when input validation fails."""

    def __init__(self, message, field=None):
        self.message = message
        self.field = field
        super().__init__(self.message)


def validate_task_title(title: Any) -> str:
    """Validate and sanitize a task title.

    Args:
        title: The title value to validate.

    Returns:
        The sanitized title string.

    Raises:
        ValidationError: If the title is invalid.
    """
    if not isinstance(title, str):
        raise ValidationError("Title must be a string", field="title")

    title = title.strip()

    if not title:
        raise ValidationError("Title cannot be empty", field="title")

    if len(title) > 200:
        raise ValidationError("Title cannot exceed 200 characters", field="title")

    return title


def validate_task_description(description: Any) -> str:
    """Validate and sanitize a task description.

    Args:
        description: The description value to validate.

    Returns:
        The sanitized description string.

    Raises:
        ValidationError: If the description is invalid.
    """
    if description is None:
        return ""

    if not isinstance(description, str):
        raise ValidationError("Description must be a string", field="description")

    description = description.strip()

    if len(description) > 2000:
        raise ValidationError(
            "Description cannot exceed 2000 characters", field="description"
        )

    return description


def validate_task_status(status: Any) -> TaskStatus:
    """Validate a task status value.

    Args:
        status: The status value to validate.

    Returns:
        The corresponding TaskStatus enum value.

    Raises:
        ValidationError: If the status is invalid.
    """
    if isinstance(status, TaskStatus):
        return status

    if not isinstance(status, str):
        raise ValidationError("Status must be a string", field="status")

    valid_statuses = [s.value for s in TaskStatus]
    if status not in valid_statuses:
        raise ValidationError(
            f"Invalid status. Must be one of: {', '.join(valid_statuses)}",
            field="status",
        )

    return TaskStatus(status)


def validate_task_priority(priority: Any) -> TaskPriority:
    """Validate a task priority value.

    Args:
        priority: The priority value to validate.

    Returns:
        The corresponding TaskPriority enum value.

    Raises:
        ValidationError: If the priority is invalid.
    """
    if isinstance(priority, TaskPriority):
        return priority

    if not isinstance(priority, str):
        raise ValidationError("Priority must be a string", field="priority")

    valid_priorities = [p.value for p in TaskPriority]
    if priority not in valid_priorities:
        raise ValidationError(
            f"Invalid priority. Must be one of: {', '.join(valid_priorities)}",
            field="priority",
        )

    return TaskPriority(priority)


def validate_due_date(due_date: Any) -> datetime:
    """Validate a due date value.

    Args:
        due_date: The due date value to validate (ISO format string).

    Returns:
        The parsed datetime object.

    Raises:
        ValidationError: If the due date is invalid or in the past.
    """
    if due_date is None:
        return None

    if isinstance(due_date, datetime):
        return due_date

    if not isinstance(due_date, str):
        raise ValidationError("Due date must be an ISO format string", field="due_date")

    try:
        parsed = datetime.fromisoformat(due_date)
    except (ValueError, TypeError):
        raise ValidationError(
            "Due date must be in ISO format (e.g., 2024-12-31T23:59:59)",
            field="due_date",
        )

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)

    return parsed


def validate_tags(tags: Any) -> list:
    """Validate a list of tags.

    Args:
        tags: The tags value to validate.

    Returns:
        The validated list of tag strings.

    Raises:
        ValidationError: If the tags are invalid.
    """
    if tags is None:
        return []

    if not isinstance(tags, list):
        raise ValidationError("Tags must be a list", field="tags")

    if len(tags) > 10:
        raise ValidationError("Cannot have more than 10 tags", field="tags")

    validated_tags = []
    for tag in tags:
        if not isinstance(tag, str):
            raise ValidationError("Each tag must be a string", field="tags")
        tag = tag.strip().lower()
        if not tag:
            continue
        if len(tag) > 50:
            raise ValidationError(
                "Each tag cannot exceed 50 characters", field="tags"
            )
        validated_tags.append(tag)

    return validated_tags
