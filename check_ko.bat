@echo off
setlocal
cd /d "%~dp0"
echo [Basalt Korean Patch - check]
python -X utf8 apply.py check %*
pause
