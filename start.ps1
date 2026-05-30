$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
$Backend = Join-Path $Root "backend"
$Frontend = Join-Path $Root "frontend"
$VenvPython = Join-Path $Backend ".venv\Scripts\python.exe"
$VenvPip = Join-Path $Backend ".venv\Scripts\pip.exe"
$LogDir = Join-Path $Root "logs"
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

function Stop-Port($Port) {
    Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue |
        ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }
}

Write-Host "==> Medical RAG: setup + start (one shot)" -ForegroundColor Cyan

if (-not (Test-Path $VenvPython)) {
    Write-Host "==> Creating Python venv..."
    python -m venv (Join-Path $Backend ".venv")
}

Write-Host "==> Installing Python dependencies..."
& $VenvPip install -r (Join-Path $Backend "requirements.txt") -q

$EnvFile = Join-Path $Backend ".env"
if (-not (Test-Path $EnvFile)) {
    Copy-Item (Join-Path $Backend ".env.example") $EnvFile
}

Write-Host "==> Seeding knowledge base..."
Push-Location $Backend
& $VenvPython scripts\seed_sample.py
Pop-Location

if (-not (Test-Path (Join-Path $Frontend "node_modules"))) {
    Write-Host "==> Installing frontend dependencies..."
    Push-Location $Frontend
    npm install --silent
    Pop-Location
}

Stop-Port 8000
Stop-Port 5173

$apiOut = Join-Path $LogDir "api.out.log"
$apiErr = Join-Path $LogDir "api.err.log"
$uiOut = Join-Path $LogDir "ui.out.log"
$uiErr = Join-Path $LogDir "ui.err.log"

Write-Host "==> Starting API (port 8000)..."
Start-Process -FilePath $VenvPython -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000" `
    -WorkingDirectory $Backend -WindowStyle Hidden `
    -RedirectStandardOutput $apiOut -RedirectStandardError $apiErr

Write-Host "==> Starting UI (port 5173)..."
Start-Process -FilePath "cmd.exe" -ArgumentList "/c", "npm run dev" `
    -WorkingDirectory $Frontend -WindowStyle Hidden `
    -RedirectStandardOutput $uiOut -RedirectStandardError $uiErr

function Test-HttpOk($Url) {
    try {
        $code = (curl.exe -s -o NUL -w "%{http_code}" --max-time 5 $Url)
        return $code -eq "200"
    } catch { return $false }
}

Write-Host "==> Waiting for servers..."
Start-Sleep -Seconds 5
$ready = $false
for ($i = 0; $i -lt 90; $i++) {
    $apiOk = Test-HttpOk "http://127.0.0.1:8000/health"
    $uiOk = Test-HttpOk "http://localhost:5173/"
    if ($apiOk -and $uiOk) { $ready = $true; break }
    Start-Sleep -Seconds 2
}

if ($ready) {
    Write-Host ""
    Write-Host "READY" -ForegroundColor Green
    Write-Host "  App:  http://localhost:5173"
    Write-Host "  API:  http://127.0.0.1:8000/docs"
    Write-Host "  Logs: $LogDir"
    Write-Host ""
    exit 0
}

Write-Host "Servers started but health check timed out. Check logs in $LogDir" -ForegroundColor Yellow
exit 1
