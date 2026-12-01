"""Smoke test for models.py + database.py against a real echora.db.

Run from the project folder:  python smoke_test_db.py
"""
import os

import database as db

TEST_DB = "echora.db"

# Start clean so results are repeatable.
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

conn = db.get_connection(TEST_DB)
db.init_db(conn)
db.init_db(conn)  # calling twice must not error (IF NOT EXISTS)
print("PASS init_db (idempotent)")

# CREATE
a = db.create_task(conn, "Write README")
b = db.create_task(conn, "Fix bug", category="dev")
assert a.id == 1 and b.id == 2, (a.id, b.id)
assert a.completed_at is None and b.category == "dev"
print("PASS create_task")

# LIST
tasks = db.list_tasks(conn)
assert [t.title for t in tasks] == ["Write README", "Fix bug"], tasks
assert tasks[1].category == "dev"
print("PASS list_tasks")

# COMPLETE
assert db.complete_task(conn, a.id) is True
assert db.complete_task(conn, 999) is False  # missing id
done = {t.id: t for t in db.list_tasks(conn)}
assert done[a.id].completed_at is not None
assert done[b.id].completed_at is None
print("PASS complete_task (timestamp:", done[a.id].completed_at + ")")

# DELETE
assert db.delete_task(conn, b.id) is True
assert db.delete_task(conn, b.id) is False  # already gone
remaining = db.list_tasks(conn)
assert [t.id for t in remaining] == [a.id], remaining
print("PASS delete_task")

# PERSISTENCE: reopen the file with a fresh connection.
conn.close()
conn2 = db.get_connection(TEST_DB)
again = db.list_tasks(conn2)
assert len(again) == 1 and again[0].title == "Write README"
conn2.close()
print("PASS persistence across connections")

print("\nALL CHECKS PASSED - echora.db is at", os.path.abspath(TEST_DB))
