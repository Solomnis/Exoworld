<#
.SYNOPSIS
  Missietest HQ01 (order 002): start het spel headless in Hadem 1535 met een echte GameInstance, loopt de queststappen
  via wereldfeiten door, slaat halverwege op, zet nog een stap, laadt terug en controleert dat de quest weer op de
  opgeslagen stap staat. Daarna alle stappen af tot "klaar". Controle op de log-regels van ew.Quest.
  Deel 2 (2026-12-08): de hele quest via gameplay (gesprekken, poort lopen, veer, deur), hulpzin, opslaan, laden.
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
# --- deel 2: de hele quest via gameplay (nieuw spel bij de veerstoep; gesprekken, door de poort lopen, veer, deur) ---
$Log2 = $Log -replace '\.log$', '_gameplay.log'
$spel = @(
    @(14, 'ew.Talk Berend_Veer'), @(16, 'ew.Talk Poortwachter_Dijkpoort'),
    @(17, 'ew.QuestHintSeconds 4'),
    @(18, 'ew.WalkTest 5140 -13400 800 90 9 poort'),
    @(34, 'ew.Talk Touwslager_Markt'), @(36, 'ew.QuestHintSeconds 0'),
    @(37, 'ew.Ferry start'), @(59, 'ew.Ferry grip'),
    @(80, 'ew.WalkTest 42100 -57450 400 90 3 deur'),
    @(86, 'ew.Load Quick'), @(108, 'ew.Quest'), @(110, 'quit')
)
$exec2 = 'ew.Fact HQ01.Gestart 0,' + (($spel | ForEach-Object { "ew.After $($_[0]) $($_[1])" }) -join ',')
Start-Process -Wait -FilePath (Join-Path $Engine 'Engine\Binaries\Win64\UnrealEditor.exe') -ArgumentList @(
    "`"$(Join-Path $Repo 'ExoWorld.uproject')`"", $Kaart, '-game', '-nullrhi', '-unattended', '-nosound', '-nosplash',
    "`"-ExecCmds=$exec2`"", "-abslog=`"$Log2`"") | Out-Null
$wissels = @(Select-String -Path $Log2 -Pattern 'quest HQ01: stap (\d+)/6' | ForEach-Object { [int]$_.Matches[0].Groups[1].Value })
$ok2 = (($wissels | Select-Object -First 7) -join ',') -eq '1,2,3,4,5,6,7'
Write-Host ("{0} gameplay: stapwissels {1} (verwacht 1..7)" -f $(if ($ok2) { 'OK  ' } else { 'FOUT' }), ($wissels -join ','))
if (-not $ok2) { $fout++ }
$checks = @(
    @('quest HQ01 klaar: opgeslagen', 'opgeslagen bij klaar'),
    @('quest HQ01: hulp bij stap', 'hulpzin na stilstaan (Berend haalt je op)'),
    @('veer: touw vastgehouden', 'golf: touw vastgehouden'),
    @("quest HQ01 '[^']*': stap 7/6", 'na laden nog steeds klaar'))
foreach ($c in $checks) {
    $hit = Select-String -Path $Log2 -Pattern $c[0] -Quiet
    if (-not $hit) { $fout++ }
    Write-Host ("{0} gameplay: {1}" -f $(if ($hit) { 'OK  ' } else { 'FOUT' }), $c[1])
}

# --- deel 3: "Berend haalt je op" (T7, 2026-12-09): stil blijven staan ver van de stap -> neergezet bij de plek van de stap
$Log3 = $Log -replace '\.log$', '_ophalen.log'
$exec3 = 'ew.Fact HQ01.Gestart 0,ew.After 12 ew.Talk Berend_Veer,ew.After 14 ew.QuestFetchSeconds 15,' +
         'ew.After 45 ew.WalkTest 5200 -17000 650 90 2 brug,ew.After 50 ew.Fact HQ01.PoortDoor 1,ew.After 51 ew.Fact HQ01.Touw 1,ew.After 75 quit'
Start-Process -Wait -FilePath (Join-Path $Engine 'Engine\Binaries\Win64\UnrealEditor.exe') -ArgumentList @(
    "`"$(Join-Path $Repo 'ExoWorld.uproject')`"", $Kaart, '-game', '-nullrhi', '-unattended', '-nosound', '-nosplash',
    "`"-ExecCmds=$exec3`"", "-abslog=`"$Log3`"") | Out-Null
$checks3 = @(
    @('ophalen bij stap 2: speler \d+ m weg', 'ophalen: stap 2, ver weg -> opgehaald'),
    @('Ondertitel: Berend: Daar ben je! Ik zocht je al', 'ophalen: Berend zegt het'),
    @('ophalen bij stap 2 overgeslagen', 'ophalen: niet als je al bij de plek bent'),
    @('ophalen bij stap 4: speler \d+ m weg', 'ophalen: stap 4 -> terug naar de stoep'))
foreach ($c in $checks3) {
    $hit = Select-String -Path $Log3 -Pattern $c[0] -Quiet
    if (-not $hit) { $fout++ }
    Write-Host ("{0} {1}" -f $(if ($hit) { 'OK  ' } else { 'FOUT' }), $c[1])
}

# --- deel 4: roeiproef (T4/S4, 2026-12-09): A zelf 10 slagen, B 3 slagen en dan niets (Berend biedt aan, neemt over),
#     C overgeven met de knop. Geen variant kan mislukken; de golf komt altijd.
[System.Threading.Thread]::CurrentThread.CurrentCulture = [cultureinfo]::InvariantCulture
$Log4 = $Log -replace '\.log$', '_roeien.log'
$c4 = @('ew.Fact HQ01.Gestart 1', 'ew.Fact HQ01.BerendGesproken 1', 'ew.Fact HQ01.PoortDoor 1', 'ew.Fact HQ01.Touw 1', 'ew.After 12 ew.Ferry start zelf')
$t4 = 14; for ($i = 0; $i -lt 11; $i++) { $c4 += "ew.After $t4 ew.Ferry row"; $t4 += 1.5 }
$c4 += 'ew.After 34 ew.Ferry grip', 'ew.After 55 ew.Fact HQ01.Overgestoken 0', 'ew.After 55 ew.Fact HQ01.TouwVastgehouden 0',
       'ew.After 56 ew.Ferry start zelf', 'ew.After 57 ew.Ferry row', 'ew.After 58.5 ew.Ferry row', 'ew.After 60 ew.Ferry row', 'ew.After 105 ew.Ferry grip',
       'ew.After 125 ew.Fact HQ01.Overgestoken 0', 'ew.After 125 ew.Fact HQ01.TouwVastgehouden 0', 'ew.After 126 ew.Ferry start zelf',
       'ew.After 127 ew.Ferry row', 'ew.After 129 ew.Ferry overgeven', 'ew.After 150 ew.Ferry grip', 'ew.After 172 quit'
Start-Process -Wait -FilePath (Join-Path $Engine 'Engine\Binaries\Win64\UnrealEditor.exe') -ArgumentList @(
    "`"$(Join-Path $Repo 'ExoWorld.uproject')`"", $Kaart, '-game', '-nullrhi', '-unattended', '-nosound', '-nosplash',
    "`"-ExecCmds=$($c4 -join ',')`"", "-abslog=`"$Log4`"") | Out-Null
$checks4 = @(
    @('roeislag 10 \(60 m van 60\)', 'roeien A: zelf de hele vaart geroeid'),
    @('Moe\? Zeg het maar', 'roeien B: Berend biedt aan na stilstaan'),
    @('Berend neemt het roeien over \(na 3 slagen\)', 'roeien B: Berend neemt over (niet vast)'),
    @('Berend neemt het roeien over \(na 1 slagen\)', 'roeien C: overgeven met de knop'))
foreach ($c in $checks4) {
    $hit = Select-String -Path $Log4 -Pattern $c[0] -Quiet
    if (-not $hit) { $fout++ }
    Write-Host ("{0} {1}" -f $(if ($hit) { 'OK  ' } else { 'FOUT' }), $c[1])
}
$golven = @(Select-String -Path $Log4 -Pattern 'veer: terug aan de stoep').Count
if ($golven -lt 3) { $fout++ }
Write-Host ("{0} roeien: alle drie de vaarten terug aan de stoep ({1}/3)" -f $(if ($golven -ge 3) { 'OK  ' } else { 'FOUT' }), $golven)

# --- deel 5: tol BETALEN (T2/T8) + touw in de tas + feiten voor/na laden (T6), 2026-12-09 ---
# deel 2 nam het uitstel bij Gerlach; hier de andere keuze: de tolgaarder krijgt een stuiver (10 -> 9), vlag = 1.
$Log5 = $Log -replace '\.log$', '_tol.log'
$exec5 = 'ew.Fact HQ01.Gestart 0,ew.After 14 ew.Talk Berend_Veer,ew.After 16 ew.Talk Tolgaarder_Dijkpoort,' +
         'ew.After 17 ew.Fact TolBetaald_Dijkpoort,ew.After 18 ew.WalkTest 5140 -13400 800 90 9 poort,' +
         'ew.After 34 ew.Talk Touwslager_Markt,ew.After 35 ew.Inventory,ew.After 36 ew.Ferry start,ew.After 59 ew.Ferry grip,' +
         'ew.After 80 ew.WalkTest 42100 -57450 400 90 3 deur,ew.After 85 ew.Fact Verhaal.HQ,ew.After 85.5 ew.Inventory,' +
         'ew.After 86 ew.Load Quick,ew.After 108 ew.Fact Verhaal.HQ,ew.After 108.5 ew.Fact TolBetaald_Dijkpoort,ew.After 109 ew.Inventory,ew.After 111 quit'
Start-Process -Wait -FilePath (Join-Path $Engine 'Engine\Binaries\Win64\UnrealEditor.exe') -ArgumentList @(
    "`"$(Join-Path $Repo 'ExoWorld.uproject')`"", $Kaart, '-game', '-nullrhi', '-unattended', '-nosound', '-nosplash',
    "`"-ExecCmds=$exec5`"", "-abslog=`"$Log5`"") | Out-Null
$checks5 = @(
    @('Tolgaarder: 1 stuiver betaald \(over: 9\)', 'tol: een stuiver betaald'),
    @('Feit TolBetaald_Dijkpoort = 1', 'tol: vlag TolBetaald_Dijkpoort = 1'),
    @('Touwslager geeft 1 x Touw', 'touw: de touwslager geeft het touw'),
    @('^\s+1 x Touw', 'touw: in de tas (inventaris)'),
    @('veer: touw gemist \(1\), opnieuw vastgrijpen', 'golf: gemist -> opnieuw bij vastgrijpen'),
    @('veer: touw vastgehouden \(na 1 keer missen\)', 'golf: daarna wel vastgehouden'))
foreach ($c in $checks5) {
    $hit = Select-String -Path $Log5 -Pattern $c[0] -Quiet
    if (-not $hit) { $fout++ }
    Write-Host ("{0} {1}" -f $(if ($hit) { 'OK  ' } else { 'FOUT' }), $c[1])
}
# voor en na laden: Verhaal.HQ = 1 (2x), tolvlag en touw blijven
$hq = @(Select-String -Path $Log5 -Pattern 'Feit Verhaal\.HQ = 1').Count
$touw = @(Select-String -Path $Log5 -Pattern '^\s+1 x Touw').Count
$okL = ($hq -ge 2) -and ($touw -ge 3)
if (-not $okL) { $fout++ }
Write-Host ("{0} laden: Verhaal.HQ = 1 voor en na laden ({1}/2), touw in de tas na touwslager/klaar/laden ({2}/3)" -f $(if ($okL) { 'OK  ' } else { 'FOUT' }), $hq, $touw)

# --- deel 6: "eerlijk praten of wegkijken" op de schuit (QUESTS HQ01 keuze 2, 2026-12-09) ---
# vaart 1: eerlijk kiezen -> HQ01.Eerlijk = 1; vaart 2: niets kiezen -> na 8 s wegkijken = 2
$Log6 = $Log -replace '\.log$', '_eerlijk.log'
$exec6 = 'ew.Fact HQ01.Gestart 1,ew.Fact HQ01.BerendGesproken 1,ew.Fact HQ01.PoortDoor 1,ew.Fact HQ01.Touw 1,ew.After 12 ew.Ferry start,' +
         'ew.After 20.5 ew.Ferry eerlijk,ew.After 21 ew.Fact HQ01.Eerlijk,ew.After 30 ew.Ferry grip,' +
         'ew.After 50 ew.Fact HQ01.Overgestoken 0,ew.After 50 ew.Fact HQ01.TouwVastgehouden 0,ew.After 50 ew.Fact HQ01.Eerlijk 0,' +
         'ew.After 51 ew.Ferry start,ew.After 75 ew.Fact HQ01.Eerlijk,ew.After 76 ew.Ferry grip,ew.After 98 quit'
Start-Process -Wait -FilePath (Join-Path $Engine 'Engine\Binaries\Win64\UnrealEditor.exe') -ArgumentList @(
    "`"$(Join-Path $Repo 'ExoWorld.uproject')`"", $Kaart, '-game', '-nullrhi', '-unattended', '-nosound', '-nosplash',
    "`"-ExecCmds=$exec6`"", "-abslog=`"$Log6`"") | Out-Null
$checks6 = @(
    @('Berend begint over het veer \(keuze open\)', 'gesprek: Berend begint over het veer'),
    @('gesprek gekozen: eerlijk praten', 'gesprek: eerlijk praten gekozen'),
    @('Feit HQ01\.Eerlijk = 1', 'gesprek: HQ01.Eerlijk = 1'),
    @('gesprek gekozen: wegkijken', 'gesprek: niets gekozen -> wegkijken'),
    @('Feit HQ01\.Eerlijk = 2', 'gesprek: HQ01.Eerlijk = 2'))
foreach ($c in $checks6) {
    $hit = Select-String -Path $Log6 -Pattern $c[0] -Quiet
    if (-not $hit) { $fout++ }
    Write-Host ("{0} {1}" -f $(if ($hit) { 'OK  ' } else { 'FOUT' }), $c[1])
}

$geladen = Select-String -Path $Log -Pattern 'quests: \d+ geladen' -Quiet
if (-not $geladen) { $fout++; Write-Host 'FOUT questsysteem niet geladen (Config/EWQuests.json)' }
Write-Host ("Missietest HQ01: {0} ({1} fouten). Logs: {2} en {3}" -f $(if ($fout) { 'ROOD' } else { 'GROEN' }), $fout, $Log, $Log2)
exit [int]($fout -gt 0)
