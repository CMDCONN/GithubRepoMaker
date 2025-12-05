@echo off
echo Installing/updating Flet...
pip install -q flet
echo.
echo Starting GitHub Repository Creator...
python github_repo_creator.py
if errorlevel 1 (
    echo.
    echo Python not found. Please make sure Python 3.8+ is installed.
    echo You can download it from https://www.python.org/downloads/
    pause
)

