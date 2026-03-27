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

:: Add comm-tracker hostname (requires admin on first run)
findstr /C:"comm-tracker" %WINDIR%\System32\drivers\etc\hosts >nul 2>&1
if %errorlevel% neq 0 (
    echo Adding comm-tracker hostname...
    echo 127.0.0.1    comm-tracker >> %WINDIR%\System32\drivers\etc\hosts 2>nul
    if %errorlevel% neq 0 (
        echo [NOTE] Could not add hostname automatically. Run this script as Administrator once,
        echo        or manually add "127.0.0.1    comm-tracker" to C:\Windows\System32\drivers\etc\hosts
    ) else (
        echo Hostname added successfully!
    )
)

:: Install dependencies
echo Installing dependencies...
python -m pip install flask flask-cors pywin32 psutil --quiet
echo Dependencies installed!
echo.

:: Start the tracker
echo ============================================
echo   Starting Communication Time Tracker...
echo   Dashboard: http://comm-tracker:5000
echo   Press Ctrl+C to stop
echo ============================================
echo.

:: Open browser after a short delay
start "" http://comm-tracker:5000

:: Run the tracker
python "%~dp0tracker.py"

pause
