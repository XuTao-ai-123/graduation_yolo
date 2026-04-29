@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo [frontend] Python not found in PATH.
  pause
  exit /b 1
)

python .\serve_local.py --open
endlocal
