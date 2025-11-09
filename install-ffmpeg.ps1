# FFmpeg Installation Script for Windows
Write-Host "FFmpeg Installation for Math Video Generator" -ForegroundColor Cyan
Write-Host "=============================================" -ForegroundColor Cyan

# Check if FFmpeg is already installed
$ffmpegPath = Get-Command ffmpeg -ErrorAction SilentlyContinue
if ($ffmpegPath) {
    Write-Host "`n✅ FFmpeg is already installed at: $($ffmpegPath.Source)" -ForegroundColor Green
    ffmpeg -version | Select-String "ffmpeg version" | Write-Host -ForegroundColor Yellow
    exit 0
}

Write-Host "`n❌ FFmpeg not found. Installing...`n" -ForegroundColor Yellow

# Check if Chocolatey is installed
$chocoPath = Get-Command choco -ErrorAction SilentlyContinue
if ($chocoPath) {
    Write-Host "Using Chocolatey to install FFmpeg..." -ForegroundColor Green
    choco install ffmpeg -y
    Write-Host "`n✅ FFmpeg installed successfully!" -ForegroundColor Green
    Write-Host "Please restart your PowerShell terminal for changes to take effect." -ForegroundColor Yellow
} else {
    Write-Host "Chocolatey not found. Installing manually..." -ForegroundColor Yellow
    Write-Host "`nPlease follow these steps to install FFmpeg:" -ForegroundColor Cyan
    Write-Host "=============================================" -ForegroundColor Cyan
    Write-Host "1. Download FFmpeg from: https://www.gyan.dev/ffmpeg/builds/" -ForegroundColor White
    Write-Host "2. Download the 'ffmpeg-release-essentials.zip' file" -ForegroundColor White
    Write-Host "3. Extract to: C:\ffmpeg" -ForegroundColor White
    Write-Host "4. Add C:\ffmpeg\bin to your PATH environment variable" -ForegroundColor White
    Write-Host "5. Restart PowerShell" -ForegroundColor White
    Write-Host "`nOr install Chocolatey first:" -ForegroundColor Yellow
    Write-Host "Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))" -ForegroundColor Gray
    Write-Host "`nThen run this script again." -ForegroundColor Yellow
}
