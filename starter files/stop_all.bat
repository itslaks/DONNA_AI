@echo off
SETLOCAL EnableDelayedExpansion

TITLE DONNA AI - Complete Shutdown

COLOR 0C
echo ========================================================================
echo                    DONNA AI - System Shutdown
echo ========================================================================
echo.

echo Stopping all DONNA AI services...
echo.

REM Get project directory
SET SCRIPT_DIR=%~dp0
SET PROJECT_DIR=%SCRIPT_DIR%..
SET LOG_DIR=%PROJECT_DIR%\logs

REM Stop Python processes (Flask and Worker)
echo [1/4] Stopping Python processes (Flask and Worker)...
taskkill /F /FI "WINDOWTITLE eq DONNA AI - Flask App*" >nul 2>&1
taskkill /F /FI "WINDOWTITLE eq DONNA AI - Worker*" >nul 2>&1
taskkill /F /FI "WINDOWTITLE eq DONNA AI*" >nul 2>&1

REM Stop Python processes running app.py or worker.py
for /f "tokens=2" %%a in ('tasklist /FI "IMAGENAME eq python.exe" /FO LIST ^| findstr "PID"') do (
    wmic process where "ProcessId=%%a" get CommandLine 2>nul | findstr /i "app.py worker.py" >nul
    if not errorlevel 1 (
        taskkill /F /PID %%a >nul 2>&1
    )
)
timeout /t 1 /nobreak >nul

REM Stop Redis (only if started by our scripts)
echo [2/4] Stopping Redis server...
taskkill /F /FI "WINDOWTITLE eq Redis Server*" >nul 2>&1
for /f "tokens=2" %%a in ('tasklist /FI "IMAGENAME eq redis-server.exe" /FO LIST 2^>nul ^| findstr "PID"') do (
    taskkill /F /PID %%a >nul 2>&1
)
timeout /t 1 /nobreak >nul

REM Stop Tor (only if started by our scripts)
echo [3/4] Stopping Tor service...
taskkill /F /FI "WINDOWTITLE eq Tor Service*" >nul 2>&1
for /f "tokens=2" %%a in ('tasklist /FI "IMAGENAME eq tor.exe" /FO LIST 2^>nul ^| findstr "PID"') do (
    REM Check if it's our Tor instance by checking command line
    wmic process where "ProcessId=%%a" get CommandLine 2>nul | findstr /i "donna_torrc" >nul
    if not errorlevel 1 (
        taskkill /F /PID %%a >nul 2>&1
    )
)
timeout /t 1 /nobreak >nul

REM Cleanup temporary Tor files
echo [4/4] Cleaning up temporary files...
if exist "%TEMP%\donna_torrc*.tmp" del "%TEMP%\donna_torrc*.tmp" >nul 2>&1
if exist "%TEMP%\donna_tor_data" (
    rd /s /q "%TEMP%\donna_tor_data" >nul 2>&1
)

echo.
echo ========================================================================
echo                    ALL SERVICES STOPPED
echo ========================================================================
echo.
echo Services stopped:
echo   - Flask Application: Stopped
echo   - RQ Worker: Stopped
echo   - Redis Server: Stopped (if started by DONNA AI)
echo   - Tor Service: Stopped (if started by DONNA AI)
echo.
echo Note: If you started Redis or Tor manually, they may still be running.
echo.
pause