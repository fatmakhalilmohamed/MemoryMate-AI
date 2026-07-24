$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path ".\ngrok.exe")) {
    Write-Host "ngrok.exe was not found inside the project folder." -ForegroundColor Red
    exit 1
}

Write-Host "Starting ngrok for SafeGuide AI Lite on port 8501..." -ForegroundColor Green
& ".\ngrok.exe" http 8501