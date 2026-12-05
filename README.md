# My Notes – Dockerized Flask Application

A simple, responsive Notes Web App built using Python and Flask, containerized with Docker.

## 🌐 Live Application

**Try the application:** [Add your deployed application URL here]

Anyone can access and use the Notes application directly through a web browser. No need to install Python, Docker Desktop, or download the source code.

## Features
- Clean and responsive notes dashboard.
- Create and view notes.
- Dedicated note editor.
- REST API using Flask.
- Health check endpoint.
- In-memory note storage.

## Tech Stack
Python · Flask · HTML · CSS · JavaScript · Docker · Git · GitHub

## Run Locally

**Prerequisites:** Python 3 and pip.

```bash
git clone https://github.com/Sajshi24/notes-app-docker.git
cd notes-app-docker

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open: http://localhost:8000

## Run with Docker

**Prerequisite:** Docker Engine (Docker Desktop on Windows/macOS or Docker Engine on Linux).

Build the image:

```bash
docker build -t devdeploy .
```

Run the container:

```bash
docker run -d --name notes-container -p 8000:8000 devdeploy
```

Open: http://localhost:8000

View logs:

```bash
docker logs notes-container
```

Stop the container:

```bash
docker stop notes-container
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Notes homepage |
| GET | `/notes` | Retrieve all notes |
| POST | `/notes` | Create a note |
| GET | `/health` | Health check |

**Note:** Notes are stored in memory and are not permanently saved. They may be lost when the application restarts.

---

Built as part of the **SkillMe DevOps Internship – Week 1**.

**GitHub Repository:** https://github.com/Sajshi24/notes-app-docker