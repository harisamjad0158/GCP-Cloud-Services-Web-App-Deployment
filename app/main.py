import os
import json
import hmac
import secrets
import logging
from datetime import datetime, timezone

from flask import (
    Flask, jsonify, request,
    render_template, session
)
from google.cloud import firestore, storage


def create_app(db=None, bucket=None):
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static"
    )

    app.config.update(
        SECRET_KEY=os.environ["APP_SECRET_KEY"],
        MAX_CONTENT_LENGTH=64 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SECURE=True,
        SESSION_COOKIE_SAMESITE="Strict"
    )

    project = os.environ["GCP_PROJECT"]

    if db is None:
        db = firestore.Client(project=project)

    if bucket is None:
        bucket = storage.Client(
            project=project
        ).bucket(os.environ["STORAGE_BUCKET"])

    tasks = db.collection("tasks")

    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s"
    )

    def log(event, **fields):
        app.logger.info(json.dumps({
            "severity": "INFO",
            "event": event,
            **fields
        }))

    @app.before_request
    def csrf_protection():
        if request.method in ("POST", "PUT", "DELETE"):
            expected = session.get("csrf", "")
            supplied = request.headers.get(
                "X-CSRF-Token", ""
            )

            if not expected or not hmac.compare_digest(
                expected, supplied
            ):
                return jsonify(error="Invalid CSRF token"), 403

    @app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = "no-store"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "frame-ancestors 'none'; "
            "object-src 'none'; base-uri 'self'"
        )
        return response

    @app.get("/")
    def index():
        if "csrf" not in session:
            session["csrf"] = secrets.token_urlsafe(32)

        return render_template(
            "index.html",
            csrf=session["csrf"]
        )

    @app.get("/api/health")
    def health():
        return jsonify(
            status="healthy",
            environment=os.getenv("APP_ENV", "production")
        )

    @app.get("/api/tasks")
    def list_tasks():
        documents = tasks.limit(100).stream()

        return jsonify([
            {"id": doc.id, **doc.to_dict()}
            for doc in documents
        ])

    @app.post("/api/tasks")
    def create_task():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify(error="Invalid JSON"), 400

        title = data.get("title")

        if not isinstance(title, str):
            return jsonify(error="Title required"), 400

        title = title.strip()

        if not title or len(title) > 200:
            return jsonify(
                error="Title must contain 1-200 characters"
            ), 400

        document = tasks.document()

        task = {
            "title": title,
            "completed": False,
            "created_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

        document.set(task)

        log("task_created", task_id=document.id)

        return jsonify(id=document.id, **task), 201

    @app.put("/api/tasks/<task_id>")
    def update_task(task_id):
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify(error="Invalid JSON"), 400

        if type(data.get("completed")) is not bool:
            return jsonify(
                error="Boolean completed field required"
            ), 400

        document = tasks.document(task_id)

        if not document.get().exists:
            return jsonify(error="Task not found"), 404

        document.update({
            "completed": data["completed"]
        })

        log("task_updated", task_id=task_id)

        return jsonify(status="updated")

    @app.delete("/api/tasks/<task_id>")
    def delete_task(task_id):
        document = tasks.document(task_id)

        if not document.get().exists:
            return jsonify(error="Task not found"), 404

        document.delete()

        log("task_deleted", task_id=task_id)

        return jsonify(status="deleted")

    @app.post("/api/export")
    def export_tasks():
        documents = tasks.limit(100).stream()

        payload = [
            {"id": doc.id, **doc.to_dict()}
            for doc in documents
        ]

        object_name = "exports/tasks-latest.json"

        bucket.blob(object_name).upload_from_string(
            json.dumps(payload, indent=2),
            content_type="application/json"
        )

        log("tasks_exported", count=len(payload))

        return jsonify(
            status="exported",
            object=object_name,
            count=len(payload)
        )

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify(error="Internal server error"), 500

    return app
