# My Notes – Flask & PostgreSQL Docker Compose Application

A clean, responsive Notes Web Application built with Python and Flask, backed by PostgreSQL for persistent storage, and orchestrated with Docker Compose.

> **Upgrade Note:** PostgreSQL is now used instead of the Week 1 in-memory notes list, so notes persist across application and container restarts.

## Features

- **Create and retrieve notes** through a responsive Notes dashboard and dedicated full-page note editor.
- **PostgreSQL-backed persistent storage** using the `psycopg` 3 driver (`psycopg[binary]`).
- **Automatic table initialization** that creates the `notes` table (`id`, `title`, `content`, `created_at`) on startup if it does not already exist.
- **Database connection retry logic** on startup (up to 10 attempts, waiting 2 seconds between attempts) so the app waits cleanly for PostgreSQL to become ready.
- **Database health check endpoint** (`GET /health`) that verifies live PostgreSQL connectivity.

## Tech Stack

- **Backend:** Python, Flask, psycopg 3 (`psycopg[binary]`)
- **Database:** PostgreSQL (`postgres:16-alpine`)
- **Frontend:** HTML5, CSS3, JavaScript (`fetch` API)
- **Containers & Tooling:** Docker, Docker Compose, Git, GitHub

## Prerequisites

- **Docker Engine** or **Docker Desktop** (includes Docker Compose)
- **Git**

## Setup Instructions (Docker Compose)

1. **Clone the repository:**

```bash
git clone https://github.com/Sajshi24/notes-app-docker.git
cd notes-app-docker
```

2. **Create a local `.env` file from `.env.example`:**

On Windows (PowerShell / Command Prompt):

```powershell
copy .env.example .env
```

On macOS / Linux:

```bash
cp .env.example .env
```

3. **Configure your database credentials in `.env`:**

Open `.env` and replace the placeholder password with your own database password before starting the containers:

```env
POSTGRES_USER=notes_user
POSTGRES_PASSWORD=your_secure_password
POSTGRES_DB=notes_db
```

4. **Build and start the application and PostgreSQL database:**

```bash
docker compose up --build
```

5. **Open the application in your browser:**

```text
http://localhost:8000
```

## Useful Docker Compose Commands

Build images and start containers in the foreground:

```bash
docker compose up --build
```

Start containers in the background (detached mode):

```bash
docker compose up -d
```

Check the status of running services:

```bash
docker compose ps
```

View logs from the Flask application container:

```bash
docker compose logs app
```

View logs from the PostgreSQL database container:

```bash
docker compose logs db
```

Stop and remove containers (while keeping stored database data):

```bash
docker compose down
```

## Architecture Overview

The application runs as two connected services defined in `docker-compose.yaml`:

- **`app` service (`notes-app`):** Built from the project's existing `Dockerfile` (`python:3.12-slim`), running the Flask server on port `8000`. It waits for `db` to pass its health check and connects to PostgreSQL using the Compose service hostname **`db`** via `DATABASE_URL` (`postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@db:5432/${POSTGRES_DB}`).
- **`db` service (`notes-db`):** Uses the official **`postgres:16-alpine`** image, receives `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB` from environment variables, and runs a `pg_isready` health check.
- **`postgres_data` named volume:** Mounted at `/var/lib/postgresql/data` inside the `db` container so database records are stored outside the container lifecycle.

Database credentials are supplied strictly through environment variables (`DATABASE_URL` for Flask and `POSTGRES_*` for PostgreSQL) rather than being hardcoded in Python source files.

## Data Persistence

Notes are persisted in the **`postgres_data`** Docker named volume:

- Running `docker compose down` followed by `docker compose up` stops and recreates the containers, **while keeping `postgres_data` intact**, so your saved notes remain available.
- **Warning:** Running `docker compose down -v` removes named volumes along with the containers, which **permanently deletes all stored notes** in `postgres_data`.

## Security Notes

- `.env` is listed in `.gitignore` so local secrets are excluded from Git tracking.
- `.env.example` is committed to the repository as a safe template with placeholder values.
- **Never commit actual database passwords** or `.env` files to version control.

## API Endpoints

| Method | Endpoint | Description | Responses |
|---|---|---|---|
| `GET` | `/` | Renders the Notes homepage and editor UI | `200 OK` (HTML) |
| `GET` | `/notes` | Retrieves all notes from PostgreSQL (`id`, `title`, `content`, `created_at`) | `200 OK` (JSON), `500` on DB error |
| `POST` | `/notes` | Validates JSON (`title`, `content`) and inserts a new note into PostgreSQL | `201 Created` (JSON), `400` on invalid input, `500` on DB error |
| `GET` | `/health` | Checks Flask and PostgreSQL connectivity (`SELECT 1`) | `200 OK` (`{"status": "ok"}`), `503` when DB is unavailable |

Example `POST /notes` request body:

```json
{
  "title": "Docker Compose Note",
  "content": "Notes are now saved in PostgreSQL!"
}
```

## Week 1 Reference (Local Python & Single-Container Setup)

This project started in **Week 1** as a standalone Flask app with in-memory storage and a `Dockerfile`. Now that it requires PostgreSQL via `DATABASE_URL`, running `app.py` directly outside Docker Compose requires a reachable PostgreSQL instance:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Set `DATABASE_URL` to your PostgreSQL connection string and run:

```bash
python app.py
```

Building the standalone image from `Dockerfile`:

```bash
docker build -t devdeploy .
```

---

Built as part of the **SkillMe DevOps Internship – Week 1 & Week 2**.

**GitHub Repository:** https://github.com/Sajshi24/notes-app-docker
