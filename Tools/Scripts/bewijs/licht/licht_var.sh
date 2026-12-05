#!/bin/bash
# licht_foto.sh vNN ["extra execcmds vooraf, komma-gescheiden"] -> scratchpad/licht_vNN/*.png (vaste bewijsset lichtstudie)
V=$1; PRE="$2"; PAD="C:/Users/jerem/AppData/Local/Temp/claude/a276efbf6113a836/5355e99e-4665-4818-a47d-07c81d9c30ee/scratchpad"; REPO="/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"
cd "$REPO"; touch "$PAD/voor_lv$V"
C="ew.Time 10.5 0"; [ -n "$PRE" ] && C="$C,$PRE"
C="$C,r.DynamicGlobalIlluminationMethod,r.Lumen.DiffuseIndirect.Allow,r.Lumen.ScreenProbeGather.ShortRangeAO,r.SkyLight.RealTimeReflectionCapture"
C="$C,ew.After 25 ew.Cam 2500 500 4600 2 135 80 show,ew.After 43 HighResShot 1,ew.After 45 ew.LocalExposureShadowDag 0.3,ew.After 51 HighResShot 1,ew.After 53 ew.LocalExposureShadowDag 0.5,ew.After 53 ew.SkyLeak 0.3,ew.After 59 HighResShot 1,ew.After 61 ew.SkyLeak 0.05,ew.After 61 r.Lumen.ScreenProbeGather.ShortRangeAO 0,ew.After 67 HighResShot 1,ew.After 69 ew.SkyLeak 0.05,ew.After 69 r.Lumen.ScreenProbeGather.ShortRangeAO 1,ew.After 70 ew.Cam 19549 -16427 9724 -11 41 show,ew.After 88 HighResShot 1,ew.After 90 ew.LocalExposureShadowDag 0.3,ew.After 96 HighResShot 1,ew.After 98 ew.LocalExposureShadowDag 0.5,ew.After 98 ew.SkyLeak 0.3,ew.After 104 HighResShot 1,ew.After 106 ew.SkyLeak 0.05,ew.After 106 r.Lumen.ScreenProbeGather.ShortRangeAO 0,ew.After 112 HighResShot 1,ew.After 114 ew.SkyLeak 0.05,ew.After 114 r.Lumen.ScreenProbeGather.ShortRangeAO 1,ew.After 117 quit"
MSYS_NO_PATHCONV=1 timeout 600 "/c/Program Files (x86)/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$(cygpath -w "$REPO/ExoWorld.uproject")" /Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1 -game -windowed -ResX=1280 -ResY=800 -nosplash -unattended "-abslog=$PAD/lv$V.log" "-ExecCmds=$C" >/dev/null 2>&1
cd "$PAD"; mkdir -p var_$V; python -c "
import glob,os,shutil
fs=sorted([f for f in glob.glob(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png') if os.path.getmtime(f)>os.path.getmtime('voor_lv$V')],key=os.path.getmtime)
names=['01_basis', '01_le03', '01_leak03', '01_ao0', '04_basis', '04_le03', '04_leak03', '04_ao0']
for n,f in zip(names,fs): shutil.copy(f,'var_$V/'+n+'.png')
print('$V',len(fs))"
