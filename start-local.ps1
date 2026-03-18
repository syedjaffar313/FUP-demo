# ============================================================
# FUP Demo — One-Click Local Dev Startup
# Pulls config from Azure, writes .env, starts backend + opens site
# Usage: .\start-local.ps1
# ============================================================

$ErrorActionPreference = "Continue"

$AppName    = "fup-demo-app"
$RG         = "FUPWEBSITEDEMO"
$BackendDir = Join-Path $PSScriptRoot "backend"
$EnvFile    = Join-Path $BackendDir ".env"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  FUP Demo — Local Development Startup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# ──────────────────────────────────────────────
# 1. Check Azure CLI login
# ──────────────────────────────────────────────
Write-Host "`n[1/5] Checking Azure CLI login..." -ForegroundColor Yellow
$account = az account show --query "name" -o tsv 2>$null
if (-not $account) {
    Write-Host "  Not logged in. Running az login..." -ForegroundColor Red
    az login --use-device-code
    $account = az account show --query "name" -o tsv 2>$null
}
if ($account) {
    Write-Host "  Logged in: $account" -ForegroundColor Green
} else {
    Write-Host "  ERROR: Could not log in to Azure CLI." -ForegroundColor Red
    exit 1
}

# ──────────────────────────────────────────────
# 2. Pull config from Azure and write .env
#    This ensures local dev always has the right
#    credentials without manual copy-paste.
# ──────────────────────────────────────────────
Write-Host "`n[2/5] Syncing config from Azure App Service..." -ForegroundColor Yellow

$settings = az webapp config appsettings list --name $AppName --resource-group $RG -o json 2>$null | ConvertFrom-Json
if (-not $settings) {
    Write-Host "  ERROR: Could not fetch app settings. Check your Azure permissions." -ForegroundColor Red
    exit 1
}

# Build .env content from Azure app settings
$envLines = @(
    "# Auto-generated from Azure App Service settings",
    "# Last synced: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')",
    "# Do NOT commit this file (it contains secrets)",
    ""
)
foreach ($s in $settings) {
    # Skip Azure-internal settings
    if ($s.name -match "^(SCM_|WEBSITE|DOCKER_)") { continue }
    $envLines += "$($s.name)=$($s.value)"
}
# Override APP_ENV for local dev (enables /api/docs and uses AzureCliCredential)
$envLines += ""
$envLines += "# Local dev overrides"
$envLines += "APP_ENV=development"
$envLines += "CORS_ORIGINS=http://localhost:8000,http://localhost:3000,http://127.0.0.1:8000"

$envContent = $envLines -join "`n"
Set-Content -Path $EnvFile -Value $envContent -Encoding UTF8
Write-Host "  .env written with $($settings.Count) settings" -ForegroundColor Green
Write-Host "  APP_ENV overridden to 'development' (uses AzureCliCredential)" -ForegroundColor Gray

# ──────────────────────────────────────────────
# 3. Install Python dependencies
# ──────────────────────────────────────────────
Write-Host "`n[3/5] Checking Python dependencies..." -ForegroundColor Yellow
Push-Location $BackendDir
$installed = pip show fastapi 2>$null
if (-not $installed) {
    Write-Host "  Installing requirements..."
    pip install -r requirements.txt --quiet
} else {
    Write-Host "  Dependencies already installed" -ForegroundColor Green
}
Pop-Location

# ──────────────────────────────────────────────
# 4. Start the backend server
# ──────────────────────────────────────────────
Write-Host "`n[4/5] Starting backend server..." -ForegroundColor Yellow

# Kill any existing server on port 8000
$portUsers = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
foreach ($pid in $portUsers) {
    if ($pid -gt 0) {
        Write-Host "  Stopping existing process on port 8000 (PID $pid)..." -ForegroundColor Yellow
        Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
        Start-Sleep -Seconds 1
    }
}

Start-Process -FilePath "python" -ArgumentList "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000", "--reload" -WorkingDirectory $BackendDir -WindowStyle Normal
Write-Host "  Server starting on http://localhost:8000" -ForegroundColor Green

# ──────────────────────────────────────────────
# 5. Verify server is running and open browser
# ──────────────────────────────────────────────
Write-Host "`n[5/5] Verifying server..." -ForegroundColor Yellow
$retries = 0
$maxRetries = 15
while ($retries -lt $maxRetries) {
    try {
        $health = Invoke-RestMethod -Uri "http://localhost:8000/api/health" -TimeoutSec 5
        if ($health.status -eq "ok") {
            Write-Host "  Server is healthy!" -ForegroundColor Green
            break
        }
    } catch { }
    $retries++
    Write-Host "  Waiting for server... ($retries/$maxRetries)" -ForegroundColor Gray
    Start-Sleep -Seconds 3
}

if ($retries -ge $maxRetries) {
    Write-Host "  Server did not start. Check the uvicorn terminal window for errors." -ForegroundColor Red
    Write-Host "  Common fixes:" -ForegroundColor Yellow
    Write-Host "    - Run: az login   (token may have expired)" -ForegroundColor Yellow
    Write-Host "    - Check backend\.env has correct COSMOS_ENDPOINT" -ForegroundColor Yellow
    exit 1
}

# Test DB connection
try {
    $prompts = Invoke-RestMethod -Uri "http://localhost:8000/api/prompts/?sort=rank&category=all" -TimeoutSec 15
    Write-Host "  Database connected: $($prompts.Count) prompts loaded" -ForegroundColor Green
} catch {
    Write-Host "  Warning: Prompts not loading. Cosmos DB may be unreachable from your network." -ForegroundColor Yellow
    Write-Host "  The site will still start — prompts just won't load from DB." -ForegroundColor Yellow
}

# Open browser
Write-Host "`nOpening http://localhost:8000 in browser..." -ForegroundColor Cyan
Start-Process "http://localhost:8000"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  FUP Demo LOCAL at http://localhost:8000" -ForegroundColor Green
Write-Host "  API docs:  http://localhost:8000/api/docs" -ForegroundColor Green
Write-Host "  Admin:     http://localhost:8000/admin.html" -ForegroundColor Green
Write-Host "  Azure:     https://$AppName.azurewebsites.net" -ForegroundColor Gray
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
