@echo off
REM MTG Arena Collection Exporter Launcher
REM Double-click this file to start the application

echo MTG Arena Collection Exporter
echo ================================
echo.
echo Starting application...
echo.

REM Get the directory where this batch file is located
set SCRIPT_DIR=%~dp0

REM Change to script directory
cd /d "%SCRIPT_DIR%"

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo.
    echo Please install Python 3.7+ from:
    echo https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

REM Check if requirements are installed
python -c "import requests" >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r "%SCRIPT_DIR%requirements.txt"
    echo.
)

REM Launch the GUI
python "%SCRIPT_DIR%arena_exporter.py"

if errorlevel 1 (
    echo.
    echo Application closed with errors.
    pause
)
