#!/bin/bash
# muur_foto3.sh vNN -> docs/lookdev/muren_versies/vNN_maat.jpg (muren v18e, regisseur v17 M11/M12): figuur (Salim) tegen de
# buitenkant van de westmuur over de hele hoogte, torentop met kantelen van buiten (schuin onder) en van dichtbij.
V=$1; PAD="${PAD:-C:/Users/jerem/AppData/Local/Temp/claude/s/466473092765/scratchpad}"; REPO="/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"
cd "$REPO"; touch "$PAD/voor_mm$V"
C="ew.Time 10.5 0,ew.After 25 ew.Opstellen 445 1500 160 180 0 Salim,ew.After 30 ew.Cam -1300 1500 4560 12 0 60 show,ew.After 45 HighResShot 1"
C="$C,ew.After 48 ew.Cam -700 3300 4520 22 -48 60 show,ew.After 56 HighResShot 1"
C="$C,ew.After 58 ew.Cam 40 2950 5150 18 -45 45 show,ew.After 66 HighResShot 1,ew.After 69 quit"
MSYS_NO_PATHCONV=1 timeout 300 "/c/Program Files (x86)/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$(cygpath -w "$REPO/ExoWorld.uproject")" /Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1 -game -windowed -ResX=1280 -ResY=800 -nosplash -unattended "-abslog=$PAD/mm$V.log" "-ExecCmds=$C" >/dev/null 2>&1
cd "$PAD"; python -c "
from PIL import Image
import glob,os
fs=sorted([f for f in glob.glob(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png') if os.path.getmtime(f)>os.path.getmtime('voor_mm$V')],key=os.path.getmtime)
ims=[Image.open(f).convert('RGB').resize((640,400)) for f in fs[:3]]
o=Image.new('RGB',(1920,400));[o.paste(im,(i*640,0)) for i,im in enumerate(ims)];o.save(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/docs/lookdev/muren_versies/${V}_maat.jpg',quality=85);print('$V maat',len(fs))"
