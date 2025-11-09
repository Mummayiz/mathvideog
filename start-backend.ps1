#!/usr/bin/env pwsh
# Start backend server

Write-Host "Starting Backend Server..." -ForegroundColor Green
Set-Location "c:\Users\Lenovo\Documents\mathvideog\backend"
& "C:/Users/Lenovo/Documents/mathvideog/.venv/Scripts/uvicorn.exe" server:app --reload --port 8000
