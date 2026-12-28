param([switch]$WaitForResult, [string]$ProfilePath = (Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Paradox Interactive/Imperator'))
$logs = Join-Path $ProfilePath 'logs'
do {
$rows = @(Get-ChildItem -LiteralPath $logs -Filter '*.log' | Select-String -SimpleMatch 'NYLAB_ALL')
if (!$WaitForResult -or ($rows.Line -match "NYLAB_ALL END (PASS|WITH FAIL OR SKIP)")) { break }
Start-Sleep -Seconds 3
} while ($true)
if (!$rows) { Write-Output 'Brak wpisów NYLAB_ALL w bieżącej sesji.'; return }
$out = Join-Path $ProfilePath ('NY-Lab-Reports/Suite-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
New-Item -ItemType Directory -Path $out -Force | Out-Null
$rows | ForEach-Object { '{0}:{1} {2}' -f $_.Filename,$_.LineNumber,$_.Line } | Set-Content -LiteralPath (Join-Path $out 'Suite.txt') -Encoding utf8
Copy-Item -LiteralPath (Join-Path $logs 'error.log') -Destination $out
Write-Output $out
