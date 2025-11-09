# Start Backend and Frontend Servers

Write-Host "Starting Math Video Generator Application..." -ForegroundColor Cyan

# Check if backend .env exists
if (-Not (Test-Path "backend\.env")) {
    Write-Host "WARNING: backend\.env not found. Please create it with required environment variables." -ForegroundColor Yellow
    Write-Host "See SETUP_INSTRUCTIONS.md for details." -ForegroundColor Yellow
}

# Check if frontend .env exists
if (-Not (Test-Path "frontend\.env")) {
    Write-Host "WARNING: frontend\.env not found. Please create it with required environment variables." -ForegroundColor Yellow
    Write-Host "See SETUP_INSTRUCTIONS.md for details." -ForegroundColor Yellow
}

# Start backend in a new window
Write-Host "`nStarting Backend Server..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd backend; Write-Host 'Backend Server Starting...' -ForegroundColor Green; uvicorn server:app --reload --port 8000"

# Wait a moment for backend to start
Start-Sleep -Seconds 3

# Start frontend in a new window
Write-Host "Starting Frontend Server..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd frontend; Write-Host 'Frontend Server Starting...' -ForegroundColor Green; npm start"

Write-Host "`nServers are starting..." -ForegroundColor Cyan
Write-Host "Backend: http://localhost:8000" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Cyan
Write-Host "`nPress any key to close this window (servers will keep running)..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
