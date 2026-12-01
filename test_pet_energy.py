"""Pet energy checks for services.py. Uses its own DB file; never touches echora.db.

Run from the project folder:  python test_pet_energy.py
"""
import os
from datetime import datetime, timedelta, timezone

import database as db
import services as svc

TEST_DB = "test_pet_energy.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

conn = svc.init(TEST_DB)
svc.init(TEST_DB).close()  # second init must not reseed or error

# Pin the clock so results are exact. T0 = "now" for the test.
T0 = datetime(2026, 11, 13, 12, 0, tzinfo=timezone.utc)
db.save_pet_state(conn, 50.0, T0.isoformat())

# 0. Baseline
e0 = svc.get_energy(conn, now=T0)
assert e0 == 50.0, e0
print(f"PASS baseline energy = {e0}")

# 1. Completing a task raises energy
task = svc.add_task(conn, "Write README")
assert svc.complete_task(conn, task.id, now=T0) is True
e1 = svc.get_energy(conn, now=T0)
assert e1 == 50.0 + svc.ENERGY_BOOST_PER_TASK, e1
print(f"PASS completion boost: {e0} -> {e1}")

# 2. Completing the SAME task again does NOT boost
assert svc.complete_task(conn, task.id, now=T0) is False
e2 = svc.get_energy(conn, now=T0)
assert e2 == e1, (e1, e2)
print(f"PASS re-completion ignored: energy still {e2}")

# 3. Elapsed-time decay: 2 hours later, nothing else happened
T2 = T0 + timedelta(hours=2)
e3 = svc.get_energy(conn, now=T2)
expected = e1 - 2 * svc.ENERGY_DECAY_PER_HOUR
assert e3 == expected, (e3, expected)
print(f"PASS decay after 2h: {e1} -> {e3}")

# 3b. Reading is read-only: reading again doesn't decay "twice"
assert svc.get_energy(conn, now=T2) == e3
stored, ts = db.get_pet_state(conn)
assert stored == e1 and ts == T0.isoformat(), (stored, ts)
print("PASS reads don't write (no tick counter): stored row unchanged")

# 4. Boost after decay starts from the DECAYED value, not the stale stored one
t2 = svc.add_task(conn, "Fix bug")
svc.complete_task(conn, t2.id, now=T2)
e4 = svc.get_energy(conn, now=T2)
assert e4 == e3 + svc.ENERGY_BOOST_PER_TASK, e4
print(f"PASS boost after decay: {e3} -> {e4}")

# 5. Clamps: never below 0, never above 100
assert svc.get_energy(conn, now=T2 + timedelta(days=30)) == svc.ENERGY_MIN
for i in range(10):
    t = svc.add_task(conn, f"spam {i}")
    svc.complete_task(conn, t.id, now=T2)
assert svc.get_energy(conn, now=T2) == svc.ENERGY_MAX
print("PASS clamped to 0..100")

# 6. Missing task id: no crash, no boost
before = svc.get_energy(conn, now=T2)
assert svc.complete_task(conn, 9999, now=T2) is False
assert svc.get_energy(conn, now=T2) == before
print("PASS missing id: no boost")

# 7. Persistence: fresh connection sees the same pet state
conn.close()
conn2 = db.get_connection(TEST_DB)
assert svc.get_energy(conn2, now=T2) == svc.ENERGY_MAX
conn2.close()
print("PASS persistence across connections")

# 8. Real clock (no `now`): just shows it works live
conn3 = db.get_connection(TEST_DB)
print(f"INFO live energy right now: {svc.get_energy(conn3):.2f}")
conn3.close()

print("\nALL PET ENERGY CHECKS PASSED")
