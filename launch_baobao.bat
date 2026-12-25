@echo off
rem Baobao launcher (Windows): sets itself up on first run, starts the app,
rem and opens your browser. Close this window to stop the app.
cd /d "%~dp0"

rem Already running (e.g. double-clicked twice)? Just open the browser.
netstat -ano | findstr /r /c:":8501 .*LISTENING" >nul
if not errorlevel 1 goto already_running

if exist ".venv\Scripts\activate.bat" goto activate

echo First run: setting up Baobao (needs internet, takes a few minutes)...
set "PY="
where py >nul 2>&1 && set "PY=py"
if not defined PY where python >nul 2>&1 && set "PY=python"
if not defined PY goto no_python
%PY% -m venv .venv
if errorlevel 1 goto no_python
call ".venv\Scripts\activate.bat"
python -m pip install -r requirements.txt
if errorlevel 1 goto install_failed
goto start

:activate
call ".venv\Scripts\activate.bat"

:start
rem Skip Streamlit's one-time welcome/email prompt so the app starts straight away.
if not exist "%USERPROFILE%\.streamlit\credentials.toml" (
    mkdir "%USERPROFILE%\.streamlit" 2>nul
    > "%USERPROFILE%\.streamlit\credentials.toml" echo [general]
    >> "%USERPROFILE%\.streamlit\credentials.toml" echo email = ""
)
echo Starting Baobao... Close this window to stop the app.
streamlit run streamlit_app.py --server.port 8501
echo.
echo Baobao stopped.
pause
exit /b 0

:already_running
echo Baobao is already running. Opening it in your browser...
start "" http://localhost:8501
timeout /t 2 >nul
exit /b 0

:no_python
if exist ".venv" rmdir /s /q ".venv"
echo.
echo Python 3 wasn't found on this PC.
echo Install it from https://www.python.org/downloads/
echo During setup, tick "Add python.exe to PATH". Then double-click this file again.
pause
exit /b 1

:install_failed
call deactivate 2>nul
if exist ".venv" rmdir /s /q ".venv"
echo.
echo Installing Streamlit failed. Check your internet connection and try again.
pause
exit /b 1
