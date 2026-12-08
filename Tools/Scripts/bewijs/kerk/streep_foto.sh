#!/bin/bash
# streep_foto.sh NAAM -> docs/lookdev/kerk_hints/NAAM.jpg (2026-12-08, hint 4): zonnestreep bij de derde pijler.
# Van boven (6 m boven de zuidbeuk, beeld boven = zuid, links = oost) om 11:30, 12:00, 12:30 + ooghoogte om 12:00.
V=$1; PAD="${PAD:-C:/Users/jerem/AppData/Local/Temp/claude/s/466473092765/scratchpad}"; REPO="/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"
cd "$REPO"; touch "$PAD/voor_sf$V"
C="ew.Time 11.5 0"; T=40
for H in 11.5 12 12.5; do C="$C,ew.After $T ew.Time $H 0,ew.After $((T+3)) ew.Cam 7822 3406 1140 -90 93.2 90 show,ew.After $((T+10)) HighResShot 1"; T=$((T+13)); done
C="$C,ew.After $T ew.Time 12 0,ew.After $((T+3)) ew.Cam 7947 2953 710 -30 93.2 70 show,ew.After $((T+10)) HighResShot 1,ew.After $((T+12)) ew.Cam 8007 3156 690 -90 93.2 60 show,ew.After $((T+19)) HighResShot 1,ew.After $((T+22)) quit"
MSYS_NO_PATHCONV=1 timeout 400 "/c/Program Files (x86)/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$(cygpath -w "$REPO/ExoWorld.uproject")" /Game/Exoworld/Maps/Era1500/L_Hattem_1535 -game -windowed -ResX=1280 -ResY=800 -nosplash -unattended "-abslog=$PAD/sf$V.log" "-ExecCmds=$C" >/dev/null 2>&1
cd "$PAD"; python -c "
from PIL import Image, ImageDraw
import glob,os
fs=sorted([f for f in glob.glob(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png') if os.path.getmtime(f)>os.path.getmtime('voor_sf$V')],key=os.path.getmtime)
ims=[Image.open(f).convert('RGB').resize((960,600)) for f in fs[:5]]
o=Image.new('RGB',(1920,1800));d=ImageDraw.Draw(o)
for i,im in enumerate(ims): o.paste(im,((i%2)*960,(i//2)*600)); d.text(((i%2)*960+10,(i//2)*600+10),['11:30 boven','12:00 boven','12:30 boven','12:00 ooghoogte','12:00 recht boven de streep'][i],fill=(255,255,0))
o.save(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/docs/lookdev/kerk_hints/$V.jpg',quality=85);print('$V',len(fs))"
