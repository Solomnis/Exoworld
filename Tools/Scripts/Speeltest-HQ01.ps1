<#
.SYNOPSIS
  Speeltest HQ01 (order 002, TEST stap 8-11) met echte invoer (v1.0, 2026-12-09, OORDEEL_v09 punt 2): de hele quest in
  één stuk. Lopen = WalkTest per stuk (looppas, botsing echt, 0,5 s tussen de stukken); praten = naar de NPC toe
  (`ew.Approach`, laatste 1-2 m, afstand in het log) en dan de toets E (`ew.Key E`: Enhanced Input, focus, prompt);
  de veer helemaal met E (instappen, roeien, gesprek, vasthouden). Leestijd na elk gesprek. Foto's met interface
  (`ew.ShotUI`). Tijden per spelerseis S1-S6 uit het log:
  S1 start -> opdracht (stap 2) · S2 -> door de poort (stap 3) · S3 -> touw + terug, instappen (veer begint) ·
  S4 -> de golf · S5 -> vastgehouden · S6 -> klaar (stap 7).
  A = de gewone run: tol betalen, terug over het veerpad, zelf roeien, eerlijk praten, meteen vasthouden.
  B = de "foute" run: na Berend de verkeerde kant op tot hij je ophaalt, uitstel bij Gerlach, terug langs de kade,
      3 slagen en dan niets (Berend neemt over), niets zeggen (= wegkijken), de eerste golf missen.
.EXAMPLE
  .\Speeltest-HQ01.ps1 -Variant A            # verpakte build van vandaag
  .\Speeltest-HQ01.ps1 -Variant A -Editor    # editor -game (BOUW; stad wordt ongekookt opgebouwd)
#>
param([ValidateSet('A', 'B')][string]$Variant = 'A',
      [string]$Exe = ('E:\Builds\Exoworld_{0}\Windows\ExoWorld.exe' -f (Get-Date -Format 'yyyy-MM-dd')),
      [string]$AlleenLog = '',   # een eerder log opnieuw uitlezen (zonder te spelen)
      [switch]$Editor)
$ErrorActionPreference = 'Stop'
[System.Threading.Thread]::CurrentThread.CurrentCulture = [cultureinfo]::InvariantCulture
$Repo = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$Kaart = '/Game/Exoworld/Maps/Era1500/L_Hattem_1535'
$Log = if ($AlleenLog) { $AlleenLog } else { Join-Path $env:TEMP ("ew_speeltest_hq01_{0}_{1}.log" -f $Variant, (Get-Date -Format yyyyMMdd_HHmmss)) }
$Snelheid = 450.0
# 3 s stil na elk loopstuk: ew.After telt echte tijd en met 0,5 s liepen stukken na een trage frame door elkaar (speler in het water, 2026-12-09)
$Pauze = 3.0

# routes (zelfde punten als Test-Route-HQ01.ps1)
$rd = @(@(201750, 499325), @(201740, 499260), @(201710, 499220), @(201680, 499155), @(201650, 499125), @(201590, 499155),
        @(201520, 499140), @(201485, 499080), @(201450, 498990), @(201382, 498930))
$veerpad = @($rd | ForEach-Object { , @((($_[0] - 201330) * 100.0), ((498760 - $_[1]) * 100.0)) })
$kade = @(@(42000.0, -56500.0), @(42200.0, -52600.0), @(43100.0, -50700.0), @(43100.0, -47300.0), @(41400.0, -44400.0), @(36000.0, -38700.0), @(35800.0, -35900.0), @(30900.0, -35200.0), @(27400.0, -37000.0), @(23900.0, -37000.0), @(23100.0, -36900.0), @(22600.0, -36700.0), @(21800.0, -36100.0), @(18400.0, -32700.0), @(17200.0, -29100.0), @(16800.0, -23800.0), @(15000.0, -22000.0), @(12000.0, -23000.0), @(5200.0, -17000.0))
$poort = @(5140.0, -13400.0)
$stad = @(@(5100.0, -10200.0), @(5125.0, -4625.0), @(5725.0, -1875.0))

$script:t = 10.0
$script:cmds = @('ew.Fact HQ01.Gestart 0', 'ew.InteractDebug 2')
$script:lopen = 0.0
function Add-Do([string]$c, [double]$wacht = 1.0) { $script:cmds += ('ew.After {0} {1}' -f $script:t, $c); $script:t += $wacht }
function Add-Walk($pts, [string]$naam) {
    for ($i = 0; $i -lt $pts.Count - 1; $i++) {
        $a = $pts[$i]; $b = $pts[$i + 1]
        $dx = $b[0] - $a[0]; $dy = $b[1] - $a[1]; $len = [Math]::Sqrt($dx * $dx + $dy * $dy)
        $dur = [Math]::Round($len / $Snelheid, 1)
        Add-Do ('ew.WalkTest {0} {1} 900 {2:0.0} {3} {4}{5}' -f $a[0], $a[1], ([Math]::Atan2($dy, $dx) * 180 / [Math]::PI), $dur, $naam, $i) ($dur + $Pauze)
        $script:lopen += $dur
    }
}
$script:nShot = 0
function Add-Shot([string]$wat) { Add-Do ('ew.ShotUI {0}_{1:00}_{2}' -f $Variant, $script:nShot, $wat) 0.3; $script:nShot++ }
# ew.After telt echte tijd: na een trage frame vallen opdrachten samen; E pas 2 s na het aanlopen (anders nog geen focus, 2026-12-09)
function Add-Talk([string]$profiel, [double]$lezen) { Add-Do "ew.Approach $profiel 150" 2.0; Add-Do 'ew.Key E' 1.2; Add-Shot $profiel.Split('_')[0].ToLower(); $script:t += $lezen }

$heen = @($veerpad) + , $poort
$tolhuis = @(4800.0, -12300.0)    # tolgaarder staat ~15 m binnen de Dijkpoort (4555, -11939; ew.Approach-log 2026-12-09)
$terug = if ($Variant -eq 'A') { @($veerpad) + , $poort } else { @($kade) + , $poort }
[array]::Reverse($terug)
$naarStad = @(, $poort) + $stad
$uitStad = @($naarStad); [array]::Reverse($uitStad)
$naarSchuit = @(@(42000.0, -56500.0), @(42790.0, -57150.0), @(42790.0, -57900.0))   # de stoep op langs de rand: Berend staat midden op de stoep (speeltest 2026-12-09)

Add-Do 'ew.Quest' 2
Add-Shot 'start'
Add-Talk 'Berend_Veer' 11                      # opdracht: twee regels
if ($Variant -eq 'B') {
    # fout: de verkeerde kant op (landinwaarts, weg van de stad: +X) en treuzelen tot Berend je ophaalt (testwaarde 20 s)
    Add-Do 'ew.QuestFetchSeconds 20' 0.5
    Add-Do 'ew.WalkTest 42600 -57000 900 0 8 weg' 30
    Add-Shot 'opgehaald'; Add-Do 'ew.QuestFetchSeconds 0' 0.5
}
Add-Walk $heen 'heen'
if ($Variant -eq 'A') { Add-Walk @($poort, $tolhuis) 'tol'; Add-Talk 'Tolgaarder_Dijkpoort' 5; Add-Walk @($tolhuis, $stad[0]) 'poortin' }
else { Add-Talk 'Poortwachter_Dijkpoort' 7; Add-Walk @($poort, $stad[0]) 'poortin' }
Add-Walk $stad 'stad'
Add-Talk 'Touwslager_Markt' 6
Add-Do 'ew.Inventory' 0.5
Add-Walk $uitStad 'uitstad'
Add-Walk $terug 'terug'
Add-Walk $naarSchuit 'stoep'
Add-Do 'ew.LookAt 42980 -57920 250' 1.5              # naar het instappunt van de schuit kijken (muis); WalkTest draait alleen het lichaam
Add-Shot 'instappen'
Add-Do 'ew.Key E' 2.5                                  # "Zelf roeien"
if ($Variant -eq 'A') {
    # elke 1,5 s E: roeien; tijdens Berends gesprek is E bij Berend "Eerlijk praten"; bij de golf "Vasthouden"
    for ($k = 0; $k -lt 22; $k++) { Add-Do 'ew.Key E' 1.5; if ($k -in 3, 9, 14) { Add-Shot "vaart$k" } }
} else {
    for ($k = 0; $k -lt 3; $k++) { Add-Do 'ew.Key E' 1.5 }
    $script:t += 40                                    # niets doen: Berend biedt aan (12 s), neemt over (25 s); niets zeggen = wegkijken
    Add-Shot 'vaart_berend'
    $script:t += 8                                     # eerste golf missen (5 s), dan vasthouden
    for ($k = 0; $k -lt 4; $k++) { Add-Do 'ew.Key E' 1.5 }
}
Add-Shot 'golf'
$script:t += 16                                        # terug naar de stoep (Berend roeit)
Add-Do 'ew.WalkTest 42100 -57450 400 90 3 deur' 5
Add-Shot 'einde'; Add-Do 'ew.Quest' 1; Add-Do 'ew.Inventory' 1; Add-Do 'ew.Fact Verhaal.HQ' 1
Add-Do 'ew.Save SpeeltestHQ01' 3; Add-Do 'ew.Load SpeeltestHQ01' 25; Add-Do 'ew.Quest' 1; Add-Do 'ew.Fact Verhaal.HQ' 2
Add-Do 'quit' 0

$shotDir = if ($Editor) { Join-Path $Repo 'Saved\Screenshots\UI' } else { Join-Path (Split-Path $Exe) 'ExoWorld\Saved\Screenshots\UI' }
if (-not $AlleenLog) {
    Remove-Item (Join-Path $shotDir "$($Variant)_*.png") -ErrorAction SilentlyContinue
    Get-Process ExoWorld -ErrorAction SilentlyContinue | Stop-Process -Force
    $common = @($Kaart, '-windowed', '-ResX=1600', '-ResY=900', '-unattended', '-nosound', "`"-ExecCmds=$($script:cmds -join ',')`"", "-abslog=`"$Log`"")
    if ($Editor) {
        Start-Process -Wait -FilePath 'C:\Program Files (x86)\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe' -ArgumentList (@("`"$(Join-Path $Repo 'ExoWorld.uproject')`"", '-game') + $common) | Out-Null
    } else {
        Start-Process -Wait -FilePath $Exe -ArgumentList ($common + '-dpcvars=g.TimeoutForBlockOnRenderFence=600000') | Out-Null
        Get-Process ExoWorld -ErrorAction SilentlyContinue | Stop-Process -Force
    }
}

# tijd per spelerseis S1-S6: eerste logregel van elk ijkpunt
function Get-Stamp([string]$pat) {
    $m = Select-String -Path $Log -Pattern $pat | Select-Object -First 1
    if (-not $m) { return $null }
    if ($m.Line -match '^\[(\d{4})\.(\d\d)\.(\d\d)-(\d\d)\.(\d\d)\.(\d\d):(\d{3})\]') {
        return [datetime]::new([int]$Matches[1], [int]$Matches[2], [int]$Matches[3], [int]$Matches[4], [int]$Matches[5], [int]$Matches[6], [int]$Matches[7])
    }
    return $null
}
$punten = @(@('start', 'quest HQ01: stap 1/6'), @('S1', 'quest HQ01: stap 2/6'), @('S2', 'quest HQ01: stap 3/6'),
            @('S3', 'veer: oversteek begint'), @('S4', 'veer: de golf komt'), @('S5', 'veer: touw vastgehouden'), @('S6', 'quest HQ01: stap 7/6'))
$stamps = @($punten | ForEach-Object { Get-Stamp $_[1] })
Write-Host ("Speeltest HQ01 {0}{1}: script {2:N1} min, waarvan {3:N1} min lopen. Log: {4}" -f $Variant, $(if ($Editor) { ' (editor)' } else { '' }), ($script:t / 60), ($script:lopen / 60), $Log)
for ($i = 1; $i -lt $punten.Count; $i++) {
    if ($stamps[$i] -and $stamps[$i - 1]) {
        # loopstukken in dit stuk tellen: elk had $Pauze s testpauze die een speler niet heeft
        $n = @(Select-String -Path $Log -Pattern '\[EW\] WalkTest ' | Where-Object {
            $_.Line -match '^\[(\d{4})\.(\d\d)\.(\d\d)-(\d\d)\.(\d\d)\.(\d\d):(\d{3})\]' -and
            ($ts = [datetime]::new([int]$Matches[1], [int]$Matches[2], [int]$Matches[3], [int]$Matches[4], [int]$Matches[5], [int]$Matches[6], [int]$Matches[7])) -gt $stamps[$i - 1] -and $ts -le $stamps[$i] }).Count
        $raw = ($stamps[$i] - $stamps[$i - 1]).TotalMinutes
        Write-Host ("  {0}: {1:N1} min (zonder {2} testpauzes: {3:N1} min)" -f $punten[$i][0], $raw, $n, [Math]::Max(0.0, $raw - $n * $Pauze / 60.0))
    } else { Write-Host ("  {0}: NIET GEHAALD" -f $punten[$i][0]) }
}
if ($stamps[0] -and $stamps[-1]) { Write-Host ("  totaal: {0:N1} min" -f ($stamps[-1] - $stamps[0]).TotalMinutes) }
foreach ($p in 'ew.Approach', 'ophalen bij stap', 'veer: ', 'Ondertitel:', 'Verhaal.HQ =|HQ01.Eerlijk|TolBetaald') {
    Select-String -Path $Log -Pattern $p | Where-Object { $_.Line -notmatch 'ew.After|Warning: \s' } | Select-Object -First 8 |
        ForEach-Object { $l = $_.Line -replace '^\[[^\]]*\]\[[^\]]*\]LogExoworld: Display: ', ''; '  ' + $l.Substring(0, [Math]::Min(160, $l.Length)) }
}

# foto's (met interface) naar docs/orders/002 als jpg
$doel = Join-Path $Repo 'docs\orders\002'
foreach ($f in @(Get-ChildItem $shotDir -Filter "$($Variant)_*.png" -ErrorAction SilentlyContinue | Sort-Object Name)) {
    $out = Join-Path $doel ("test_v10_{0}.jpg" -f $f.BaseName)
    python -c "import sys;from PIL import Image;im=Image.open(sys.argv[1]).convert('RGB');im.thumbnail((1280,1280));im.save(sys.argv[2],quality=85)" $f.FullName $out
    Write-Host "  foto $out"
}
