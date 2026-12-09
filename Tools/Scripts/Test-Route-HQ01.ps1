<#
  Looptest HQ01 (order 002, BOUW v0.9 punt 1): de speler loopt (normale looppas, ew.WalkTest) het veerpad af, stuk voor
  stuk: stoep -> veerpad -> Dijkpoort -> markt (of terug met -Terug). Per stuk: gelopen afstand tegen de lengte van het stuk
  (< 90 % = VAST: botst ergens tegen) en de hoogte aan het eind (midden van de speler onder z 150 cm = zwemt: in het water of de gracht).
  Elk stuk begint op zijn eigen beginpunt (teleport), dus een fout in één stuk verbergt de rest niet.
  Waarom geen ew.TestRoute: die bewoog de speler headless niet (2026-12-08, 0 cm in 4 s; WalkTest wel 18 m) -> verfijnpunt.
  Punten: VEERPAD_HQ01 uit Tools/Terrain/build_hattem_landmask.py (RD -> UE: x=(rd_x-201330)*100, y=(498760-rd_y)*100).
  Met -Perf (T10, 2026-12-09): CSV-profiel van de hele wandeling (CsvProfile Start/Stop), renderprofiel -Profile,
  2560x1440 in een venster, vsync uit; samenvatting via analyze_perf_csv.py naar docs/perf/.
  Met -Kade (punt 1e, 2026-12-09): stoep -> Dijkpoortbrug langs de westoever van de oude arm in plaats van het veerpad
  (punten uit Tools/Scripts/route_hq01_kade.py, stoep eerst); de stad daarna is gelijk.
  Gebruik: .\Test-Route-HQ01.ps1 [-Terug] [-Kade] [-Exe <verpakte ExoWorld.exe>] [-Perf]   (stad en botsing alleen betrouwbaar met -Exe:
  ongekookt -game bouwt meshes bij het laden, dan staat de stad er nog niet en loop je door huizen, VERFIJNEN 2026-12-09)
#>
param([switch]$Terug, [string]$Exe = '', [switch]$Perf, [string]$Profile = 'DoelPC', [switch]$Kade, [string[]]$ExtraArgs = @())
$ErrorActionPreference = 'Stop'
[System.Threading.Thread]::CurrentThread.CurrentCulture = [cultureinfo]::InvariantCulture   # decimaalpunt: een komma splitst ExecCmds
$Repo = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$Engine = 'C:\Program Files (x86)\UE_5.8'
$Kaart = '/Game/Exoworld/Maps/Era1500/L_Hattem_1535'
$Log = Join-Path $env:TEMP "ew_route_hq01_$(Get-Date -Format yyyyMMdd_HHmmss).log"
$Snelheid = 450.0     # cm/s, gemeten looppas (WalkTest 2026-12-08: 427-457)

$rd = @(@(201750, 499325), @(201740, 499260), @(201710, 499220), @(201680, 499155), @(201650, 499125), @(201590, 499155),
        @(201520, 499140), @(201485, 499080), @(201450, 498990), @(201382, 498930))
$pts = @($rd | ForEach-Object { , @((($_[0] - 201330) * 100.0), ((498760 - $_[1]) * 100.0)) })
if ($Kade) { $pts = @(@(42000.0, -56500.0), @(42200.0, -52600.0), @(43100.0, -50700.0), @(43100.0, -47300.0), @(41400.0, -44400.0), @(36000.0, -38700.0), @(35800.0, -35900.0), @(30900.0, -35200.0), @(27400.0, -37000.0), @(23900.0, -37000.0), @(23100.0, -36900.0), @(22600.0, -36700.0), @(21800.0, -36100.0), @(18400.0, -32700.0), @(17200.0, -29100.0), @(16800.0, -23800.0), @(15000.0, -22000.0), @(12000.0, -23000.0), @(5200.0, -17000.0)) }   # route_hq01_kade.py + laatste stuk veerpad naar de brug
# binnen de muren langs de straat naar de klantkant van de touwslagerskraam (Tools/Scripts/route_hq01_straten.py; de oude
# rechte lijn poort -> markt liep in de weekbuild tegen een huis, 2026-12-09)
$pts += , @(5140.0, -13400.0)    # buiten de Dijkpoort
$pts += , @(5100.0, -10200.0)    # net binnen de poort
$pts += , @(5125.0, -4625.0)
$pts += , @(5725.0, -1875.0)     # touwslager
if ($Terug) { [array]::Reverse($pts) }

$t = 12.0; $cmds = @("ew.Fact TolBetaald_Dijkpoort 2", "ew.After 10 ew.Fact HQ01.BerendGesproken 1"); $stukken = @()
if ($Perf) { $cmds = @("ew.RenderProfile $Profile", 'r.VSync 0', 't.MaxFPS 0') + $cmds + @('ew.After 11.5 CsvProfile Start') }
for ($i = 0; $i -lt $pts.Count - 1; $i++) {
    $a = $pts[$i]; $b = $pts[$i + 1]
    $dx = $b[0] - $a[0]; $dy = $b[1] - $a[1]; $len = [Math]::Sqrt($dx * $dx + $dy * $dy)
    $yaw = [Math]::Atan2($dy, $dx) * 180 / [Math]::PI
    $dur = [Math]::Round($len / $Snelheid, 1)
    $cmds += ('ew.After {0} ew.WalkTest {1} {2} 900 {3:0.0} {4} s{5}' -f $t, $a[0], $a[1], $yaw, $dur, $i)
    $stukken += [pscustomobject]@{ Nr = $i; Lengte = $len; Duur = $dur; DoelX = $b[0]; DoelY = $b[1] }
    $t += $dur + 3
}
if ($Perf) { $cmds += "ew.After $([int]$t - 1) ew.DrawStats"; $cmds += "ew.After $([int]$t) CsvProfile Stop" }   # DrawStats: wat tekent er bij de touwslager (T10)
$cmds += "ew.After $([int]$t + 3) quit"
$res = if ($Perf) { @('-ResX=2560', '-ResY=1440') } else { @('-ResX=1280', '-ResY=720') }
$csvDirs = @((Join-Path $Repo 'Saved\Profiling\CSV'), (Join-Path $env:LOCALAPPDATA 'UnrealEngine\5.8\Saved\Profiling\CSV'))
if ($Exe) { $csvDirs += Join-Path (Split-Path $Exe) 'ExoWorld\Saved\Profiling\CSV' }
$csvVoor = @(Get-ChildItem $csvDirs -Filter *.csv -Recurse -ErrorAction SilentlyContinue | ForEach-Object FullName)
if ($Exe) {
    $argList = @($Kaart, '-windowed', '-dpcvars=g.TimeoutForBlockOnRenderFence=600000') + $res + @('-unattended', '-nosound', "`"-ExecCmds=$($cmds -join ',')`"", "-abslog=`"$Log`"") + $ExtraArgs
    Start-Process -Wait -FilePath $Exe -ArgumentList $argList | Out-Null
} else {
    $argList = @("`"$(Join-Path $Repo 'ExoWorld.uproject')`"", $Kaart, '-game', '-nullrhi', '-unattended', '-nosound', '-nosplash',
                 "`"-ExecCmds=$($cmds -join ',')`"", "-abslog=`"$Log`"")
    Start-Process -Wait -FilePath (Join-Path $Engine 'Engine\Binaries\Win64\UnrealEditor.exe') -ArgumentList $argList | Out-Null
}

$fout = 0; $totaal = 0.0; $tijd = 0.0
foreach ($s in $stukken) {
    $m = Select-String -Path $Log -Pattern "WalkTest s$($s.Nr): (-?\d+) cm rechtuit .* eind X=(-?[\d.]+) Y=(-?[\d.]+) Z=(-?[\d.]+)" | Select-Object -First 1
    if (-not $m) { $fout++; Write-Host ("FOUT stuk {0}: geen meting" -f $s.Nr); continue }
    $along = [double]$m.Matches[0].Groups[1].Value; $z = [double]$m.Matches[0].Groups[4].Value
    $deel = $along / $s.Lengte; $nat = $z -lt 150    # z = midden van de capsule (~90 cm boven de voeten); zwemmen ~ waterspiegel 50
    # elk stuk begint stil: optrekken kost ~1-2 m, dus een kort stuk (bochten langs de kade) mag 2,5 m tekort komen
    $ex = [double]$m.Matches[0].Groups[2].Value; $ey = [double]$m.Matches[0].Groups[3].Value
    $bijDoel = [Math]::Sqrt([Math]::Pow($ex - $s.DoelX, 2) + [Math]::Pow($ey - $s.DoelY, 2)) -le 300   # al op het eindpunt (vorig stuk schoot door)
    $ok = (($deel -ge 0.9) -or ($along -ge $s.Lengte - 250) -or $bijDoel) -and -not $nat
    if (-not $ok) { $fout++ }
    $totaal += $s.Lengte; $tijd += $s.Duur
    Write-Host ("{0} stuk {1,2}: {2,5:0} m, gelopen {3,4:0} % in {4,4:0.0} s, eind z {5,4:0} cm{6}" -f $(if ($ok) { 'OK  ' } else { 'FOUT' }),
        $s.Nr, ($s.Lengte / 100), ($deel * 100), $s.Duur, $z, $(if ($nat) { '  (IN HET WATER)' } else { '' }))
}
Write-Host ("Looptest HQ01 {0}{5}: {1:0} m, ~{2:0.0} min lopen; {3}. Log: {4}" -f $(if ($Terug) { 'terug' } else { 'heen' }),
    ($totaal / 100), ($tijd / 60), $(if ($fout) { "$fout FOUT" } else { 'GEHAALD' }), $Log, $(if ($Kade) { ' (kade)' } else { '' }))
if ($Perf) {
    $csv = Get-ChildItem $csvDirs -Filter *.csv -Recurse -ErrorAction SilentlyContinue | Where-Object { $csvVoor -notcontains $_.FullName } |
           Sort-Object LastWriteTime | Select-Object -Last 1
    if (-not $csv) { Write-Host "FOUT geen CSV-profiel gevonden in $($csvDirs -join ', ')"; exit 1 }
    $vram = Join-Path $env:TEMP 'ew_vram_leeg.csv'; 'time,vram_mib' | Set-Content $vram -Encoding utf8
    $naam = $(if ($Kade) { 'kade_' } else { '' }) + $(if ($Terug) { 'terug' } else { 'heen' })
    $out = Join-Path $Repo ("docs\perf\{0}_route_hq01_{1}_{2}.md" -f (Get-Date -Format 'yyyy-MM-dd_HHmm'), $naam, $Profile)
    $bouw = if ($Exe) { "verpakte build ``$Exe`` (Development, gekookt)" } else { 'editor-build met `-game` (Development, niet gecookt)' }
    python -I (Join-Path $PSScriptRoot 'analyze_perf_csv.py') $csv.FullName $vram $out --warmup 0 --profile $Profile --map "$Kaart (route HQ01)" --res 2560x1440 --build $bouw
    Write-Host "Prestatie: $out (CSV $($csv.FullName))"
}
exit [int]($fout -gt 0)
