@echo off
cd /d "%~dp0"
:loop
git add .
git commit -m "Hourly auto-update %date% %time%"
git push origin main
timeout /t 3600 /nobreak
goto loop
