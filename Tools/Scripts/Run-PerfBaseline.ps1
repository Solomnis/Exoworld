<#
.SYNOPSIS
  Prestatiemeting: start het spel los op een kaart, neemt een CSV-profiel op en meet het VRAM.

.DESCRIPTION
  - Start UnrealEditor.exe -game (geen editor) op volledig scherm met het gekozen renderingprofiel.
  - CSV-profiler legt frametijden vast (FrameTime, GameThread, RenderThread, GPU); het spel sluit zelf af.
  - nvidia-smi meet elke seconde het gebruikte videogeheugen.
  - analyze_perf_csv.py vat alles samen in docs/perf/<datum>_<kaart>_<profiel>.md

  Sluit de editor eerst: die gebruikt zelf GPU, VRAM en RAM en vertekent de meting.

.EXAMPLE
  .\Tools\Scripts\Run-PerfBaseline.ps1
  .\Tools\Scripts\Run-PerfBaseline.ps1 -Profile Hoog -Frames 4000
#>
param(
    [string]$Map = "/Game/Exoworld/Maps/Debug/L_Proving_Flat",
    [string]$Profile = "DoelPC",
    [int]$Frames = 6000,         # 2026-12-05: lang genoeg dat een camerasprong (ew.After 20) in de opwarmtijd valt
    [int]$WarmupFrames = 3500,
    [int]$ResX = 2560,
    [int]$ResY = 1440,
    [string]$Engine = "C:\Program Files (x86)\UE_5.8",
    [switch]$Windowed,         # in een venster i.p.v. volledig scherm (gebruiker werkt op de pc; 2026-12-02)
    [string]$Extra = ""        # extra commando's, bijv. "ew.After 25 BugItGo x y z p y r" (camera op een vaste plek)
)

$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path "$PSScriptRoot\..\..").Path
$Project = Join-Path $Repo "ExoWorld.uproject"
$Exe = Join-Path $Engine "Engine\Binaries\Win64\UnrealEditor.exe"
# Met de engine in Program Files schrijft -game naar de gebruikersmap i.p.v. <project>/Saved
$CsvDirs = @((Join-Path $Repo "Saved\Profiling\CSV"),
             (Join-Path $env:LOCALAPPDATA "UnrealEngine\5.8\Saved\Profiling\CSV"))
$Stamp = Get-Date -Format "yyyy-MM-dd_HHmm"
$VramLog = Join-Path $env:TEMP "ew_vram_$Stamp.csv"

if (Get-Process UnrealEditor -ErrorAction SilentlyContinue) {
    Write-Warning "Er draait nog een Unreal-editor; de meting wordt daardoor minder betrouwbaar."
}

$before = @(Get-ChildItem $CsvDirs -Filter *.csv -ErrorAction SilentlyContinue | ForEach-Object FullName)

$exec = "ew.RenderProfile $Profile,r.VSync 0,t.MaxFPS 0"
if ($Extra) { $exec = "$exec,$Extra" }
$gameArgs = @("`"$Project`"", $Map, "-game", $(if ($Windowed) { "-windowed" } else { "-fullscreen" }), "-ResX=$ResX", "-ResY=$ResY",
          "-csvCaptureFrames=$Frames", "-ExitAfterCsvProfiling", "-unattended", "-nosplash",
          "-ExecCmds=`"$exec`"", "-csvMetadata=`"profile=$Profile,map=$Map`"")

Write-Host "Spel starten: $Map, profiel $Profile, ${ResX}x$ResY, $Frames frames..."
$game = Start-Process -FilePath $Exe -ArgumentList $gameArgs -PassThru

# VRAM meten zolang het spel draait
"time,vram_mib" | Set-Content $VramLog -Encoding utf8
while (-not $game.HasExited) {
    $used = (& nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits).Trim()
    "$(Get-Date -Format o),$used" | Add-Content $VramLog -Encoding utf8
    Start-Sleep -Seconds 1
}

$new = Get-ChildItem $CsvDirs -Filter *.csv -ErrorAction SilentlyContinue |
       Where-Object { $before -notcontains $_.FullName } | Sort-Object LastWriteTime | Select-Object -Last 1
if (-not $new) { throw "Geen nieuw CSV-profiel gevonden in $($CsvDirs -join ' of ') (exitcode $($game.ExitCode))." }

$outDir = Join-Path $Repo "docs\perf"
New-Item -ItemType Directory -Force $outDir | Out-Null
$mapName = ($Map -split "/")[-1]
$out = Join-Path $outDir "${Stamp}_${mapName}_$Profile.md"

python -I "$PSScriptRoot\analyze_perf_csv.py" $new.FullName $VramLog $out --warmup $WarmupFrames --profile $Profile --map $Map --res "${ResX}x$ResY"
Write-Host "Rapport: $out"
