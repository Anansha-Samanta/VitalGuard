Param(
  [int]$Requests = 100,
  [switch]$Commit = $false,
  [string]$RepoRoot = "D:\DUSTU\SRM KTR 2023\VitalGuard"
)

# Ensure we run from backend folder
$backend = Join-Path $RepoRoot "backend"
Set-Location $backend

Write-Host "Warmup 5 requests..."
1..5 | ForEach-Object {
  Invoke-RestMethod -Uri http://127.0.0.1:5000/predict -Method Post -Body (@{voltage=220;current=2;temperature=60;vibration=0.5;uptime_hours=100;error_count_last_24h=0} | ConvertTo-Json) -ContentType "application/json" | Out-Null
  Start-Sleep -Milliseconds 100
}

Write-Host "Running $Requests measured requests..."
1..$Requests | ForEach-Object {
  Invoke-RestMethod -Uri http://127.0.0.1:5000/predict -Method Post -Body (@{voltage=220;current=2;temperature=60;vibration=0.5;uptime_hours=100;error_count_last_24h=0} | ConvertTo-Json) -ContentType "application/json" | Out-Null
  Start-Sleep -Milliseconds 20
}

# Fetch metrics and health
$metrics = Invoke-RestMethod -Uri http://127.0.0.1:5000/metrics -Method Get
$health  = Invoke-RestMethod -Uri http://127.0.0.1:5000/health  -Method Get

# Save snapshots to docs/
$docs = Join-Path $backend "docs"
if (!(Test-Path $docs)) { New-Item -ItemType Directory -Path $docs | Out-Null }

$metrics | ConvertTo-Json -Depth 5 | Out-File (Join-Path $docs "metrics_api_snapshot.json") -Encoding utf8
$health | ConvertTo-Json -Depth 5  | Out-File (Join-Path $docs "health_api_snapshot.json") -Encoding utf8

# Save last snapshot to docs/metrics_last_snapshot.json for judges (if available)
$pathHistory = Join-Path $backend "metrics_history.json"
if (Test-Path $pathHistory) {
  try {
    $history = Get-Content $pathHistory -Raw | ConvertFrom-Json
    $last = $history[-1]
    $last | ConvertTo-Json -Depth 5 | Out-File (Join-Path $docs "metrics_last_snapshot.json") -Encoding utf8
    Write-Host "Saved last metrics snapshot to docs/metrics_last_snapshot.json"
  } catch {
    Write-Host "Warning: could not parse metrics_history.json - $_"
  }
} else {
  Write-Host "No metrics_history.json found in backend folder"
}

# Optionally commit and tag (interactive confirmation)
if ($Commit) {
  Write-Host "Committing docs to git. Confirm? (Y/N)"
  $ans = Read-Host
  if ($ans -match '^[Yy]') {
    Set-Location $RepoRoot
    git add backend/docs/metrics_api_snapshot.json backend/docs/health_api_snapshot.json backend/docs/metrics_last_snapshot.json
    git commit -m "docs: automated metrics snapshot"
    git tag -a demo-autosnapshot -m "demo: autosnapshot"
    Write-Host "Committed and tagged demo-autosnapshot"
  } else {
    Write-Host "Skipped commit"
  }
}
