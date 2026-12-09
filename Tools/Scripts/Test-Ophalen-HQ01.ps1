<#
.SYNOPSIS
  HQ01 T7 (order 002): "Berend haalt je op" met de ECHTE tijd uit Config/EWQuests.json (ophalen_na_s, geen testwaarde).
  Praat met Berend (stap 2), blijf op de stoep staan, wacht tot Berend je ophaalt (naar de Dijkpoort), foto's met
  interface, loop weg en kijk of Berend terug naar zijn plek gaat.

.EXAMPLE
  .\Tools\Scripts\Test-Ophalen-HQ01.ps1 -Editor
  .\Tools\Scripts\Test-Ophalen-HQ01.ps1 -Exe E:\Builds\Exoworld_2026-12-09\Windows\ExoWorld.exe
#>
param([string]$Exe = '', [switch]$Editor)

[System.Threading.Thread]::CurrentThread.CurrentCulture = [Globalization.CultureInfo]::InvariantCulture
$Repo = (Resolve-Path "$PSScriptRoot\..\..").Path
$quests = Get-Content (Join-Path $Repo 'Config\EWQuests.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$wacht = ($quests.quests | Where-Object { $_.id -eq 'HQ01' }).ophalen_na_s
$praat = 15
$op = $praat + $wacht                     # ophalen ~ hier (speeltijd), plus 1 s fade
$cmds = @(
    "ew.After $praat ew.Talk Berend_Veer",
    "ew.After $($praat + 2) ew.ShotUI ophalen_00_stoep",
    "ew.After $($op + 4) ew.ShotUI ophalen_01_berend",
    "ew.After $($op + 10) ew.ShotUI ophalen_02_berend_zin",
    "ew.After $($op + 14) ew.WalkTest 5200 -17000 620 270 14 weg",
    "ew.After $($op + 32) ew.ShotUI ophalen_03_weg",
    "ew.After $($op + 36) quit"
)
$Log = Join-Path $env:TEMP "ew_ophalen_hq01_$(Get-Date -Format yyyyMMdd_HHmmss).log"
$common = @('/Game/Exoworld/Maps/Era1500/L_Hattem_1535', '-windowed', '-ResX=1600', '-ResY=900', '-unattended', '-nosound',
    "`"-ExecCmds=$($cmds -join ',')`"", "-abslog=`"$Log`"")
$t0 = Get-Date
if ($Editor) {
    Start-Process -Wait -FilePath 'C:\Program Files (x86)\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe' `
        -ArgumentList (@("`"$(Join-Path $Repo 'ExoWorld.uproject')`"", '-game') + $common) | Out-Null
    $shotDir = Join-Path $Repo 'Saved\Screenshots\UI'
} else {
    Start-Process -Wait -FilePath $Exe -ArgumentList $common | Out-Null
    $shotDir = Join-Path (Split-Path $Exe) 'ExoWorld\Saved\Screenshots\UI'
}
Write-Host ("Ophalen HQ01 (ophalen_na_s = {0} s, echt): {1:N1} min. Log: {2}" -f $wacht, ((Get-Date) - $t0).TotalMinutes, $Log)
Select-String -Path $Log -Pattern '\[EW\] (quest HQ01: (stap|ophalen)|ophalen)|Ondertitel: Berend' | ForEach-Object {
    '  ' + ($_.Line -replace '^\[[^\]]*\]\[[^\]]*\]LogExoworld: Display: ', '')
}
$dest = Join-Path $Repo 'docs\orders\002'
Get-ChildItem $shotDir -Filter 'ophalen_*.png' -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -gt $t0 } | ForEach-Object {
    Add-Type -AssemblyName System.Drawing
    $img = [System.Drawing.Image]::FromFile($_.FullName)
    $out = Join-Path $dest ("test_v10_" + $_.BaseName + '.jpg')
    $img.Save($out, [System.Drawing.Imaging.ImageFormat]::Jpeg); $img.Dispose()
    "  foto $out"
}
