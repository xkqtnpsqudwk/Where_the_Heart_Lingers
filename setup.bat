@echo off
title Maeum Landscape - Setup
setlocal enabledelayedexpansion

REM This .bat location = project root; ACE-Step is the sibling folder
set "PROJ=%~dp0"
set "ACESTEP=%~dp0..\ACE-Step-1.5"
set "VENV=%PROJ%venv"
set "PY=%VENV%\Scripts\python.exe"

echo ============================================
echo   Maeum Landscape - one-time setup
echo ============================================
echo.

REM ---------- 0) prerequisites ----------
echo [0/5] Checking prerequisites ...
set "MISSING="
where python >nul 2>&1 || set "MISSING=!MISSING! python"
where git    >nul 2>&1 || set "MISSING=!MISSING! git"
where uv     >nul 2>&1 || set "MISSING=!MISSING! uv"
where ollama >nul 2>&1 || set "MISSING=!MISSING! ollama"
if defined MISSING echo     [ERROR] Missing tools:!MISSING!
if defined MISSING echo     Install them from their official sites, then re-run.
if defined MISSING goto :fail
where nvidia-smi >nul 2>&1 || echo     [WARN] No NVIDIA GPU detected - may be very slow or fail.
echo     OK
echo.

REM ---------- 1) venv ----------
echo [1/5] Python virtual env venv ...
if exist "%PY%" echo     already exists - skip
if not exist "%PY%" python -m venv "%VENV%"
if not exist "%PY%" echo     [ERROR] venv creation failed
if not exist "%PY%" goto :fail
echo.

REM ---------- 2) torch (CUDA) ----------
echo [2/5] Installing PyTorch CUDA build ... may take a few minutes.
"%PY%" -c "import torch" >nul 2>&1
if not errorlevel 1 echo     already installed - skip
if errorlevel 1 "%PY%" -m pip install --disable-pip-version-check torch --index-url https://download.pytorch.org/whl/cu124
if errorlevel 1 echo     [ERROR] torch install failed
if errorlevel 1 goto :fail
echo.

REM ---------- 3) app packages ----------
echo [3/5] Installing app packages from requirements.txt ...
"%PY%" -m pip install --disable-pip-version-check -r "%PROJ%requirements.txt"
if errorlevel 1 echo     [ERROR] package install failed
if errorlevel 1 goto :fail
echo.

REM ---------- 4) ollama model ----------
echo [4/5] Ollama model exaone3.5:2.4b - fast if already present ...
ollama pull exaone3.5:2.4b
if errorlevel 1 echo     [WARN] model pull failed - check that Ollama is running.
echo.

REM ---------- 5) ACE-Step (local music) ----------
echo [5/5] Preparing ACE-Step 1.5 local music server ...
if not exist "%ACESTEP%\pyproject.toml" echo     cloning ...
if not exist "%ACESTEP%\pyproject.toml" git clone --depth 1 https://github.com/ace-step/ACE-Step-1.5.git "%ACESTEP%"
if exist "%ACESTEP%\pyproject.toml" uv --directory "%ACESTEP%" sync
if not exist "%ACESTEP%\pyproject.toml" echo     [WARN] ACE-Step setup failed - app still works without music.
echo.

echo ============================================
echo   Setup complete!  Next:  run.bat
echo ============================================
goto :end

:fail
echo.
echo [STOPPED] Setup did not finish. Check the messages above and re-run.

:end
pause
