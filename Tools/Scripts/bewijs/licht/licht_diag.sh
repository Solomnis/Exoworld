#!/bin/bash
# licht_foto.sh vNN ["extra execcmds vooraf, komma-gescheiden"] -> scratchpad/licht_vNN/*.png (vaste bewijsset lichtstudie)
V=$1; PRE="$2"; PAD="C:/Users/jerem/AppData/Local/Temp/claude/a276efbf6113a836/5355e99e-4665-4818-a47d-07c81d9c30ee/scratchpad"; REPO="/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"
cd "$REPO"; touch "$PAD/voor_ld$V"
C="ew.Time 10.5 0"; [ -n "$PRE" ] && C="$C,$PRE"
C="$C,r.DynamicGlobalIlluminationMethod,r.Lumen.DiffuseIndirect.Allow,r.Lumen.ScreenProbeGather.ShortRangeAO,r.SkyLight.RealTimeReflectionCapture"
C="$C,ew.After 25 ew.Cam 1800 1300 4560 14 0 75 show,ew.After 43 HighResShot 1,ew.After 45 ShowFlag.Fog 0,ew.After 50 HighResShot 1,ew.After 52 ShowFlag.Fog 1"
C="$C,ew.After 54 ew.Cam 6000 -3000 5900 -22 135 75 show,ew.After 64 HighResShot 1"
C="$C,ew.After 66 ew.Cam 4280 2280 5700 -2 90 70 show,ew.After 76 HighResShot 1,ew.After 78 ew.Cam 4280 2280 5700 -2 180 70 show,ew.After 86 HighResShot 1"
C="$C,ew.After 88 ew.Cam 4280 2280 5700 -2 0 70 show,ew.After 96 HighResShot 1,ew.After 98 ShowFlag.Fog 0,ew.After 103 HighResShot 1,ew.After 105 ShowFlag.Fog 1,ew.After 108 quit"
MSYS_NO_PATHCONV=1 timeout 600 "/c/Program Files (x86)/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$(cygpath -w "$REPO/ExoWorld.uproject")" /Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1 -game -windowed -ResX=1280 -ResY=800 -nosplash -unattended "-abslog=$PAD/ld$V.log" "-ExecCmds=$C" >/dev/null 2>&1
cd "$PAD"; mkdir -p diag_$V; python -c "
import glob,os,shutil
fs=sorted([f for f in glob.glob(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png') if os.path.getmtime(f)>os.path.getmtime('voor_ld$V')],key=os.path.getmtime)
names=['03','03_zondermist','02nieuw','h_zuid','h_west','h_oost','h_oost_zondermist']
for n,f in zip(names,fs): shutil.copy(f,'diag_$V/'+n+'.png')
print('$V',len(fs))"
