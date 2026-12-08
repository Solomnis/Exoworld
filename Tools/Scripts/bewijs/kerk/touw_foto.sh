#!/bin/bash
# touw_foto.sh NAAM -> docs/lookdev/kerk_hints/NAAM.jpg (2026-12-08, KERK_HINTS.md hint 1): klokkentouw in de kerk van Hattem.
# Kerk: oorsprong 8511/2904/527.7, yaw ~3.2; touw op u -20.8 v -0.6 (setup_church_koster.py), vloer z ~540.
# 1 breed vanuit het schip (ooghoogte), 2 knopen en rafels van dichtbij, 3 omhoog naar het gewelf, 4 kostertafel + touw.
V=$1; PAD="${PAD:-C:/Users/jerem/AppData/Local/Temp/claude/s/466473092765/scratchpad}"; REPO="/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"
cd "$REPO"; touch "$PAD/voor_kt$V"
C="ew.Time 10.5 0,ew.After 40 ew.Cam 6952 3017 710 3 183 70 show,ew.After 55 HighResShot 1"
C="$C,ew.After 58 ew.Cam 6531 2853 690 0 183 60 show,ew.After 66 HighResShot 1"
C="$C,ew.After 69 ew.Cam 6711 2864 710 50 183 70 show,ew.After 77 HighResShot 1"
C="$C,ew.After 80 ew.Cam 6791 3209 700 -2 197 70 show,ew.After 88 HighResShot 1,ew.After 91 quit"
MSYS_NO_PATHCONV=1 timeout 420 "/c/Program Files (x86)/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$(cygpath -w "$REPO/ExoWorld.uproject")" /Game/Exoworld/Maps/Era1500/L_Hattem_1535 -game -windowed -ResX=1280 -ResY=800 -nosplash -unattended "-abslog=$PAD/kt$V.log" "-ExecCmds=$C" >/dev/null 2>&1
cd "$PAD"; python -c "
from PIL import Image
import glob,os
fs=sorted([f for f in glob.glob(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png') if os.path.getmtime(f)>os.path.getmtime('voor_kt$V')],key=os.path.getmtime)
ims=[Image.open(f).convert('RGB').resize((960,600)) for f in fs[:4]]
o=Image.new('RGB',(1920,1200));[o.paste(im,((i%2)*960,(i//2)*600)) for i,im in enumerate(ims)];o.save(r'C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/docs/lookdev/kerk_hints/$V.jpg',quality=85);print('$V',len(fs))"
