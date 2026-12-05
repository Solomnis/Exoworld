#!/bin/bash
# licht_foto.sh vNN ["extra execcmds vooraf, komma-gescheiden"] -> scratchpad/licht_vNN/*.png (vaste bewijsset lichtstudie)
V=$1; PRE="$2"; PAD="C:/Users/jerem/AppData/Local/Temp/claude/a276efbf6113a836/5355e99e-4665-4818-a47d-07c81d9c30ee/scratchpad"; REPO="/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"
cd "$REPO"; touch "$PAD/voor_l3$V"
C="ew.Time 10.5 0"; [ -n "$PRE" ] && C="$C,$PRE"
C="$C,r.DynamicGlobalIlluminationMethod,r.Lumen.DiffuseIndirect.Allow,r.Lumen.ScreenProbeGather.ShortRangeAO,r.SkyLight.RealTimeReflectionCapture"
C="$C,ew.After 25 ew.Time 13 0,ew.After 25 ew.Cam 2500 500 4600 2 135 80 show,ew.After 37 ew.SkyLeak 0.05,ew.After 44 HighResShot 1,ew.After 46 ew.SkyLeak 0.3,ew.After 53 HighResShot 1,ew.After 55 ew.SkyLeak 0.6,ew.After 62 HighResShot 1,ew.After 64 ew.Time 16.6 0,ew.After 64 ew.SkyLeak 0.05,ew.After 64 ew.Cam 2500 500 4600 2 -45 80 show,ew.After 77 HighResShot 1,ew.After 79 ew.SkyLeak 0.3,ew.After 86 HighResShot 1,ew.After 88 ew.SkyLeak 0.6,ew.After 95 HighResShot 1,ew.After 97 ew.SkyLeak 0.05,ew.After 97 ew.GoldenHourElev 40,ew.After 97 ew.GoldenHourExp 1,ew.After 104 HighResShot 1,ew.After 106 ew.Time 10.5 0,ew.After 115 HighResShot 1,ew.After 117 ew.Time 17.5 0,ew.After 126 HighResShot 1,ew.After 128 ew.GoldenHourElev 15,ew.After 128 ew.GoldenHourExp 2,ew.After 135 HighResShot 1,ew.After 137 ew.Time 19.4 0,ew.After 137 ew.Cam 2300 3900 4620 -8 -120 60 show,ew.After 148 HighResShot 1,ew.After 150 ew.TwilightDemagenta 0.25,ew.After 157 HighResShot 1,ew.After 159 ew.Time 10.5 0,ew.After 159 ew.TwilightDemagenta 0.12,ew.After 159 ew.Cam 23000 -23000 11500 -2 135 60 show,ew.After 172 HighResShot 1,ew.After 174 ew.Cam 23000 -23000 11500 -2 -45 60 show,ew.After 182 HighResShot 1,ew.After 186 quit"
MSYS_NO_PATHCONV=1 timeout 700 "/c/Program Files (x86)/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$(cygpath -w "$REPO/ExoWorld.uproject")" /Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1 -game -windowed -ResX=1280 -ResY=800 -nosplash -unattended "-abslog=$PAD/l3$V.log" "-ExecCmds=$C" >/dev/null 2>&1
cd "$PAD"; mkdir -p var3_$V; python -c "
import glob,os,shutil
fs=sorted([f for f in glob.glob(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png') if os.path.getmtime(f)>os.path.getmtime('voor_l3$V')],key=os.path.getmtime)
names=['01_1300_leak0.05', '01_1300_leak0.3', '01_1300_leak0.6', '08_1640_basis', '08_1640_leak0.3', '08_1640_leak0.6', '08_1640_warm40', '08_1030_warm40', '08_1730_warm40', '08_1730_basis', '10_1924_basis', '10_1924_dm025', 'h_ZW', 'h_NO']
for n,f in zip(names,fs): shutil.copy(f,'var3_$V/'+n+'.png')
print('$V',len(fs))"
