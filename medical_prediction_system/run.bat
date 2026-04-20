@echo off
REM Medical Disease Prediction System - Startup Script (Windows)

echo ==========================================
echo Medical Disease Prediction System
echo ==========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed.
    echo Please install Python 3.8 or higher from python.org
    pause
    exit /b 1
)

echo Checking dependencies...

REM Check if Flask is installed
python -c "import flask" >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing required Python packages...
    pip install -r requirements.txt
)

echo.
echo Starting backend server...
echo.
echo Once the server starts, open your browser to:
echo   -^> http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo.
echo ==========================================
echo.

REM Start the Flask application
cd backend
python app.py
