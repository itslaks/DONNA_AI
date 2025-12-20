@echo off
SETLOCAL EnableDelayedExpansion

REM ========================================================================
REM DONNA AI - Complete Startup Script (Windows)
REM ========================================================================
REM This script handles the complete startup sequence:
REM 1. Redis server
REM 2. Tor connection
REM 3. Python virtual environment
REM 4. RQ worker
REM ========================================================================

TITLE DONNA AI - Worker Startup

COLOR 0A
echo ========================================================================
echo                    DONNA AI - OSINT Platform
echo                         Worker Startup
echo ========================================================================
echo.

REM ------------------------------------------------------------------------
REM Configuration
REM ------------------------------------------------------------------------
SET REDIS_PORT=6379
SET TOR_SOCKS_PORT=9050
SET TOR_CONTROL_PORT=9051
SET REDIS_DOWNLOAD_URL=https://github.com/microsoftarchive/redis/releases/download/win-3.0.504/Redis-x64-3.0.504.msi
REM Get the script directory and navigate to project root
SET SCRIPT_DIR=%~dp0
SET PROJECT_DIR=%SCRIPT_DIR%..
cd /d "%PROJECT_DIR%"

SET VENV_DIR=%PROJECT_DIR%\venv
SET REDIS_DIR=%PROJECT_DIR%\redis
SET LOG_DIR=%PROJECT_DIR%\logs

REM Create logs directory
if not exist "%LOG_DIR%" mkdir "%LOG_DIR%"

REM ------------------------------------------------------------------------
REM Step 1: Check Python Installation
REM ------------------------------------------------------------------------
echo [1/6] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    COLOR 0C
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

python --version
echo [OK] Python is installed
echo.

REM ------------------------------------------------------------------------
REM Step 2: Check/Activate Virtual Environment
REM ------------------------------------------------------------------------
echo [2/6] Checking Python virtual environment...
if not exist "%VENV_DIR%\Scripts\activate.bat" (
    echo [WARN] Virtual environment not found, creating...
    python -m venv venv
    if errorlevel 1 (
        COLOR 0C
        echo [ERROR] Failed to create virtual environment!
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created
)

echo Activating virtual environment...
call "%VENV_DIR%\Scripts\activate.bat"
if errorlevel 1 (
    COLOR 0C
    echo [ERROR] Failed to activate virtual environment!
    pause
    exit /b 1
)
echo [OK] Virtual environment activated
echo.

REM ------------------------------------------------------------------------
REM Step 3: Install/Update Dependencies
REM ------------------------------------------------------------------------
echo [3/6] Checking Python dependencies...
pip show redis >nul 2>&1
if errorlevel 1 (
    echo [WARN] Dependencies not installed, installing now...
    echo This may take a few minutes...
    pip install -r requirements.txt --quiet
    if errorlevel 1 (
        COLOR 0C
        echo [ERROR] Failed to install dependencies!
        echo Try running: pip install -r requirements.txt
        pause
        exit /b 1
    )
    echo [OK] Dependencies installed
) else (
    echo [OK] Dependencies already installed
)
echo.

REM ------------------------------------------------------------------------
REM Step 4: Check/Start Redis Server
REM ------------------------------------------------------------------------
echo [4/6] Checking Redis server...

REM Check if Redis is already running
netstat -an | findstr ":%REDIS_PORT%" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo [OK] Redis is already running on port %REDIS_PORT%
    goto :redis_ok
)

REM Try to find Redis installation
SET REDIS_EXE=
if exist "%REDIS_DIR%\redis-server.exe" (
    SET REDIS_EXE=%REDIS_DIR%\redis-server.exe
) else if exist "C:\Program Files\Redis\redis-server.exe" (
    SET REDIS_EXE=C:\Program Files\Redis\redis-server.exe
) else (
    where redis-server.exe >nul 2>&1
    if not errorlevel 1 (
        for /f "delims=" %%i in ('where redis-server.exe') do SET REDIS_EXE=%%i
    )
)

if not defined REDIS_EXE (
    COLOR 0E
    echo [WARN] Redis not found on this system!
    echo.
    echo Redis is required for DONNA AI to function.
    echo.
    echo Options:
    echo   1. Download Redis for Windows from:
    echo      %REDIS_DOWNLOAD_URL%
    echo   2. Use WSL (Windows Subsystem for Linux) with Redis
    echo   3. Use Docker: docker run -d -p 6379:6379 redis
    echo.
    set /p CONTINUE="Continue without Redis? (Not recommended) [y/N]: "
    if /i not "!CONTINUE!"=="y" (
        echo Exiting...
        pause
        exit /b 1
    )
    goto :redis_skip
)

echo Found Redis at: %REDIS_EXE%
echo Starting Redis server...
start "Redis Server" /MIN "%REDIS_EXE%" --port %REDIS_PORT% --dir "%LOG_DIR%"
timeout /t 3 /nobreak >nul

REM Verify Redis started
netstat -an | findstr ":%REDIS_PORT%" | findstr "LISTENING" >nul 2>&1
if errorlevel 1 (
    COLOR 0C
    echo [ERROR] Redis failed to start!
    echo Check logs in %LOG_DIR%
    pause
    exit /b 1
)

echo [OK] Redis server started successfully
:redis_ok
echo.

:redis_skip

REM ------------------------------------------------------------------------
REM Step 5: Check/Start Tor
REM ------------------------------------------------------------------------
echo [5/6] Checking Tor connection...

REM Check if Tor is already running
netstat -an | findstr ":%TOR_SOCKS_PORT%" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo [OK] Tor is already running on port %TOR_SOCKS_PORT%
    goto :tor_ok
)

REM Try to find Tor Browser installation
SET TOR_EXE=
SET TOR_BROWSER_DIRS[0]=C:\Program Files\Tor Browser\Browser\TorBrowser\Tor
SET TOR_BROWSER_DIRS[1]=C:\Program Files (x86)\Tor Browser\Browser\TorBrowser\Tor
SET TOR_BROWSER_DIRS[2]=%USERPROFILE%\Desktop\Tor Browser\Browser\TorBrowser\Tor
SET TOR_BROWSER_DIRS[3]=%USERPROFILE%\AppData\Local\Tor Browser\Browser\TorBrowser\Tor

for /L %%i in (0,1,3) do (
    if exist "!TOR_BROWSER_DIRS[%%i]!\tor.exe" (
        SET TOR_EXE=!TOR_BROWSER_DIRS[%%i]!\tor.exe
        goto :tor_found
    )
)

REM Check PATH
where tor.exe >nul 2>&1
if not errorlevel 1 (
    for /f "delims=" %%i in ('where tor.exe') do SET TOR_EXE=%%i
    goto :tor_found
)

:tor_not_found
COLOR 0E
echo [WARN] Tor not found on this system!
echo.
echo Tor is required for dark web searches in DONNA AI.
echo.
echo Options:
echo   1. Download Tor Browser from: https://www.torproject.org/download/
echo   2. Tor will be automatically started when needed (embedded mode)
echo   3. Dark web searches will be disabled if Tor is unavailable
echo.
echo [INFO] DONNA AI will attempt to use embedded Tor if available
goto :tor_skip

:tor_found
echo Found Tor at: %TOR_EXE%

REM Create temporary Tor configuration
SET TOR_CONFIG=%TEMP%\donna_torrc.tmp
echo SocksPort %TOR_SOCKS_PORT% > "%TOR_CONFIG%"
echo ControlPort %TOR_CONTROL_PORT% >> "%TOR_CONFIG%"
echo DataDirectory %TEMP%\donna_tor_data >> "%TOR_CONFIG%"
echo Log notice stdout >> "%TOR_CONFIG%"

echo Starting Tor service...
start "Tor Service" /MIN "%TOR_EXE%" -f "%TOR_CONFIG%"
echo Waiting for Tor to bootstrap (this may take 30-60 seconds)...

REM Wait for Tor to start (max 60 seconds)
SET TOR_WAIT=0
:tor_wait_loop
timeout /t 2 /nobreak >nul
SET /A TOR_WAIT+=2

netstat -an | findstr ":%TOR_SOCKS_PORT%" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo [OK] Tor started successfully
    goto :tor_ok
)

if %TOR_WAIT% LSS 60 (
    echo Still waiting... (%TOR_WAIT%s / 60s^)
    goto :tor_wait_loop
)

COLOR 0E
echo [WARN] Tor took too long to start
echo DONNA AI will attempt to use embedded Tor if needed
goto :tor_skip

:tor_ok
echo [OK] Tor is operational
:tor_skip
echo.

REM ------------------------------------------------------------------------
REM Step 6: Start RQ Worker
REM ------------------------------------------------------------------------
echo [6/6] Starting DONNA AI RQ Worker...
echo.
echo ========================================================================
echo                      WORKER IS NOW RUNNING
echo ========================================================================
echo.
echo The worker will process search jobs from the DONNA AI application.
echo Press Ctrl+C to stop the worker.
echo.
echo Logs are being written to: %LOG_DIR%
echo.
echo ========================================================================
echo.

REM Start the worker with logging
echo Starting Python worker...
echo.
echo ========================================================================
echo                      WORKER IS NOW RUNNING
echo ========================================================================
echo.
echo The worker will process search jobs from the DONNA AI application.
echo Press Ctrl+C to stop the worker.
echo.
echo Logs are being written to: %LOG_DIR%
echo.
echo ========================================================================
echo.

REM Start the worker (from project root)
python python_files\worker.py
if errorlevel 1 (
    COLOR 0C
    echo.
    echo [ERROR] Worker failed to start!
    echo Check that all dependencies are installed: pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

REM If worker exits, show message
echo.
COLOR 0E
echo ========================================================================
echo                     WORKER HAS STOPPED
echo ========================================================================
echo.
echo The RQ worker has exited. Check the logs for errors:
echo %LOG_DIR%
echo.

:cleanup
echo Cleaning up...

REM Kill Redis if we started it
tasklist /FI "WINDOWTITLE eq Redis Server" 2>NUL | find /I /N "redis-server.exe">NUL
if not errorlevel 1 (
    echo Stopping Redis server...
    taskkill /FI "WINDOWTITLE eq Redis Server" /F >nul 2>&1
)

REM Kill Tor if we started it
tasklist /FI "WINDOWTITLE eq Tor Service" 2>NUL | find /I /N "tor.exe">NUL
if not errorlevel 1 (
    echo Stopping Tor service...
    taskkill /FI "WINDOWTITLE eq Tor Service" /F >nul 2>&1
    if exist "%TOR_CONFIG%" del "%TOR_CONFIG%"
)

COLOR 0F
echo.
echo Cleanup complete.
pause
exit /b 0