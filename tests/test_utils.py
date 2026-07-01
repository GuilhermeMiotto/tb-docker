"""Unit tests for the utils module."""

from datetime import datetime, timedelta, timezone

import pytest

from app.models import Task, TaskPriority, TaskStatus
from app.utils import (
    calculate_days_until,
    format_datetime,
    generate_task_summary,
    parse_iso_datetime,
    slugify,
    truncate_text,
)


class TestFormatDatetime:
    """Tests for format_datetime."""

    def test_none_returns_empty(self):
        assert format_datetime(None) == ""

    def test_default_format(self):
        dt = datetime(2025, 3, 15, 10, 30, 45, tzinfo=timezone.utc)
        assert format_datetime(dt) == "2025-03-15 10:30:45"

    def test_custom_format(self):
        dt = datetime(2025, 3, 15, 10, 30, 45, tzinfo=timezone.utc)
        assert format_datetime(dt, "%d/%m/%Y") == "15/03/2025"


class TestParseIsoDatetime:
    """Tests for parse_iso_datetime."""

    def test_empty_string_returns_none(self):
        assert parse_iso_datetime("") is None

    def test_none_returns_none(self):
        assert parse_iso_datetime(None) is None

    def test_valid_iso_string(self):
        result = parse_iso_datetime("2025-06-15T10:00:00")
        assert result is not None
        assert result.year == 2025
        assert result.month == 6
        assert result.day == 15
        assert result.tzinfo == timezone.utc

    def test_iso_with_timezone(self):
        result = parse_iso_datetime("2025-06-15T10:00:00+00:00")
        assert result is not None
        assert result.tzinfo is not None

    def test_invalid_string_returns_none(self):
        assert parse_iso_datetime("not-a-date") is None

    def test_integer_returns_none(self):
        assert parse_iso_datetime(12345) is None


class TestSlugify:
    """Tests for slugify."""

    def test_empty_string(self):
        assert slugify("") == ""

    def test_simple_text(self):
        assert slugify("Hello World") == "hello-world"

    def test_special_characters(self):
        assert slugify("Hello! @World#") == "hello-world"

    def test_multiple_spaces(self):
        assert slugify("hello   world") == "hello-world"

    def test_underscores(self):
        assert slugify("hello_world") == "hello-world"

    def test_leading_trailing_hyphens(self):
        assert slugify("--hello--") == "hello"

    def test_mixed_case(self):
        assert slugify("My Task Title") == "my-task-title"

    def test_consecutive_hyphens(self):
        assert slugify("hello---world") == "hello-world"


class TestTruncateText:
    """Tests for truncate_text."""

    def test_empty_string(self):
        assert truncate_text("") == ""

    def test_short_text(self):
        assert truncate_text("short") == "short"

    def test_exact_max_length(self):
        text = "x" * 100
        assert truncate_text(text) == text

    def test_exceeds_max_length(self):
        text = "x" * 150
        result = truncate_text(text)
        assert len(result) == 100
        assert result.endswith("...")

    def test_custom_max_length(self):
        result = truncate_text("Hello World!", max_length=8)
        assert len(result) == 8
        assert result.endswith("...")

    def test_custom_suffix(self):
        result = truncate_text("Hello World!", max_length=10, suffix="…")
        assert result.endswith("…")
        assert len(result) == 10


class TestCalculateDaysUntil:
    """Tests for calculate_days_until."""

    def test_none_returns_none(self):
        assert calculate_days_until(None) is None

    def test_future_date(self):
        future = datetime.now(timezone.utc) + timedelta(days=10)
        result = calculate_days_until(future)
        assert result >= 9  # account for partial day

    def test_past_date(self):
        past = datetime.now(timezone.utc) - timedelta(days=5)
        result = calculate_days_until(past)
        assert result <= -4

    def test_naive_datetime(self):
        future = datetime.now() + timedelta(days=5)
        result = calculate_days_until(future)
        assert result is not None


class TestGenerateTaskSummary:
    """Tests for generate_task_summary."""

    def test_empty_list(self):
        summary = generate_task_summary([])
        assert summary["total"] == 0
        assert summary["overdue"] == 0
        assert summary["by_status"]["pending"] == 0
        assert summary["by_priority"]["medium"] == 0

    def test_single_task(self):
        task = Task(title="Test", status=TaskStatus.PENDING, priority=TaskPriority.HIGH)
        summary = generate_task_summary([task])
        assert summary["total"] == 1
        assert summary["by_status"]["pending"] == 1
        assert summary["by_priority"]["high"] == 1

    def test_multiple_tasks(self):
        tasks = [
            Task(title="T1", status=TaskStatus.PENDING, priority=TaskPriority.LOW),
            Task(title="T2", status=TaskStatus.COMPLETED, priority=TaskPriority.HIGH),
            Task(title="T3", status=TaskStatus.PENDING, priority=TaskPriority.LOW),
        ]
        summary = generate_task_summary(tasks)
        assert summary["total"] == 3
        assert summary["by_status"]["pending"] == 2
        assert summary["by_status"]["completed"] == 1
        assert summary["by_priority"]["low"] == 2
        assert summary["by_priority"]["high"] == 1

    def test_overdue_tasks(self):
        past = datetime.now(timezone.utc) - timedelta(days=1)
        tasks = [
            Task(title="Overdue", due_date=past, status=TaskStatus.PENDING),
            Task(title="Not overdue", status=TaskStatus.PENDING),
        ]
        summary = generate_task_summary(tasks)
        assert summary["overdue"] == 1
