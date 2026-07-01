"""Unit tests for the validators module."""

from datetime import datetime, timezone

import pytest

from app.models import TaskPriority, TaskStatus
from app.validators import (
    ValidationError,
    validate_due_date,
    validate_tags,
    validate_task_description,
    validate_task_priority,
    validate_task_status,
    validate_task_title,
)


class TestValidateTaskTitle:
    """Tests for validate_task_title."""

    def test_valid_title(self):
        assert validate_task_title("My Task") == "My Task"

    def test_strips_whitespace(self):
        assert validate_task_title("  Hello  ") == "Hello"

    def test_empty_string_raises(self):
        with pytest.raises(ValidationError) as exc_info:
            validate_task_title("")
        assert exc_info.value.field == "title"
        assert "empty" in exc_info.value.message.lower()

    def test_whitespace_only_raises(self):
        with pytest.raises(ValidationError):
            validate_task_title("   ")

    def test_non_string_raises(self):
        with pytest.raises(ValidationError) as exc_info:
            validate_task_title(123)
        assert exc_info.value.field == "title"
        assert "string" in exc_info.value.message.lower()

    def test_none_raises(self):
        with pytest.raises(ValidationError):
            validate_task_title(None)

    def test_exceeds_max_length(self):
        with pytest.raises(ValidationError) as exc_info:
            validate_task_title("x" * 201)
        assert "200" in exc_info.value.message

    def test_exactly_max_length(self):
        title = "x" * 200
        assert validate_task_title(title) == title


class TestValidateTaskDescription:
    """Tests for validate_task_description."""

    def test_valid_description(self):
        assert validate_task_description("A description") == "A description"

    def test_none_returns_empty(self):
        assert validate_task_description(None) == ""

    def test_strips_whitespace(self):
        assert validate_task_description("  desc  ") == "desc"

    def test_non_string_raises(self):
        with pytest.raises(ValidationError) as exc_info:
            validate_task_description(42)
        assert exc_info.value.field == "description"

    def test_exceeds_max_length(self):
        with pytest.raises(ValidationError) as exc_info:
            validate_task_description("x" * 2001)
        assert "2000" in exc_info.value.message

    def test_exactly_max_length(self):
        desc = "x" * 2000
        assert validate_task_description(desc) == desc


class TestValidateTaskStatus:
    """Tests for validate_task_status."""

    def test_valid_status_string(self):
        assert validate_task_status("pending") == TaskStatus.PENDING
        assert validate_task_status("in_progress") == TaskStatus.IN_PROGRESS
        assert validate_task_status("completed") == TaskStatus.COMPLETED
        assert validate_task_status("cancelled") == TaskStatus.CANCELLED

    def test_enum_passthrough(self):
        assert validate_task_status(TaskStatus.PENDING) == TaskStatus.PENDING

    def test_invalid_status_raises(self):
        with pytest.raises(ValidationError) as exc_info:
            validate_task_status("invalid")
        assert exc_info.value.field == "status"

    def test_non_string_raises(self):
        with pytest.raises(ValidationError):
            validate_task_status(123)


class TestValidateTaskPriority:
    """Tests for validate_task_priority."""

    def test_valid_priority_string(self):
        assert validate_task_priority("low") == TaskPriority.LOW
        assert validate_task_priority("medium") == TaskPriority.MEDIUM
        assert validate_task_priority("high") == TaskPriority.HIGH
        assert validate_task_priority("critical") == TaskPriority.CRITICAL

    def test_enum_passthrough(self):
        assert validate_task_priority(TaskPriority.HIGH) == TaskPriority.HIGH

    def test_invalid_priority_raises(self):
        with pytest.raises(ValidationError) as exc_info:
            validate_task_priority("urgent")
        assert exc_info.value.field == "priority"

    def test_non_string_raises(self):
        with pytest.raises(ValidationError):
            validate_task_priority(99)


class TestValidateDueDate:
    """Tests for validate_due_date."""

    def test_none_returns_none(self):
        assert validate_due_date(None) is None

    def test_datetime_passthrough(self):
        dt = datetime(2030, 1, 1, tzinfo=timezone.utc)
        assert validate_due_date(dt) == dt

    def test_valid_iso_string(self):
        result = validate_due_date("2030-06-15T10:00:00")
        assert isinstance(result, datetime)
        assert result.year == 2030
        assert result.month == 6
        assert result.tzinfo == timezone.utc

    def test_iso_string_with_timezone(self):
        result = validate_due_date("2030-06-15T10:00:00+00:00")
        assert isinstance(result, datetime)

    def test_invalid_format_raises(self):
        with pytest.raises(ValidationError) as exc_info:
            validate_due_date("not-a-date")
        assert exc_info.value.field == "due_date"

    def test_non_string_raises(self):
        with pytest.raises(ValidationError):
            validate_due_date(12345)


class TestValidateTags:
    """Tests for validate_tags."""

    def test_none_returns_empty_list(self):
        assert validate_tags(None) == []

    def test_valid_tags(self):
        assert validate_tags(["python", "docker"]) == ["python", "docker"]

    def test_strips_and_lowercases(self):
        assert validate_tags(["  Python  ", "DOCKER"]) == ["python", "docker"]

    def test_removes_empty_tags(self):
        assert validate_tags(["valid", "", "  "]) == ["valid"]

    def test_non_list_raises(self):
        with pytest.raises(ValidationError) as exc_info:
            validate_tags("not a list")
        assert exc_info.value.field == "tags"

    def test_non_string_tag_raises(self):
        with pytest.raises(ValidationError):
            validate_tags([123, "valid"])

    def test_too_many_tags_raises(self):
        with pytest.raises(ValidationError) as exc_info:
            validate_tags([f"tag{i}" for i in range(11)])
        assert "10" in exc_info.value.message

    def test_tag_too_long_raises(self):
        with pytest.raises(ValidationError):
            validate_tags(["x" * 51])

    def test_exactly_max_tags(self):
        tags = [f"tag{i}" for i in range(10)]
        result = validate_tags(tags)
        assert len(result) == 10
