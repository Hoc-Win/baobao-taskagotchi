# Echora

A small gamified task app with a pet companion, **Aeris**. Complete tasks to
keep her energy up. Her energy drains slowly in real time, whether the app is
open or not.

Built with Python, Streamlit, and SQLite.

## What it does

- Add, complete, and delete tasks.
- Aeris starts at 50 energy. Each completed task gives +15. She loses 5 per
  hour. Energy stays between 0 and 100.
- Her mood follows her energy: 😴 tired (under 30), 🙂 okay (under 70),
  ✨ energized (70+).

## Run it locally

You need Python 3 and Git. It was built and tested on Python 3.14.

**Linux / macOS**

```bash
git clone https://github.com/Hoc-Win/echora.git
cd echora
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

On Ubuntu, if `python3 -m venv` fails, install the venv package for your
Python version first (for example `sudo apt install python3.14-venv`).

**Windows (PowerShell)**

```powershell
git clone https://github.com/Hoc-Win/echora.git
cd echora
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Streamlit prints a local URL (usually http://localhost:8501). Open it in your
browser.

## Your data

Tasks and Aeris's state live in `echora.db`, a SQLite file the app creates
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
| `smoke_test_db.py`, `test_pet_energy.py` | Tests. |
| `prototypes/` | Early experiments, kept for reference. Not part of the app. |

## Design notes

- Time-based state (pet energy) is stored as a timestamp and calculated when
  it's read, not ticked on every rerun.
- The Streamlit file holds no SQL or game logic. That keeps the UI swappable.
