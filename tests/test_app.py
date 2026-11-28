from unittest.mock import MagicMock

import pytest

from app.main import create_app


@pytest.fixture
def setup_app(monkeypatch):
    monkeypatch.setenv("GCP_PROJECT", "test-project")
    monkeypatch.setenv("STORAGE_BUCKET", "test-bucket")
    monkeypatch.setenv("APP_SECRET_KEY", "unit-test-only")

    db = MagicMock()
    bucket = MagicMock()

    collection = db.collection.return_value
    document = collection.document.return_value
    document.id = "task-123"
    document.get.return_value.exists = True

    collection.limit.return_value.stream.return_value = []

    app = create_app(db=db, bucket=bucket)
    app.config["TESTING"] = True

    client = app.test_client()

    with client.session_transaction() as session:
        session["csrf"] = "test-token"

    return client, collection, document, bucket


HEADERS = {"X-CSRF-Token": "test-token"}


def test_health(setup_app):
    client, *_ = setup_app
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_homepage(setup_app):
    client, *_ = setup_app
    response = client.get("/")
    assert response.status_code == 200
    assert b"Cloud Task Manager" in response.data


def test_empty_tasks(setup_app):
    client, *_ = setup_app
    assert client.get("/api/tasks").json == []


def test_list_tasks(setup_app):
    client, collection, *_ = setup_app
    doc = MagicMock()
    doc.id = "task-123"
    doc.to_dict.return_value = {
        "title": "Deploy app",
        "completed": False
    }

    collection.limit.return_value.stream.return_value = [doc]

    assert client.get("/api/tasks").json == [{
        "id": "task-123",
        "title": "Deploy app",
        "completed": False
    }]


def test_create_task(setup_app):
    client, _, document, _ = setup_app

    response = client.post(
        "/api/tasks",
        json={"title": " Deploy app "},
        headers=HEADERS
    )

    assert response.status_code == 201
    assert response.json["title"] == "Deploy app"
    assert response.json["completed"] is False
    document.set.assert_called_once()


@pytest.mark.parametrize("title", [
    "", "   ", None, 123, "x" * 201
])
def test_invalid_title(setup_app, title):
    client, _, document, _ = setup_app

    response = client.post(
        "/api/tasks",
        json={"title": title},
        headers=HEADERS
    )

    assert response.status_code == 400
    document.set.assert_not_called()


def test_invalid_json(setup_app):
    client, *_ = setup_app

    response = client.post(
        "/api/tasks",
        data="{invalid",
        content_type="application/json",
        headers=HEADERS
    )

    assert response.status_code == 400


def test_update_task(setup_app):
    client, _, document, _ = setup_app

    response = client.put(
        "/api/tasks/task-123",
        json={"completed": True},
        headers=HEADERS
    )

    assert response.status_code == 200
    document.update.assert_called_once_with({
        "completed": True
    })


@pytest.mark.parametrize("value", [
    "true", 1, None, []
])
def test_invalid_update(setup_app, value):
    client, _, document, _ = setup_app

    response = client.put(
        "/api/tasks/task-123",
        json={"completed": value},
        headers=HEADERS
    )

    assert response.status_code == 400
    document.update.assert_not_called()


def test_update_missing_task(setup_app):
    client, _, document, _ = setup_app
    document.get.return_value.exists = False

    response = client.put(
        "/api/tasks/missing",
        json={"completed": True},
        headers=HEADERS
    )

    assert response.status_code == 404


def test_delete_task(setup_app):
    client, _, document, _ = setup_app

    response = client.delete(
        "/api/tasks/task-123",
        headers=HEADERS
    )

    assert response.status_code == 200
    document.delete.assert_called_once()


def test_delete_missing_task(setup_app):
    client, _, document, _ = setup_app
    document.get.return_value.exists = False

    response = client.delete(
        "/api/tasks/missing",
        headers=HEADERS
    )

    assert response.status_code == 404
    document.delete.assert_not_called()


def test_storage_export(setup_app):
    client, _, _, bucket = setup_app

    response = client.post(
        "/api/export",
        headers=HEADERS
    )

    assert response.status_code == 200

    bucket.blob.assert_called_once_with(
        "exports/tasks-latest.json"
    )

    bucket.blob.return_value.upload_from_string \
        .assert_called_once_with(
            "[]",
            content_type="application/json"
        )


@pytest.mark.parametrize("headers", [
    {}, {"X-CSRF-Token": "incorrect"}
])
def test_csrf_rejected(setup_app, headers):
    client, _, document, _ = setup_app

    response = client.post(
        "/api/tasks",
        json={"title": "Blocked"},
        headers=headers
    )

    assert response.status_code == 403
    document.set.assert_not_called()


def test_security_headers(setup_app):
    client, *_ = setup_app
    response = client.get("/api/health")

    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Cache-Control"] == "no-store"
