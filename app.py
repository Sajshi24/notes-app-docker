from flask import Flask, render_template, jsonify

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


@app.route("/notes")
def get_notes():
    """Return all notes as a JSON response."""
    return jsonify(notes)


@app.route("/health")
def health():
    """Health check endpoint — returns status ok with HTTP 200."""
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
