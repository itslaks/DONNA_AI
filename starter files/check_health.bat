@echo off
SETLOCAL EnableDelayedExpansion

TITLE DONNA AI - Health Check

COLOR 0B
echo ========================================================================
echo                    DONNA AI - Health Check
echo ========================================================================
echo.

SET PROJECT_DIR=%~dp0..
SET REDIS_PORT=6379
SET TOR_SOCKS_PORT=9050
SET FLASK_PORT=5000
SET HEALTHY=1

REM Check Redis
echo [CHECK] Redis Server (port %REDIS_PORT%)...
netstat -an | findstr ":%REDIS_PORT%" | findstr "LISTENING" >nul 2>&1
if errorlevel 1 (
    COLOR 0E
    echo     [FAIL] Redis is not running
    SET HEALTHY=0
) else (
    COLOR 0A
    echo     [OK] Redis is running
)

REM Check Tor
echo [CHECK] Tor Service (port %TOR_SOCKS_PORT%)...
netstat -an | findstr ":%TOR_SOCKS_PORT%" | findstr "LISTENING" >nul 2>&1
if errorlevel 1 (
    COLOR 0E
    echo     [WARN] Tor is not running (will use embedded if available)
) else (
    COLOR 0A
    echo     [OK] Tor is running
)

REM Check Flask
echo [CHECK] Flask Application (port %FLASK_PORT%)...
netstat -an | findstr ":%FLASK_PORT%" | findstr "LISTENING" >nul 2>&1
if errorlevel 1 (
    COLOR 0C
    echo     [FAIL] Flask is not running
    SET HEALTHY=0
) else (
    COLOR 0A
    echo     [OK] Flask is running
    REM Try to connect
    curl -s http://localhost:%FLASK_PORT%/diag/health >nul 2>&1
    if errorlevel 1 (
        COLOR 0E
        echo     [WARN] Flask is running but not responding
    ) else (
        COLOR 0A
        echo     [OK] Flask is responding
    )
)

REM Check Worker
echo [CHECK] RQ Worker...
tasklist /FI "IMAGENAME eq python.exe" | findstr /i "worker.py" >nul 2>&1
if errorlevel 1 (
    COLOR 0E
    echo     [WARN] Worker process not detected (may be running in background)
) else (
    COLOR 0A
    echo     [OK] Worker process is running
)

echo.
echo ========================================================================
if %HEALTHY%==0 (
    COLOR 0C
    echo                    SYSTEM HEALTH: UNHEALTHY
    echo.
    echo Some critical services are not running.
    echo Run start_all.bat to start all services.
) else (
    COLOR 0A
    echo                    SYSTEM HEALTH: OK
    echo.
    echo All critical services are running.
)
echo ========================================================================
echo.
pause

