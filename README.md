# Baobao the Taskagotchi

A small gamified task app with a pet companion, **Baobao**. Complete tasks to
keep her energy up. Her energy drains slowly in real time, whether the app is
open or not.

Built with Python, Streamlit, and SQLite.

Inspired by the Taskagotchi concept
([ssenc17/taskagotchi](https://github.com/ssenc17/taskagotchi)). No code reused.

**Live demo:** https://baobao-taskagotchi.streamlit.app
(shared demo: tasks reset sometimes, times shown in UTC, may need a wake-up click)

## What it does

- Type a task and press Enter to add it. Complete or delete it with one
  click. Blank titles are rejected and extra spaces are trimmed.
- Each task shows when it was added and when it was completed.
- Filter the list: All, To do, or Done. The list scrolls on its own, so the
  add box and Baobao stay in view.
- Baobao, a little bao bun, has a picture for each mood: 💤 sleepy (under 10),
  😴 tired (under 30), 🙂 okay (under 70), ✨ energized (70+).

## How Baobao's energy works

- She starts at **50**.
- Each completed task gives **+15**.
- She loses **5 per hour** of real time, whether the app is open or not.
- Energy always stays between **0 and 100**.

Under the hood, the app stores her energy and the time it was saved. When
you open the app, it works out the current value:

```
energy now = saved energy - 5 x (hours since it was saved)   (kept within 0-100)
```

Completing a task first settles that decay, then adds 15 and saves the new
value with the current time. A week away drops her to 0; four completed
tasks bring her back to energized.

## Run it locally

You need Python 3 and Git. It was built and tested on Python 3.14.

**Linux / macOS**

```bash
git clone https://github.com/Hoc-Win/baobao-taskagotchi.git
cd baobao-taskagotchi
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

On Ubuntu, if `python3 -m venv` fails, install the venv package for your
Python version first (for example `sudo apt install python3.14-venv`).

**Windows (PowerShell)**

```powershell
git clone https://github.com/Hoc-Win/baobao-taskagotchi.git
cd baobao-taskagotchi
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Streamlit prints a local URL (usually http://localhost:8501). Open it in your
browser.

## Your data

Tasks and Baobao's state live in `echora.db`, a SQLite file the app creates
next to `services.py` on first run. It is git-ignored, so your tasks never
end up in the repo.

> ⚠️ `smoke_test_db.py` **deletes `echora.db`** every time it runs. Don't run
> it once you have tasks you care about.

## Project layout

| File | Role |
|---|---|
| `streamlit_app.py` | UI only. Calls the service layer and renders. |
| `services.py` | App logic: tasks, pet energy decay/boost, mood. |
| `database.py` | SQLite setup and queries (plain `sqlite3`, no ORM). |
| `models.py` | The `Task` data model. |
| `assets/` | Baobao's four mood pictures (PNG). |
| `smoke_test_db.py`, `test_pet_energy.py` | Tests. |

## Design notes

- Time-based state (pet energy) is stored as a timestamp and calculated when
  it's read, not ticked on every rerun.
- The Streamlit file holds no SQL or game logic. That keeps the UI swappable.
