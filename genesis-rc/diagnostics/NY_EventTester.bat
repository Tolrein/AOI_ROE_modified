@echo off
cd /d "%~dp0"
python -X utf8 NY_EventTester.py --scenariusze %*
pause
