import logging
import os
import sys
import time

import psycopg
from psycopg.rows import dict_row

logger = logging.getLogger(__name__)

MAX_DB_RETRIES = 10
RETRY_DELAY_SECONDS = 2

CREATE_NOTES_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS notes (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""


def get_database_url():
    """Return the PostgreSQL connection string from the DATABASE_URL environment variable."""
    database_url = os.environ.get("DATABASE_URL", "").strip()
    if not database_url:
        raise RuntimeError("DATABASE_URL environment variable is not set.")
    return database_url


def get_connection():
    """Open and return a new PostgreSQL connection with dictionary row results."""
    return psycopg.connect(get_database_url(), row_factory=dict_row)


def serialize_note(row):
    """Convert a database note row into a JSON-serializable dictionary."""
    created_at = row.get("created_at")
    return {
        "id": row["id"],
        "title": row["title"],
        "content": row["content"],
        "created_at": created_at.isoformat() if created_at is not None else None,
    }


def init_db(max_retries=MAX_DB_RETRIES, retry_delay=RETRY_DELAY_SECONDS):
    """Connect to PostgreSQL with retries and ensure the notes table exists."""
    try:
        get_database_url()
    except RuntimeError as exc:
        logger.error("Startup failed: %s", exc)
        sys.exit(1)

    for attempt in range(1, max_retries + 1):
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(CREATE_NOTES_TABLE_SQL)
            logger.info("Database connection established and notes table is ready.")
            return
        except psycopg.Error as exc:
            logger.warning(
                "Database connection attempt %d/%d failed: %s",
                attempt,
                max_retries,
                exc,
            )
            if attempt < max_retries:
                time.sleep(retry_delay)

    logger.error(
        "Unable to connect to PostgreSQL after %d attempts. Exiting.",
        max_retries,
    )
    sys.exit(1)


def fetch_all_notes():
    """Fetch all notes from PostgreSQL ordered from newest to oldest."""
    query = """
        SELECT id, title, content, created_at
        FROM notes
        ORDER BY created_at DESC, id DESC;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall()
    return [serialize_note(row) for row in rows]


def insert_note(title, content):
    """Insert a new note into PostgreSQL and return the created record."""
    query = """
        INSERT INTO notes (title, content)
        VALUES (%s, %s)
        RETURNING id, title, content, created_at;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (title, content))
            row = cur.fetchone()
    return serialize_note(row)


def check_db_health():
    """Verify PostgreSQL connectivity by executing a lightweight query."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
            cur.fetchone()
