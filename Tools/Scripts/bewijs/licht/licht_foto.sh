#!/bin/bash
# licht_foto.sh vNN ["extra execcmds vooraf, komma-gescheiden"] -> scratchpad/licht_vNN/*.png (vaste bewijsset lichtstudie)
V=$1; PRE="$2"; PAD="C:/Users/jerem/AppData/Local/Temp/claude/a276efbf6113a836/5355e99e-4665-4818-a47d-07c81d9c30ee/scratchpad"; REPO="/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"
cd "$REPO"; touch "$PAD/voor_li$V"
C="ew.Time 10.5 0"; [ -n "$PRE" ] && C="$C,$PRE"
C="$C,r.DynamicGlobalIlluminationMethod,r.Lumen.DiffuseIndirect.Allow,r.Lumen.ScreenProbeGather.ShortRangeAO,r.SkyLight.RealTimeReflectionCapture"
C="$C,ew.After 25 ew.Cam 2500 500 4600 2 135 80 show,ew.After 45 HighResShot 1"
C="$C,ew.After 47 ew.Cam 6000 -3000 6100 -18 135 75 show,ew.After 57 HighResShot 1"
C="$C,ew.After 59 ew.Cam 1800 1300 4560 14 0 75 show,ew.After 65 HighResShot 1"
C="$C,ew.After 67 ew.Cam 19549 -16427 9724 -11 41 show,ew.After 80 HighResShot 1"
C="$C,ew.After 82 ew.Cam 1154 3196 4447 12 -44 show,ew.After 90 HighResShot 1"
C="$C,ew.After 92 ew.Time 13 0,ew.After 94 ew.Cam 2500 500 4600 2 135 80 show,ew.After 104 HighResShot 1"
C="$C,ew.After 106 ew.Time 16.6 0,ew.After 108 ew.Cam 19549 -16427 9724 -11 41 show,ew.After 120 HighResShot 1"
C="$C,ew.After 122 ew.Cam 2500 500 4600 2 -45 80 show,ew.After 130 HighResShot 1"
C="$C,ew.After 132 ew.Time 18.6 0,ew.After 134 ew.Cam 2500 500 4600 2 -45 80 show,ew.After 144 HighResShot 1"
C="$C,ew.After 146 ew.Time 19.4 0,ew.After 148 ew.Cam 2300 3900 4620 -8 -120 60 show,ew.After 160 HighResShot 1,ew.After 163 quit"
MSYS_NO_PATHCONV=1 timeout 600 "/c/Program Files (x86)/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$(cygpath -w "$REPO/ExoWorld.uproject")" /Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1 -game -windowed -ResX=1280 -ResY=800 -nosplash -unattended "-abslog=$PAD/li$V.log" "-ExecCmds=$C" >/dev/null 2>&1
cd "$PAD"; mkdir -p licht_$V; python -c "
import glob,os,shutil
fs=sorted([f for f in glob.glob(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png') if os.path.getmtime(f)>os.path.getmtime('voor_li$V')],key=os.path.getmtime)
names=['01_hofZW1030','02_hoekNO1030','03_hoftoren1030','04_bad1030','05_poort1030','06_hofZW1300','07_bad1640','08_hofNO1640','09_hofNO1836','10_poort1924']
for n,f in zip(names,fs): shutil.copy(f,'licht_$V/'+n+'.png')
print('$V',len(fs))"
