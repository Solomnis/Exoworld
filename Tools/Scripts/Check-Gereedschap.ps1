<#
Controleert in één keer of het gereedschap van de studio bereikbaar is (studio/GEREEDSCHAP.md). Verandert niets.

  .\Tools\Scripts\Check-Gereedschap.ps1          # programma's, venvs, sleutelbestanden, poorten
  .\Tools\Scripts\Check-Gereedschap.ps1 -Mcp     # ook `claude mcp list` (duurt ~20 s)

Uitvoer per regel: OK / MIST / DICHT (poort niet open = programma draait niet; geen fout).
Dit is een bereikbaarheidscheck, geen werkingstest: de status WERKT in GEREEDSCHAP.md komt alleen uit een echte test.
#>
param([switch]$Mcp)

$Repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$Tools = Join-Path $env:USERPROFILE ".ew-tools"
$fout = 0

function Test-Ding($naam, $pad) {
    if (Test-Path -LiteralPath $pad) { Write-Output ("OK    {0,-28} {1}" -f $naam, $pad) }
    else { Write-Output ("MIST  {0,-28} {1}" -f $naam, $pad); $script:fout++ }
}
function Test-Poort($naam, $poort) {
    $c = New-Object System.Net.Sockets.TcpClient
    try { $c.Connect("127.0.0.1", $poort); Write-Output ("OK    {0,-28} poort {1} open" -f $naam, $poort) }
    catch { Write-Output ("DICHT {0,-28} poort {1} (draait niet)" -f $naam, $poort) }
    finally { $c.Close() }
}
function Test-Commando($naam, $cmd) {
    $g = Get-Command $cmd -ErrorAction SilentlyContinue
    if ($g) { Write-Output ("OK    {0,-28} {1}" -f $naam, $g.Source) } else { Write-Output ("MIST  {0,-28} {1} niet in PATH" -f $naam, $cmd); $script:fout++ }
}

Write-Output "== Programma's"
Test-Ding "Unreal Editor 5.8" "C:\Program Files (x86)\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
Test-Ding "Build.bat" "C:\Program Files (x86)\UE_5.8\Engine\Build\BatchFiles\Build.bat"
Test-Ding "Blender 5.2" "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
Test-Commando "ImageMagick" "magick"
Test-Commando "GitHub CLI" "gh"
Test-Commando "git-lfs" "git-lfs"
Test-Commando "python" "python"
Test-Ding "ComfyUI (E:)" "E:\ComfyUI_windows_portable\run_nvidia_gpu.bat"
Test-Ding "SDXL-model" "E:\ComfyUI_windows_portable\ComfyUI\models\checkpoints\sd_xl_base_1.0.safetensors"
Test-Ding "ACE-Step (muziek)" (Join-Path $Tools "ACE-Step-1.5\.venv\Scripts\python.exe")
Test-Ding "Chatterbox (tts-venv)" (Join-Path $Tools "tts-venv\Scripts\python.exe")
Test-Ding "image-venv (concept)" (Join-Path $Tools "image-venv\Scripts\python.exe")
Test-Ding "social-venv (video)" (Join-Path $Tools "social-venv\Scripts\python.exe")

Write-Output "== Scripts in de repo"
foreach ($s in "Tools\Scripts\Run-Tests.ps1", "Tools\Scripts\Run-PerfBaseline.ps1", "Tools\Scripts\ue_mcp.py",
               "Tools\Scripts\comfy.py", "Tools\Scripts\sketchfab.py", "Tools\Scripts\freesound.py",
               "Tools\Blender\basis_import.py", "Tools\Scripts\bewijs", "Tools\Scripts\verbruik.py") {
    Test-Ding (Split-Path -Leaf $s) (Join-Path $Repo $s)
}

Write-Output "== Sleutelbestanden (alleen of ze bestaan; inhoud wordt niet gelezen)"
$Geheim = Join-Path $env:USERPROFILE "Exoworld_geheim"
Test-Ding "Sketchfab-sleutel" (Join-Path $Geheim "sketchfab_token.txt")
Test-Ding "Freesound-sleutel" (Join-Path $Geheim "freesound_token.txt")

Write-Output "== Poorten"
Test-Poort "Unreal MCP (editor open)" 8000
Test-Poort "ComfyUI" 8188

if ($Mcp) {
    Write-Output "== claude mcp list"
    & claude mcp list 2>&1 | Select-Object -Skip 1 | ForEach-Object { "      $_" }
}
Write-Output ("== Klaar: {0} ontbrekend" -f $fout)
exit $fout
