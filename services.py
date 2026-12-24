"""Service layer: the only module the UI talks to.

All SQL lives in database.py. All pet math, mood thresholds and
completion callbacks live here. `now` parameters are for tests only;
the UI never passes them.
"""
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import database as db
from models import Task

# Keep the DB next to this file, so it works no matter where you launch from.
DB_PATH = str(Path(__file__).with_name("echora.db"))

DECAY_PER_HOUR = 5.0
COMPLETION_BOOST = 15.0
MIN_ENERGY, MAX_ENERGY = 0.0, 100.0

# Mood thresholds: below SLEEPY_BELOW is "sleepy", below TIRED_BELOW "tired",
# below OKAY_BELOW "okay", otherwise "energized".
SLEEPY_BELOW = 10
TIRED_BELOW = 30
OKAY_BELOW = 70


@contextmanager
def _connect():
    """Open a connection, make sure tables exist, always close it after."""
    conn = db.get_connection(DB_PATH)
    try:
        db.init_db(conn)
        yield conn
    finally:
        conn.close()


def _utc_now(now: Optional[datetime]) -> datetime:
    return now or datetime.now(timezone.utc)


def _clamp(value: float) -> float:
    return max(MIN_ENERGY, min(MAX_ENERGY, value))


def _decayed_energy(conn, now: datetime) -> float:
    """Current energy = stored energy minus decay since last_updated_at."""
    energy, last_iso = db.get_pet_state(conn, now.isoformat())
    hours = (now - datetime.fromisoformat(last_iso)).total_seconds() / 3600
    return _clamp(energy - max(hours, 0) * DECAY_PER_HOUR)


# ---------- task pass-throughs ----------

def add_task(title: str, category: Optional[str] = None) -> Optional[Task]:
    title = title.strip()
    if not title:
        return None
    with _connect() as conn:
        return db.create_task(conn, title, category)


def list_tasks() -> list[Task]:
    with _connect() as conn:
        return db.list_tasks(conn)


def delete_task(task_id: int) -> bool:
    with _connect() as conn:
        return db.delete_task(conn, task_id)


def complete_task(task_id: int, now: Optional[datetime] = None) -> bool:
    """Completes a task and boosts energy. Re-completing does nothing."""
    with _connect() as conn:
        if not db.complete_task(conn, task_id):
            return False  # already done or missing: no boost
        task = db.get_task(conn, task_id)
        on_task_completed(conn, task, _utc_now(now))
        return True


# ---------- completion callback ----------

def on_task_completed(conn, task: Task, now: datetime) -> None:
    """Settle decay first, then add the boost, then save with a fresh timestamp."""
    energy = _clamp(_decayed_energy(conn, now) + COMPLETION_BOOST)
    db.set_pet_state(conn, energy, now.isoformat())


# ---------- pet reads ----------

def get_pet_energy(now: Optional[datetime] = None) -> float:
    with _connect() as conn:
        return _decayed_energy(conn, _utc_now(now))


def mood_for_energy(energy: float) -> str:
    if energy < SLEEPY_BELOW:
        return "sleepy"
    if energy < TIRED_BELOW:
        return "tired"
    if energy < OKAY_BELOW:
        return "okay"
    return "energized"


def get_pet_status(now: Optional[datetime] = None) -> dict:
    """Everything the UI needs to draw Baobao: energy (0-100 int) and a mood label."""
    energy = get_pet_energy(now)
    return {"energy": round(energy), "mood": mood_for_energy(energy)}


# ---------- Task filter (added 12-22-26) ----------
def list_tasks_filtered(show: str = "all"):
    """Tasks for the UI list. show = "all", "open" (not completed) or "done"."""
    tasks = list_tasks()
    if show == "open":
        return [t for t in tasks if not t.completed_at]
    if show == "done":
        return [t for t in tasks if t.completed_at]
    return tasks


# ---------- display helpers (added 12-23-26) ----------
def format_task_time(iso: Optional[str]) -> str:
    """'2026-12-23T18:43:05' -> 'Dec 23, 6:43 PM'. Missing -> '—'."""
    if not iso:
        return "—"
    dt = datetime.fromisoformat(iso)
    hour = dt.hour % 12 or 12
    return f"{dt:%b} {dt.day}, {hour}:{dt:%M %p}"
