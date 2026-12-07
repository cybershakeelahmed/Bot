@echo off
REM Tahir Terminal Bot V5 - Windows launcher
REM Double-click karen, NAYA terminal window khulega.
cd /d %~dp0
where python >nul 2>nul
if %errorlevel%==0 (
  start "Tahir Terminal Bot" cmd /k python tahir_terminal_bot.py %*
  exit /b 0
)
where py >nul 2>nul
if %errorlevel%==0 (
  start "Tahir Terminal Bot" cmd /k py tahir_terminal_bot.py %*
  exit /b 0
)
echo.
echo  [ERROR] Python nahi mila! Bot band nahi hoga, pehle ye parhen:
echo.
echo    1. https://www.python.org/downloads/ se Python install karen
echo    2. Install karte waqt "Add Python to PATH" par tick lagayen
echo    3. Phir SETUP.bat chalayen, us ke baad START.bat
echo.
pause
