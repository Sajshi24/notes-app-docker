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


@app.route("/notes", methods=["POST"])
def create_note():
    """Validate JSON input, insert a new note into PostgreSQL, and return it."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON."}), 400

    title = data.get("title")
    content = data.get("content")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "Note title is required and cannot be empty."}), 400

    cleaned_title = title.strip()
    if len(cleaned_title) > 255:
        return jsonify({"error": "Note title must be 255 characters or fewer."}), 400

    if not isinstance(content, str) or not content.strip():
        return jsonify({"error": "Note content is required and cannot be empty."}), 400

    cleaned_content = content.strip()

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
