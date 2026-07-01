"""Business logic services for the Task Manager application."""

from datetime import datetime, timezone
from typing import Optional

from app.models import Task, TaskPriority, TaskStatus
from app.validators import (
    ValidationError,
    validate_due_date,
    validate_tags,
    validate_task_description,
    validate_task_priority,
    validate_task_status,
    validate_task_title,
)


class TaskStore:
    """In-memory task storage and management."""

    def __init__(self):
        self._tasks: dict[str, Task] = {}

    def create_task(
        self,
        title: str,
        description: str = "",
        priority: str = "medium",
        due_date: Optional[str] = None,
        tags: Optional[list] = None,
    ) -> Task:
        """Create a new task with validation.

        Args:
            title: The task title.
            description: Optional task description.
            priority: Task priority level.
            due_date: Optional due date in ISO format.
            tags: Optional list of tags.

        Returns:
            The created Task object.

        Raises:
            ValidationError: If any input is invalid.
        """
        validated_title = validate_task_title(title)
        validated_description = validate_task_description(description)
        validated_priority = validate_task_priority(priority)
        validated_due_date = validate_due_date(due_date)
        validated_tags = validate_tags(tags)

        task = Task(
            title=validated_title,
            description=validated_description,
            priority=validated_priority,
            due_date=validated_due_date,
            tags=validated_tags,
        )

        self._tasks[task.task_id] = task
        return task

    def get_task(self, task_id: str) -> Optional[Task]:
        """Retrieve a task by ID.

        Args:
            task_id: The task ID to look up.

        Returns:
            The Task object if found, None otherwise.
        """
        return self._tasks.get(task_id)

    def list_tasks(
        self,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        tag: Optional[str] = None,
    ) -> list[Task]:
        """List tasks with optional filtering.

        Args:
            status: Filter by status value.
            priority: Filter by priority value.
            tag: Filter by tag.

        Returns:
            List of matching tasks.
        """
        tasks = list(self._tasks.values())

        if status:
            validated_status = validate_task_status(status)
            tasks = [t for t in tasks if t.status == validated_status]

        if priority:
            validated_priority = validate_task_priority(priority)
            tasks = [t for t in tasks if t.priority == validated_priority]

        if tag:
            tag = tag.strip().lower()
            tasks = [t for t in tasks if tag in t.tags]

        return tasks

    def update_task(self, task_id: str, **kwargs) -> Optional[Task]:
        """Update an existing task.

        Args:
            task_id: The ID of the task to update.
            **kwargs: Fields to update (title, description, status, priority, due_date, tags).

        Returns:
            The updated Task object, or None if not found.

        Raises:
            ValidationError: If any input is invalid.
        """
        task = self._tasks.get(task_id)
        if task is None:
            return None

        if "title" in kwargs:
            task.title = validate_task_title(kwargs["title"])

        if "description" in kwargs:
            task.description = validate_task_description(kwargs["description"])

        if "status" in kwargs:
            task.status = validate_task_status(kwargs["status"])

        if "priority" in kwargs:
            task.priority = validate_task_priority(kwargs["priority"])

        if "due_date" in kwargs:
            task.due_date = validate_due_date(kwargs["due_date"])

        if "tags" in kwargs:
            task.tags = validate_tags(kwargs["tags"])

        task.updated_at = datetime.now(timezone.utc)
        return task

    def delete_task(self, task_id: str) -> bool:
        """Delete a task by ID.

        Args:
            task_id: The ID of the task to delete.

        Returns:
            True if the task was deleted, False if not found.
        """
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False

    def search_tasks(self, query: str) -> list[Task]:
        """Search tasks by title and description.

        Args:
            query: The search query string.

        Returns:
            List of tasks matching the query.
        """
        if not query or not query.strip():
            return []

        query = query.lower().strip()
        results = []

        for task in self._tasks.values():
            if query in task.title.lower() or query in task.description.lower():
                results.append(task)

        return results

    def get_overdue_tasks(self) -> list[Task]:
        """Get all overdue tasks.

        Returns:
            List of tasks that are past their due date.
        """
        return [task for task in self._tasks.values() if task.is_overdue()]

    def count_tasks(self) -> int:
        """Get the total number of tasks.

        Returns:
            The total task count.
        """
        return len(self._tasks)
