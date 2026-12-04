# bewijs2.sh: vaste bewijsfoto's met ew.Opstellen -> bewijs2.jpg (groep 10 m, voeten 3x, loop+draai 6 s)
cd "$(dirname "$0")/../../.."; PAD="${PAD:-$TEMP/ew_bewijs}"; mkdir -p "$PAD"
for k in groep v1 v2 v3 loop; do rm -rf "${PAD:?}/o_$k"; mkdir -p "$PAD/o_$k"; done
L="Mahrokh+Golnar+Yadgar+Hovsep+Kamran+Salim+Ahmed+Jalal"
C="ew.Time 12.4 0,r.MotionBlurQuality 0,ew.After 40 ew.Opstellen 2500 1300 160 180 0 $L,ew.After 42 ew.Cam 1500 1300 4600 -2 0 68 show,ew.After 52 ew.Record 0.2 $PAD/o_groep 30"
C="$C,ew.After 54 ew.Cam 2230 900 4440 -6 0 58 show,ew.After 60 ew.Record 0.2 $PAD/o_v1 30,ew.After 62 ew.Cam 2230 1300 4440 -6 0 58 show,ew.After 68 ew.Record 0.2 $PAD/o_v2 30,ew.After 70 ew.Cam 2230 1700 4440 -6 0 58 show,ew.After 76 ew.Record 0.2 $PAD/o_v3 30"
C="$C,ew.After 78 ew.Opstellen 2500 1300 160 0 -500 $L,ew.After 78 ew.Cam 1500 1300 4600 -2 0 68 show,ew.After 79 ew.Record 7 $PAD/o_loop 15,ew.After 88 quit"
MSYS_NO_PATHCONV=1 timeout 300 "/c/Program Files (x86)/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$(cygpath -w "$PWD/ExoWorld.uproject")" /Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1 -game -windowed -ResX=1600 -ResY=900 -nosplash -unattended "-abslog=$PAD/o.log" "-ExecCmds=$C" >/dev/null 2>&1
cd "$PAD"; python -c "
from PIL import Image; import glob
g=Image.open(sorted(glob.glob('o_groep/*.png'))[-1]).convert('RGB').resize((1600,900))
v=[Image.open(sorted(glob.glob('o_v%d/*.png'%k))[-1]).convert('RGB').resize((533,300)) for k in (1,2,3)]
fs=sorted(glob.glob('o_loop/*.png')); lp=[Image.open(fs[int(i*(len(fs)-1)/3)]).convert('RGB').resize((400,225)) for i in range(4)] if fs else []
o=Image.new('RGB',(1600,1425)); o.paste(g,(0,0)); [o.paste(im,(i*533,900)) for i,im in enumerate(v)]; [o.paste(im,(i*400,1200)) for i,im in enumerate(lp)]; o.save('bewijs2.jpg',quality=82)"
