# Start All Servers Script
Write-Host "Starting AI Math Problem Solver..." -ForegroundColor Cyan

# Stop any existing processes
Write-Host "`nStopping existing processes..." -ForegroundColor Yellow
Get-Process python*,uvicorn*,node* -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 2

# Start Backend
Write-Host "`nStarting Backend Server..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\backend' ; ..\..venv\Scripts\uvicorn.exe server:app --host 127.0.0.1 --port 8000" -WindowStyle Normal

# Wait for backend to start
Start-Sleep -Seconds 5

# Start Frontend
Write-Host "Starting Frontend Server..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\frontend' ; npm start" -WindowStyle Normal

# Wait and verify
Start-Sleep -Seconds 10

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "✅ Servers Starting!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Backend:  http://localhost:8000/api/" -ForegroundColor Yellow
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Yellow
Write-Host "`nWait 10-15 seconds for frontend to compile..." -ForegroundColor Magenta
Write-Host "Then open http://localhost:3000 in your browser!" -ForegroundColor Magenta
Write-Host "========================================`n" -ForegroundColor Cyan
