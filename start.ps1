# ASVS Quick Start Script (Windows PowerShell)
# Run from the asvs\ folder: .\start.ps1

$Root = $PSScriptRoot   # absolute path to the folder this script is in

Write-Host ""
Write-Host "  ASVS — Autonomous Startup Venture Studio" -ForegroundColor Cyan
Write-Host "  ==========================================" -ForegroundColor Cyan
Write-Host ""

# ── Check .env ────────────────────────────────────────────────────────────────
if (-not (Test-Path "$Root\.env")) {
    Copy-Item "$Root\.env.example" "$Root\.env"
    Write-Host "  Created .env from .env.example." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "  ACTION REQUIRED:" -ForegroundColor Red
    Write-Host "  1. Open $Root\.env" -ForegroundColor White
    Write-Host "  2. Paste your GROQ_API_KEY  (free at https://console.groq.com)" -ForegroundColor White
    Write-Host "  3. Re-run .\start.ps1" -ForegroundColor White
    Write-Host ""
    exit 1
}

# ── Install backend ───────────────────────────────────────────────────────────
Write-Host "  [1/2] Installing backend dependencies..." -ForegroundColor Green
Push-Location "$Root\backend"
pip install -r requirements.txt --quiet
Pop-Location

# ── Install frontend ──────────────────────────────────────────────────────────
Write-Host "  [2/2] Installing frontend dependencies..." -ForegroundColor Green
Push-Location "$Root\frontend"
npm install --silent
Pop-Location

# ── Launch servers ────────────────────────────────────────────────────────────
Write-Host ""
Write-Host "  Launching servers..." -ForegroundColor Green

# Backend window
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "Set-Location '$Root\backend'; Write-Host 'Backend starting...' -ForegroundColor Cyan; python -m uvicorn main:app --reload --port 8000"
) -WindowStyle Normal

# Give backend 2 seconds head-start before frontend opens
Start-Sleep -Seconds 2

# Frontend window
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "Set-Location '$Root\frontend'; Write-Host 'Frontend starting...' -ForegroundColor Cyan; npm run dev"
) -WindowStyle Normal

Write-Host ""
Write-Host "  Two windows are opening:" -ForegroundColor White
Write-Host "   Backend  → http://localhost:8000" -ForegroundColor Cyan
Write-Host "   Frontend → http://localhost:3000" -ForegroundColor Cyan
Write-Host "   API Docs → http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Wait ~10 seconds then open http://localhost:3000" -ForegroundColor Green
Write-Host ""
