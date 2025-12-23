@echo off
SETLOCAL EnableDelayedExpansion

TITLE DONNA AI - Windows Startup

COLOR 0D
echo ========================================================================
echo                    DONNA AI - OSINT Platform
echo                      Windows Auto-Startup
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

REM Create necessary directories
if not exist "%LOG_DIR%" mkdir "%LOG_DIR%"
if not exist "%REDIS_DIR%" mkdir "%REDIS_DIR%"

echo [AUTO-START] Starting DONNA AI background services...
echo.

REM ========================================================================
REM STEP 1: Activate Virtual Environment
REM ========================================================================
echo [1/5] Activating virtual environment...
if exist "%VENV_DIR%\Scripts\activate.bat" (
    call "%VENV_DIR%\Scripts\activate.bat"
    echo [OK] Virtual environment activated
) else (
    echo [INFO] Using system Python (no virtual environment)
)
echo.

REM ========================================================================
REM STEP 2: Start Redis Server
REM ========================================================================
echo [2/5] Starting Redis server...
netstat -an | findstr ":%REDIS_PORT%" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo [OK] Redis is already running on port %REDIS_PORT%
) else (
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
        echo [STARTING] Redis server...
        start /B "" "%REDIS_EXE%" --port %REDIS_PORT% --dir "%LOG_DIR%" > "%LOG_DIR%\redis.log" 2>&1
        timeout /t 3 /nobreak >nul
        
        netstat -an | findstr ":%REDIS_PORT%" | findstr "LISTENING" >nul 2>&1
        if not errorlevel 1 (
            echo [OK] Redis server started successfully
        ) else (
            echo [WARN] Redis may not have started properly
        )
    ) else (
        echo [WARN] Redis not found - background jobs may be limited
    )
)
echo.

REM ========================================================================
REM STEP 3: Start Tor Service
REM ========================================================================
echo [3/5] Starting Tor service...
netstat -an | findstr ":%TOR_SOCKS_PORT%" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo [OK] Tor is already running on port %TOR_SOCKS_PORT%
) else (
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
    
    echo [WARN] Tor not found - will use embedded Tor if available
    goto :tor_done
    
    :tor_found
    echo [STARTING] Tor service...
    SET TOR_CONFIG=%TEMP%\donna_torrc_%RANDOM%.tmp
    echo SocksPort %TOR_SOCKS_PORT% > "%TOR_CONFIG%"
    echo ControlPort %TOR_CONTROL_PORT% >> "%TOR_CONFIG%"
    echo DataDirectory %TEMP%\donna_tor_data >> "%TOR_CONFIG%"
    echo Log notice file "%LOG_DIR%\tor.log" >> "%TOR_CONFIG%"
    
    start /B "" "%TOR_EXE%" -f "%TOR_CONFIG%" > "%LOG_DIR%\tor_startup.log" 2>&1
    
    SET TOR_WAIT=0
    :tor_wait_loop
    timeout /t 2 /nobreak >nul
    SET /A TOR_WAIT+=2
    
    netstat -an | findstr ":%TOR_SOCKS_PORT%" | findstr "LISTENING" >nul 2>&1
    if not errorlevel 1 (
        echo [OK] Tor started successfully
        goto :tor_done
    )
    
    if %TOR_WAIT% LSS 30 (
        goto :tor_wait_loop
    )
    
    echo [WARN] Tor took too long to start - will use embedded Tor if needed
    
    :tor_done
)
echo.

REM ========================================================================
REM STEP 4: Initialize Database
REM ========================================================================
echo [4/5] Initializing database...
python "%PROJECT_DIR%\python_files\init_db.py" 2>nul
if errorlevel 1 (
    echo [WARN] Database initialization had issues - check if database exists
) else (
    echo [OK] Database initialized successfully
)
echo.

REM ========================================================================
REM STEP 5: Start RQ Worker
REM ========================================================================
echo [5/5] Starting RQ Worker...
SET WORKER_PY=%PROJECT_DIR%\python_files\worker.py
if exist "%WORKER_PY%" (
    SET WORKER_BAT=%TEMP%\donna_worker_%RANDOM%.bat
    (
        echo @echo off
        echo cd /d "%PROJECT_DIR%"
        echo if exist "%VENV_DIR%\Scripts\activate.bat" call "%VENV_DIR%\Scripts\activate.bat"
        echo python "%WORKER_PY%" ^> "%LOG_DIR%\worker.log" 2^>^&1
    ) > "%WORKER_BAT%"
    
    start /B "" cmd.exe /c "%WORKER_BAT%"
    timeout /t 3 /nobreak >nul
    
    tasklist /FI "IMAGENAME eq python.exe" | findstr /i "python.exe" >nul 2>&1
    if not errorlevel 1 (
        echo [OK] RQ Worker started in background
    ) else (
        echo [WARN] Worker may not have started - check %LOG_DIR%\worker.log
    )
) else (
    echo [WARN] worker.py not found - background jobs may be limited
)
echo.

REM ========================================================================
REM FINAL STATUS
REM ========================================================================
echo ========================================================================
echo                    BACKGROUND SERVICES STARTED
echo ========================================================================
echo.
echo Services Status:
netstat -an | findstr ":%REDIS_PORT%" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo   [OK] Redis: Running on port %REDIS_PORT%
) else (
    echo   [WARN] Redis: Not detected
)
netstat -an | findstr ":%TOR_SOCKS_PORT%" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo   [OK] Tor: Running on port %TOR_SOCKS_PORT%
) else (
    echo   [INFO] Tor: Will use embedded Tor if needed
)
tasklist /FI "IMAGENAME eq python.exe" | findstr /i "python.exe" >nul 2>&1
if not errorlevel 1 (
    echo   [OK] RQ Worker: Running in background
) else (
    echo   [WARN] RQ Worker: Not detected
)
echo.
echo ========================================================================
echo                    NEXT STEP: START FLASK MANUALLY
echo ========================================================================
echo.
echo All background services are running.
echo.
echo To start Flask application, run:
echo   python app.py
echo.
echo Or if using virtual environment:
echo   call venv\Scripts\activate.bat ^&^& python app.py
echo.
echo Once Flask is running, access at: http://localhost:5000
echo.
echo To stop all services, run: stop_windows.bat
echo.
echo Logs available in: %LOG_DIR%
echo.
echo This window will close in 5 seconds...
timeout /t 5 /nobreak >nul 2>nul
exit /b 0

