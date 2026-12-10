@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"

echo ============================================================
echo   Basalt Korean Patch - one click: patch + server start
echo ============================================================
echo.

echo [1/2] Applying the Korean web UI patch...
python -X utf8 "%~dp0apply.py" apply
if errorlevel 1 (
    echo.
    echo [!] The Korean patch failed - the web UI stays English.
    echo     Basalt will still start in a moment.
    echo.
)

echo [2/2] Starting Basalt...
if exist "C:\basalt\bin\basalt.exe" (
    cd /d C:\basalt
    bin\basalt.exe serve --config basalt_config.json
    echo.
    echo Basalt stopped. Press any key to close this window.
    pause >nul
) else (
    echo [!] C:\basalt\bin\basalt.exe was not found.
    echo     Install Basalt to C:\basalt, or edit this file and change
    echo     "C:\basalt" to your install path.
    echo.
    pause
)