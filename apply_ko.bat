@echo off
setlocal
cd /d "%~dp0"
echo [Basalt Korean Patch - apply]
python -X utf8 apply.py apply %*
if errorlevel 1 (
    echo.
    echo ERROR: patch reported a failure. See the messages above.
    pause
    exit /b 1
)
echo.
echo Done. Hard-refresh your browser (Ctrl+F5). No server restart needed.
pause
