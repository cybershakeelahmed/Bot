@echo off
REM ============================================================
REM Tahir Terminal Bot V5 - EXE Builder (Windows PC par chalayen)
REM Ye file PyInstaller se ek single .exe banati hai.
REM NOTE: EXE sirf Windows PC par banta hai. Pehle SETUP.bat chalayen.
REM ============================================================
cd /d %~dp0
echo.
echo  Tahir Terminal Bot V5 - EXE ban raha hai...
echo.

set PYCMD=
where python >nul 2>nul
if %errorlevel%==0 set PYCMD=python
if not defined PYCMD (
  where py >nul 2>nul
  if %errorlevel%==0 set PYCMD=py
)
if not defined PYCMD (
  echo  [ERROR] Python nahi mila! Pehle SETUP.bat chalayen.
  pause
  exit /b 1
)

echo  PyInstaller check ho raha hai...
%PYCMD% -m pip show pyinstaller >nul 2>nul
if %errorlevel% neq 0 (
  echo  PyInstaller install ho raha hai...
  %PYCMD% -m pip install pyinstaller
)

echo  EXE build ho raha hai (kuch minute lag sakte hain)...
%PYCMD% -m PyInstaller --onefile --name TahirTerminalBot --add-data "assets.txt;." --add-data "data;data" tahir_terminal_bot.py
if %errorlevel% neq 0 (
  echo.
  echo  [ERROR] EXE nahi bana. Upar wala error dekhen.
  echo  Bot START.bat se bhi chalta hai, EXE zaroori nahi hai.
  pause
  exit /b 1
)

echo.
echo  ============================================================
echo   EXE ban gaya: dist\TahirTerminalBot.exe
echo   NOTE: data\, chart\, signals\ folders EXE ke saath
echo   wale folder mein rakhen, bot wahin files parhta/likhta hai.
echo  ============================================================
echo.
pause
