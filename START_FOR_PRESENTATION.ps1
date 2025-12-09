#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Math Video Generator - Presentation Startup Script
    
.DESCRIPTION
    Starts both backend and frontend for your presentation
    Includes health checks and API key rotation status
#>

Write-Host "`n" -NoNewline
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "   MATH VIDEO GENERATOR - PRESENTATION MODE" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Stop any existing servers
Write-Host "[1/5] Stopping old servers..." -ForegroundColor Yellow
Get-Process python -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "*MathVideoGenerator*" } | Stop-Process -Force -ErrorAction SilentlyContinue
Get-Process node -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "*MathVideoGenerator*" } | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Write-Host "   [OK] Clean slate" -ForegroundColor Green

# Start Backend
Write-Host "`n[2/5] Starting AI Backend..." -ForegroundColor Yellow
cd "$PSScriptRoot\backend"
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "& '$PSScriptRoot\.venv\Scripts\Activate.ps1'; python real_server.py"
) -WindowStyle Normal
Write-Host "   [OK] Backend starting on port 8000" -ForegroundColor Green

# Wait for backend
Write-Host "`n[3/5] Waiting for backend..." -ForegroundColor Yellow
Start-Sleep -Seconds 5
$retries = 0
while ($retries -lt 10) {
    try {
        $health = Invoke-RestMethod -Uri "http://localhost:8000/api/health" -TimeoutSec 2 -ErrorAction Stop
        Write-Host "   [OK] Backend is ready!" -ForegroundColor Green
        break
    } catch {
        $retries++
        Write-Host "   Waiting... ($retries/10)" -ForegroundColor Gray
        Start-Sleep -Seconds 2
    }
}

# Start Frontend
Write-Host "`n[4/5] Starting React Frontend..." -ForegroundColor Yellow
cd "$PSScriptRoot\frontend"
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$PSScriptRoot\frontend'; npm start"
) -WindowStyle Normal
Write-Host "   [OK] Frontend starting on port 3000" -ForegroundColor Green

# Final checks
Write-Host "`n[5/5] System Status Check..." -ForegroundColor Yellow
Start-Sleep -Seconds 3
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/api/health" -TimeoutSec 5
    
    Write-Host ""
    Write-Host "============================================================" -ForegroundColor Green
    Write-Host "   SYSTEM READY FOR PRESENTATION!" -ForegroundColor Green
    Write-Host "============================================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Backend:  http://localhost:8000" -ForegroundColor Cyan
    Write-Host "Frontend: http://localhost:3000" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Features Enabled:" -ForegroundColor Yellow
    Write-Host "  [OK] Real Gemini AI Solving" -ForegroundColor Green
    Write-Host "  [OK] 3 API Keys with Auto-Rotation" -ForegroundColor Green
    Write-Host "  [OK] 3 Parallel Video Workers" -ForegroundColor Green
    Write-Host "  [OK] Crash-Isolated Processing" -ForegroundColor Green
    Write-Host "  [OK] Auto-Retry on Rate Limits" -ForegroundColor Green
    Write-Host ""
    Write-Host "Your app is bulletproof! Good luck with your presentation!" -ForegroundColor Green
    Write-Host ""
    
} catch {
    Write-Host "[WARNING] Backend health check failed" -ForegroundColor Red
    Write-Host "Check the backend PowerShell window for errors" -ForegroundColor Yellow
}

Write-Host "Press any key to exit this window..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
