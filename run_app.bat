@echo off
cd /d "%~dp0"
set DEMO_PORT=8001
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start_demo_server.ps1"
pause
