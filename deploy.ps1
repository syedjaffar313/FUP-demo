# ============================================================
# FUP Demo — Deploy to Azure App Service
# Deploys code from local → Azure and opens the live site
# Usage: .\deploy.ps1
# ============================================================

param(
    [switch]$SkipOpen   # Add -SkipOpen to skip opening browser
)

$ErrorActionPreference = "Stop"

# ── Constants ──
$AppName    = "fup-demo-app"
$RG         = "FUPWEBSITEDEMO"
$SiteUrl    = "https://$AppName.azurewebsites.net"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  FUP Demo — Deploying to Azure" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# 1. Check Azure CLI login
Write-Host "`n[1/4] Checking Azure CLI login..." -ForegroundColor Yellow
$account = az account show --query "name" -o tsv 2>$null
if (-not $account) {
    Write-Host "  Not logged in. Logging in..." -ForegroundColor Red
    az login --use-device-code
    $account = az account show --query "name" -o tsv
}
Write-Host "  Logged in: $account" -ForegroundColor Green

# 2. Deploy via zip deploy (the reliable way)
Write-Host "`n[2/4] Packaging and deploying code..." -ForegroundColor Yellow

$zipPath = Join-Path $env:TEMP "fup-deploy.zip"
if (Test-Path $zipPath) { Remove-Item $zipPath -Force }

# Package backend + frontend + startup.sh (exclude junk)
$projectRoot = $PSScriptRoot
Push-Location $projectRoot

# Create zip with only the files Azure needs
$filesToInclude = @()
$filesToInclude += Get-ChildItem -Path "backend" -Recurse -File | Where-Object { $_.FullName -notmatch '__pycache__|\.pyc$|\.env$' }
$filesToInclude += Get-ChildItem -Path "frontend" -Recurse -File
$filesToInclude += Get-Item "startup.sh"

# Build a temp staging folder to zip from
$staging = Join-Path $env:TEMP "fup-staging"
if (Test-Path $staging) { Remove-Item $staging -Recurse -Force }
New-Item -ItemType Directory -Path $staging | Out-Null

foreach ($file in $filesToInclude) {
    $relativePath = $file.FullName.Substring($projectRoot.Length + 1)
    $destPath = Join-Path $staging $relativePath
    $destDir = Split-Path $destPath -Parent
    if (-not (Test-Path $destDir)) { New-Item -ItemType Directory -Path $destDir -Force | Out-Null }
    Copy-Item $file.FullName $destPath
}

# Create zip
Compress-Archive -Path "$staging\*" -DestinationPath $zipPath -Force
Remove-Item $staging -Recurse -Force
Pop-Location

$zipSize = [math]::Round((Get-Item $zipPath).Length / 1MB, 2)
Write-Host "  Package size: ${zipSize}MB" -ForegroundColor Green

# Deploy
Write-Host "  Deploying to $AppName..." -ForegroundColor Yellow
az webapp deploy --name $AppName --resource-group $RG --src-path $zipPath --type zip --only-show-errors 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "  zip deploy failed, trying az webapp up..." -ForegroundColor Yellow
    az webapp up --name $AppName --resource-group $RG --runtime "PYTHON:3.11" --only-show-errors 2>$null
}
Write-Host "  Deployed!" -ForegroundColor Green

# Clean up
Remove-Item $zipPath -Force -ErrorAction SilentlyContinue

# 3. Restart the app to pick up new code
Write-Host "`n[3/4] Restarting app..." -ForegroundColor Yellow
az webapp restart --name $AppName --resource-group $RG --only-show-errors 2>$null
Start-Sleep -Seconds 5

# 4. Verify deployment
Write-Host "`n[4/4] Verifying deployment..." -ForegroundColor Yellow
$retries = 0
$maxRetries = 12
while ($retries -lt $maxRetries) {
    try {
        $health = Invoke-RestMethod -Uri "$SiteUrl/api/health" -TimeoutSec 10
        if ($health.status -eq "ok") {
            Write-Host "  Health check: OK" -ForegroundColor Green
            break
        }
    } catch { }
    $retries++
    Write-Host "  Waiting for app to start... ($retries/$maxRetries)" -ForegroundColor Gray
    Start-Sleep -Seconds 5
}

if ($retries -ge $maxRetries) {
    Write-Host "  Warning: App did not respond to health check. It may still be starting." -ForegroundColor Red
    Write-Host "  Check logs:  az webapp log tail --name $AppName --resource-group $RG" -ForegroundColor Yellow
} else {
    # Check prompts
    try {
        $prompts = Invoke-RestMethod -Uri "$SiteUrl/api/prompts/?sort=rank&category=all" -TimeoutSec 15
        Write-Host "  Prompts loaded: $($prompts.Count)" -ForegroundColor Green
    } catch {
        Write-Host "  Warning: Prompts endpoint returned an error (Cosmos DB may need a moment)" -ForegroundColor Yellow
    }
}

# Open browser
if (-not $SkipOpen) {
    Write-Host "`nOpening $SiteUrl ..." -ForegroundColor Cyan
    Start-Process $SiteUrl
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  LIVE:   $SiteUrl" -ForegroundColor Green
Write-Host "  Admin:  $SiteUrl/admin.html" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
