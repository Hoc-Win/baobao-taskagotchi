"""Pet energy checks for services.py.

Safe by design: before any service call, this redirects services.DB_PATH to a
temporary folder, so it can never open or change your real echora.db.

Run from the project folder:  python3 test_pet_energy.py
"""
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import database as db
import services as svc

# ---- Safety: point services at a throwaway DB before anything else runs ----
REAL_DB = Path(svc.DB_PATH).resolve()
_tmp = tempfile.TemporaryDirectory()
svc.DB_PATH = str(Path(_tmp.name) / "test_pet_energy.db")
assert Path(svc.DB_PATH).resolve() != REAL_DB, "refusing to run against the real database"


def close(a: float, b: float) -> bool:
    return abs(a - b) < 1e-9


def seed_state(energy: float, now: datetime) -> None:
    """Put the single pet_state row at a known energy and timestamp."""
    conn = db.get_connection(svc.DB_PATH)
    try:
        db.init_db(conn)
        db.get_pet_state(conn, now.isoformat())  # makes sure the row exists
        db.set_pet_state(conn, energy, now.isoformat())
    finally:
        conn.close()


def stored_state(now: datetime):
    """Read the raw stored row (energy, last_updated_at) without services."""
    conn = db.get_connection(svc.DB_PATH)
    try:
        return db.get_pet_state(conn, now.isoformat())
    finally:
        conn.close()


def run() -> None:
    # Pin the clock so results are exact. T0 = "now" for the test.
    T0 = datetime(2026, 11, 13, 12, 0, tzinfo=timezone.utc)
    seed_state(50.0, T0)

    # 0. Baseline
    e0 = svc.get_pet_energy(now=T0)
    assert close(e0, 50.0), e0
    print(f"PASS baseline energy = {e0}")

    # 1. Completing a task raises energy
    task = svc.add_task("Write README")
    assert task is not None
    assert svc.complete_task(task.id, now=T0) is True
    e1 = svc.get_pet_energy(now=T0)
    assert close(e1, 50.0 + svc.COMPLETION_BOOST), e1
    print(f"PASS completion boost: {e0} -> {e1}")

    # 2. Completing the SAME task again does NOT boost
    assert svc.complete_task(task.id, now=T0) is False
    e2 = svc.get_pet_energy(now=T0)
    assert close(e2, e1), (e1, e2)
    print(f"PASS re-completion ignored: energy still {e2}")

    # 3. Elapsed-time decay: 2 hours later, nothing else happened
    T2 = T0 + timedelta(hours=2)
    e3 = svc.get_pet_energy(now=T2)
    expected = e1 - 2 * svc.DECAY_PER_HOUR
    assert close(e3, expected), (e3, expected)
    print(f"PASS decay after 2h: {e1} -> {e3}")

    # 3b. Reading is read-only: reading again doesn't decay "twice"
    assert close(svc.get_pet_energy(now=T2), e3)
    stored, ts = stored_state(T2)
    assert close(stored, e1) and ts == T0.isoformat(), (stored, ts)
    print("PASS reads don't write (no tick counter): stored row unchanged")

    # 4. Boost after decay starts from the DECAYED value, not the stale stored one
    t2 = svc.add_task("Fix bug")
    assert svc.complete_task(t2.id, now=T2) is True
    e4 = svc.get_pet_energy(now=T2)
    assert close(e4, e3 + svc.COMPLETION_BOOST), e4
    print(f"PASS boost after decay: {e3} -> {e4}")

    # 5. Clamps: never below 0, never above 100
    assert close(svc.get_pet_energy(now=T2 + timedelta(days=30)), svc.MIN_ENERGY)
    for i in range(10):
        t = svc.add_task(f"spam {i}")
        svc.complete_task(t.id, now=T2)
    assert close(svc.get_pet_energy(now=T2), svc.MAX_ENERGY)
    print("PASS clamped to 0..100")

    # 6. Missing task id: no crash, no boost
    before = svc.get_pet_energy(now=T2)
    assert svc.complete_task(9999, now=T2) is False
    assert close(svc.get_pet_energy(now=T2), before)
    print("PASS missing id: no boost")

    # 7. Persistence: a fresh connection sees the same pet state
    stored, ts = stored_state(T2)
    assert close(stored, svc.MAX_ENERGY) and ts == T2.isoformat(), (stored, ts)
    print("PASS persistence across connections")

    # 8. Mood thresholds (live in services, not the UI)
    assert svc.mood_for_energy(0) == "sleepy"
    assert svc.mood_for_energy(svc.SLEEPY_BELOW - 0.1) == "sleepy"
    assert svc.mood_for_energy(svc.SLEEPY_BELOW) == "tired"
    assert svc.mood_for_energy(svc.TIRED_BELOW - 0.1) == "tired"
    assert svc.mood_for_energy(svc.TIRED_BELOW) == "okay"
    assert svc.mood_for_energy(svc.OKAY_BELOW - 0.1) == "okay"
    assert svc.mood_for_energy(svc.OKAY_BELOW) == "energized"
    assert svc.mood_for_energy(100) == "energized"
    assert svc.get_pet_status(now=T2) == {"energy": 100, "mood": "energized"}
    print("PASS mood thresholds and get_pet_status")

    # 9. Task housekeeping: blank titles rejected, delete works once
    assert svc.add_task("   ") is None
    t3 = svc.add_task("Temporary")
    assert svc.delete_task(t3.id) is True
    assert svc.delete_task(t3.id) is False
    print("PASS blank title rejected, delete works once")

    # 9b. Task times: new tasks get created_at; display format
    t4 = svc.add_task("Timed")
    assert t4.created_at is not None
    listed = {t.id: t for t in svc.list_tasks()}
    assert listed[t4.id].created_at == t4.created_at
    assert svc.format_task_time(None) == "—"
    assert svc.format_task_time("2026-12-23T18:43:05") == "Dec 23, 6:43 PM"
    assert svc.format_task_time("2026-12-10T00:05:00") == "Dec 10, 12:05 AM"
    print("PASS created_at saved and times formatted")

    # 9c. Upgrade: an old database without created_at gains the column,
    #     keeps its rows, and old tasks show created_at = None.
    old_path = str(Path(_tmp.name) / "old_schema.db")
    conn = db.get_connection(old_path)
    try:
        conn.execute("CREATE TABLE tasks (id INTEGER PRIMARY KEY AUTOINCREMENT,"
                     " title TEXT NOT NULL, completed_at TEXT, category TEXT)")
        conn.execute("INSERT INTO tasks (title) VALUES ('Old task')")
        conn.commit()
        db.init_db(conn)
        db.init_db(conn)  # running twice must not error
        old = db.list_tasks(conn)
        assert [t.title for t in old] == ["Old task"] and old[0].created_at is None
        assert db.create_task(conn, "New task").created_at is not None
    finally:
        conn.close()
    print("PASS old database upgraded in place, old rows kept")

    # 10. Real clock (no `now`): just shows the live path works
    print(f"INFO live status (test DB, real clock): {svc.get_pet_status()}")

    print("\nALL PET ENERGY CHECKS PASSED")


try:
    run()
finally:
    _tmp.cleanup()
