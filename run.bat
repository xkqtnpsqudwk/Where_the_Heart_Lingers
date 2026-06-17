@echo off
title Maeum Landscape - Run
setlocal

REM This .bat location = project root; ACE-Step is the sibling folder
set "PROJ=%~dp0"
set "ACESTEP=%~dp0..\ACE-Step-1.5"

echo ============================================
echo   Maeum Landscape - local run
echo ============================================
echo.

echo [1/2] Starting ACE-Step music server in a new window, port 8001 ...
if exist "%ACESTEP%\pyproject.toml" start "ACE-Step API Server" cmd /k uv --directory "%ACESTEP%" run acestep-api --port 8001
if not exist "%ACESTEP%\pyproject.toml" echo     [WARN] ACE-Step not found at %ACESTEP% - music will be skipped.

echo     Waiting 6s for server init ...
timeout /t 6 /nobreak >nul

echo [2/2] Starting Streamlit app ... a browser tab will open shortly.
echo.
cd /d "%PROJ%"
"%PROJ%venv\Scripts\python.exe" -m streamlit run app.py

echo.
echo Streamlit stopped. Close the ACE-Step window too, or run stop.bat.
pause
