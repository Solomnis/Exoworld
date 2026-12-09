<#
  Veer met echte toetsen (order 002, BOUW v1.0 punt 1b, 2026-12-09): editor -game bij de stoep, speler op de stoep
  voor de schuit, daarna alleen `ew.Key E` (Enhanced Input, focus en prompt zoals een speler) en `ew.ShotUI` (foto MET
  interface naar Saved/Screenshots/UI/k*.png). Log: focuswissels (ew.InteractDebug 2) en de veer-regels.
  Verwacht: instappen (Zelf roeien) -> roeislagen -> "Eerlijk praten" tijdens het gesprek -> roeien -> golf -> vastgehouden.
#>
[System.Threading.Thread]::CurrentThread.CurrentCulture = [cultureinfo]::InvariantCulture
$c = @('ew.InteractDebug 2','ew.Fact HQ01.Gestart 1','ew.Fact HQ01.BerendGesproken 1','ew.Fact HQ01.PoortDoor 1','ew.Fact HQ01.Touw 1',
 'ew.After 20 ew.WalkTest 42800 -57920 900 0 0.2 stoep','ew.After 23 ew.ShotUI k00_stoep','ew.After 24 ew.Key E','ew.After 26.5 ew.ShotUI k01_ingestapt')
$t = 28.0; $n = 2
while ($t -lt 64) { $c += ('ew.After {0} ew.Key E' -f $t); if ($n % 2 -eq 0) { $c += ('ew.After {0} ew.ShotUI k{1:00}' -f ($t + 0.5), $n) }; $n++; $t += 1.5 }
$c += 'ew.After 75 quit'
$log = Join-Path $env:TEMP 'ew_veer_toets.log'
Remove-Item 'C:\Projects\ExoWorld\Saved\Screenshots\UI\k*.png' -ErrorAction SilentlyContinue
Start-Process -Wait 'C:\Program Files (x86)\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe' -ArgumentList @('"C:\Projects\ExoWorld\ExoWorld.uproject"','/Game/Exoworld/Maps/Era1500/L_Hattem_1535','-game','-windowed','-ResX=1280','-ResY=720','-unattended','-nosound',"`"-ExecCmds=$($c -join ',')`"","-abslog=`"$log`"")
Select-String $log -Pattern '\[EW\] (veer|focus)' | Select-Object -First 40 | % { $_.Line.Substring(12, [Math]::Min(150, $_.Line.Length - 12)) }
