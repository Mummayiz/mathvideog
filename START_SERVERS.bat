@echo off
echo ============================================================
echo    MATH VIDEO GENERATOR - STARTING SERVERS
echo ============================================================
echo.

:: Start Backend
echo Starting Backend Server (Real AI)...
start "Backend Server" cmd /k "cd /d %~dp0backend && ..\\.venv\\Scripts\\activate.bat && python real_server.py"

:: Wait for backend to start
timeout /t 4 /nobreak > nul

:: Start Frontend
echo Starting Frontend Server...
start "Frontend Server" cmd /k "cd /d %~dp0frontend && npm start"

echo.
echo ============================================================
echo    SERVERS STARTING...
echo ============================================================
echo.
echo Backend:  http://localhost:8000/api/
echo Frontend: http://localhost:3000
echo.
echo Both servers are starting in separate windows.
echo Please wait a few seconds for them to fully initialize.
echo.
pause
