"""Flask routes for the Task Manager API."""

from flask import Blueprint, current_app, jsonify, request

from app.services import TaskStore
from app.utils import generate_task_summary
from app.validators import ValidationError

tasks_bp = Blueprint("tasks", __name__)


def get_store() -> TaskStore:
    """Get the task store from the app context or create a default one."""
    if "store" not in current_app.extensions:
        current_app.extensions["store"] = TaskStore()
    return current_app.extensions["store"]


@tasks_bp.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "service": "task-manager"})


@tasks_bp.route("/tasks", methods=["POST"])
def create_task():
    """Create a new task."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    try:
        task = get_store().create_task(
            title=data.get("title", ""),
            description=data.get("description", ""),
            priority=data.get("priority", "medium"),
            due_date=data.get("due_date"),
            tags=data.get("tags"),
        )
        return jsonify(task.to_dict()), 201
    except ValidationError as e:
        return jsonify({"error": e.message, "field": e.field}), 400


@tasks_bp.route("/tasks", methods=["GET"])
def list_tasks():
    """List tasks with optional filters."""
    status = request.args.get("status")
    priority = request.args.get("priority")
    tag = request.args.get("tag")

    try:
        tasks = get_store().list_tasks(status=status, priority=priority, tag=tag)
        return jsonify([task.to_dict() for task in tasks])
    except ValidationError as e:
        return jsonify({"error": e.message, "field": e.field}), 400


@tasks_bp.route("/tasks/<task_id>", methods=["GET"])
def get_task(task_id):
    """Get a specific task by ID."""
    task = get_store().get_task(task_id)
    if task is None:
        return jsonify({"error": "Task not found"}), 404
    return jsonify(task.to_dict())


@tasks_bp.route("/tasks/<task_id>", methods=["PUT"])
def update_task(task_id):
    """Update an existing task."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    try:
        task = get_store().update_task(task_id, **data)
        if task is None:
            return jsonify({"error": "Task not found"}), 404
        return jsonify(task.to_dict())
    except ValidationError as e:
        return jsonify({"error": e.message, "field": e.field}), 400


@tasks_bp.route("/tasks/<task_id>", methods=["DELETE"])
def delete_task(task_id):
    """Delete a task."""
    deleted = get_store().delete_task(task_id)
    if not deleted:
        return jsonify({"error": "Task not found"}), 404
    return jsonify({"message": "Task deleted successfully"})


@tasks_bp.route("/tasks/search", methods=["GET"])
def search_tasks():
    """Search tasks by query string."""
    query = request.args.get("q", "")
    tasks = get_store().search_tasks(query)
    return jsonify([task.to_dict() for task in tasks])


@tasks_bp.route("/tasks/summary", methods=["GET"])
def task_summary():
    """Get task summary statistics."""
    tasks = get_store().list_tasks()
    summary = generate_task_summary(tasks)
    return jsonify(summary)
