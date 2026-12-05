# Notes App – Dockerized Flask Application

A simple Notes Web App built using Python and Flask, containerized with Docker.

## Features
- View and create notes.
- REST API using Flask.
- Health check endpoint.
- In-memory note storage.
- Docker containerization.

## Tech Stack
Python · Flask · HTML · CSS · JavaScript · Docker

## Project Structure

```text
notes-app-docker/
├── app.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
└── templates/
    └── index.html
```

## Run Locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open: http://localhost:8000

## Run with Docker

**Build the image:**

```bash
docker build -t devdeploy .
```

**Run the container:**

```bash
docker run -d --name notes-container -p 8000:8000 devdeploy
```

**View logs:**

```bash
docker logs notes-container
```

**Stop the container:**

```bash
docker stop notes-container
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Homepage |
| GET | `/notes` | Get all notes |
| POST | `/notes` | Create a note |
| GET | `/health` | Health check |

**Note:** Notes are stored in memory and are not permanently saved.

---

Built as part of the **SkillMe DevOps Internship – Week 1**.