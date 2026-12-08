<#
.SYNOPSIS
  Korte opstart (max. 25 regels): actieve order + afdeling, git log -10, open vragen, laatste back-up, weekverbruik.
  CLAUDE.md: elke sessie begint hiermee; daarna alleen bestanden lezen die nodig zijn (klant 2026-12-08).
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File Tools\Scripts\Start-Sessie.ps1
#>
param([string]$BackupMap = 'E:\Backup\ExoWorld')
$ErrorActionPreference = 'Continue'
$Repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Push-Location $Repo
try {
    $uit = New-Object System.Collections.Generic.List[string]
    $uit.Add("== Exoworld $(Get-Date -Format 'yyyy-MM-dd HH:mm') ==")

    # actieve order + afdeling (uit de tabel van de bon)
    $bonnen = Get-ChildItem 'studio\orders' -Filter '*.md' | Where-Object { $_.Name -match '^\d{3}_' }
    $act = $bonnen | Where-Object { Select-String -LiteralPath $_.FullName -Pattern '^\|\s*Status\s*\|\s*\**ACTIEF\b' -Quiet }
    foreach ($b in @($act)) {
        $afd = (Select-String -LiteralPath $b.FullName -Pattern '^\|\s*Huidige afdeling\s*\|\s*(.+?)\s*\|\s*$').Matches |
            Select-Object -First 1 | ForEach-Object { $_.Groups[1].Value }
        $uit.Add("Order ACTIEF: studio/orders/$($b.Name) | afdeling: $afd")
    }
    if (-not $act) { $uit.Add('Order ACTIEF: GEEN (zie studio/PLANNING.md)') }
    $pauze = @($bonnen | Where-Object { Select-String -LiteralPath $_.FullName -Pattern '^\|\s*Status\s*\|\s*\**GEPAUZEERD' -Quiet })
    if ($pauze) { $uit.Add("Gepauzeerd: $(($pauze | ForEach-Object Name) -join ', ')") }

    # git log -10
    $uit.Add('-- git log --')
    git log --oneline -10 2>$null | ForEach-Object { $uit.Add(($_ -replace '^(.{0,100}).*$', '$1')) }

    # open vragen: kopregels **Vnn. ...** zonder ✅
    # open = blok zonder ✅ en zonder ingevuld "Antwoord:"
    $vt = Get-Content 'vragen\VRAGEN.md' -Encoding UTF8 -Raw
    $vragen = @([regex]::Split($vt, '(?m)^(?=(?:✅\s*)?\*\*V\d+\.)') | Where-Object { $_ -match '^(?:✅\s*)?\*\*V(\d+)\.' } | ForEach-Object {
        $nr = [regex]::Match($_, '\*\*V(\d+)\.').Groups[1].Value
        $beantwoord = ($_ -match '✅') -or ($_ -match '(?m)Antwoord:\**[ \t]*\S')
        if (-not $beantwoord) { "V$nr" }
    })
    $uit.Add("Open vragen (vragen/VRAGEN.md): $(if ($vragen) { $vragen -join ', ' } else { 'geen' })")

    # laatste back-up
    $snap = if (Test-Path $BackupMap) { Get-ChildItem -LiteralPath $BackupMap -Directory | Where-Object { $_.Name -match '^\d{4}-\d{2}-\d{2}_\d{4}$' } | Sort-Object Name | Select-Object -Last 1 }
    $uit.Add("Laatste back-up: $(if ($snap) { $snap.Name } else { 'geen gevonden in ' + $BackupMap })")

    # weekverbruik
    $week = python Tools/Scripts/verbruik.py --week 2>&1 | Select-Object -Last 2
    foreach ($w in $week) { $uit.Add("Verbruik: $w") }

    $uit | Select-Object -First 25 | ForEach-Object { Write-Host $_ }
} finally { Pop-Location }
