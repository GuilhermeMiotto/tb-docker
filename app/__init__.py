"""Task Manager Application - A sample Python application for Docker demonstration."""

from flask import Flask

from app.routes import tasks_bp


def create_app(config=None):
    """Application factory for creating Flask app instances."""
    app = Flask(__name__)

    app.config["TESTING"] = False
    app.config["DATABASE_URI"] = "sqlite:///tasks.db"

    if config:
        app.config.update(config)

    app.register_blueprint(tasks_bp)

    return app
