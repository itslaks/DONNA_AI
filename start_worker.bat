@echo off
REM Start RQ worker for DONNA AI on Windows
echo Starting DONNA AI RQ Worker...
call venv\Scripts\activate.bat
python worker.py
pause

