@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\scripts\Start-Judge-TestBuild.ps1"
if errorlevel 1 (
  echo.
  echo Launch failed. See the diagnostic above.
  pause
  exit /b 1
)
