@echo off
chcp 65001 >nul
title 마음이 머무는 풍경 - 종료기
echo 로컬 서버 종료 + GPU 메모리 정리 중 ...

REM 포트 8001 (ACE-Step) 점유 프로세스 종료
for /f "tokens=5" %%p in ('netstat -ano ^| findstr ":8001" ^| findstr "LISTENING"') do taskkill /F /PID %%p >nul 2>&1
REM 포트 8501 (Streamlit) 점유 프로세스 종료
for /f "tokens=5" %%p in ('netstat -ano ^| findstr ":8501" ^| findstr "LISTENING"') do taskkill /F /PID %%p >nul 2>&1
REM ACE-Step 서버 창 종료 (있으면)
taskkill /F /FI "WINDOWTITLE eq ACE-Step API Server*" >nul 2>&1
REM Ollama 로드 모델 언로드 (VRAM 반환)
ollama stop exaone3.5:2.4b >nul 2>&1

echo 완료. ACE-Step / Streamlit 종료, Ollama 모델 언로드됨.
pause
