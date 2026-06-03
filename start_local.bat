@echo off
REM Run local CloudVault development server on Windows.
cd /d "%~dp0"
if not exist .venv (
    python -m venv .venv
    .venv\Scripts\python.exe -m pip install --upgrade pip
    .venv\Scripts\python.exe -m pip install -r requirements.txt
)
if not exist .env (
    copy .env.example .env
    echo Copied .env.example to .env. Edit .env with your credentials before running again.
    pause
    exit /b 1
)
.venv\Scripts\activate
python app.py
