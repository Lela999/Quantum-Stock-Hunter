@echo off
cd /d "%~dp0"
where py >nul 2>&1
if not errorlevel 1 (py -3 -m unittest -v > TEST_RESULTS_LOCAL.txt 2>&1) else (python -m unittest -v > TEST_RESULTS_LOCAL.txt 2>&1)
type TEST_RESULTS_LOCAL.txt
pause