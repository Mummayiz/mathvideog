@echo off
echo ============================================================
echo MATH VIDEO GENERATOR - STARTING FOR PRESENTATION
echo ============================================================
cd /d "%~dp0backend"
echo Starting backend server...
python simple_server.py
pause
