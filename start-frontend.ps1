#!/usr/bin/env pwsh
# Start frontend server

Write-Host "Starting Frontend Server..." -ForegroundColor Green
Set-Location "c:\Users\Lenovo\Documents\mathvideog\frontend"
$env:BROWSER = "none"
npm start
