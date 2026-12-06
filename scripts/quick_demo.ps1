# Quick demo of the click task factory. Runs in about 2 minutes by default.
#   -Live   also runs Harbor nop and oracle in Docker for click-filesize (about 5 minutes)
#   -Full   re-runs every local gate for all five tasks (about 15 minutes; overwrites validation.json)
param([switch]$Live, [switch]$Full)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$py = Join-Path $root '.venv\Scripts\python.exe'
$harbor = Join-Path $root '.venv\Scripts\harbor.exe'
$env:Path = 'C:\Program Files\Docker\Docker\resources\bin;' + $env:Path

if (-not (Test-Path $py)) { throw 'No .venv found. Follow the setup steps in README.md first.' }

Write-Host '== 1. Build the five task packages'
& $py pipeline\factory.py build all

Write-Host '== 2. Harbor lint for each task'
foreach ($task in Get-ChildItem -LiteralPath tasks -Directory -Filter 'click-*') {
    Write-Host "-- $($task.Name)"
    & $harbor lint $task.FullName | Select-Object -Last 2
}

Write-Host '== 3. Summary table'
& $py pipeline\factory.py report
Get-Content reports\validation.md

if ($Live) {
    Write-Host '== 4. Live Harbor checks in Docker (click-filesize)'
    docker info --format '{{.ServerVersion}}' | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Docker is not running. Start Docker Desktop and try again.' }
    & $harbor run -p tasks\click-filesize -a nop -k 1 -o harbor-out\demo-nop --no-delete -y | Select-Object -Last 3
    & $harbor run -p tasks\click-filesize -a oracle -k 1 -o harbor-out\demo-oracle --no-delete -y | Select-Object -Last 3
    Get-ChildItem harbor-out\demo-nop, harbor-out\demo-oracle -Recurse -Filter reward.txt | ForEach-Object { "$($_.FullName): $(Get-Content $_.FullName)" }
}

if ($Full) {
    Write-Host '== 5. Full local validation for all five tasks (about 15 minutes)'
    & $py pipeline\factory.py validate all
    & $py pipeline\factory.py report
}

Write-Host 'Done.'
