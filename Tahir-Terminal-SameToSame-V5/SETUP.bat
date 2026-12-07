@echo off
REM ============================================================
REM Tahir Terminal Bot V5 - One-Click Setup (Windows)
REM Double-click karen. Ye file:
REM   1. Python check karegi
REM   2. requirements.txt ki libraries install karegi
REM   3. Desktop par shortcut banayegi
REM ============================================================
cd /d %~dp0
echo.
echo  Tahir Terminal Bot V5 - Setup shuru ho raha hai...
echo.

REM --- 1. Python check ---
set PYCMD=
where python >nul 2>nul
if %errorlevel%==0 set PYCMD=python
if not defined PYCMD (
  where py >nul 2>nul
  if %errorlevel%==0 set PYCMD=py
)
if not defined PYCMD (
  echo  [ERROR] Python nahi mila!
  echo.
  echo  Pehle Python install karen:
  echo    1. https://www.python.org/downloads/ kholen
  echo    2. "Download Python" par click karen
  echo    3. Install karte waqt "Add Python to PATH" par tick zaroor lagayen
  echo    4. Phir ye SETUP.bat dobara chalayen
  echo.
  pause
  exit /b 1
)
echo  Python mil gaya: %PYCMD%
%PYCMD% --version
echo.

REM --- 2. Libraries install ---
echo  Libraries install ho rahi hain (questionary, openpyxl, Pillow)...
%PYCMD% -m pip install --upgrade pip
%PYCMD% -m pip install -r requirements.txt
if %errorlevel% neq 0 (
  echo.
  echo  [WARNING] Kuch libraries install nahi hui.
  echo  Bot phir bhi chalega: number wala menu use hoga,
  echo  Excel ki jagah CSV banega, chart photo off rahegi.
  echo  Internet check karke SETUP.bat dobara chala sakte hain.
  echo.
) else (
  echo  Libraries install ho gayi hain.
  echo.
)

REM --- 3. Desktop shortcut ---
echo  Desktop shortcut ban raha hai...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop')+'\Tahir Terminal Bot.lnk'); $s.TargetPath='%~dp0START.bat'; $s.WorkingDirectory='%~dp0'; $s.Save()"
if %errorlevel%==0 (
  echo  Desktop par "Tahir Terminal Bot" shortcut ban gaya hai.
) else (
  echo  [WARNING] Shortcut nahi bana. START.bat is folder se double-click karen.
)
echo.
echo  ============================================================
echo   SETUP COMPLETE! Ab Desktop shortcut ya START.bat chalayen.
echo   Naya kala terminal khulega. LIVE mode. Signal estimate hai.
echo  ============================================================
echo.
pause
