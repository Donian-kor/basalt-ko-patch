@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
python -X utf8 ko_log.py --lines %*
if errorlevel 1 (
    echo.
    echo [!] Python failed. Try: C:\basalt\.venv\Scripts\python.exe -X utf8 ko_log.py --lines %*
    pause
    exit /b 1
)
pause