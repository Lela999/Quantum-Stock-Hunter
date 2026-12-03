@echo off
cd /d "%~dp0"
echo Quantum Stock Hunter V41 - startup diagnostics
where py >nul 2>&1
if not errorlevel 1 (
  py -3 app.py
  goto finish
)
where python >nul 2>&1
if errorlevel 1 (
  echo Python not found. Install Python 3.10 or newer.
  goto finish
)
python app.py
:finish
echo Server stopped. See messages above for details.
pause