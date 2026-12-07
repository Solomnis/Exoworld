#!/bin/bash
# gebruik: muur_foto.sh vNN -> docs/lookdev/muren_versies/vNN.jpg (6 plekken uit de speeltest, 10.30 uur)
V=$1; PAD="${PAD:-C:/Users/jerem/AppData/Local/Temp/claude/s/695908611971/scratchpad}"; REPO="/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"
cd "$REPO"; mkdir -p docs/lookdev/muren_versies; touch "$PAD/voor_mu$V"
C="ew.Time 10.5 0,ew.After 25 ew.Cam 1154 3196 4447 12 -44 show,ew.After 45 HighResShot 1,ew.After 47 ew.Cam 716 3084 4305 45 -86 show,ew.After 55 HighResShot 1,ew.After 57 ew.Cam 742 2825 4699 -29 -92 show,ew.After 63 HighResShot 1,ew.After 65 ew.Cam 472 2689 4412 38 -82 show,ew.After 71 HighResShot 1,ew.After 73 ew.Cam 160 2075 4410 25 33 show,ew.After 79 HighResShot 1,ew.After 81 ew.Cam 2300 3900 4620 -8 -120 60 show,ew.After 89 HighResShot 1,ew.After 92 quit"
MSYS_NO_PATHCONV=1 timeout 300 "/c/Program Files (x86)/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$(cygpath -w "$REPO/ExoWorld.uproject")" /Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1 -game -windowed -ResX=1280 -ResY=800 -nosplash -unattended "-abslog=$PAD/mu$V.log" "-ExecCmds=$C" >/dev/null 2>&1
cd "$PAD"; python -c "
from PIL import Image
import glob,os
fs=sorted([f for f in glob.glob(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png') if os.path.getmtime(f)>os.path.getmtime('voor_mu$V')],key=os.path.getmtime)
ims=[Image.open(f).convert('RGB').resize((640,400)) for f in fs[:6]]
o=Image.new('RGB',(1920,800));[o.paste(im,((i%3)*640,(i//3)*400)) for i,im in enumerate(ims)];o.save(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/docs/lookdev/muren_versies/$V.jpg',quality=85);print('$V',len(fs))"
