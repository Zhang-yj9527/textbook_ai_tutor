param(
    [switch]$Build,
    [switch]$Foreground
)

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

if (!(Test-Path ".env")) {
    Write-Host "[ERROR] .env not found. Copy .env.example to .env first." -ForegroundColor Red
    exit 1
}

if ($Build) {
    Write-Host "[INFO] Building image..." -ForegroundColor Cyan
    docker compose build
}

Write-Host "[INFO] Starting service..." -ForegroundColor Cyan
if ($Foreground) {
    docker compose up
} else {
    docker compose up -d
}

Write-Host "[INFO] Checking health endpoint..." -ForegroundColor Cyan
$healthUrl = "http://127.0.0.1:8000/api/v1/health"
$ok = $false
for ($i = 1; $i -le 20; $i++) {
    try {
        $resp = Invoke-RestMethod -Uri $healthUrl -Method Get -TimeoutSec 5
        if ($resp.status -eq "ok") {
            $ok = $true
            break
        }
    } catch {
    }
    Start-Sleep -Seconds 2
}

if ($ok) {
    Write-Host "[OK] Service is healthy." -ForegroundColor Green
    Write-Host "Demo: http://127.0.0.1:8000/demo"
    Write-Host "Docs: http://127.0.0.1:8000/docs"
} else {
    Write-Host "[ERROR] Health check failed. Inspect logs with: docker compose logs -f" -ForegroundColor Red
    exit 1
}
