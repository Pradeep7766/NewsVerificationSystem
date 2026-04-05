@echo off
REM Quick Start Script for News Verification System on Windows
REM Run this to set everything up and start the application

cls
echo.
echo ==========================================
echo  News Verification System - Quick Start
echo ==========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo [1/4] Checking Python installation...
python --version
echo.

REM Create virtual environment if it doesn't exist
if not exist venv (
    echo [2/4] Creating virtual environment...
    python -m venv venv
    echo Virtual environment created!
    echo.
) else (
    echo [2/4] Virtual environment already exists...
    echo.
)

REM Activate virtual environment
echo [3/4] Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Install requirements
echo [4/4] Installing dependencies (this may take a few minutes)...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo Dependencies installed successfully!
echo.

REM Start the application
echo.
echo ==========================================
echo  Starting News Verification System...
echo ==========================================
echo.
echo Web interface will open at: http://localhost:5000
echo.
echo Press CTRL+C to stop the server
echo.

python app.py
