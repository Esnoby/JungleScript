@echo off
rem JungleScript IDE - one-step setup and launcher (Windows)
rem usage:  setup_windows.bat [port]      (default port: 8000)

setlocal
chcp 65001 >nul
set PYTHONUTF8=1

rem Always work from the folder that contains this script
cd /d "%~dp0"
set "ROOT=%CD%"
set "PORT=%~1"
if "%PORT%"=="" set "PORT=8000"
set "HOST=127.0.0.1"

echo === JungleScript IDE setup ===

rem 1. Find a suitable Python (3.12+ is required by Django 6.x)
set "PY="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)" >nul 2>&1
if not errorlevel 1 set "PY=py -3"
if not defined PY (
  python -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)" >nul 2>&1
  if not errorlevel 1 set "PY=python"
)
if not defined PY (
  echo ERROR: Python 3.12 or newer was not found.
  echo Install it from https://www.python.org/downloads/ and tick "Add python.exe to PATH".
  pause
  exit /b 1
)
for /f "delims=" %%v in ('%PY% --version') do echo Using %%v

rem 2. Create the virtual environment (only if it does not exist yet)
if not exist "venv\Scripts\python.exe" (
  echo Creating virtual environment in .\venv ...
  if exist venv rmdir /s /q venv
  %PY% -m venv venv
  if errorlevel 1 (
    echo ERROR: could not create the virtual environment.
    pause
    exit /b 1
  )
) else (
  echo Virtual environment already exists, reusing it.
)

set "VENV_PY=%ROOT%\venv\Scripts\python.exe"

rem 3. Install requirements
echo Installing requirements ...
"%VENV_PY%" -m pip install --upgrade pip >nul 2>&1
"%VENV_PY%" -m pip install -r requirements.txt
if errorlevel 1 (
  echo ERROR: installing requirements failed. Check your internet connection.
  pause
  exit /b 1
)

rem 4. Prepare the Django project
cd JungleScriptsGUI
"%VENV_PY%" manage.py migrate --noinput >nul
"%VENV_PY%" manage.py check
if errorlevel 1 (
  pause
  exit /b 1
)

rem 5. Start the server (and open the browser)
echo.
echo ------------------------------------------------------------
echo  IDE is starting. Open this address in your browser:
echo    http://%HOST%:%PORT%/
echo  Press Ctrl+C in this window to stop the server.
echo ------------------------------------------------------------
echo.

start "" /b cmd /c "timeout /t 3 >nul & start http://%HOST%:%PORT%/"
"%VENV_PY%" manage.py runserver %HOST%:%PORT%

endlocal
