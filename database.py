import sqlite3
from datetime import datetime
from typing import Optional

from models import Task

DB_PATH = "echora.db"
STARTING_ENERGY = 50.0


def get_connection(db_path: str = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # lets us access columns by name
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            completed_at TEXT,
            category TEXT,
            created_at TEXT
        )
    """)
    # Older databases were made before created_at existed: add it in place.
    # Existing rows keep their data and get NULL (shown as "—").
    columns = [row["name"] for row in conn.execute("PRAGMA table_info(tasks)")]
    if "created_at" not in columns:
        conn.execute("ALTER TABLE tasks ADD COLUMN created_at TEXT")
    # Single-row table: id is always 1. Timestamps are UTC ISO strings.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS pet_state (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            energy REAL NOT NULL,
            last_updated_at TEXT NOT NULL
        )
    """)
    conn.commit()


# ---------- tasks ----------

def _row_to_task(row: sqlite3.Row) -> Task:
    return Task(
        id=row["id"],
        title=row["title"],
        completed_at=row["completed_at"],
        category=row["category"],
        created_at=row["created_at"],
    )


def create_task(conn: sqlite3.Connection, title: str, category: Optional[str] = None) -> Task:
    created_at = datetime.now().isoformat(timespec="seconds")
    cursor = conn.execute(
        "INSERT INTO tasks (title, completed_at, category, created_at) VALUES (?, ?, ?, ?)",
        (title, None, category, created_at),
    )
    conn.commit()
    return Task(id=cursor.lastrowid, title=title, completed_at=None,
                category=category, created_at=created_at)


def list_tasks(conn: sqlite3.Connection) -> list[Task]:
    rows = conn.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    return [_row_to_task(row) for row in rows]


def get_task(conn: sqlite3.Connection, task_id: int) -> Optional[Task]:
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return _row_to_task(row) if row else None


def complete_task(conn: sqlite3.Connection, task_id: int) -> bool:
    """Returns True only if this call actually completed the task.

    The `completed_at IS NULL` guard makes re-completion a no-op in one
    atomic statement, so two quick reruns can't both succeed.
    """
    timestamp = datetime.now().isoformat(timespec="seconds")
    cursor = conn.execute(
        "UPDATE tasks SET completed_at = ? WHERE id = ? AND completed_at IS NULL",
        (timestamp, task_id),
    )
    conn.commit()
    return cursor.rowcount > 0


def delete_task(conn: sqlite3.Connection, task_id: int) -> bool:
    cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    return cursor.rowcount > 0


# ---------- pet state ----------

def get_pet_state(conn: sqlite3.Connection, now_iso: str) -> tuple[float, str]:
    """Returns (energy, last_updated_at). Creates the row on first use."""
    row = conn.execute("SELECT energy, last_updated_at FROM pet_state WHERE id = 1").fetchone()
    if row is None:
        conn.execute(
            "INSERT INTO pet_state (id, energy, last_updated_at) VALUES (1, ?, ?)",
            (STARTING_ENERGY, now_iso),
        )
        conn.commit()
        return STARTING_ENERGY, now_iso
    return row["energy"], row["last_updated_at"]


def set_pet_state(conn: sqlite3.Connection, energy: float, now_iso: str) -> None:
    conn.execute(
        "UPDATE pet_state SET energy = ?, last_updated_at = ? WHERE id = 1",
        (energy, now_iso),
    )
    conn.commit()
