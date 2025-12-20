@echo off
SETLOCAL EnableDelayedExpansion

TITLE DONNA AI - Flask Application

COLOR 0B
echo ========================================================================
echo                    DONNA AI - OSINT Platform
echo                    Flask Application Startup
echo ========================================================================
echo.

REM Get the script directory and navigate to project root
SET SCRIPT_DIR=%~dp0
SET PROJECT_DIR=%SCRIPT_DIR%..
cd /d "%PROJECT_DIR%"

REM Activate virtual environment
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    echo [OK] Virtual environment activated
) else (
    COLOR 0C
    echo [ERROR] Virtual environment not found!
    echo Please run start_worker.bat first to set up the environment.
    pause
    exit /b 1
)

REM Check if .env file exists
if not exist ".env" (
    COLOR 0E
    echo [WARN] .env file not found, creating from template...
    if exist ".env.example" (
        copy ".env.example" ".env" >nul
        echo [OK] Created .env file
        echo [INFO] Please edit .env and add your API keys if needed
    ) else (
        echo [INFO] .env.example not found, continuing without .env
    )
)

REM Check if Redis is running
netstat -an | findstr ":6379" | findstr "LISTENING" >nul 2>&1
if errorlevel 1 (
    COLOR 0E
    echo [WARN] Redis server not detected on port 6379
    echo [INFO] DONNA AI will work but background jobs may be limited
    echo [INFO] Start Redis or run start_worker.bat to start it automatically
    echo.
)

echo.
echo Starting Flask application...
echo Application will be available at: http://localhost:5000
echo Press Ctrl+C to stop the application
echo.
echo ========================================================================
echo.

REM Start Flask app
python app.py

REM If app exits, show message
echo.
COLOR 0E
echo ========================================================================
echo                  FLASK APPLICATION HAS STOPPED
echo ========================================================================
echo.
pause