"""Meet zittende animaties tegen de zit-loop van UEWSitComponent (AS_Sit_01): plek van bekken, voeten en handen
t.o.v. de wortel, in de ruimte van de animatie (cm), gemiddeld en min/max over 24 beelden.
Doel: weten of een zittende animatie op dezelfde zitplek past (zelfde bekkenhoogte en -afstand achter de voeten).

Gebruik (editor): py "<repo>/Tools/Unreal/measure_seated_anims.py" [--anims pad1,pad2 --out naam.txt]
                  -> Saved/anim_zitten.txt (of Saved/<naam>); werkt voor elke animatie (ook staand)
"""
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
ANIMS = [
    "/Game/FreeAnimationLibrary/Animations/Update_2/Chair/AS_Sit_01",
    "/Game/TavernAnims/Animations/AS_CheersAndDrink",
    "/Game/TavernAnims/Animations/AS_CheersAndDrink2",
    "/Game/TavernAnims/Animations/AS_CheersAndDrink3",
]
if "--anims" in sys.argv:
    ANIMS = sys.argv[sys.argv.index("--anims") + 1].split(",")
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "anim_zitten.txt"
BONES = ["pelvis", "foot_l", "foot_r", "hand_l", "hand_r", "head", "middle_01_l", "middle_01_r"]
APE = unreal.AnimPoseExtensions


def main():
    opt = unreal.AnimPoseEvaluationOptions()
    lines = []
    for path in ANIMS:
        seq = unreal.load_asset(path)
        if not seq:
            lines.append(f"{path}: niet gevonden")
            continue
        n = 24
        acc = {b: [] for b in BONES}
        length = seq.get_play_length()
        for i in range(n):
            pose = APE.get_anim_pose_at_time(seq, length * i / n, opt)
            for b in BONES:
                t = APE.get_bone_pose(pose, b, unreal.AnimPoseSpaces.WORLD).translation
                acc[b].append((t.x, t.y, t.z))
        lines.append(f"{seq.get_name()} ({length:.1f} s)")
        for b in BONES:
            pts = acc[b]
            mean = [sum(p[k] for p in pts) / n for k in range(3)]
            lo = [min(p[k] for p in pts) for k in range(3)]
            hi = [max(p[k] for p in pts) for k in range(3)]
            lines.append(f"  {b:8s} gem ({mean[0]:6.1f},{mean[1]:6.1f},{mean[2]:6.1f})  "
                         f"min ({lo[0]:6.1f},{lo[1]:6.1f},{lo[2]:6.1f})  max ({hi[0]:6.1f},{hi[1]:6.1f},{hi[2]:6.1f})")
    (REPO / "Saved" / OUT).write_text("\n".join(lines) + "\n", encoding="utf-8")
    unreal.log_warning(f"[EW] animatiemeting klaar: Saved/{OUT}")


main()
