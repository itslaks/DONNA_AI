@echo off
TITLE DONNA AI - System Check

COLOR 0F
echo ========================================================================
echo                    DONNA AI - System Requirements Check
echo ========================================================================
echo.

SET PASS=0
SET FAIL=0

REM Check Python
echo [CHECK] Python 3.8+
python --version 2>nul | findstr /R "Python 3\.[89] Python 3\.1[0-9]" >nul
if errorlevel 1 (
    echo [FAIL] Python 3.8+ not found
    SET /A FAIL+=1
) else (
    python --version
    echo [PASS]
    SET /A PASS+=1
)
echo.

REM Check pip
echo [CHECK] pip
pip --version >nul 2>&1
if errorlevel 1 (
    echo [FAIL] pip not found
    SET /A FAIL+=1
) else (
    echo [PASS] pip is available
    SET /A PASS+=1
)
echo.

REM Check Redis
echo [CHECK] Redis
netstat -an | findstr ":6379" | findstr "LISTENING" >nul 2>&1
if errorlevel 1 (
    echo [WARN] Redis not running (will be started automatically)
) else (
    echo [PASS] Redis is running
    SET /A PASS+=1
)
echo.

REM Check Tor
echo [CHECK] Tor
netstat -an | findstr ":9050" | findstr "LISTENING" >nul 2>&1
if errorlevel 1 (
    echo [WARN] Tor not running (will use embedded Tor if available)
) else (
    echo [PASS] Tor is running
    SET /A PASS+=1
)
echo.

REM Check virtual environment
echo [CHECK] Virtual Environment
if exist "venv\Scripts\activate.bat" (
    echo [PASS] Virtual environment exists
    SET /A PASS+=1
) else (
    echo [WARN] Virtual environment not found (will be created)
)
echo.

REM Check .env file
echo [CHECK] Configuration File
if exist ".env" (
    echo [PASS] .env file exists
    SET /A PASS+=1
) else (
    echo [WARN] .env file not found (will be created from template)
)
echo.

echo ========================================================================
echo                         SYSTEM CHECK SUMMARY
echo ========================================================================
echo Tests Passed: %PASS%
echo Tests Failed: %FAIL%
echo.

if %FAIL% GTR 0 (
    COLOR 0C
    echo [RESULT] Some critical checks failed!
    echo Please install missing dependencies before running DONNA AI.
) else (
    COLOR 0A
    echo [RESULT] System is ready! You can now run start_all.bat
)
echo.
pause