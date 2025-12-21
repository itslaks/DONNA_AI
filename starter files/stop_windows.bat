@echo off
SETLOCAL EnableDelayedExpansion

TITLE DONNA AI - Windows Shutdown

COLOR 0C
echo ========================================================================
echo                    DONNA AI - Stopping Services
echo ========================================================================
echo.

SET REDIS_PORT=6379
SET TOR_SOCKS_PORT=9050
SET TOR_CONTROL_PORT=9051

REM ========================================================================
REM Stop Redis
REM ========================================================================
echo [1/3] Stopping Redis...
netstat -an | findstr ":%REDIS_PORT%" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":%REDIS_PORT%" ^| findstr "LISTENING"') do (
        taskkill /PID %%a /F >nul 2>&1
    )
    echo [OK] Redis stopped
) else (
    echo [INFO] Redis was not running
)
echo.

REM ========================================================================
REM Stop Tor
REM ========================================================================
echo [2/3] Stopping Tor...
netstat -an | findstr ":%TOR_SOCKS_PORT%" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":%TOR_SOCKS_PORT%" ^| findstr "LISTENING"') do (
        taskkill /PID %%a /F >nul 2>&1
    )
    echo [OK] Tor stopped
) else (
    echo [INFO] Tor was not running
)
echo.

REM ========================================================================
REM Stop RQ Worker
REM ========================================================================
echo [3/3] Stopping RQ Worker...
tasklist /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq *worker*" >nul 2>&1
if not errorlevel 1 (
    taskkill /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq *worker*" /F >nul 2>&1
    echo [OK] RQ Worker stopped
) else (
    REM Try to find worker process by checking command line
    for /f "tokens=2" %%a in ('tasklist /FI "IMAGENAME eq python.exe" /FO CSV /NH 2^>nul ^| findstr /i "worker"') do (
        taskkill /PID %%a /F >nul 2>&1
    )
    echo [INFO] RQ Worker processes stopped (if any were running)
)
echo.

echo ========================================================================
echo                    ALL SERVICES STOPPED
echo ========================================================================
echo.
echo Note: Flask application (python app.py) must be stopped manually
echo       Press Ctrl+C in the Flask terminal window
echo.
timeout /t 3 /nobreak >nul
exit /b 0

