@echo off
cd /d "%~dp0"
where python >nul 2>nul
if %errorlevel%==0 (
  python main.py --modo demo
) else (
  py main.py --modo demo
)
echo.
pause
