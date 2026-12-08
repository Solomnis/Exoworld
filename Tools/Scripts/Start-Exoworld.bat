@echo off
rem Start Exoworld: Unreal-editor (met MCP-server) + Claude Code in een eigen venster (2026-12-08).
rem Claude draait BUITEN Unreal: bij een herstart van de editor (C++-wijziging) blijft het gesprek gewoon staan.
rem   Start-Exoworld.bat          -> editor (als die nog niet draait) + Claude, verder met het vorige gesprek
rem   Start-Exoworld.bat nieuw    -> idem, maar een nieuw gesprek
set "PROJ=%~dp0..\.."
pushd "%PROJ%"
set "PROJ=%CD%"
popd
set "UE=C:\Program Files (x86)\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"

tasklist /FI "IMAGENAME eq UnrealEditor.exe" | find /I "UnrealEditor.exe" >nul
if errorlevel 1 (
  echo Unreal starten...
  start "" "%UE%" "%PROJ%\ExoWorld.uproject"
) else (
  echo Unreal draait al.
)

if /I "%~1"=="nieuw" (
  wt -w 0 nt --title "Claude Exoworld" -d "%PROJ%" cmd /k claude
) else (
  wt -w 0 nt --title "Claude Exoworld" -d "%PROJ%" cmd /k claude --continue
)
