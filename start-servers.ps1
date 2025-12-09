# Start Both Servers for Math Video Generator
Write-Host "Starting Math Video Generator Servers..." -ForegroundColor Cyan

# Kill any existing processes on these ports
Write-Host "`nCleaning up existing processes..." -ForegroundColor Yellow
Stop-Process -Name python,node -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

# Start Backend in new window
Write-Host "`nStarting Backend Server on port 8000..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\MathVideoGenerator-\backend; python -m uvicorn server:app --host 127.0.0.1 --port 8000"

# Wait for backend to initialize
Start-Sleep -Seconds 5

# Start Frontend in new window
Write-Host "Starting Frontend Server on port 3000..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\MathVideoGenerator-\frontend; npm start"

# Instructions
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "✅ Servers are starting!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Backend:  http://127.0.0.1:8000/api/" -ForegroundColor Yellow
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Yellow
Write-Host "`nWait 10-15 seconds for servers to fully start..." -ForegroundColor Magenta
Write-Host "Then open http://localhost:3000 in your browser!" -ForegroundColor Magenta
Write-Host "========================================`n" -ForegroundColor Cyan
