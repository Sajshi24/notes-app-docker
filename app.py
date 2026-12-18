import logging
import os

import psycopg
from flask import Flask, jsonify, render_template, request

from db import check_db_health, fetch_all_notes, init_db, insert_note

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)


@app.route("/")
def index():
    """Render the main Notes application page."""
    return render_template("index.html")


@app.route("/notes", methods=["GET"])
def get_notes():
    """Retrieve all notes from PostgreSQL and return them as JSON."""
    try:
        notes = fetch_all_notes()
        return jsonify(notes), 200
    except (psycopg.Error, RuntimeError) as exc:
        logger.error("Failed to fetch notes: %s", exc)
        return jsonify({"error": "Failed to retrieve notes from the database."}), 500


def _validate_note_payload(data):
    """Validate and normalize the incoming JSON payload for creating a note."""
    if not isinstance(data, dict):
        return None, None, "Request body must be a valid JSON object."

    title = data.get("title")
    if title is None:
        return None, None, "Note title is required."
    if not isinstance(title, str):
        return None, None, "Note title must be a string."
    cleaned_title = title.strip()
    if not cleaned_title:
        return None, None, "Note title cannot be empty."
    if len(cleaned_title) > 255:
        return None, None, "Note title must be 255 characters or fewer."

    content = data.get("content")
    if content is None:
        return None, None, "Note content is required."
    if not isinstance(content, str):
        return None, None, "Note content must be a string."
    cleaned_content = content.strip()
    if not cleaned_content:
        return None, None, "Note content cannot be empty."

    return cleaned_title, cleaned_content, None


@app.route("/notes", methods=["POST"])
def create_note():
    """Validate JSON input, insert a new note into PostgreSQL, and return it."""
    data = request.get_json(silent=True)
    cleaned_title, cleaned_content, error_message = _validate_note_payload(data)
    if error_message is not None:
        return jsonify({"error": error_message}), 400

    try:
        new_note = insert_note(cleaned_title, cleaned_content)
        return jsonify(new_note), 201
    except (psycopg.Error, RuntimeError) as exc:
        logger.error("Failed to create note: %s", exc)
        return jsonify({"error": "Failed to save note to the database."}), 500


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint — verifies Flask and PostgreSQL connectivity."""
    try:
        check_db_health()
        return jsonify({"status": "ok"}), 200
    except (psycopg.Error, RuntimeError) as exc:
        logger.warning("Health check failed: %s", exc)
        return jsonify({"status": "error", "error": "Database unavailable."}), 503


if __name__ == "__main__":
    init_db()
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=8000, debug=debug_mode, use_reloader=False)
