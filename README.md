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

## Download

No coding needed beyond installing Python. Pick your system, extract the zip,
and follow the quick start below.

| System | Download |
|---|---|
| **Windows 10/11** | [baobao-taskagotchi-windows.zip](https://github.com/Hoc-Win/baobao-taskagotchi/releases/latest/download/baobao-taskagotchi-windows.zip) |
| **Linux (Ubuntu)** | [baobao-taskagotchi-linux.zip](https://github.com/Hoc-Win/baobao-taskagotchi/releases/latest/download/baobao-taskagotchi-linux.zip) |

All versions: [Releases](https://github.com/Hoc-Win/baobao-taskagotchi/releases).

## Quick start: double-click launcher

Downloaded a zip? Extract it, then:

- **Windows:** double-click `launch_baobao.bat`. See `START HERE - Windows.txt`
  for the full steps, including the desktop shortcut.
- **Linux (Ubuntu):** run `bash install_linux_launcher.sh` once, then press
  Super and type "Baobao" (or use the desktop icon).

The first launch sets everything up by itself: it needs internet and takes a
few minutes. After that it starts in seconds. A small window opens and
Baobao opens in your browser. **Close that window to stop the app.**
Double-clicking again while it's running just reopens the browser.
You need Python 3 installed (on Windows, from python.org).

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


## Project layout

| File | Role |
|---|---|
| `streamlit_app.py` | UI only. Calls the service layer and renders. |
| `services.py` | App logic: tasks, pet energy decay/boost, mood. |
| `database.py` | SQLite setup and queries (plain `sqlite3`, no ORM). |
| `models.py` | The `Task` data model. |
| `assets/` | Baobao's four mood pictures (PNG) and the Windows icon. |
| `launch_baobao.*`, `install_linux_launcher.sh`, `create_desktop_shortcut.bat`, `START HERE - Windows.txt` | Double-click launchers, icon setup, Windows guide. |
| `test_pet_energy.py` | Tests (safe: uses a temporary database). |
| `smoke_test_db.py` | Database smoke test. ⚠️ **Deletes `echora.db`**: don't run it on real data. Not included in the download zips. |

## Design notes

- Time-based state (pet energy) is stored as a timestamp and calculated when
  it's read, not ticked on every rerun.
- The Streamlit file holds no SQL or game logic. That keeps the UI swappable.

## How I built this

I built Baobao with AI-assisted development (Claude). I set the direction
and the rules, the AI wrote most of the code, and I ran and tested each
piece before moving on.

1. **Scoped it on purpose.** Started from a wishlist inspired by the
   Taskagotchi concept, then cut it to a first version I could finish:
   tasks, one pet stat, and a deadline. Everything else went into a backlog.
2. **Set the architecture first.** Settled it with the AI's input on
   tradeoffs, then wrote the rules down for it to follow: Streamlit for the
   UI, SQLite for storage, no database code or game logic in the UI file,
   and pet energy calculated from timestamps rather than counting ticks.
3. **Built one piece at a time.** Each component (data model, database,
   pet energy, UI) had a clear "done" check, and I kept a build log of what
   worked, what was parked, and what was broken.
4. **Verified, not trusted.** Ran automated tests for the energy math,
   tested a fresh clone from GitHub, and checked what I was publishing. My
   first push accidentally included my personal task database. It showed up
   in the commit output, so I deleted the repo and re-pushed with clean
   history rather than just removing the file.
5. **Shipped and iterated on real feedback.** A friend ran it and sent four
   suggestions, and I delivered all four. One, disabling the Add button
   until something is typed, didn't work with Streamlit's text box, so I
   replaced the button with Enter-to-add and a send arrow that stays greyed
   out while the box is empty. Then I added double-click launchers and
   tested the Windows release on a separate PC.
