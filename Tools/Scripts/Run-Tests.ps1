<#
.SYNOPSIS
  Draait de automatische tests van Exoworld headless (zonder venster) en toont het resultaat.

.EXAMPLE
  .\Tools\Scripts\Run-Tests.ps1                 # alle tests onder "Exoworld"
  .\Tools\Scripts\Run-Tests.ps1 -Filter Exoworld.Inventory
  .\Tools\Scripts\Run-Tests.ps1 -Missie         # daarna ook de missietests (HQ01, ~15 min; niet in de pre-push hook)
#>
param(
    [string]$Filter = "Exoworld",
    [string]$Engine = "C:\Program Files (x86)\UE_5.8",
    [switch]$Missie
)

$Repo = (Resolve-Path "$PSScriptRoot\..\..").Path
$Log = Join-Path $env:TEMP "ew_tests_$(Get-Date -Format yyyyMMdd_HHmmss).log"

& (Join-Path $Engine "Engine\Binaries\Win64\UnrealEditor-Cmd.exe") (Join-Path $Repo "ExoWorld.uproject") `
    "-ExecCmds=Automation RunTests $Filter; Quit" -unattended -nullrhi -nosplash -NoSound "-abslog=$Log" | Out-Null

$results = Select-String -Path $Log -Pattern "Test Completed\. Result=\{(\w+)\} Name=\{[^}]*\} Path=\{([^}]*)\}"
if (-not $results) { Write-Warning "Geen testresultaten gevonden; zie $Log"; exit 1 }

$failed = 0
foreach ($r in $results) {
    $state = $r.Matches[0].Groups[1].Value
    $path = $r.Matches[0].Groups[2].Value
    if ($state -ne "Success") { $failed++ }
    Write-Host ("{0,-8} {1}" -f $state, $path)
}
Write-Host "$($results.Count) tests, $failed mislukt. Log: $Log"
if ($Missie) {
    # missietests (order 002 T8): hele quest headless via gameplay, keuzes, faalpaden, opslaan/laden
    & (Join-Path $PSScriptRoot 'Test-Missie-HQ01.ps1') -Engine $Engine
    if ($LASTEXITCODE) { $failed++; Write-Host 'Missietest HQ01 ROOD' }
}
exit [int]($failed -gt 0)
