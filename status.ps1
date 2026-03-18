# ============================================================
# FUP Demo — Status Check
# Shows you everything: Azure URL, health, prompts, config
# Usage: .\status.ps1
# ============================================================

$ErrorActionPreference = "Continue"

$AppName = "fup-demo-app"
$RG      = "FUPWEBSITEDEMO"
$SiteUrl = "https://$AppName.azurewebsites.net"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  FUP Demo — Status Report" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# ── Azure Login ──
Write-Host "`n[Azure Account]" -ForegroundColor Yellow
$account = az account show --query "{name:name, id:id}" -o json 2>$null | ConvertFrom-Json
if ($account) {
    Write-Host "  Subscription: $($account.name)" -ForegroundColor Green
} else {
    Write-Host "  NOT LOGGED IN  — run: az login" -ForegroundColor Red
}

# ── App Service ──
Write-Host "`n[App Service]" -ForegroundColor Yellow
$app = az webapp show --name $AppName --resource-group $RG --query "{url:defaultHostName, state:state}" -o json 2>$null | ConvertFrom-Json
if ($app) {
    Write-Host "  URL:   https://$($app.url)" -ForegroundColor Green
    Write-Host "  State: $($app.state)" -ForegroundColor $(if ($app.state -eq "Running") { "Green" } else { "Red" })
} else {
    Write-Host "  App Service not found!" -ForegroundColor Red
}

# ── Health Check ──
Write-Host "`n[Health Check]" -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "$SiteUrl/api/health" -TimeoutSec 10
    Write-Host "  Status: $($health.status)" -ForegroundColor Green
} catch {
    Write-Host "  FAILED: $($_.Exception.Message)" -ForegroundColor Red
}

# ── Prompts ──
Write-Host "`n[Prompts / Cosmos DB]" -ForegroundColor Yellow
try {
    $prompts = Invoke-RestMethod -Uri "$SiteUrl/api/prompts/?sort=rank&category=all" -TimeoutSec 15
    Write-Host "  Prompts loaded: $($prompts.Count)" -ForegroundColor Green
    if ($prompts.Count -gt 0) {
        Write-Host "  Top prompt: `"$($prompts[0].question)`" ($($prompts[0].clicks) clicks)" -ForegroundColor Gray
    }
    # Count categories
    $categories = $prompts | ForEach-Object { $_.category } | Sort-Object -Unique
    Write-Host "  Categories: $($categories.Count) ($($categories -join ', '))" -ForegroundColor Gray
} catch {
    Write-Host "  FAILED: $($_.Exception.Message)" -ForegroundColor Red
}

# ── Cosmos DB Config ──
Write-Host "`n[Cosmos DB (Azure)]" -ForegroundColor Yellow
$cosmos = az cosmosdb show --name fup-demo-cosmos --resource-group $RG --query "{publicNetworkAccess:publicNetworkAccess, disableLocalAuth:disableLocalAuth}" -o json 2>$null | ConvertFrom-Json
if ($cosmos) {
    Write-Host "  Public network:  $($cosmos.publicNetworkAccess)" -ForegroundColor $(if ($cosmos.publicNetworkAccess -eq "Enabled") { "Green" } else { "Yellow" })
    Write-Host "  Local auth:      $(if ($cosmos.disableLocalAuth) { 'Disabled (Azure AD only)' } else { 'Enabled (keys work)' })" -ForegroundColor $(if ($cosmos.disableLocalAuth) { "Yellow" } else { "Green" })
}

# ── Quick Links ──
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  QUICK LINKS:" -ForegroundColor Cyan
Write-Host "  Site:    $SiteUrl" -ForegroundColor White
Write-Host "  Admin:   $SiteUrl/admin.html" -ForegroundColor White
Write-Host "  API:     $SiteUrl/api/health" -ForegroundColor White
Write-Host "  Logs:    az webapp log tail --name $AppName --resource-group $RG" -ForegroundColor Gray
Write-Host "  Redeploy: .\deploy.ps1" -ForegroundColor Gray
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
