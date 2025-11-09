#!/usr/bin/env pwsh
# Install frontend dependencies

Write-Host "Installing frontend dependencies..." -ForegroundColor Green
Set-Location "c:\Users\Lenovo\Documents\mathvideog\frontend"
npm install --legacy-peer-deps
Write-Host "Done!" -ForegroundColor Green
