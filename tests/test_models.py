"""Unit tests for the models module."""

from datetime import datetime, timedelta, timezone

import pytest

from app.models import Task, TaskPriority, TaskStatus


class TestTaskStatus:
    """Tests for TaskStatus enum."""

    def test_status_values(self):
        assert TaskStatus.PENDING.value == "pending"
        assert TaskStatus.IN_PROGRESS.value == "in_progress"
        assert TaskStatus.COMPLETED.value == "completed"
        assert TaskStatus.CANCELLED.value == "cancelled"

    def test_status_from_value(self):
        assert TaskStatus("pending") == TaskStatus.PENDING
        assert TaskStatus("in_progress") == TaskStatus.IN_PROGRESS


class TestTaskPriority:
    """Tests for TaskPriority enum."""

    def test_priority_values(self):
        assert TaskPriority.LOW.value == "low"
        assert TaskPriority.MEDIUM.value == "medium"
        assert TaskPriority.HIGH.value == "high"
        assert TaskPriority.CRITICAL.value == "critical"

    def test_priority_from_value(self):
        assert TaskPriority("low") == TaskPriority.LOW
        assert TaskPriority("critical") == TaskPriority.CRITICAL


class TestTask:
    """Tests for Task dataclass."""

    def test_create_task_defaults(self):
        task = Task(title="Test task")
        assert task.title == "Test task"
        assert task.description == ""
        assert task.status == TaskStatus.PENDING
        assert task.priority == TaskPriority.MEDIUM
        assert task.task_id is not None
        assert task.created_at is not None
        assert task.updated_at is None
        assert task.due_date is None
        assert task.tags == []

    def test_create_task_with_all_fields(self):
        due = datetime(2030, 12, 31, tzinfo=timezone.utc)
        task = Task(
            title="Full task",
            description="A detailed description",
            status=TaskStatus.IN_PROGRESS,
            priority=TaskPriority.HIGH,
            due_date=due,
            tags=["urgent", "backend"],
        )
        assert task.title == "Full task"
        assert task.description == "A detailed description"
        assert task.status == TaskStatus.IN_PROGRESS
        assert task.priority == TaskPriority.HIGH
        assert task.due_date == due
        assert task.tags == ["urgent", "backend"]

    def test_to_dict(self):
        task = Task(title="Dict test", description="Desc")
        result = task.to_dict()
        assert result["title"] == "Dict test"
        assert result["description"] == "Desc"
        assert result["status"] == "pending"
        assert result["priority"] == "medium"
        assert result["task_id"] == task.task_id
        assert result["created_at"] is not None
        assert result["updated_at"] is None
        assert result["due_date"] is None
        assert result["tags"] == []

    def test_to_dict_with_dates(self):
        due = datetime(2030, 6, 15, 10, 0, 0, tzinfo=timezone.utc)
        task = Task(title="Dated", due_date=due)
        task.updated_at = datetime(2025, 1, 1, tzinfo=timezone.utc)
        result = task.to_dict()
        assert result["due_date"] == due.isoformat()
        assert result["updated_at"] == task.updated_at.isoformat()

    def test_mark_completed(self):
        task = Task(title="Complete me")
        assert task.status == TaskStatus.PENDING
        task.mark_completed()
        assert task.status == TaskStatus.COMPLETED
        assert task.updated_at is not None

    def test_mark_in_progress(self):
        task = Task(title="Start me")
        task.mark_in_progress()
        assert task.status == TaskStatus.IN_PROGRESS
        assert task.updated_at is not None

    def test_cancel(self):
        task = Task(title="Cancel me")
        task.cancel()
        assert task.status == TaskStatus.CANCELLED
        assert task.updated_at is not None

    def test_is_overdue_no_due_date(self):
        task = Task(title="No due date")
        assert task.is_overdue() is False

    def test_is_overdue_future_date(self):
        future = datetime.now(timezone.utc) + timedelta(days=30)
        task = Task(title="Future task", due_date=future)
        assert task.is_overdue() is False

    def test_is_overdue_past_date(self):
        past = datetime.now(timezone.utc) - timedelta(days=1)
        task = Task(title="Overdue task", due_date=past)
        assert task.is_overdue() is True

    def test_is_overdue_completed_task(self):
        past = datetime.now(timezone.utc) - timedelta(days=1)
        task = Task(title="Done task", due_date=past, status=TaskStatus.COMPLETED)
        assert task.is_overdue() is False

    def test_unique_task_ids(self):
        task1 = Task(title="Task 1")
        task2 = Task(title="Task 2")
        assert task1.task_id != task2.task_id
