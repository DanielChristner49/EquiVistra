@echo off
REM ============================================================
REM  EquiVista Ultra — Windows launcher
REM  First run: creates a Python venv and installs dependencies
REM  Subsequent runs: just starts the app
REM ============================================================
setlocal
cd /d "%~dp0"

REM --- 1. Check Python is installed ---
where python >nul 2>&1
if errorlevel 1 (
    echo.
    echo  [!] Python is not installed or not on PATH.
    echo      Download Python 3.11+ from https://www.python.org/downloads/
    echo      During install, CHECK the box "Add python.exe to PATH".
    echo.
    pause
    exit /b 1
)

REM --- 2. Create venv if missing ---
if not exist ".venv\Scripts\python.exe" (
    echo.
    echo  [*] First-time setup: creating virtual environment...
    python -m venv .venv
    if errorlevel 1 (
        echo  [!] Failed to create venv. Aborting.
        pause
        exit /b 1
    )
    echo  [*] Installing dependencies (this can take a few minutes)...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo  [!] Dependency install failed. Aborting.
        pause
        exit /b 1
    )
    echo  [+] Setup complete.
    echo.
)

REM --- 3. Launch Streamlit ---
echo.
echo  EquiVista Ultra is starting at http://localhost:8501
echo  Close this window or press Ctrl+C to stop the server.
echo.
".venv\Scripts\streamlit.exe" run app.py

endlocal
