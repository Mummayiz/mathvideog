@echo off
echo ========================================
echo Starting Math Video Generator Backend
echo ========================================
cd /d "%~dp0backend"
python run_server.py
pause
