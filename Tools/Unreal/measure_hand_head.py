"""Meet per beeld de afstand van een hand tot het hoofd in een animatie (eten, gapen: komt de hand echt bij de mond?)
en hoe ver het eind van het begin ligt (lus zonder sprong). 2026-11-26, eet-animatie.

Gebruik (editor):  py @Tools/Unreal/measure_hand_head.py --anims AS_KM_eten_00,AS_KM_eten_01 [--hand hand_l]
"""
import math
import sys

import unreal

BASE = "/Game/Exoworld/Shared/Animations/Kimodo"
APE = unreal.AnimPoseExtensions


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv and sys.argv.index(name) + 1 < len(sys.argv) else default


def pos(pose, bone):
    t = APE.get_bone_pose(pose, bone, unreal.AnimPoseSpaces.WORLD)
    return t.translation


def main():
    hand = arg("--hand", "hand_l")
    for name in arg("--anims", "").split(","):
        seq = unreal.load_asset(f"{BASE}/{name}")
        if not seq:
            unreal.log_warning(f"[EW] meet: {name} niet gevonden")
            continue
        n = unreal.AnimationLibrary.get_num_frames(seq)
        opts = unreal.AnimPoseEvaluationOptions()
        d, prev_close, bites = [], False, 0
        for f in range(0, n, 3):
            p = APE.get_anim_pose_at_frame(seq, f, opts)
            h, k = pos(p, hand), pos(p, "head")
            dist = math.dist((h.x, h.y, h.z), (k.x, k.y, k.z))
            d.append(dist)
            close = dist < 22.0
            bites += 1 if close and not prev_close else 0
            prev_close = close
        p0, p1 = APE.get_anim_pose_at_frame(seq, 0, opts), APE.get_anim_pose_at_frame(seq, n - 1, opts)
        jump = max(math.dist((pos(p0, b).x, pos(p0, b).y, pos(p0, b).z), (pos(p1, b).x, pos(p1, b).y, pos(p1, b).z))
                   for b in (hand, "hand_r", "head", "pelvis"))
        unreal.log_warning(f"[EW] meet {name}: {n} beelden, hand-hoofd min {min(d):.0f} max {max(d):.0f} cm, "
                           f"happen {bites}, sprong eind-begin {jump:.0f} cm | " + " ".join(f"{x:.0f}" for x in d[::2]))


main()
