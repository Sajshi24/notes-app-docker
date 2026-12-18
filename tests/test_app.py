from unittest.mock import patch

import psycopg
import pytest

import app as app_module


@pytest.fixture
def client():
    """Provide a Flask test client without connecting to a live database."""
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as test_client:
        yield test_client


def test_health_check_success(client):
    """GET /health returns HTTP 200 and status ok when PostgreSQL is reachable."""
    with patch.object(app_module, "check_db_health", return_value=None):
        response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_health_check_database_unavailable(client):
    """GET /health returns HTTP 503 when PostgreSQL is unreachable."""
    with patch.object(
        app_module,
        "check_db_health",
        side_effect=psycopg.OperationalError("connection refused"),
    ):
        response = client.get("/health")

    assert response.status_code == 503
    assert response.get_json() == {"status": "error", "error": "Database unavailable."}


def test_get_notes_returns_json_list(client):
    """GET /notes returns stored notes in the expected JSON format."""
    sample_notes = [
        {
            "id": 1,
            "title": "First Note",
            "content": "Hello from PostgreSQL",
            "created_at": "2026-12-18T10:00:00",
        }
    ]
    with patch.object(app_module, "fetch_all_notes", return_value=sample_notes):
        response = client.get("/notes")

    assert response.status_code == 200
    assert response.get_json() == sample_notes


def test_create_note_success(client):
    """POST /notes validates input, saves the note, and returns HTTP 201."""
    created_note = {
        "id": 2,
        "title": "Week 3 Note",
        "content": "Testing with pytest",
        "created_at": "2026-12-18T10:05:00",
    }
    with patch.object(app_module, "insert_note", return_value=created_note) as mock_insert:
        response = client.post(
            "/notes",
            json={"title": "  Week 3 Note  ", "content": "  Testing with pytest  "},
        )

    assert response.status_code == 201
    assert response.get_json() == created_note
    mock_insert.assert_called_once_with("Week 3 Note", "Testing with pytest")


@pytest.mark.parametrize(
    "payload",
    [
        {"content": "Missing title"},
        {"title": "", "content": "Empty title"},
        {"title": "   ", "content": "Whitespace title"},
        {"title": "Valid title"},
        {"title": "Valid title", "content": ""},
        {"title": "Valid title", "content": "  \t\n  "},
        {"title": "a" * 256, "content": "Title too long"},
        {"title": 123, "content": "Non-string title"},
        {"title": "Valid title", "content": ["not", "a", "string"]},
        ["not", "a", "json", "object"],
    ],
)
def test_create_note_rejects_invalid_payloads(client, payload):
    """POST /notes returns HTTP 400 with a JSON error for invalid note payloads."""
    with patch.object(app_module, "insert_note") as mock_insert:
        response = client.post("/notes", json=payload)

    assert response.status_code == 400
    body = response.get_json()
    assert isinstance(body, dict)
    assert "error" in body and body["error"]
    mock_insert.assert_not_called()


def test_create_note_rejects_malformed_json(client):
    """POST /notes returns HTTP 400 when the request body is invalid JSON."""
    with patch.object(app_module, "insert_note") as mock_insert:
        response = client.post(
            "/notes",
            data="{invalid-json",
            content_type="application/json",
        )

    assert response.status_code == 400
    assert "error" in response.get_json()
    mock_insert.assert_not_called()


def test_ci_demo_failure():
    assert 1 == 2