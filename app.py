from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

# In-memory list of sample notes (persists only while the app is running)
notes = [
    {
        "id": 1,
        "title": "Welcome Note",
        "content": "Welcome to your Notes App! This is a simple Flask application."
    },
    {
        "id": 2,
        "title": "Docker Learning",
        "content": "Next step: containerize this app using a Dockerfile and Docker."
    },
    {
        "id": 3,
        "title": "Git & Version Control",
        "content": "Use Git to track changes and push your project to GitHub."
    }
]


@app.route("/")
def index():
    """Render the main Notes application page."""
    return render_template("index.html")


@app.route("/notes", methods=["GET"])
def get_notes():
    """Return all notes as a JSON response."""
    return jsonify(notes)


@app.route("/notes", methods=["POST"])
def create_note():
    """Create a new note from JSON input and store it in memory."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON."}), 400

    title = data.get("title")
    content = data.get("content")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "Note title is required and cannot be empty."}), 400

    if not isinstance(content, str) or not content.strip():
        return jsonify({"error": "Note content is required and cannot be empty."}), 400

    # Generate a unique incremental ID based on existing notes
    next_id = max((note["id"] for note in notes), default=0) + 1
    new_note = {
        "id": next_id,
        "title": title.strip(),
        "content": content.strip()
    }
    notes.append(new_note)

    return jsonify(new_note), 201


@app.route("/health")
def health():
    """Health check endpoint — returns status ok with HTTP 200."""
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
