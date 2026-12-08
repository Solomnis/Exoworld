<#
.SYNOPSIS
  Back-up van wat niet in git staat (Content/, Art/, Saved/Moodboards/) naar E:\Backup\ExoWorld, als datum-snapshots.
.DESCRIPTION
  Elke run maakt een map E:\Backup\ExoWorld\JJJJ-MM-DD_UUMM met een volledige kopie. Bestanden die sinds de vorige
  snapshot niet veranderd zijn (zelfde grootte en wijzigtijd) worden een hardlink naar de vorige snapshot: ze kosten
  geen extra ruimte, maar elke snapshot is een gewone, complete map (terugzetten = terugkopiëren). De laatste 8
  snapshots blijven bewaard; oudere worden opgeruimd (een hardlink weghalen raakt de nieuwere snapshots niet).
  Geen /MIR: in de bron verwijderde bestanden blijven in de oudere snapshots staan.
  Draaien na elke werkdag, met Unreal dicht (klant 2026-12-08, besluit in docs/DECISIONS.md).
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File Tools\Scripts\Backup-Exoworld.ps1
  powershell -ExecutionPolicy Bypass -File Tools\Scripts\Backup-Exoworld.ps1 -Test        # alleen terugzettest
#>
param(
    [string]$Bron = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path,
    [string]$Doel = 'E:\Backup\ExoWorld',
    [string[]]$Mappen = @('Content', 'Art', 'Saved\Moodboards'),
    [int]$Bewaar = 8,
    [switch]$Test,
    [int]$TestAantal = 25
)
$ErrorActionPreference = 'Stop'

Add-Type -Namespace EW -Name Link -MemberDefinition @'
[DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
public static extern bool CreateHardLink(string lpFileName, string lpExistingFileName, IntPtr lpSecurityAttributes);
'@

function Get-Snapshots {
    if (-not (Test-Path $Doel)) { return @() }
    @(Get-ChildItem -LiteralPath $Doel -Directory | Where-Object { $_.Name -match '^\d{4}-\d{2}-\d{2}_\d{4}$' } |
      Sort-Object Name)
}

function Test-Terugzetten {
    $laatste = Get-Snapshots | Select-Object -Last 1
    if (-not $laatste) { throw 'Geen snapshot gevonden om te testen.' }
    $alle = @(Get-ChildItem -LiteralPath $laatste.FullName -Recurse -File | Where-Object { $_.Name -ne 'BACKUP_INFO.txt' })
    $proef = $alle | Get-Random -Count ([math]::Min($TestAantal, $alle.Count))
    $tmp = Join-Path $env:TEMP ("ew_terugzettest_" + (Get-Date -Format 'yyyyMMdd_HHmmss'))
    $fout = 0
    foreach ($f in $proef) {
        $rel = $f.FullName.Substring($laatste.FullName.Length + 1)
        $terug = Join-Path $tmp $rel
        New-Item -ItemType Directory -Force (Split-Path $terug) | Out-Null
        Copy-Item -LiteralPath $f.FullName -Destination $terug
        $origineel = Join-Path $Bron $rel
        if (-not (Test-Path -LiteralPath $origineel)) { Write-Host "  (bron bestaat niet meer) $rel"; continue }
        $a = (Get-FileHash -LiteralPath $terug -Algorithm SHA256).Hash
        $b = (Get-FileHash -LiteralPath $origineel -Algorithm SHA256).Hash
        if ($a -ne $b) { $fout++; Write-Host "  VERSCHIL: $rel" -ForegroundColor Red }
    }
    Remove-Item -Recurse -Force $tmp
    Write-Host "Terugzettest $($laatste.Name): $($proef.Count) bestanden teruggezet en vergeleken (SHA-256), $fout verschillen."
    if ($fout) { exit 1 }
}

if ($Test) { Test-Terugzetten; exit 0 }

if (Get-Process -Name 'UnrealEditor*' -ErrorAction SilentlyContinue) {
    throw 'Unreal draait nog. Sluit de editor (opslaan!) en start de back-up opnieuw.'
}

New-Item -ItemType Directory -Force $Doel | Out-Null
$vorige = Get-Snapshots | Select-Object -Last 1
$naam = Get-Date -Format 'yyyy-MM-dd_HHmm'
$nieuw = Join-Path $Doel "$naam.bezig"
if (Test-Path $nieuw) { Remove-Item -Recurse -Force $nieuw }

# ruimte: alles wat nieuw of gewijzigd is moet erbij passen, plus 10 GB marge
$bestanden = foreach ($m in $Mappen) {
    $p = Join-Path $Bron $m
    if (Test-Path $p) { Get-ChildItem -LiteralPath $p -Recurse -File -Force }
}
$teKopieren = 0L
$plan = foreach ($f in $bestanden) {
    $rel = $f.FullName.Substring($Bron.TrimEnd('\').Length + 1)
    $link = $null
    if ($vorige) {
        $oud = Join-Path $vorige.FullName $rel
        $o = Get-Item -LiteralPath $oud -ErrorAction SilentlyContinue
        if ($o -and $o.Length -eq $f.Length -and $o.LastWriteTimeUtc -eq $f.LastWriteTimeUtc) { $link = $oud }
    }
    if (-not $link) { $teKopieren += $f.Length }
    [pscustomobject]@{ Rel = $rel; Bron = $f.FullName; Link = $link }
}
$vrij = (Get-PSDrive ($Doel.Substring(0, 1))).Free
if ($teKopieren + 10GB -gt $vrij) {
    throw ("Te weinig ruimte op {0}: nodig {1:N1} GB + 10 GB marge, vrij {2:N1} GB." -f $Doel.Substring(0, 2), ($teKopieren / 1GB), ($vrij / 1GB))
}
Write-Host ("{0} bestanden; nieuw of gewijzigd: {1:N2} GB; vorige snapshot: {2}" -f $plan.Count, ($teKopieren / 1GB), $(if ($vorige) { $vorige.Name } else { 'geen' }))

$gelinkt = 0; $gekopieerd = 0; $fouten = @()
foreach ($p in $plan) {
    $doelPad = Join-Path $nieuw $p.Rel
    $dir = Split-Path $doelPad
    if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
    try {
        if ($p.Link -and [EW.Link]::CreateHardLink($doelPad, $p.Link, [IntPtr]::Zero)) { $gelinkt++; continue }
        [System.IO.File]::Copy($p.Bron, $doelPad, $true)          # behoudt de wijzigtijd
        $gekopieerd++
    } catch { $fouten += "$($p.Rel): $($_.Exception.Message)" }
}

@(
    "Exoworld back-up $naam"
    "Bron: $Bron"
    "Mappen: $($Mappen -join ', ')"
    "Bestanden: $($plan.Count) (gekopieerd $gekopieerd, hardlink naar vorige $gelinkt, fouten $($fouten.Count))"
    ("Nieuw of gewijzigd: {0:N2} GB" -f ($teKopieren / 1GB))
    "Vorige snapshot: $(if ($vorige) { $vorige.Name } else { 'geen' })"
) + $fouten | Set-Content -Encoding utf8 (Join-Path $nieuw 'BACKUP_INFO.txt')

if ($fouten) {
    Write-Host "MISLUKT: $($fouten.Count) bestanden niet gekopieerd; snapshot blijft als $nieuw staan." -ForegroundColor Red
    $fouten | Select-Object -First 10 | ForEach-Object { Write-Host "  $_" }
    exit 1
}
Rename-Item -LiteralPath $nieuw -NewName $naam
Write-Host "Klaar: $Doel\$naam (gekopieerd $gekopieerd, hardlink $gelinkt)."

$snaps = Get-Snapshots
if ($snaps.Count -gt $Bewaar) {
    foreach ($s in $snaps | Select-Object -First ($snaps.Count - $Bewaar)) {
        Write-Host "Oude snapshot opgeruimd: $($s.Name)"
        Remove-Item -LiteralPath $s.FullName -Recurse -Force
    }
}
