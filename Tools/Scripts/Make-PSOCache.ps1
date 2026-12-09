<#
  Gebundelde PSO-cache (order 002 HQ01, TEST v0.9, 2026-12-09). Probleem: in de eerste rit na een nieuwe build bouwt de
  driver de PSO's van de stad tijdens het spelen (5 haperingen tot 1,3 s, 10 s-venster 23 fps). Met een gebundelde
  cache compileert het spel ze bij het laden.
  Stappen: 1) weekbuild (koken schrijft stabiele sleutels *.shk, DefaultEngine.ini [DevOptions.Shaders]);
  2) de routes lopen met -logPSO (veerpad en kade, heen en terug) -> Saved/CollectedPSOs/*.rec.upipelinecache;
  3) ShaderPipelineCacheTools expand -> Build/Windows/PipelineCaches/ExoWorld_PCD3D_SM6.spc;
  4) weekbuild opnieuw: de koker zet de .spc om in ExoWorld_PCD3D_SM6.stable.upipelinecache in de pak.
  Gebruik: .\Make-PSOCache.ps1 [-SkipFirstBuild]   (de .spc gaat in git: Build/ is geen Content)
#>
param([switch]$SkipFirstBuild, [switch]$SkipRecord)   # SkipRecord: opnames van een eerdere run hergebruiken
$ErrorActionPreference = 'Stop'
$Repo = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$Engine = 'C:\Program Files (x86)\UE_5.8'
$Kaart = '/Game/Exoworld/Maps/Era1500/L_Hattem_1535'
$Build = 'E:\Builds\Exoworld_{0}' -f (Get-Date -Format 'yyyy-MM-dd')
$Exe = Join-Path $Build 'Windows\ExoWorld.exe'

if (-not $SkipFirstBuild -and -not $SkipRecord) { & (Join-Path $PSScriptRoot 'Build-Week.ps1') -Kaarten $Kaart }
$recDir = Join-Path $Build 'Windows\ExoWorld\Saved\CollectedPSOs'
if (-not $SkipRecord) {
if (Test-Path $recDir) { Remove-Item (Join-Path $recDir '*') -Force }

foreach ($r in @(@{}, @{ Terug = $true }, @{ Kade = $true }, @{ Kade = $true; Terug = $true })) {
    Get-Process ExoWorld -ErrorAction SilentlyContinue | Stop-Process -Force
    & (Join-Path $PSScriptRoot 'Test-Route-HQ01.ps1') -Exe $Exe -ExtraArgs @('-logPSO') @r | Select-String 'Looptest' | ForEach-Object Line
}
Get-Process ExoWorld -ErrorAction SilentlyContinue | Stop-Process -Force
}

$recs = @(Get-ChildItem $recDir -Filter '*.rec.upipelinecache' -ErrorAction SilentlyContinue)
$shks = @(Get-ChildItem (Join-Path $Repo 'Saved\Cooked\Windows\ExoWorld\Metadata\PipelineCaches') -Filter '*-PCD3D_SM6.shk' -Recurse -ErrorAction SilentlyContinue)
Write-Host ("opnames: {0}, stabiele sleutels: {1}" -f $recs.Count, $shks.Count)
if (-not $recs -or -not $shks) { throw "Geen opnames of geen .shk: niets om uit te breiden (staat NeedsShaderStableKeys aan, en sloot het spel netjes af?)" }

$outDir = Join-Path $Repo 'Build\Windows\PipelineCaches'
New-Item -ItemType Directory -Force $outDir | Out-Null
$spc = Join-Path $outDir 'ExoWorld_PCD3D_SM6.spc'
$log = Join-Path $env:TEMP 'ew_psocache_expand.log'
$toolArgs = @("`"$(Join-Path $Repo 'ExoWorld.uproject')`"", '-run=ShaderPipelineCacheTools', 'expand') +
        @($recs | ForEach-Object { "`"$($_.FullName)`"" }) + @($shks | ForEach-Object { "`"$($_.FullName)`"" }) +
        @("`"$spc`"", '-unattended', '-nullrhi', "-abslog=`"$log`"")
Start-Process -Wait -FilePath (Join-Path $Engine 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe') -ArgumentList $toolArgs
if (-not (Test-Path $spc)) { throw "Geen .spc gemaakt; zie $log" }
Write-Host ("PSO-cache: {0} ({1:N0} KB)" -f $spc, ((Get-Item $spc).Length / 1KB))
Select-String $log -Pattern 'PSOs|psos|Wrote|wrote' | Select-Object -Last 3 | ForEach-Object Line

& (Join-Path $PSScriptRoot 'Build-Week.ps1') -Kaarten $Kaart
Select-String (Join-Path $Repo ("Saved\Logs\Build-Week_{0}.log" -f (Get-Date -Format 'yyyy-MM-dd'))) -Pattern 'ShaderPipelineCacheToolsCommandlet' | Select-Object -Last 2 | ForEach-Object Line
