@echo off
setlocal
cd /d "%~dp0"
echo [Basalt Korean Patch - restore]
python -X utf8 apply.py restore %*
pause
