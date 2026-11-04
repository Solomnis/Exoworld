<#
.SYNOPSIS
  Neemt het regenpakket van de gebruiker over (UE 5.8-project "WeatherSystem") naar Content/WeatherSystem.

.DESCRIPTION
  Alleen de bruikbare mappen: Rain (Niagara-regen + materiaal + textuur), Materials (natte/droge materiaalfuncties,
  GeneralMPC), Textures en BluePrints (WeatherManagmentBP, alleen als voorbeeld). Het pad blijft /Game/WeatherSystem/...,
  zodat de verwijzingen tussen de assets kloppen (zoals bij het motion-matching-pakket van Epic).
  Niet mee: Characters, Input, ThirdPerson, Mesh en de testkaart.
  Content staat niet in git; dit script maakt de kopie opnieuw. Sluit de editor eerst (of laat hem daarna de map scannen).

.EXAMPLE
  .\Tools\Scripts\Import-WeatherSystem.ps1
  .\Tools\Scripts\Import-WeatherSystem.ps1 -Source "E:\System weer\WeatherSystem"
#>
param(
    [string]$Source = "E:\System weer\WeatherSystem"
)
$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$src = Join-Path $Source "Content\WeatherSystem"
$dst = Join-Path $repo "Content\WeatherSystem"
if (-not (Test-Path $src)) { throw "Bron niet gevonden: $src" }

foreach ($dir in @("Rain", "Materials", "Textures", "BluePrints")) {
    $from = Join-Path $src $dir
    $to = Join-Path $dst $dir
    New-Item -ItemType Directory -Force -Path $to | Out-Null
    Copy-Item -Path (Join-Path $from "*") -Destination $to -Recurse -Force
    $n = (Get-ChildItem $to -Recurse -Filter *.uasset).Count
    Write-Host "[EW] $dir -> $to ($n assets)"
}
Write-Host "[EW] regenpakket klaar in $dst"
