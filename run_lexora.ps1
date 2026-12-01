Set-Location $PSScriptRoot

Write-Host "===================================================" -ForegroundColor Cyan
Write-Host "  Starting LEXORA Legal Intelligence Platform...  " -ForegroundColor Green
Write-Host "===================================================" -ForegroundColor Cyan

# Auto-setup Python venv if missing
if (-not (Test-Path ".\venv\Scripts\python.exe")) {
    Write-Host "`n[Setup] Creating Python virtual environment..." -ForegroundColor Yellow
    if (Get-Command py -ErrorAction SilentlyContinue) {
        py -3.12 -m venv venv
    } else {
        python -m venv venv
    }
    if (-not (Test-Path ".\venv\Scripts\python.exe")) {
        Write-Host "[Error] Python 3.12+ is required. Install Python and retry." -ForegroundColor Red
        exit 1
    }
    Write-Host "[Setup] Installing backend dependencies..." -ForegroundColor Yellow
    .\venv\Scripts\python.exe -m pip install -r backend\requirements.txt
}

# Auto-setup frontend dependencies if missing
if (-not (Test-Path ".\frontend\node_modules")) {
    Write-Host "`n[Setup] Installing frontend dependencies..." -ForegroundColor Yellow
    Push-Location ".\frontend"
    npm install
    Pop-Location
}

$env:PYTHONPATH = "backend"

# Initialize / upgrade SQLite database and seed Demo Account
Write-Host "`n[Setup] Initializing database and Demo Account..." -ForegroundColor Yellow
.\venv\Scripts\python.exe -m app.core.init_db

# Start Backend
Write-Host "`n1. Launching Backend API on http://127.0.0.1:8000 ..." -ForegroundColor Yellow
$backendProc = Start-Process -FilePath ".\venv\Scripts\uvicorn.exe" -WorkingDirectory $PSScriptRoot -ArgumentList "app.main:app", "--host", "127.0.0.1", "--port", "8000", "--reload" -PassThru

Start-Sleep -Seconds 3

# Start Frontend
Write-Host "2. Launching Frontend Web App on http://localhost:3000 ..." -ForegroundColor Yellow
$frontendProc = Start-Process -FilePath "cmd.exe" -WorkingDirectory (Join-Path $PSScriptRoot "frontend") -ArgumentList "/k", "npm run dev" -PassThru

Start-Sleep -Seconds 3
Start-Process "http://localhost:3000"

Write-Host "`nLEXORA successfully started!" -ForegroundColor Green
Write-Host "  Frontend:     http://localhost:3000" -ForegroundColor Cyan
Write-Host "  Backend Docs: http://127.0.0.1:8000/docs" -ForegroundColor Cyan
Write-Host "`nPress any key to stop both services..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

if ($backendProc -and -not $backendProc.HasExited) {
    taskkill /PID $backendProc.Id /T /F 2>$null | Out-Null
}
if ($frontendProc -and -not $frontendProc.HasExited) {
    taskkill /PID $frontendProc.Id /T /F 2>$null | Out-Null
}
Write-Host "Services stopped cleanly." -ForegroundColor Red
