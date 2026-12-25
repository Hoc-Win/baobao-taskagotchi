#!/usr/bin/env bash
# Baobao launcher (Linux): sets itself up on first run, starts the app,
# and opens your browser. Close this window to stop the app.
APP_DIR="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
URL="http://localhost:8501"
cd "$APP_DIR" || exit 1

fail() { echo; echo "$1"; read -rp "Press Enter to close."; exit 1; }

# Already running (e.g. double-clicked twice)? Just open the browser.
if (echo > /dev/tcp/127.0.0.1/8501) 2>/dev/null; then
    echo "Baobao is already running. Opening it in your browser..."
    xdg-open "$URL" >/dev/null 2>&1
    sleep 2
    exit 0
fi

# First run: create the Python environment and install Streamlit.
if [ ! -f .venv/bin/activate ]; then
    echo "First run: setting up Baobao (needs internet, takes a few minutes)..."
    if ! python3 -m venv .venv; then
        rm -rf .venv
        fail "Couldn't create the Python environment. On Ubuntu run:
  sudo apt install python3-venv
(or python3.X-venv for your Python version), then double-click again."
    fi
    source .venv/bin/activate
    if ! pip install -r requirements.txt; then
        deactivate; rm -rf .venv
        fail "Installing Streamlit failed. Check your internet connection and try again."
    fi
else
    source .venv/bin/activate
fi

# Skip Streamlit's one-time welcome/email prompt so the app starts straight away.
if [ ! -f "$HOME/.streamlit/credentials.toml" ]; then
    mkdir -p "$HOME/.streamlit"
    printf '[general]\nemail = ""\n' > "$HOME/.streamlit/credentials.toml"
fi

echo "Starting Baobao... Close this window to stop the app."
streamlit run streamlit_app.py --server.port 8501

# Only reached if Streamlit stops on its own (e.g. an error): keep it readable.
read -rp "Baobao stopped. Press Enter to close."
