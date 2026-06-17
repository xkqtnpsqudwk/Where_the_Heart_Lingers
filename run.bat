@echo off
chcp 65001 >nul
title 마음이 머무는 풍경 - 실행기
setlocal

REM 이 .bat 파일이 있는 폴더 = 프로젝트 루트
set "PROJ=%~dp0"
REM ACE-Step는 프로젝트 옆 폴더 (D:\EPITECH\ACE-Step-1.5)
set "ACESTEP=%~dp0..\ACE-Step-1.5"

echo ============================================
echo   마음이 머무는 풍경 - 로컬 실행
echo ============================================
echo.

echo [1/2] ACE-Step 음악 서버 시작 - 새 창, 포트 8001 ...
if exist "%ACESTEP%\pyproject.toml" (
  start "ACE-Step API Server" cmd /k uv --directory "%ACESTEP%" run acestep-api --port 8001
) else (
  echo     [경고] ACE-Step 폴더가 없습니다: %ACESTEP%
  echo            음악 생성은 건너뜁니다. README의 ACE-Step 설치 안내 참고.
)

echo     서버 준비 대기 6초 ...
timeout /t 6 /nobreak >nul

echo [2/2] Streamlit 앱 시작 ... 잠시 후 브라우저가 열립니다.
echo.
cd /d "%PROJ%"
"%PROJ%venv\Scripts\python.exe" -m streamlit run app.py

echo.
echo Streamlit이 종료되었습니다. ACE-Step 서버 창은 따로 닫거나 stop.bat 을 실행하세요.
pause
