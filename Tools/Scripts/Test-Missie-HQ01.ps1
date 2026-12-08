<#
.SYNOPSIS
  Missietest HQ01 (order 002): start het spel headless in Hadem 1535 met een echte GameInstance, loopt de queststappen
  via wereldfeiten door, slaat halverwege op, zet nog een stap, laadt terug en controleert dat de quest weer op de
  opgeslagen stap staat. Daarna alle stappen af tot "klaar". Controle op de log-regels van ew.Quest.
  Gameplay (Berend, touw, roeien) zet later dezelfde feiten; deze test blijft dan geldig.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File Tools\Scripts\Test-Missie-HQ01.ps1
#>
param(
    [string]$Engine = 'C:\Program Files (x86)\UE_5.8',
    [string]$Kaart = '/Game/Exoworld/Maps/Era1500/L_Hattem_1535'
)
$Repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$Log = Join-Path $env:TEMP "ew_missie_hq01_$(Get-Date -Format yyyyMMdd_HHmmss).log"

# tijdlijn (seconden na start van de kaart); ew.Quest schrijft "quest HQ01 '...': stap N/6"
$stappen = @(
    @(10, 'ew.Fact HQ01.Gestart 0'), @(10.5, 'ew.Fact HQ01.BerendGesproken 0'), @(10.5, 'ew.Fact HQ01.PoortDoor 0'),
    @(10.5, 'ew.Fact HQ01.Touw 0'), @(10.5, 'ew.Fact HQ01.Overgestoken 0'), @(10.5, 'ew.Fact HQ01.TouwVastgehouden 0'),
    @(10.5, 'ew.Fact Verhaal.HQ 0'),
    @(11, 'ew.Quest'),                                   # A: stap 0
    @(12, 'ew.Fact HQ01.Gestart 1'), @(13, 'ew.Quest'),  # B: stap 1
    @(14, 'ew.Fact HQ01.BerendGesproken 1'), @(15, 'ew.Fact HQ01.PoortDoor 1'), @(16, 'ew.Quest'),  # C: stap 3
    @(17, 'ew.Save MissieHQ01'),
    @(19, 'ew.Fact HQ01.Touw 1'), @(20, 'ew.Quest'),     # D: stap 4
    @(21, 'ew.Load MissieHQ01'),
    @(45, 'ew.Quest'),                                   # E: na laden weer stap 3
    @(46, 'ew.Fact HQ01.Touw 1'), @(46.5, 'ew.Fact HQ01.Overgestoken 1'), @(47, 'ew.Fact HQ01.TouwVastgehouden 1'),
    @(47.5, 'ew.Quest'),                                 # F: stap 6
    @(48, 'ew.Fact Verhaal.HQ 1'), @(49, 'ew.Quest'),    # G: stap 7 = klaar
    @(51, 'quit')
)
$exec = ($stappen | ForEach-Object { "ew.After $($_[0]) $($_[1])" }) -join ','
$verwacht = @(0, 1, 3, 4, 3, 6, 7)

$p = Start-Process -PassThru -Wait -FilePath (Join-Path $Engine 'Engine\Binaries\Win64\UnrealEditor.exe') -ArgumentList @(
    "`"$(Join-Path $Repo 'ExoWorld.uproject')`"", $Kaart, '-game', '-nullrhi', '-unattended', '-nosound', '-nosplash',
    "`"-ExecCmds=$exec`"", "-abslog=`"$Log`"")

$gezien = @(Select-String -Path $Log -Pattern "quest HQ01 '[^']*': stap (\d+)/6\s+doel: (.*)$" | ForEach-Object {
    [pscustomobject]@{ Stap = [int]$_.Matches[0].Groups[1].Value; Doel = $_.Matches[0].Groups[2].Value.Trim() } })
$fout = 0
for ($i = 0; $i -lt $verwacht.Count; $i++) {
    $g = if ($i -lt $gezien.Count) { $gezien[$i] } else { $null }
    $ok = $g -and $g.Stap -eq $verwacht[$i]
    $doelOk = $g -and (($g.Stap -ge 1 -and $g.Stap -le 6) -eq [bool]$g.Doel)
    if (-not ($ok -and $doelOk)) { $fout++ }
    Write-Host ("{0} controle {1}: verwacht stap {2}, gezien {3} '{4}'" -f $(if ($ok -and $doelOk) { 'OK  ' } else { 'FOUT' }),
        [char](65 + $i), $verwacht[$i], $(if ($g) { $g.Stap } else { '-' }), $(if ($g) { $g.Doel } else { '' }))
}
$geladen = Select-String -Path $Log -Pattern 'quests: \d+ geladen' -Quiet
if (-not $geladen) { $fout++; Write-Host 'FOUT questsysteem niet geladen (Config/EWQuests.json)' }
Write-Host ("Missietest HQ01: {0} ({1} fouten). Log: {2}" -f $(if ($fout) { 'ROOD' } else { 'GROEN' }), $fout, $Log)
exit [int]($fout -gt 0)
