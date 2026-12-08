<#
.SYNOPSIS
  A/B-test van render-instellingen binnen één run op een vaste camera (prestatie stap 3, 2026-11-20).
.DESCRIPTION
  Start het spel (-game, volledig scherm), zet een vaste camera, zet de dynamische resolutie uit (vaste
  -ScreenPercentage) en speelt de varianten na elkaar af. Tussen twee varianten 1,5 s `t.MaxFPS 20` als markering;
  Tools/Scripts/csv_segments.py knipt het CSV-profiel daarop. Aan het eind van elke variant een HighResShot (valt in
  de afgeknipte staart). Varianten: "naam=cmd;cmd" (elke variant zet zelf terug wat de vorige veranderde).
.EXAMPLE
  .\Run-ABTest.ps1 -Cam "5450 -9200 644 -6 88.2 75" -Variants "basis=r.Nanite.DicingRate 2|dicing4=r.Nanite.DicingRate 4"
#>
param(
    [string]$Map = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535?Start=Wal",   # vaste meetplek (sinds 2026-12-08 start een nieuw spel bij de veerstoep)
    [Parameter(Mandatory)][string]$Cam,
    [Parameter(Mandatory)][string]$Variants,     # "naam=cmd;cmd|naam=cmd" (| tussen varianten)
    [int]$Seconds = 10,
    [int]$ScreenPercentage = 58,
    [string]$Time = "10.5",
    [int]$ResX = 2560, [int]$ResY = 1440,
    [string]$Engine = "C:\Program Files (x86)\UE_5.8"
)
$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path "$PSScriptRoot\..\..").Path
$Exe = Join-Path $Engine "Engine\Binaries\Win64\UnrealEditor.exe"
$CsvDir = @((Join-Path $Repo "Saved\Profiling\CSV"), (Join-Path $env:LOCALAPPDATA "UnrealEngine\5.8\Saved\Profiling\CSV"))
$before = @(Get-ChildItem $CsvDir -Filter *.csv -ErrorAction SilentlyContinue | ForEach-Object FullName)

$c = @("ew.RenderProfile DoelPC", "r.VSync 0", "t.MaxFPS 0", "r.DynamicRes.OperationMode 0",
       "r.ScreenPercentage $ScreenPercentage", "r.GPUCsvStatsEnabled 1", "ew.Time $Time", "ew.Weather Helder",
       "ew.After 25 ew.Cam $Cam", "ew.After 32 csvprofile start")
$t = 34.0
$names = @()
foreach ($v in ($Variants -split "\|")) {
    $name, $cmds = $v -split "=", 2
    $names += $name
    $c += "ew.After $t t.MaxFPS 20"
    foreach ($cmd in ($cmds -split ";")) { if ($cmd.Trim()) { $c += "ew.After $($t + 0.2) $($cmd.Trim())" } }
    $c += "ew.After $($t + 1.5) t.MaxFPS 0"
    $c += "ew.After $($t + 1.5 + $Seconds - 0.6) HighResShot 1"
    $t += 1.5 + $Seconds
}
$c += "ew.After $t csvprofile stop"
$c += "ew.After $($t + 3) quit"
$exec = $c -join ","
$args_ = @("`"$Repo\ExoWorld.uproject`"", $Map, "-game", "-fullscreen", "-ResX=$ResX", "-ResY=$ResY", "-unattended",
           "-nosplash", "-ExecCmds=`"$exec`"")
Write-Host "A/B: $($names -join ', ') ($Seconds s elk)"
$p = Start-Process -FilePath $Exe -ArgumentList $args_ -PassThru
$p.WaitForExit()
$new = Get-ChildItem $CsvDir -Filter *.csv -ErrorAction SilentlyContinue | Where-Object { $before -notcontains $_.FullName } |
       Sort-Object LastWriteTime | Select-Object -Last 1
if (-not $new) { throw "Geen nieuw CSV-profiel gevonden." }
python -I "$PSScriptRoot\csv_segments.py" $new.FullName --names ($names -join ",")
