# predict_test.ps1
# Usage: run this script from PowerShell while your backend is running.
# Make sure you've activated the project's venv if needed.


$baseUrl = "http://127.0.0.1:5000/predict"


# Define a set of sample payloads (adjust values as needed)
$payloads = @(
@{ voltage=230; current=2; temperature=70; vibration=0.6; uptime_hours=120; error_count_last_24h=1 },
@{ voltage=220; current=10; temperature=90; vibration=1.5; uptime_hours=720; error_count_last_24h=5 },
@{ voltage=110; current=20; temperature=150; vibration=3.0; uptime_hours=1000; error_count_last_24h=15 },
@{ voltage=5; current=0.1; temperature=30; vibration=0.1; uptime_hours=10; error_count_last_24h=0 },
@{ voltage=240; current=5; temperature=200; vibration=5.0; uptime_hours=50000; error_count_last_24h=50 }
)


$results = @()


foreach ($p in $payloads) {
$json = $p | ConvertTo-Json -Depth 5
try {
$resp = Invoke-RestMethod -Uri $baseUrl -Method Post -Body $json -ContentType "application/json"
$entry = [PSCustomObject]@{
payload = $p
response = $resp
timestamp = (Get-Date).ToString('o')
}
$results += $entry
Write-Host "OK ->" ($resp | ConvertTo-Json -Depth 5)
} catch {
Write-Warning "Request failed for payload: $($p | ConvertTo-Json) -- $_"
$results += [PSCustomObject]@{ payload=$p; response=$null; error=$_.Exception.Message; timestamp=(Get-Date).ToString('o') }
}
}


# Save results to JSON file in current directory
$out = $results | ConvertTo-Json -Depth 10
$out | Out-File -FilePath "test_results.json" -Encoding utf8
Write-Host "Saved results to test_results.json"