#!/bin/bash
# muur_foto2.sh vNN -> docs/lookdev/muren_versies/vNN_extra.jpg: extra bewijs (regisseur v06): badhuis-schaduwmuur 10.30
# en 16.40, close-up muur (cam 3 dichterbij, smal), lange muur op ~25 m, poort van dichtbij.
V=$1; PAD="${PAD:-C:/Users/jerem/AppData/Local/Temp/claude/s/695908611971/scratchpad}"; REPO="/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"
cd "$REPO"; touch "$PAD/voor_mx$V"
C="ew.Time 10.5 0,ew.After 25 ew.Cam 19549 -16427 9724 -11 41 show,ew.After 45 HighResShot 1"
C="$C,ew.After 47 ew.Cam 742 2700 4560 -8 -92 35 show,ew.After 55 HighResShot 1"
C="$C,ew.After 57 ew.Cam 1154 3196 4447 8 -44 25 show,ew.After 63 HighResShot 1"
C="$C,ew.After 65 ew.Cam 3600 5200 4700 -4 -125 50 show,ew.After 73 HighResShot 1"
C="$C,ew.After 75 ew.Cam 1800 1300 4560 14 0 75 show,ew.After 81 HighResShot 1"
C="$C,ew.After 83 ew.Cam 3150 1300 4560 4 0 60 show,ew.After 89 HighResShot 1"
C="$C,ew.After 91 ew.Cam 2000 400 4560 6 40 80 show,ew.After 97 HighResShot 1"
C="$C,ew.After 99 ew.Cam 742 2810 4820 0 -90 30 show,ew.After 105 HighResShot 1"
C="$C,ew.After 107 ew.Opstellen 1500 2790 160 90 0 Salim,ew.After 109 ew.Cam 1500 4300 4560 4 -90 62 show,ew.After 116 HighResShot 1"
C="$C,ew.After 118 ew.Cam 2350 3450 4560 0 -125 60 show,ew.After 124 HighResShot 1"
C="$C,ew.After 126 ew.Time 16.6 0,ew.After 128 ew.Cam 19549 -16427 9724 -11 41 show,ew.After 141 HighResShot 1,ew.After 144 quit"
MSYS_NO_PATHCONV=1 timeout 500 "/c/Program Files (x86)/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$(cygpath -w "$REPO/ExoWorld.uproject")" /Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1 -game -windowed -ResX=1280 -ResY=800 -nosplash -unattended "-abslog=$PAD/mx$V.log" "-ExecCmds=$C" >/dev/null 2>&1
cd "$PAD"; python -c "
from PIL import Image
import glob,os
fs=sorted([f for f in glob.glob(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png') if os.path.getmtime(f)>os.path.getmtime('voor_mx$V')],key=os.path.getmtime)
ims=[Image.open(f).convert('RGB').resize((640,400)) for f in fs[:12]]
o=Image.new('RGB',(1920,1600));[o.paste(im,((i%3)*640,(i//3)*400)) for i,im in enumerate(ims)];o.save(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/docs/lookdev/muren_versies/${V}_extra.jpg',quality=85);print('$V extra',len(fs))"
