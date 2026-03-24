@echo off
:: 한글 깨짐 방지
chcp 65001 >nul

title 트레이딩뷰 지표 OCR 봇
color 0A

:: 현재 폴더로 경로 이동
cd /d "%~dp0"

echo [알림] 파이참 가상환경(.venv)으로 봇을 실행합니다...
echo 현재 폴더: %CD%
echo =======================================================
echo.

:: 핵심 수정 부분: 파이참이 만든 .venv 안의 파이썬을 강제로 실행합니다.
".venv\Scripts\python.exe" trading_ocr.py

echo.
echo =======================================================
echo [종료됨] 스크립트가 끝났거나 에러가 발생했습니다.
pause