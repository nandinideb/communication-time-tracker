@echo off
echo ============================================
echo   Communication Time Tracker - Setup
echo ============================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed!
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

:: Install dependencies
echo Installing dependencies...
python -m pip install flask flask-cors pywin32 psutil --quiet
echo Dependencies installed!
echo.

:: Start the tracker
echo ============================================
echo   Starting Communication Time Tracker...
echo   Dashboard: http://localhost:5000
echo   Press Ctrl+C to stop
echo ============================================
echo.

:: Open browser after a short delay
start "" http://localhost:5000

:: Run the tracker
python "%~dp0tracker.py"

pause
