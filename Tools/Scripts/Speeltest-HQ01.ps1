<#
.SYNOPSIS
  Speeltest HQ01 (order 002, TEST stap 8-11, 2026-12-09): de hele quest in één stuk in de verpakte build, met echt
  lopen (WalkTest per stuk, looppas), gesprekken, tol, touwslager, terug, veer, golf, deur, opslaan en laden.
  Foto's (HighResShot) bij de belangrijke momenten en de tijd per queststap uit het log.
  A = de gewone run: tol betalen, terug over het veerpad, eerlijk praten, touw vasthouden.
  B = de "foute" run: na Berend de verkeerde kant op tot hij je ophaalt, uitstel bij Gerlach (geen tol),
      terug langs de kade, wegkijken.
  Beperking (eerlijk): praten gaat via `ew.Talk` en de veer via `ew.Ferry` (geen toetsaanslagen in een script); lopen
  is echt (botsing, hellingen, stad). Tussen de stukken staat de speler 3 s stil (zoals de looptest).
.EXAMPLE
  .\Speeltest-HQ01.ps1 -Variant A
#>
param([ValidateSet('A', 'B')][string]$Variant = 'A',
      [string]$Exe = ('E:\Builds\Exoworld_{0}\Windows\ExoWorld.exe' -f (Get-Date -Format 'yyyy-MM-dd')),
      [string]$AlleenLog = '')   # een eerder log opnieuw uitlezen (zonder te spelen)
$ErrorActionPreference = 'Stop'
[System.Threading.Thread]::CurrentThread.CurrentCulture = [cultureinfo]::InvariantCulture
$Repo = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$Kaart = '/Game/Exoworld/Maps/Era1500/L_Hattem_1535'
$Log = if ($AlleenLog) { $AlleenLog } else { Join-Path $env:TEMP ("ew_speeltest_hq01_{0}_{1}.log" -f $Variant, (Get-Date -Format yyyyMMdd_HHmmss)) }
$Snelheid = 450.0

# routes (zelfde punten als Test-Route-HQ01.ps1)
$rd = @(@(201750, 499325), @(201740, 499260), @(201710, 499220), @(201680, 499155), @(201650, 499125), @(201590, 499155),
        @(201520, 499140), @(201485, 499080), @(201450, 498990), @(201382, 498930))
$veerpad = @($rd | ForEach-Object { , @((($_[0] - 201330) * 100.0), ((498760 - $_[1]) * 100.0)) })
$kade = @(@(42000.0, -56500.0), @(42200.0, -52600.0), @(43100.0, -50700.0), @(43100.0, -47300.0), @(41400.0, -44400.0), @(36000.0, -38700.0), @(35800.0, -35900.0), @(30900.0, -35200.0), @(27400.0, -37000.0), @(23900.0, -37000.0), @(23100.0, -36900.0), @(22600.0, -36700.0), @(21800.0, -36100.0), @(18400.0, -32700.0), @(17200.0, -29100.0), @(16800.0, -23800.0), @(15000.0, -22000.0), @(12000.0, -23000.0), @(5200.0, -17000.0))
$poort = @(5140.0, -13400.0)
$stad = @(@(5100.0, -10200.0), @(5125.0, -4625.0), @(5725.0, -1875.0))

$script:t = 10.0
$script:cmds = @('ew.Fact HQ01.Gestart 0')
$script:lopen = 0.0
function Add-Do([string]$c, [double]$wacht = 1.0) { $script:cmds += ('ew.After {0} {1}' -f $script:t, $c); $script:t += $wacht }
function Add-Walk($pts, [string]$naam) {
    for ($i = 0; $i -lt $pts.Count - 1; $i++) {
        $a = $pts[$i]; $b = $pts[$i + 1]
        $dx = $b[0] - $a[0]; $dy = $b[1] - $a[1]; $len = [Math]::Sqrt($dx * $dx + $dy * $dy)
        $dur = [Math]::Round($len / $Snelheid, 1)
        Add-Do ('ew.WalkTest {0} {1} 900 {2:0.0} {3} {4}{5}' -f $a[0], $a[1], ([Math]::Atan2($dy, $dx) * 180 / [Math]::PI), $dur, $naam, $i) ($dur + 3)
        $script:lopen += $dur
    }
}
function Add-Shot([string]$wat) { Add-Do "ew.Fact FOTO_$wat" 0.2; Add-Do 'HighResShot 1' 1.5 }

$heen = @($veerpad) + , $poort
$terug = if ($Variant -eq 'A') { @($veerpad) + , $poort } else { @($kade) + , $poort }
[array]::Reverse($terug)
$naarStad = @(, $poort) + $stad
$uitStad = @($naarStad); [array]::Reverse($uitStad)

Add-Do 'ew.Quest' 3
Add-Shot 'start_stoep'
Add-Do 'ew.Talk Berend_Veer' 3; Add-Shot 'berend'; Add-Do 'ew.Quest' 6
if ($Variant -eq 'B') {
    # fout: de verkeerde kant op (landinwaarts, weg van de stad: +X) en blijven treuzelen tot Berend je ophaalt.
    # (Niet naar de brug: daar is de ophaalplek van stap 2 zelf -> "overgeslagen, 9 m van de plek", eerste run B 2026-12-09.)
    Add-Do 'ew.QuestFetchSeconds 20' 0.5
    Add-Do 'ew.WalkTest 42600 -57000 900 0 8 weg' 32
    Add-Shot 'opgehaald'; Add-Do 'ew.QuestFetchSeconds 0' 0.5; Add-Do 'ew.Quest' 1
}
Add-Walk $heen 'heen'
if ($Variant -eq 'A') { Add-Do 'ew.Talk Tolgaarder_Dijkpoort' 2; Add-Do 'ew.Fact TolBetaald_Dijkpoort' 3 }
else { Add-Do 'ew.Talk Poortwachter_Dijkpoort' 5 }
Add-Shot 'poort'; Add-Do 'ew.Quest' 1
Add-Walk $naarStad 'stad'
Add-Do 'ew.WalkTest 5725 -1875 900 0 0.4 kraam' 3   # klantkant van kraam 7, gezicht naar de touwslager (+X, 3 m; setup_hq01_veer.py)
Add-Do 'ew.Talk Touwslager_Markt' 3; Add-Shot 'touwslager'; Add-Do 'ew.Inventory' 1; Add-Do 'ew.Quest' 5
Add-Walk $uitStad 'uitstad'
Add-Walk $terug 'terug'
Add-Shot 'terug_stoep'; Add-Do 'ew.Quest' 1
Add-Do 'ew.Ferry start' 8.5
Add-Do ('ew.Ferry {0}' -f $(if ($Variant -eq 'A') { 'eerlijk' } else { 'wegkijken' })) 1
Add-Do 'ew.Fact HQ01.Eerlijk' 4; Add-Shot 'vaart'
Add-Do 'ew.Ferry grip' 2; Add-Shot 'golf'; Add-Do 'ew.Quest' 18
Add-Do 'ew.WalkTest 42100 -57450 400 90 3 deur' 6
Add-Shot 'einde'; Add-Do 'ew.Quest' 1; Add-Do 'ew.Inventory' 1; Add-Do 'ew.Fact Verhaal.HQ' 1
Add-Do 'ew.Save SpeeltestHQ01' 3; Add-Do 'ew.Load SpeeltestHQ01' 25; Add-Do 'ew.Quest' 1; Add-Do 'ew.Fact Verhaal.HQ' 2
Add-Do 'quit' 0

$shotDir = Join-Path (Split-Path $Exe) 'ExoWorld\Saved\Screenshots\Windows'
$voor = @(Get-ChildItem $shotDir -Filter *.png -ErrorAction SilentlyContinue | ForEach-Object FullName)
if ($AlleenLog) { $sinds = (Get-Item $AlleenLog).CreationTime; $voor = @(Get-ChildItem $shotDir -Filter *.png | Where-Object { $_.LastWriteTime -lt $sinds } | ForEach-Object FullName) }
else {
Get-Process ExoWorld -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Process -Wait -FilePath $Exe -ArgumentList @($Kaart, '-windowed', '-ResX=1600', '-ResY=900', '-unattended', '-nosound',
    '-dpcvars=g.TimeoutForBlockOnRenderFence=600000', "`"-ExecCmds=$($script:cmds -join ',')`"", "-abslog=`"$Log`"") | Out-Null
Get-Process ExoWorld -ErrorAction SilentlyContinue | Stop-Process -Force
}

# tijd per queststap: eerste regel "quest HQ01: stap N/6" per N, met de tijdstempel uit het log
$re = '^\[(\d{4})\.(\d\d)\.(\d\d)-(\d\d)\.(\d\d)\.(\d\d):(\d{3})\].*quest HQ01: stap (\d+)/6'
$wissels = [ordered]@{}
foreach ($m in (Select-String -Path $Log -Pattern $re)) {
    $g = $m.Matches[0].Groups
    $n = 'stap ' + $g[8].Value
    if (-not $wissels.Contains($n)) {
        $wissels[$n] = [datetime]::new([int]$g[1].Value, [int]$g[2].Value, [int]$g[3].Value, [int]$g[4].Value, [int]$g[5].Value, [int]$g[6].Value, [int]$g[7].Value)
    }
}
Write-Host ("Speeltest HQ01 {0}: {1:N1} min in het spel, waarvan {2:N1} min lopen (looppas). Log: {3}" -f $Variant, ($script:t / 60), ($script:lopen / 60), $Log)
$keys = @($wissels.Keys)
for ($i = 0; $i -lt $keys.Count; $i++) {
    $d = if ($i + 1 -lt $keys.Count) { ($wissels[$keys[$i + 1]] - $wissels[$keys[$i]]).TotalMinutes } else { [double]::NaN }
    Write-Host ("  {0}: {1}" -f $keys[$i], $(if ([double]::IsNaN($d)) { '-' } else { '{0:N1} min' -f $d }))
}
foreach ($p in 'opgehaald bij|ophalen bij stap', 'Ondertitel:', 'FOUT|Error|Ensure', 'gered|opgeslagen|geladen', 'HQ01.Eerlijk|Verhaal.HQ') {
    Select-String -Path $Log -Pattern $p | Select-Object -First 6 | ForEach-Object { '  ' + ($_.Line -replace '^\[[^\]]*\]\[[^\]]*\]', '').Substring(0, [Math]::Min(170, ($_.Line -replace '^\[[^\]]*\]\[[^\]]*\]', '').Length)) }
}

# foto's naar docs/orders/002 (jpg, 1280 breed), in de volgorde van de FOTO-regels
$nieuw = @(Get-ChildItem $shotDir -Filter *.png -ErrorAction SilentlyContinue | Where-Object { $voor -notcontains $_.FullName } | Sort-Object LastWriteTime)
$namen = @(Select-String -Path $Log -Pattern 'Feit FOTO_(\S+) ' | ForEach-Object { $_.Matches[0].Groups[1].Value })
$doel = Join-Path $Repo 'docs\orders\002'
for ($i = 0; $i -lt $nieuw.Count; $i++) {
    $naam = if ($i -lt $namen.Count) { $namen[$i] } else { "extra$i" }
    $out = Join-Path $doel ("test_v09_{0}_{1:00}_{2}.jpg" -f $Variant, $i, $naam)
    python -c "import sys;from PIL import Image;im=Image.open(sys.argv[1]).convert('RGB');im.thumbnail((1280,1280));im.save(sys.argv[2],quality=85)" $nieuw[$i].FullName $out
    Write-Host "  foto $out"
}
