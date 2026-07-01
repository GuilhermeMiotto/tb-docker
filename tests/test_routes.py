"""Unit tests for the routes module."""

import json

import pytest

from app import create_app


@pytest.fixture
def client():
    """Create a test client for the Flask app."""
    app = create_app({"TESTING": True})
    with app.test_client() as client:
        yield client


@pytest.fixture
def sample_task(client):
    """Create a sample task and return its data."""
    response = client.post(
        "/tasks",
        data=json.dumps({"title": "Sample Task", "description": "A test task"}),
        content_type="application/json",
    )
    return response.get_json()


class TestHealthCheck:
    """Tests for health check endpoint."""

    def test_health_check(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.get_json()
        assert data["status"] == "healthy"
        assert data["service"] == "task-manager"


class TestCreateTask:
    """Tests for POST /tasks."""

    def test_create_task_success(self, client):
        response = client.post(
            "/tasks",
            data=json.dumps({"title": "New Task", "priority": "high"}),
            content_type="application/json",
        )
        assert response.status_code == 201
        data = response.get_json()
        assert data["title"] == "New Task"
        assert data["priority"] == "high"
        assert data["status"] == "pending"

    def test_create_task_minimal(self, client):
        response = client.post(
            "/tasks",
            data=json.dumps({"title": "Minimal"}),
            content_type="application/json",
        )
        assert response.status_code == 201

    def test_create_task_with_tags(self, client):
        response = client.post(
            "/tasks",
            data=json.dumps({"title": "Tagged", "tags": ["python", "api"]}),
            content_type="application/json",
        )
        assert response.status_code == 201
        data = response.get_json()
        assert data["tags"] == ["python", "api"]

    def test_create_task_no_json(self, client):
        response = client.post("/tasks", data="not json")
        assert response.status_code == 400

    def test_create_task_empty_title(self, client):
        response = client.post(
            "/tasks",
            data=json.dumps({"title": ""}),
            content_type="application/json",
        )
        assert response.status_code == 400
        data = response.get_json()
        assert data["field"] == "title"

    def test_create_task_invalid_priority(self, client):
        response = client.post(
            "/tasks",
            data=json.dumps({"title": "Task", "priority": "invalid"}),
            content_type="application/json",
        )
        assert response.status_code == 400


class TestListTasks:
    """Tests for GET /tasks."""

    def test_list_empty(self, client):
        response = client.get("/tasks")
        assert response.status_code == 200
        assert response.get_json() == []

    def test_list_with_tasks(self, client, sample_task):
        response = client.get("/tasks")
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) >= 1

    def test_filter_by_status(self, client, sample_task):
        response = client.get("/tasks?status=pending")
        assert response.status_code == 200

    def test_filter_invalid_status(self, client):
        response = client.get("/tasks?status=invalid")
        assert response.status_code == 400


class TestGetTask:
    """Tests for GET /tasks/<task_id>."""

    def test_get_existing_task(self, client, sample_task):
        task_id = sample_task["task_id"]
        response = client.get(f"/tasks/{task_id}")
        assert response.status_code == 200
        data = response.get_json()
        assert data["title"] == "Sample Task"

    def test_get_nonexistent_task(self, client):
        response = client.get("/tasks/nonexistent-id")
        assert response.status_code == 404


class TestUpdateTask:
    """Tests for PUT /tasks/<task_id>."""

    def test_update_task_success(self, client, sample_task):
        task_id = sample_task["task_id"]
        response = client.put(
            f"/tasks/{task_id}",
            data=json.dumps({"title": "Updated Task"}),
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data["title"] == "Updated Task"

    def test_update_task_status(self, client, sample_task):
        task_id = sample_task["task_id"]
        response = client.put(
            f"/tasks/{task_id}",
            data=json.dumps({"status": "completed"}),
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data["status"] == "completed"

    def test_update_nonexistent_task(self, client):
        response = client.put(
            "/tasks/nonexistent-id",
            data=json.dumps({"title": "Nope"}),
            content_type="application/json",
        )
        assert response.status_code == 404

    def test_update_no_json(self, client, sample_task):
        task_id = sample_task["task_id"]
        response = client.put(f"/tasks/{task_id}", data="not json")
        assert response.status_code == 400

    def test_update_invalid_field(self, client, sample_task):
        task_id = sample_task["task_id"]
        response = client.put(
            f"/tasks/{task_id}",
            data=json.dumps({"title": ""}),
            content_type="application/json",
        )
        assert response.status_code == 400


class TestDeleteTask:
    """Tests for DELETE /tasks/<task_id>."""

    def test_delete_existing_task(self, client, sample_task):
        task_id = sample_task["task_id"]
        response = client.delete(f"/tasks/{task_id}")
        assert response.status_code == 200
        data = response.get_json()
        assert "deleted" in data["message"].lower()

    def test_delete_nonexistent_task(self, client):
        response = client.delete("/tasks/nonexistent-id")
        assert response.status_code == 404


class TestSearchTasks:
    """Tests for GET /tasks/search."""

    def test_search_with_results(self, client, sample_task):
        response = client.get("/tasks/search?q=Sample")
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) >= 1

    def test_search_no_results(self, client, sample_task):
        response = client.get("/tasks/search?q=nonexistent")
        assert response.status_code == 200
        assert response.get_json() == []

    def test_search_empty_query(self, client):
        response = client.get("/tasks/search?q=")
        assert response.status_code == 200
        assert response.get_json() == []


class TestTaskSummary:
    """Tests for GET /tasks/summary."""

    def test_summary_empty(self, client):
        response = client.get("/tasks/summary")
        assert response.status_code == 200
        data = response.get_json()
        assert data["total"] == 0

    def test_summary_with_tasks(self, client, sample_task):
        response = client.get("/tasks/summary")
        assert response.status_code == 200
        data = response.get_json()
        assert data["total"] >= 1
        assert "by_status" in data
        assert "by_priority" in data
