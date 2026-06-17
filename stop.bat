@echo off
title Maeum Landscape - Stop
echo Stopping local servers and freeing GPU memory ...

REM Kill process listening on port 8001 (ACE-Step)
for /f "tokens=5" %%p in ('netstat -ano ^| findstr ":8001" ^| findstr "LISTENING"') do taskkill /F /PID %%p >nul 2>&1
REM Kill process listening on port 8501 (Streamlit)
for /f "tokens=5" %%p in ('netstat -ano ^| findstr ":8501" ^| findstr "LISTENING"') do taskkill /F /PID %%p >nul 2>&1
REM Close the ACE-Step server window if present
taskkill /F /FI "WINDOWTITLE eq ACE-Step API Server*" >nul 2>&1
REM Unload Ollama model from VRAM
ollama stop exaone3.5:2.4b >nul 2>&1

echo Done. ACE-Step / Streamlit stopped, Ollama model unloaded.
pause
