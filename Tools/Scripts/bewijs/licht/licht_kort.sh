#!/bin/bash
# licht_foto.sh vNN ["extra execcmds vooraf, komma-gescheiden"] -> scratchpad/licht_vNN/*.png (vaste bewijsset lichtstudie)
V=$1; PRE="$2"; PAD="C:/Users/jerem/AppData/Local/Temp/claude/a276efbf6113a836/5355e99e-4665-4818-a47d-07c81d9c30ee/scratchpad"; REPO="/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"
cd "$REPO"; touch "$PAD/voor_lk$V"
C="ew.Time 10.5 0"; [ -n "$PRE" ] && C="$C,$PRE"
C="$C,r.DynamicGlobalIlluminationMethod,r.Lumen.DiffuseIndirect.Allow,r.Lumen.ScreenProbeGather.ShortRangeAO,r.SkyLight.RealTimeReflectionCapture"
C="$C,ew.After 25 ew.Cam 2500 500 4600 2 135 80 show,ew.After 45 HighResShot 1"
C="$C,ew.After 47 ew.Cam 19549 -16427 9724 -11 41 show,ew.After 60 HighResShot 1"
C="$C,ew.After 62 ew.Time 16.6 0,ew.After 64 ew.Cam 2500 500 4600 2 -45 80 show,ew.After 76 HighResShot 1,ew.After 79 quit"
MSYS_NO_PATHCONV=1 timeout 600 "/c/Program Files (x86)/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$(cygpath -w "$REPO/ExoWorld.uproject")" /Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1 -game -windowed -ResX=1280 -ResY=800 -nosplash -unattended "-abslog=$PAD/lk$V.log" "-ExecCmds=$C" >/dev/null 2>&1
cd "$PAD"; mkdir -p kort_$V; python -c "
import glob,os,shutil
fs=sorted([f for f in glob.glob(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png') if os.path.getmtime(f)>os.path.getmtime('voor_lk$V')],key=os.path.getmtime)
names=['01_hofZW1030','04_bad1030','08_hofNO1640']
for n,f in zip(names,fs): shutil.copy(f,'kort_$V/'+n+'.png')
print('$V',len(fs))"
