@echo off
echo Starting AI Job Application Agent...
echo.

if not exist venv (
    echo [ERROR] Virtual environment 'venv' not found.
    echo Running setup first...
    python -m venv venv
    venv\Scripts\pip install -r requirements.txt
    venv\Scripts\pip install google-genai
)

echo Activating environment and running main.py...
venv\Scripts\python main.py

echo.
echo Press any key to exit.
pause > nul
