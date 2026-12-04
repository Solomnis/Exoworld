# bewijs3.sh: vaste bewijsset met ew.Opstellen -> bewijs3_groep.jpg (groep 10 m + loop/draai) en bewijs3_close.jpg
# (per bewoner close-up op 2,6 m en voeten op 1 m). Rij: X=2500, Y=1300, 160 cm, yaw 180; Mahrokh Y=1860 ... Jalal Y=740.
cd "$(dirname "$0")/../../.."; PAD="${PAD:-$TEMP/ew_bewijs}"; mkdir -p "$PAD"
A="Mahrokh Golnar Yadgar Hovsep Kamran Salim Ahmed Jalal"; L="Mahrokh+Golnar+Yadgar+Hovsep+Kamran+Salim+Ahmed+Jalal"
EXE="/c/Program Files (x86)/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe"; UP="$(cygpath -w "$PWD/ExoWorld.uproject")"; MAP=/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1
for k in groep loop; do rm -rf "${PAD:?}/p_$k"; mkdir -p "$PAD/p_$k"; done
C="ew.Time 12.4 0,r.MotionBlurQuality 0,ew.After 40 ew.Opstellen 2500 1300 160 180 0 $L,ew.After 42 ew.Cam 1500 1300 4600 -2 0 68 show,ew.After 54 ew.Record 0.2 $PAD/p_groep 30"
C="$C,ew.After 56 ew.Opstellen 2500 1300 160 0 -500 $L,ew.After 56 ew.Cam 1500 1300 4600 -2 0 68 show,ew.After 57 ew.Record 8 $PAD/p_loop 10,ew.After 67 quit"
MSYS_NO_PATHCONV=1 timeout 300 "$EXE" "$UP" $MAP -game -windowed -ResX=1600 -ResY=900 -nosplash -unattended "-abslog=$PAD/p1.log" "-ExecCmds=$C" >/dev/null 2>&1
C="ew.Time 12.4 0,r.MotionBlurQuality 0,ew.After 40 ew.Opstellen 2500 1300 160 180 0 $L"; t=50; i=0
for n in $A; do y=$((1860 - i*160)); rm -rf "${PAD:?}/c_$n" "${PAD:?}/f_$n"; mkdir -p "$PAD/c_$n" "$PAD/f_$n"
  C="$C,ew.After $t ew.Cam 2240 $y 4560 -4 0 45 show,ew.After $((t+4)) ew.Record 0.2 $PAD/c_$n 30,ew.After $((t+5)) ew.Cam 2400 $y 4450 -18 0 50 show,ew.After $((t+8)) ew.Record 0.2 $PAD/f_$n 30"; t=$((t+10)); i=$((i+1)); done
C="$C,ew.After $((t+2)) quit"
MSYS_NO_PATHCONV=1 timeout 400 "$EXE" "$UP" $MAP -game -windowed -ResX=1080 -ResY=1350 -nosplash -unattended "-abslog=$PAD/p2.log" "-ExecCmds=$C" >/dev/null 2>&1
cd "$PAD"; python -c "
from PIL import Image, ImageDraw; import glob
def last(d):
  fs=sorted(glob.glob(d+'/*.png')); return Image.open(fs[-1]).convert('RGB') if fs else Image.new('RGB',(10,10))
g=last('p_groep').resize((1600,900)); fs=sorted(glob.glob('p_loop/*.png'))
lp=[Image.open(fs[int(i*(len(fs)-1)/3)]).convert('RGB').resize((400,225)) for i in range(4)] if fs else []
o=Image.new('RGB',(1600,1125)); o.paste(g,(0,0)); [o.paste(im,(i*400,900)) for i,im in enumerate(lp)]; o.save('bewijs3_groep.jpg',quality=82)
A='Mahrokh Golnar Yadgar Hovsep Kamran Salim Ahmed Jalal'.split()
o=Image.new('RGB',(8*270,338+338)); d=ImageDraw.Draw(o)
for i,n in enumerate(A):
  o.paste(last('c_'+n).resize((270,338)),(i*270,0)); o.paste(last('f_'+n).resize((270,338)),(i*270,338)); d.text((i*270+5,4),n,fill='white')
o.save('bewijs3_close.jpg',quality=85)"
