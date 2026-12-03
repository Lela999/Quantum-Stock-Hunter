@echo off
cd /d "%~dp0"
py -3 check_links.py || python check_links.py
pause