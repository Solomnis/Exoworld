#!/bin/bash
# zon_foto.sh NAAM -> docs/lookdev/kerk_hints/NAAM.jpg (2026-12-08, KERK_HINTS.md hint 4): waar valt de zon in de kerk?
# Kerk: oorsprong 8511/2904/527.7, yaw ~3.2; derde pijler van west op u -6.6 (v -3.4 zuid, v 5.8 noord), vloer z ~540.
# Per tijdstip (10, 12, 14, 16 uur): A = van boven (10 m) schuin naar het zuiden over de derde pijler,
# B = ooghoogte vanuit de noordbeuk naar de zuidelijke pijlerrij. Rijen = tijdstippen, kolommen = A, B.
V=$1; PAD="${PAD:-C:/Users/jerem/AppData/Local/Temp/claude/s/466473092765/scratchpad}"; REPO="/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"
cd "$REPO"; touch "$PAD/voor_zf$V"
C="ew.Time 10 0"; T=40
for H in 10 12 14 16; do
  C="$C,ew.After $T ew.Time $H 0,ew.After $((T+3)) ew.Cam 7852 2867 1540 -55 93 90 show,ew.After $((T+10)) HighResShot 1"
  C="$C,ew.After $((T+12)) ew.Cam 7635 2454 710 -8 93 80 show,ew.After $((T+19)) HighResShot 1"
  T=$((T+22))
done
C="$C,ew.After $((T+2)) quit"
MSYS_NO_PATHCONV=1 timeout 600 "/c/Program Files (x86)/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$(cygpath -w "$REPO/ExoWorld.uproject")" /Game/Exoworld/Maps/Era1500/L_Hattem_1535 -game -windowed -ResX=1280 -ResY=800 -nosplash -unattended "-abslog=$PAD/zf$V.log" "-ExecCmds=$C" >/dev/null 2>&1
cd "$PAD"; python -c "
from PIL import Image, ImageDraw
import glob,os
fs=sorted([f for f in glob.glob(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png') if os.path.getmtime(f)>os.path.getmtime('voor_zf$V')],key=os.path.getmtime)
ims=[Image.open(f).convert('RGB').resize((800,500)) for f in fs[:8]]
o=Image.new('RGB',(1600,2000));d=ImageDraw.Draw(o)
for i,im in enumerate(ims): o.paste(im,((i%2)*800,(i//2)*500)); d.text(((i%2)*800+10,(i//2)*500+10),f'{10+2*(i//2)}:00 {\"AB\"[i%2]}',fill=(255,255,0))
o.save(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/docs/lookdev/kerk_hints/$V.jpg',quality=82);print('$V',len(fs))"
