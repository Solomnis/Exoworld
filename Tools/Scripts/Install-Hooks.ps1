<#
.SYNOPSIS
  Installeert de git-hooks uit Tools/Scripts/hooks/ in .git/hooks/ van deze projectmap (oude hook -> .bak).
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File Tools\Scripts\Install-Hooks.ps1
#>
$ErrorActionPreference = 'Stop'
$Repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$bron = Join-Path $PSScriptRoot 'hooks'
$doel = Join-Path $Repo '.git\hooks'
foreach ($h in Get-ChildItem -LiteralPath $bron -File) {
    $d = Join-Path $doel $h.Name
    if ((Test-Path $d) -and -not (Test-Path "$d.bak")) { Copy-Item $d "$d.bak" }
    $tekst = (Get-Content -LiteralPath $h.FullName -Raw) -replace "`r`n", "`n"     # sh wil LF
    [IO.File]::WriteAllText($d, $tekst, (New-Object Text.UTF8Encoding $false))
    Write-Host "Geïnstalleerd: .git\hooks\$($h.Name)"
}
