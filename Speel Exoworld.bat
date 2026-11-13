@echo off
rem Start Exoworld zonder editor (snelst, minste geheugen): Hattem 1535, venster 1920x1080.
rem Andere kaart: sleep niets, pas hieronder MAP aan (bijv. /Game/Exoworld/Maps/Debug/L_Proving_Flat).
rem Sluit de editor eerst als je de hoogste fps wilt: die gebruikt zelf ook 1-2 GB videogeheugen.
set MAP=/Game/Exoworld/Maps/Era1500/L_Hattem_1535
start "" "C:\Program Files (x86)\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0ExoWorld.uproject" %MAP% -game -windowed -ResX=1920 -ResY=1080
