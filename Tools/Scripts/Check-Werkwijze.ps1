<#
.SYNOPSIS
  Controleert de werkwijze-afspraken (klant 2026-12-08; onderbouwing docs/research/WERKWIJZE_ONDERBOUWING.md).
.DESCRIPTION
  FOUT (exit 1):  niet precies één order ACTIEF in studio/orders/; CLAUDE.md niet onder 150 regels;
                  kapotte relatieve links tussen .md-bestanden.
  WAARSCHUWING:   laatste back-up (E:\Backup\ExoWorld) ouder dan 7 dagen of niet gevonden.
  Alle paden relatief aan de projectmap ($PSScriptRoot\..\..). Gebruikt door de pre-push-hook.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File Tools\Scripts\Check-Werkwijze.ps1
#>
param(
    [string]$BackupMap = 'E:\Backup\ExoWorld',
    [int]$MaxRegels = 150,
    [int]$BackupDagen = 7
)
$ErrorActionPreference = 'Stop'
$Repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$fouten = @(); $waarsch = @()

# 1. precies één order ACTIEF (veld "Status" in de tabel van elke bon)
$orders = Get-ChildItem (Join-Path $Repo 'studio\orders') -Filter '*.md' | Where-Object { $_.Name -match '^\d{3}_' }
$actief = @($orders | Where-Object {
    (Select-String -LiteralPath $_.FullName -Pattern '^\|\s*Status\s*\|\s*\**ACTIEF\b' -Quiet)
})
if ($actief.Count -ne 1) {
    $fouten += "Er moet precies één order ACTIEF zijn; gevonden: $($actief.Count) ($(($actief | ForEach-Object Name) -join ', '))."
}

# 2. CLAUDE.md onder de grens
$n = (Get-Content -LiteralPath (Join-Path $Repo 'CLAUDE.md')).Count
if ($n -ge $MaxRegels) { $fouten += "CLAUDE.md heeft $n regels (moet onder $MaxRegels)." }

# 3. relatieve links tussen .md-bestanden (alleen bestanden in git, zonder archief)
Push-Location $Repo
try { $mds = @(git ls-files '*.md' | Where-Object { $_ -notlike 'docs/archief/*' }) } finally { Pop-Location }
$kapot = @()
foreach ($rel in $mds) {
    $pad = Join-Path $Repo $rel
    if (-not (Test-Path -LiteralPath $pad)) { continue }          # in git maar (nog) verwijderd uit de map
    $tekst = Get-Content -LiteralPath $pad -Raw -Encoding UTF8
    if (-not $tekst) { continue }
    $tekst = [regex]::Replace($tekst, '(?s)```.*?```', '')          # codeblokken overslaan
    foreach ($m in [regex]::Matches($tekst, '\]\(([^)\s]+)\)')) {
        $doel = $m.Groups[1].Value
        if ($doel -match '^(https?:|mailto:|#|<)') { continue }
        $doel = ($doel -split '#')[0]
        if (-not $doel) { continue }
        $doel = [uri]::UnescapeDataString($doel)
        $volledig = Join-Path (Split-Path $pad) $doel
        if (-not (Test-Path -LiteralPath $volledig)) { $kapot += "$rel -> $doel" }
    }
}
if ($kapot) { $fouten += "Kapotte relatieve links ($($kapot.Count)):"; $fouten += $kapot | ForEach-Object { "  $_" } }

# 4. back-up (waarschuwing)
$snaps = @()
if (Test-Path $BackupMap) {
    $snaps = @(Get-ChildItem -LiteralPath $BackupMap -Directory | Where-Object { $_.Name -match '^\d{4}-\d{2}-\d{2}_\d{4}$' } | Sort-Object Name)
}
if (-not $snaps) { $waarsch += "Geen back-up gevonden in $BackupMap (Tools\Scripts\Backup-Exoworld.ps1)." }
else {
    $laatst = [datetime]::ParseExact($snaps[-1].Name, 'yyyy-MM-dd_HHmm', $null)
    $dagen = ((Get-Date) - $laatst).TotalDays
    if ($dagen -gt $BackupDagen) { $waarsch += ("Laatste back-up is {0:N0} dagen oud ({1}); draai Backup-Exoworld.ps1." -f $dagen, $snaps[-1].Name) }
}

foreach ($w in $waarsch) { Write-Host "WAARSCHUWING: $w" -ForegroundColor Yellow }
if ($fouten) {
    Write-Host 'Check-Werkwijze: ROOD' -ForegroundColor Red
    $fouten | ForEach-Object { Write-Host "  $_" -ForegroundColor Red }
    exit 1
}
Write-Host "Check-Werkwijze: GROEN (1 order ACTIEF: $($actief[0].Name); CLAUDE.md $n regels; $($mds.Count) .md-bestanden zonder kapotte links)" -ForegroundColor Green
exit 0
