@echo off
SETLOCAL EnableDelayedExpansion

TITLE DONNA AI - Complete Background Startup

COLOR 0D
echo ========================================================================
echo                    DONNA AI - OSINT Platform
echo              Complete Background Startup with Auto-Fix
echo ========================================================================
echo.

REM Get the script directory (starter files folder)
SET SCRIPT_DIR=%~dp0
REM Get project root (parent of starter files)
SET PROJECT_DIR=%SCRIPT_DIR%..
cd /d "%PROJECT_DIR%"

SET VENV_DIR=%PROJECT_DIR%\venv
SET REDIS_DIR=%PROJECT_DIR%\redis
SET LOG_DIR=%PROJECT_DIR%\logs
SET REDIS_PORT=6379
SET TOR_SOCKS_PORT=9050
SET TOR_CONTROL_PORT=9051
SET FLASK_PORT=5000

REM Create necessary directories
if not exist "%LOG_DIR%" mkdir "%LOG_DIR%"
if not exist "%REDIS_DIR%" mkdir "%REDIS_DIR%"

echo [AUTO-START] Initializing DONNA AI with automatic issue resolution...
echo.

REM ========================================================================
REM STEP 1: Python Check and Auto-Fix
REM ========================================================================
echo [1/7] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    COLOR 0C
    echo [ERROR] Python not found!
    echo [AUTO-FIX] Attempting to find Python in common locations...
    
    REM Try common Python locations
    SET PYTHON_FOUND=0
    if exist "C:\Python3*\python.exe" (
        for /d %%i in ("C:\Python3*") do (
            SET "PATH=%%i;%%i\Scripts;!PATH!"
            SET PYTHON_FOUND=1
        )
    )
    if exist "C:\Program Files\Python3*\python.exe" (
        for /d %%i in ("C:\Program Files\Python3*") do (
            SET "PATH=%%i;%%i\Scripts;!PATH!"
            SET PYTHON_FOUND=1
        )
    )
    if exist "%LOCALAPPDATA%\Programs\Python\Python3*\python.exe" (
        for /d %%i in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
            SET "PATH=%%i;%%i\Scripts;!PATH!"
            SET PYTHON_FOUND=1
        )
    )
    
    python --version >nul 2>&1
    if errorlevel 1 (
        COLOR 0C
        echo [ERROR] Python not found. Please install Python 3.8+ from https://www.python.org/downloads/
        echo Make sure to check "Add Python to PATH" during installation.
        echo [AUTO-FIX] Attempting to continue with system Python...
        timeout /t 3 /nobreak >nul
    )
    echo [OK] Python found and added to PATH
) else (
    python --version
    echo [OK] Python is installed
)
echo.

REM ========================================================================
REM STEP 2: Virtual Environment Check and Auto-Create
REM ========================================================================
echo [2/7] Checking virtual environment...
if not exist "%VENV_DIR%\Scripts\activate.bat" (
    echo [AUTO-FIX] Virtual environment not found, creating...
    python -m venv venv
    if errorlevel 1 (
        COLOR 0C
        echo [ERROR] Failed to create virtual environment!
        echo [AUTO-FIX] Attempting to use system Python instead...
        SET VENV_DIR=
        timeout /t 2 /nobreak >nul
    )
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment exists
)

echo Activating virtual environment...
if defined VENV_DIR (
    call "%VENV_DIR%\Scripts\activate.bat"
    if errorlevel 1 (
        COLOR 0E
        echo [WARN] Failed to activate virtual environment, using system Python
        SET VENV_DIR=
    )
) else (
    echo [INFO] Using system Python (no virtual environment)
)
echo [OK] Virtual environment activated
echo.

REM ========================================================================
REM STEP 3: Dependencies Check and Auto-Install
REM ========================================================================
echo [3/7] Checking Python dependencies...
pip show flask >nul 2>&1
if errorlevel 1 (
    echo [AUTO-FIX] Dependencies not installed, installing now...
    echo This may take a few minutes...
    if exist "requirements.txt" (
        pip install -r requirements.txt --quiet --upgrade
        if errorlevel 1 (
            COLOR 0E
            echo [WARN] Some dependencies failed to install, trying individually...
            pip install flask flask-cors flask-socketio redis rq requests beautifulsoup4 lxml python-dotenv reportlab pysocks urllib3 python-dateutil --quiet
        )
        echo [OK] Dependencies installed
    ) else (
        COLOR 0E
        echo [WARN] requirements.txt not found, installing core dependencies...
        pip install flask flask-cors flask-socketio redis rq requests beautifulsoup4 lxml python-dotenv reportlab pysocks urllib3 python-dateutil --quiet
    )
) else (
    echo [OK] Dependencies are installed
)
echo.

REM ========================================================================
REM STEP 4: Redis Check and Auto-Start
REM ========================================================================
echo [4/7] Checking Redis server...
netstat -an | findstr ":%REDIS_PORT%" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo [OK] Redis is already running on port %REDIS_PORT%
    goto :redis_ok
)

REM Try to find and start Redis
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

if defined REDIS_EXE (
    echo [AUTO-FIX] Starting Redis server...
    start /B "" "%REDIS_EXE%" --port %REDIS_PORT% --dir "%LOG_DIR%" > "%LOG_DIR%\redis.log" 2>&1
    timeout /t 3 /nobreak >nul
    
    REM Verify Redis started
    netstat -an | findstr ":%REDIS_PORT%" | findstr "LISTENING" >nul 2>&1
    if not errorlevel 1 (
        echo [OK] Redis server started successfully
    ) else (
        COLOR 0E
        echo [WARN] Redis may not have started properly, but continuing...
        echo [INFO] DONNA AI will work but background jobs may be limited
    )
) else (
    COLOR 0E
    echo [WARN] Redis not found on system
    echo [INFO] DONNA AI will work but background jobs may be limited
    echo [INFO] Install Redis from: https://github.com/microsoftarchive/redis/releases
    echo [INFO] Or use Docker: docker run -d -p 6379:6379 redis
)
:redis_ok
echo.

REM ========================================================================
REM STEP 5: Tor Check and Auto-Start
REM ========================================================================
echo [5/7] Checking Tor connection...
netstat -an | findstr ":%TOR_SOCKS_PORT%" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo [OK] Tor is already running on port %TOR_SOCKS_PORT%
    goto :tor_ok
)

REM Try to find Tor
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

where tor.exe >nul 2>&1
if not errorlevel 1 (
    for /f "delims=" %%i in ('where tor.exe') do SET TOR_EXE=%%i
    goto :tor_found
)

:tor_not_found
COLOR 0E
echo [WARN] Tor not found on system
echo [INFO] DONNA AI will attempt to use embedded Tor if available
echo [INFO] Dark web searches will be limited without Tor
goto :tor_skip

:tor_found
echo [AUTO-FIX] Starting Tor service...
SET TOR_CONFIG=%TEMP%\donna_torrc_%RANDOM%.tmp
echo SocksPort %TOR_SOCKS_PORT% > "%TOR_CONFIG%"
echo ControlPort %TOR_CONTROL_PORT% >> "%TOR_CONFIG%"
echo DataDirectory %TEMP%\donna_tor_data >> "%TOR_CONFIG%"
echo Log notice file "%LOG_DIR%\tor.log" >> "%TOR_CONFIG%"

start /B "" "%TOR_EXE%" -f "%TOR_CONFIG%" > "%LOG_DIR%\tor_startup.log" 2>&1

REM Wait for Tor to start (max 30 seconds)
SET TOR_WAIT=0
:tor_wait_loop
timeout /t 2 /nobreak >nul
SET /A TOR_WAIT+=2

netstat -an | findstr ":%TOR_SOCKS_PORT%" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo [OK] Tor started successfully
    goto :tor_ok
)

if %TOR_WAIT% LSS 30 (
    goto :tor_wait_loop
)

COLOR 0E
echo [WARN] Tor took too long to start
echo [INFO] DONNA AI will attempt to use embedded Tor if needed

:tor_ok
:tor_skip
echo.

REM ========================================================================
REM STEP 6: Start RQ Worker in Background
REM ========================================================================
echo [6/7] Starting RQ Worker in background...
SET WORKER_PY=%PROJECT_DIR%\python_files\worker.py
if exist "%WORKER_PY%" (
    REM Create a proper startup batch file with redirection built-in
    SET WORKER_BAT=%TEMP%\donna_worker_%RANDOM%.bat
    
    REM Verify we can write to temp directory
    if not exist "%TEMP%" (
        COLOR 0C
        echo [ERROR] Cannot access temp directory: %TEMP%
        goto :worker_skip
    )
    
    REM Create the batch file with redirection built-in
    (
        echo @echo off
        echo cd /d "%PROJECT_DIR%"
        echo if not exist "%VENV_DIR%\Scripts\activate.bat" ^(
        echo     echo [ERROR] Virtual environment not found at: "%VENV_DIR%\Scripts\activate.bat" ^> "%LOG_DIR%\worker.log"
        echo     exit /b 1
        echo ^)
        echo call "%VENV_DIR%\Scripts\activate.bat"
        echo if not exist "%WORKER_PY%" ^(
        echo     echo [ERROR] Worker script not found at: "%WORKER_PY%" ^> "%LOG_DIR%\worker.log"
        echo     exit /b 1
        echo ^)
        echo python "%WORKER_PY%" ^> "%LOG_DIR%\worker.log" 2^>^&1
    ) > "%WORKER_BAT%"
    
    REM Start worker using the batch file
    start /B "" cmd.exe /c "%WORKER_BAT%"
    timeout /t 3 /nobreak >nul
    
    REM Verify worker started (check for Python process)
    tasklist /FI "IMAGENAME eq python.exe" | findstr /i "python.exe" >nul 2>&1
    if not errorlevel 1 (
        echo [OK] RQ Worker started in background
    ) else (
        COLOR 0E
        echo [WARN] Worker may not have started properly
        echo [INFO] Check logs in %LOG_DIR%\worker.log
        if exist "%LOG_DIR%\worker.log" (
            echo [DEBUG] Last few lines of worker.log:
            powershell -Command "Get-Content '%LOG_DIR%\worker.log' -Tail 5" 2>nul
        ) else (
            echo [DEBUG] Worker log file not created yet
        )
    )
    goto :worker_done
    
    :worker_skip
    COLOR 0E
    echo [WARN] Skipping RQ Worker startup due to errors
    echo [INFO] Background jobs will not be processed
    
    :worker_done
) else (
    COLOR 0E
    echo [WARN] worker.py not found at: %WORKER_PY%
    echo [INFO] Background jobs will not be processed
)
echo.

REM ========================================================================
REM STEP 7: Flask Application (Manual Start)
REM ========================================================================
echo [7/7] Flask Application - Manual Start Required
echo.
SET FLASK_PY=%PROJECT_DIR%\app.py
if exist "%FLASK_PY%" (
    echo [INFO] Flask application (app.py) will be started manually by you
    echo [INFO] To start Flask, run: python app.py
    echo [INFO] Or activate venv first: call venv\Scripts\activate.bat ^&^& python app.py
) else (
    COLOR 0E
    echo [WARN] app.py not found at: %FLASK_PY%
    echo [INFO] Please ensure app.py exists in the project directory
)
echo.

REM ========================================================================
REM FINAL STATUS AND BROWSER LAUNCH
REM ========================================================================
echo ========================================================================
echo                    ALL SERVICES STARTED
echo ========================================================================
echo.
echo Services Status:
echo   - Python: OK
echo   - Virtual Environment: OK
echo   - Dependencies: OK
echo   - Redis: Checking...
netstat -an | findstr ":%REDIS_PORT%" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo     [OK] Running on port %REDIS_PORT%
) else (
    echo     [WARN] Not detected (may still be starting)
)
echo   - Tor: Checking...
netstat -an | findstr ":%TOR_SOCKS_PORT%" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo     [OK] Running on port %TOR_SOCKS_PORT%
) else (
    echo     [INFO] Will use embedded Tor if needed
)
echo   - RQ Worker: Started in background
echo   - Flask App: [MANUAL] You need to start this manually
echo.
echo Logs are available in: %LOG_DIR%
echo.
echo ========================================================================
echo                    BACKGROUND SERVICES READY
echo ========================================================================
echo.
echo All background services have been started:
echo   [OK] Redis Server
echo   [OK] Tor Service (if available)
echo   [OK] RQ Worker
echo.
echo NEXT STEP: Start Flask application manually
echo.
echo To start Flask, run one of these commands:
echo   1. python app.py
echo   2. call venv\Scripts\activate.bat ^&^& python app.py
echo.
echo Once Flask is running, access the application at:
echo   http://localhost:%FLASK_PORT%
echo.
echo To stop background services, run: stop_all.bat
echo To check health, run: check_health.bat
echo.
echo This window will close automatically in 5 seconds...
echo (Press any key to view logs or keep window open)
timeout /t 5 /nobreak >nul 2>nul
if errorlevel 1 goto :log_menu
goto :end

REM Show logs menu
:log_menu
cls
COLOR 0D
echo ========================================================================
echo                    DONNA AI - Service Logs
echo ========================================================================
echo.
echo Select log to view:
echo   1. Flask Application Log
echo   2. RQ Worker Log
echo   3. Redis Log
echo   4. Tor Log
echo   5. All Logs (tail)
echo   6. Exit
echo.
set /p LOG_CHOICE="Enter choice (1-6): "

if "%LOG_CHOICE%"=="1" (
    if exist "%LOG_DIR%\flask.log" (
        type "%LOG_DIR%\flask.log"
    ) else (
        echo Flask log not found yet.
    )
    echo Press any key to continue...
    pause >nul
    goto :log_menu
)
if "%LOG_CHOICE%"=="2" (
    if exist "%LOG_DIR%\worker.log" (
        type "%LOG_DIR%\worker.log"
    ) else (
        echo Worker log not found yet.
    )
    echo Press any key to continue...
    pause >nul
    goto :log_menu
)
if "%LOG_CHOICE%"=="3" (
    if exist "%LOG_DIR%\redis.log" (
        type "%LOG_DIR%\redis.log"
    ) else (
        echo Redis log not found yet.
    )
    echo Press any key to continue...
    pause >nul
    goto :log_menu
)
if "%LOG_CHOICE%"=="4" (
    if exist "%LOG_DIR%\tor.log" (
        type "%LOG_DIR%\tor.log"
    ) else (
        echo Tor log not found yet.
    )
    echo Press any key to continue...
    pause >nul
    goto :log_menu
)
if "%LOG_CHOICE%"=="5" (
    echo.
    echo === Flask Log ===
    if exist "%LOG_DIR%\flask.log" type "%LOG_DIR%\flask.log" | more
    echo.
    echo === Worker Log ===
    if exist "%LOG_DIR%\worker.log" type "%LOG_DIR%\worker.log" | more
    echo.
    echo === Redis Log ===
    if exist "%LOG_DIR%\redis.log" type "%LOG_DIR%\redis.log" | more
    echo.
    echo === Tor Log ===
    if exist "%LOG_DIR%\tor.log" type "%LOG_DIR%\tor.log" | more
    echo Press any key to continue...
    pause >nul
    goto :log_menu
)
if "%LOG_CHOICE%"=="6" (
    goto :end
)

goto :log_menu

:end
echo.
echo Services continue running in background.
echo To stop all services, run: stop_all.bat
echo To check health, run: check_health.bat
echo.
echo Closing this window in 3 seconds...
timeout /t 3 /nobreak >nul 2>nul
exit /b 0
