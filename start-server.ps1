#!/usr/bin/env pwsh
# Start Math Video Generator Backend Server

Write-Host "Starting Math Video Generator Backend..." -ForegroundColor Green
Write-Host "Server will run on http://127.0.0.1:8000" -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
Write-Host ""

Set-Location "D:\MathVideoGenerator-\backend"

# Start uvicorn
python -m uvicorn server:app --host 127.0.0.1 --port 8000
