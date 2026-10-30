<#
.SYNOPSIS
  Valideert en exporteert Blender-assets naar Art/Export (headless).
.EXAMPLE
  .\Tools\Scripts\Export-BlenderAssets.ps1                      # alle .blend onder Art/Blender
  .\Tools\Scripts\Export-BlenderAssets.ps1 -Path Art\Blender\Shared\Debug\ScaleRefs.blend
  .\Tools\Scripts\Export-BlenderAssets.ps1 -ValidateOnly -Strict
#>
param(
    [string]$Path,
    [switch]$ValidateOnly,
    [switch]$Strict,
    [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$script = Join-Path $root ($(if ($ValidateOnly) { 'Tools\Blender\validate.py' } else { 'Tools\Blender\export.py' }))

if ($Path) {
    $files = @(Get-Item (Resolve-Path $Path))
} else {
    $files = @(Get-ChildItem (Join-Path $root 'Art\Blender') -Recurse -Filter *.blend)
}
if (-not $files) { Write-Host 'Geen .blend-bestanden gevonden.'; exit 0 }

$failed = @()
foreach ($f in $files) {
    Write-Host "== $($f.FullName)" -ForegroundColor Cyan
    $extra = @()
    if ($Strict) { $extra = @('--', '--strict') }
    & $Blender -b $f.FullName --python-exit-code 1 -P $script @extra 2>&1 |
        Where-Object { $_ -match '^\[|^-->|GEEXPORTEERD|OVERGESLAGEN|Klaar|Error|Traceback' } |
        ForEach-Object { Write-Host $_ }
    if ($LASTEXITCODE -ne 0) { $failed += $f.Name }
}

if ($failed) {
    Write-Host "Mislukt: $($failed -join ', ')" -ForegroundColor Red
    exit 1
}
Write-Host "Alles in orde ($($files.Count) bestand(en))." -ForegroundColor Green
