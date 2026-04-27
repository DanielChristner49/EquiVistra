#!/usr/bin/env bash
# EquiVista Ultra — macOS / Linux launcher
# Double-click in Finder or run: bash run_mac.command
set -e
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
    echo "[!] python3 is not installed. Install Python 3.11+ from https://www.python.org/downloads/"
    exit 1
fi

if [ ! -x ".venv/bin/python" ]; then
    echo "[*] First-time setup: creating virtual environment..."
    python3 -m venv .venv
    echo "[*] Installing dependencies..."
    .venv/bin/python -m pip install --upgrade pip
    .venv/bin/python -m pip install -r requirements.txt
    echo "[+] Setup complete."
fi

echo
echo "EquiVista Ultra is starting at http://localhost:8501"
echo "Press Ctrl+C to stop."
echo
.venv/bin/streamlit run app.py
