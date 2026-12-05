#!/bin/bash
# licht_foto.sh vNN ["extra execcmds vooraf, komma-gescheiden"] -> scratchpad/licht_vNN/*.png (vaste bewijsset lichtstudie)
V=$1; PRE="$2"; PAD="C:/Users/jerem/AppData/Local/Temp/claude/a276efbf6113a836/5355e99e-4665-4818-a47d-07c81d9c30ee/scratchpad"; REPO="/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"
cd "$REPO"; touch "$PAD/voor_l4$V"
C="ew.Time 10.5 0"; [ -n "$PRE" ] && C="$C,$PRE"
C="$C,r.DynamicGlobalIlluminationMethod,r.Lumen.DiffuseIndirect.Allow,r.Lumen.ScreenProbeGather.ShortRangeAO,r.SkyLight.RealTimeReflectionCapture"
C="$C,ew.After 25 ew.Time 13 0,ew.After 25 ew.Cam 2500 500 4600 2 135 80 show,ew.After 44 HighResShot 1,ew.After 46 r.Lumen.ScreenProbeGather.ShortRangeAO 0,ew.After 53 HighResShot 1,ew.After 55 r.Lumen.ScreenProbeGather.ShortRangeAO 1,ew.After 55 r.Lumen.ScreenProbeGather.ScreenTraces 0,ew.After 62 HighResShot 1,ew.After 64 r.Lumen.ScreenProbeGather.ScreenTraces 1,ew.After 64 r.Lumen.ScreenProbeGather.RadianceCache 0,ew.After 71 HighResShot 1,ew.After 73 r.Lumen.ScreenProbeGather.RadianceCache 1,ew.After 73 r.Lumen.ScreenProbeGather.DownsampleFactor 8,ew.After 80 HighResShot 1,ew.After 82 r.Lumen.ScreenProbeGather.DownsampleFactor 16,ew.After 82 ew.Time 16.6 0,ew.After 82 ew.Cam 2500 500 4600 2 -45 80 show,ew.After 101 HighResShot 1,ew.After 103 r.Lumen.ScreenProbeGather.ShortRangeAO 0,ew.After 110 HighResShot 1,ew.After 112 r.Lumen.ScreenProbeGather.ShortRangeAO 1,ew.After 112 r.Lumen.ScreenProbeGather.ScreenTraces 0,ew.After 119 HighResShot 1,ew.After 121 r.Lumen.ScreenProbeGather.ScreenTraces 1,ew.After 121 r.Lumen.ScreenProbeGather.RadianceCache 0,ew.After 128 HighResShot 1,ew.After 130 r.Lumen.ScreenProbeGather.RadianceCache 1,ew.After 130 r.Lumen.ScreenProbeGather.DownsampleFactor 8,ew.After 137 HighResShot 1,ew.After 139 r.Lumen.ScreenProbeGather.DownsampleFactor 16,ew.After 141 quit"
MSYS_NO_PATHCONV=1 timeout 600 "/c/Program Files (x86)/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$(cygpath -w "$REPO/ExoWorld.uproject")" /Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1 -game -windowed -ResX=1280 -ResY=800 -nosplash -unattended "-abslog=$PAD/l4$V.log" "-ExecCmds=$C" >/dev/null 2>&1
cd "$PAD"; mkdir -p var4_$V; python -c "
import glob,os,shutil
fs=sorted([f for f in glob.glob(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png') if os.path.getmtime(f)>os.path.getmtime('voor_l4$V')],key=os.path.getmtime)
names=['01_1300_basis', '01_1300_ao0', '01_1300_st0', '01_1300_rc0', '01_1300_ds2', '08_1640_basis', '08_1640_ao0', '08_1640_st0', '08_1640_rc0', '08_1640_ds2']
for n,f in zip(names,fs): shutil.copy(f,'var4_$V/'+n+'.png')
print('$V',len(fs))"
