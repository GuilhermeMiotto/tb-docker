"""Unit tests for the services module."""

import pytest

from app.models import TaskPriority, TaskStatus
from app.services import TaskStore
from app.validators import ValidationError


class TestTaskStoreCreate:
    """Tests for TaskStore.create_task."""

    def setup_method(self):
        self.store = TaskStore()

    def test_create_basic_task(self):
        task = self.store.create_task(title="New task")
        assert task.title == "New task"
        assert task.status == TaskStatus.PENDING
        assert task.priority == TaskPriority.MEDIUM

    def test_create_task_with_all_fields(self):
        task = self.store.create_task(
            title="Full task",
            description="Description",
            priority="high",
            due_date="2030-12-31T23:59:59",
            tags=["python", "docker"],
        )
        assert task.title == "Full task"
        assert task.description == "Description"
        assert task.priority == TaskPriority.HIGH
        assert task.due_date is not None
        assert task.tags == ["python", "docker"]

    def test_create_task_invalid_title(self):
        with pytest.raises(ValidationError):
            self.store.create_task(title="")

    def test_create_task_invalid_priority(self):
        with pytest.raises(ValidationError):
            self.store.create_task(title="Task", priority="invalid")

    def test_create_stores_task(self):
        task = self.store.create_task(title="Stored")
        retrieved = self.store.get_task(task.task_id)
        assert retrieved is not None
        assert retrieved.title == "Stored"


class TestTaskStoreGet:
    """Tests for TaskStore.get_task."""

    def setup_method(self):
        self.store = TaskStore()

    def test_get_existing_task(self):
        task = self.store.create_task(title="Find me")
        result = self.store.get_task(task.task_id)
        assert result == task

    def test_get_nonexistent_task(self):
        result = self.store.get_task("nonexistent-id")
        assert result is None


class TestTaskStoreList:
    """Tests for TaskStore.list_tasks."""

    def setup_method(self):
        self.store = TaskStore()
        self.store.create_task(title="Task 1", priority="low")
        self.store.create_task(title="Task 2", priority="high")
        task3 = self.store.create_task(title="Task 3", priority="low", tags=["urgent"])
        self.store.update_task(task3.task_id, status="completed")

    def test_list_all_tasks(self):
        tasks = self.store.list_tasks()
        assert len(tasks) == 3

    def test_filter_by_status(self):
        tasks = self.store.list_tasks(status="completed")
        assert len(tasks) == 1
        assert tasks[0].title == "Task 3"

    def test_filter_by_priority(self):
        tasks = self.store.list_tasks(priority="low")
        assert len(tasks) == 2

    def test_filter_by_tag(self):
        tasks = self.store.list_tasks(tag="urgent")
        assert len(tasks) == 1
        assert tasks[0].title == "Task 3"

    def test_filter_invalid_status_raises(self):
        with pytest.raises(ValidationError):
            self.store.list_tasks(status="invalid")


class TestTaskStoreUpdate:
    """Tests for TaskStore.update_task."""

    def setup_method(self):
        self.store = TaskStore()
        self.task = self.store.create_task(title="Original")

    def test_update_title(self):
        result = self.store.update_task(self.task.task_id, title="Updated")
        assert result.title == "Updated"
        assert result.updated_at is not None

    def test_update_status(self):
        result = self.store.update_task(self.task.task_id, status="in_progress")
        assert result.status == TaskStatus.IN_PROGRESS

    def test_update_priority(self):
        result = self.store.update_task(self.task.task_id, priority="critical")
        assert result.priority == TaskPriority.CRITICAL

    def test_update_description(self):
        result = self.store.update_task(self.task.task_id, description="New desc")
        assert result.description == "New desc"

    def test_update_tags(self):
        result = self.store.update_task(self.task.task_id, tags=["new-tag"])
        assert result.tags == ["new-tag"]

    def test_update_due_date(self):
        result = self.store.update_task(
            self.task.task_id, due_date="2030-12-31T00:00:00"
        )
        assert result.due_date is not None

    def test_update_nonexistent_returns_none(self):
        result = self.store.update_task("fake-id", title="Nope")
        assert result is None

    def test_update_invalid_field_raises(self):
        with pytest.raises(ValidationError):
            self.store.update_task(self.task.task_id, title="")


class TestTaskStoreDelete:
    """Tests for TaskStore.delete_task."""

    def setup_method(self):
        self.store = TaskStore()
        self.task = self.store.create_task(title="Delete me")

    def test_delete_existing_task(self):
        result = self.store.delete_task(self.task.task_id)
        assert result is True
        assert self.store.get_task(self.task.task_id) is None

    def test_delete_nonexistent_task(self):
        result = self.store.delete_task("fake-id")
        assert result is False


class TestTaskStoreSearch:
    """Tests for TaskStore.search_tasks."""

    def setup_method(self):
        self.store = TaskStore()
        self.store.create_task(title="Python project", description="Build an API")
        self.store.create_task(title="Docker setup", description="Configure containers")
        self.store.create_task(title="Testing", description="Write python tests")

    def test_search_by_title(self):
        results = self.store.search_tasks("python")
        assert len(results) == 2  # title match + description match

    def test_search_by_description(self):
        results = self.store.search_tasks("containers")
        assert len(results) == 1

    def test_search_empty_query(self):
        results = self.store.search_tasks("")
        assert results == []

    def test_search_whitespace_query(self):
        results = self.store.search_tasks("   ")
        assert results == []

    def test_search_no_results(self):
        results = self.store.search_tasks("nonexistent")
        assert results == []

    def test_search_case_insensitive(self):
        results = self.store.search_tasks("DOCKER")
        assert len(results) == 1


class TestTaskStoreOverdue:
    """Tests for TaskStore.get_overdue_tasks."""

    def setup_method(self):
        self.store = TaskStore()

    def test_no_overdue_tasks(self):
        self.store.create_task(title="No due date")
        assert self.store.get_overdue_tasks() == []

    def test_with_overdue_task(self):
        from datetime import timedelta

        past = (
            __import__("datetime").datetime.now(__import__("datetime").timezone.utc)
            - timedelta(days=1)
        ).isoformat()
        self.store.create_task(title="Overdue", due_date=past)
        overdue = self.store.get_overdue_tasks()
        assert len(overdue) == 1


class TestTaskStoreCount:
    """Tests for TaskStore.count_tasks."""

    def test_empty_store(self):
        store = TaskStore()
        assert store.count_tasks() == 0

    def test_after_adding_tasks(self):
        store = TaskStore()
        store.create_task(title="T1")
        store.create_task(title="T2")
        assert store.count_tasks() == 2

    def test_after_deleting_task(self):
        store = TaskStore()
        task = store.create_task(title="T1")
        store.create_task(title="T2")
        store.delete_task(task.task_id)
        assert store.count_tasks() == 1
