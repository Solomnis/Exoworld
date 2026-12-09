<#
.SYNOPSIS
  Weekbuild (OPLEVERING): verpakt Exoworld (Development, Win64) naar E:\Builds\Exoworld_JJJJ-MM-DD en schrijft een regel
  in studio/OPLEVERING.md. De eerste keer duurt lang (shaders); Unreal-editor liefst dicht.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File Tools\Scripts\Build-Week.ps1
  powershell -ExecutionPolicy Bypass -File Tools\Scripts\Build-Week.ps1 -Kaarten L_Hattem_1535
#>
param(
    [string]$Engine = 'C:\Program Files (x86)\UE_5.8',
    [string]$DoelBasis = 'E:\Builds',
    [string[]]$Kaarten = @('/Game/Exoworld/Maps/Era1500/L_Hattem_1535', '/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1'),
    [string]$StartKaart = '/Game/Exoworld/Maps/Era1500/L_Hattem_1535'
)
$ErrorActionPreference = 'Stop'
$Repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$datum = Get-Date -Format 'yyyy-MM-dd'
$doel = Join-Path $DoelBasis "Exoworld_$datum"
$log = Join-Path $Repo "Saved\Logs\Build-Week_$datum.log"
New-Item -ItemType Directory -Force (Split-Path $log), $doel | Out-Null

$vrij = (Get-PSDrive ($DoelBasis.Substring(0, 1))).Free
$vrijC = (Get-PSDrive ($Repo.Substring(0, 1))).Free
if ($vrijC -lt 15GB) { throw ("Te weinig ruimte op {0} voor het koken (Saved\Cooked): {1:N1} GB vrij, minstens 15 GB." -f $Repo.Substring(0, 2), ($vrijC / 1GB)) }
if ($vrij -lt 30GB) { throw ("Te weinig ruimte op {0}: {1:N1} GB vrij (minstens 30 GB nodig)." -f $DoelBasis.Substring(0, 2), ($vrij / 1GB)) }

$uat = Join-Path $Engine 'Engine\Build\BatchFiles\RunUAT.bat'
$uproject = Join-Path $Repo 'ExoWorld.uproject'
$uatArgs = @('BuildCookRun', "-project=$uproject", '-noP4', '-platform=Win64', '-clientconfig=Development',
          '-build', '-cook', "-map=$($Kaarten -join '+')", '-stage', "-stagingdirectory=$doel", '-pak',
          '-unattended', '-utf8output')
$start = Get-Date
Write-Host "Weekbuild naar $doel (log: $log) ..."
& $uat @uatArgs *>&1 | Tee-Object -FilePath $log | Select-String -Pattern 'BUILD SUCCESSFUL|BUILD FAILED|AutomationTool exiting|Error:' |
    ForEach-Object { Write-Host $_.Line }
$code = $LASTEXITCODE
$duur = (Get-Date) - $start

$exe = Get-ChildItem -LiteralPath $doel -Recurse -Filter 'ExoWorld.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
if ($code -ne 0 -or -not $exe) {
    Write-Host "Weekbuild MISLUKT (code $code). Zie $log" -ForegroundColor Red
    exit 1
}
# speldata in Config/EW*.json (gesprekken, quests, winkels...) leest het spel los van de pak: meenemen, anders werken
# gesprekken en quests niet in de build (gemeten 2026-12-09: "EWQuests.json niet gevonden")
$cfg = Join-Path $exe.DirectoryName 'ExoWorld\Config'
New-Item -ItemType Directory -Force $cfg | Out-Null
Copy-Item (Join-Path $Repo 'Config\EW*.json') $cfg -Force
Write-Host ("Speldata gekopieerd: {0} bestanden naar {1}" -f @(Get-ChildItem (Join-Path $Repo 'Config\EW*.json')).Count, $cfg)
# startbestand: het spel opent standaard de template-kaart; dit start in Hadem 1535
$bat = Join-Path $exe.DirectoryName 'Speel Exoworld.bat'
"@echo off`r`nstart `"`" `"%~dp0ExoWorld.exe`" $StartKaart -windowed -ResX=1920 -ResY=1080 -dpcvars=g.TimeoutForBlockOnRenderFence=600000`r`n" | Set-Content -Encoding ascii $bat
$gb = (Get-ChildItem -LiteralPath $doel -Recurse -File | Measure-Object Length -Sum).Sum / 1GB

$regel = "| $datum | ``$doel`` | Development Win64 | {0:N1} GB | {1:N0} min | ``$(git -C $Repo rev-parse --short HEAD)`` | start: ``Speel Exoworld.bat`` in de buildmap |" -f $gb, $duur.TotalMinutes
$opl = Join-Path $Repo 'studio\OPLEVERING.md'
$tekst = [IO.File]::ReadAllText($opl, [Text.Encoding]::UTF8)
if ($tekst -notmatch '## Weekbuilds') {
    $tekst = $tekst.TrimEnd() + "`n`n## Weekbuilds (``Tools/Scripts/Build-Week.ps1``)`n| Datum | Map | Soort | Grootte | Duur | Commit | Starten |`n|---|---|---|---|---|---|---|`n"
}
$tekst = $tekst.TrimEnd() + "`n$regel`n"
[IO.File]::WriteAllText($opl, $tekst, (New-Object Text.UTF8Encoding $false))
Write-Host ("Weekbuild klaar: {0} ({1:N1} GB, {2:N0} min); regel in studio/OPLEVERING.md." -f $doel, $gb, $duur.TotalMinutes) -ForegroundColor Green
