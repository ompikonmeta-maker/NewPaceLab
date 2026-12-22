@echo off
rem Klik dua kali setelah mengubah file Excel: dashboard dibuat ulang dari data yang sudah ada (tanpa internet, tanpa key).
cd /d "%~dp0"
set PY=python
where python >nul 2>nul || set PY=py
if exist "%~dp0python\python.exe" set PY="%~dp0python\python.exe"
%PY% pacelab.py build
set ERR=%ERRORLEVEL%
if %ERR%==0 if exist dist\dashboard.html start "" dist\dashboard.html
if not %ERR%==0 pause
exit /b %ERR%
