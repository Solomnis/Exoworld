#!/bin/bash
# licht_berg.sh vNN: korte proef voor de verte (cam 03, 11, 12 om 10.30) -> $PAD/berg_vNN/*.png + meting L8
V=$1; PAD="${PAD:-C:/Users/jerem/AppData/Local/Temp/claude/s/695908611971/scratchpad}"; REPO="/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"; H="$(cd "$(dirname "$0")" && pwd)"
cd "$REPO"; touch "$PAD/voor_lb$V"
C="ew.Time 10.5 0,ew.After 25 ew.Time 10.5 0,ew.After 25 ew.Cam 1800 1300 4560 14 0 75 show,ew.After 40 HighResShot 1"
C="$C,ew.After 42 ew.Cam 23000 -23000 11500 12 135 75 show,ew.After 52 HighResShot 1,ew.After 54 ew.Cam 23000 -23000 11500 4 135 60 show,ew.After 63 HighResShot 1,ew.After 66 quit"
MSYS_NO_PATHCONV=1 timeout 600 "/c/Program Files (x86)/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$(cygpath -w "$REPO/ExoWorld.uproject")" /Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1 -game -windowed -ResX=1280 -ResY=800 -nosplash -unattended "-abslog=$PAD/lb$V.log" "-ExecCmds=$C" >/dev/null 2>&1
cd "$PAD"; mkdir -p berg_$V; python -c "
import glob,os,shutil
fs=sorted([f for f in glob.glob(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png') if os.path.getmtime(f)>os.path.getmtime('voor_lb$V')],key=os.path.getmtime)
for n,f in zip(['03_hoftoren1030','11_horizon1030','12_verte1030'],fs): shutil.copy(f,'berg_$V/'+n+'.png')
print('$V',len(fs))"
sed "s#DIR#berg_$V#" "$H/kleur_set4.json" | python -c "
import json,sys; d=json.load(sys.stdin); print(json.dumps({k:v for k,v in d.items() if '/03_' in k}))" > ksb_$V.json; python "$H/hue.py" ksb_$V.json
sed "s#DIR#berg_$V#" "$H/l8_4.json" > l8b_$V.json; python "$H/meet_vlak.py" l8b_$V.json | cut -c1-80
