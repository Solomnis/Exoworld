"""Greep in een Kimodo-animatie: de hand pakt een gereedschap vast (roadmap "Eigen animaties maken", 2026-11-23).

Kimodo geeft ontspannen, open handen, en de pols knikt vaak. Met een voorwerp in de hand (UEWHeldPropComponent: het
voorwerp wijst naar de knokkels, -Y) hing de zaag daardoor recht naar beneden. Dit script zet per beeld:
  - de hand in het verlengde van de onderarm (de duimkant blijft zoveel mogelijk waar hij was), zodat een zaag of
    schop langs de arm wijst;
  - de vingers in een vaste vuist (zelfde buiging als de smid, make_smith_anim.py).
Rekenfuncties uit make_smith_anim.py (Rig, Hand, curl_fingers, set_world_rot).

Gebruik (editor):  py @Tools/Unreal/kimodo_grip.py --anim AS_KM_zagen_02 [--hand r|l|both] [--wrist 1.0]
  Gereedschap met een steel in twee handen (schop, schoffel): --hand both --wrist 0 (de steel volgt de lijn tussen de handen)
  --wrist 0..1: hoeveel van de polsknik eruit gaat (1 = recht in het verlengde van de onderarm)
  --curl a,b,c: buiging per vingerkootje in graden (standaard vuist 55,85,55; vlakke hand bv. 10,12,6)
"""
import runpy
import sys
from pathlib import Path

import unreal

L = runpy.run_path(str(Path(__file__).with_name("make_smith_anim.py")), run_name="ew_lib")
Rig, Hand, curl_fingers, set_world_rot = L["Rig"], L["Hand"], L["curl_fingers"], L["set_world_rot"]
qrot, qnorm, sub, norm, dot, mul, add = L["qrot"], L["qnorm"], L["sub"], L["norm"], L["dot"], L["mul"], L["add"]
VINGERS = L["VINGERS"]
APE, LOCAL = unreal.AnimPoseExtensions, unreal.AnimPoseSpaces.LOCAL
eal = unreal.EditorAssetLibrary
BASE = "/Game/Exoworld/Shared/Animations/Kimodo"


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv and sys.argv.index(name) + 1 < len(sys.argv) else default


def slerp(a, b, t):
    d = dot(a[:3], b[:3]) + a[3] * b[3]
    if d < 0:
        b, d = tuple(-x for x in b), -d
    if d > 0.9995:
        return qnorm(tuple(x + (y - x) * t for x, y in zip(a, b)))
    import math
    th = math.acos(min(d, 1.0))
    s = math.sin(th)
    wa, wb = math.sin((1 - t) * th) / s, math.sin(t * th) / s
    return qnorm(tuple(wa * x + wb * y for x, y in zip(a, b)))


def main():
    name = arg("--anim")
    hand_arg = arg("--hand", "r")
    sides = ["r", "l"] if hand_arg == "both" else [hand_arg]
    wrist_k = float(arg("--wrist", "1.0"))
    path = f"{BASE}/{name}"
    seq = eal.load_asset(path)
    if not seq:
        raise RuntimeError(f"niet gevonden: {path}")
    model = seq.get_editor_property("data_model_interface")
    nkeys = model.get_number_of_keys()
    rig = Rig(seq)
    fingers = {sd: [f"{f}_0{k}_{sd}" for f in ("index", "middle", "ring", "pinky") for k in (1, 2, 3)] for sd in sides}
    need = []
    for sd in sides:
        for b in [f"hand_{sd}", f"thumb_03_{sd}", f"lowerarm_{sd}"] + fingers[sd]:
            need += rig.chain(b)
    need = list(dict.fromkeys(need))
    opt = unreal.AnimPoseEvaluationOptions()

    def local(i):
        pose = APE.get_anim_pose_at_frame(seq, i, opt)
        out = {}
        for b in need:
            t = APE.get_bone_pose(pose, b, LOCAL)
            p, r = t.translation, t.rotation
            out[b] = ((p.x, p.y, p.z), qnorm((r.x, r.y, r.z, r.w)))
        return out

    loc0 = local(0)
    hands, fist_rot = {}, {}
    for sd in sides:
        hands[sd] = Hand(rig, loc0, sd)
        fist = dict(loc0)
        # stevige vuist om de steel (ook links); --curl a,b,c = eigen buiging per kootje (2026-11-26: vlakke hand bij
        # het kou-gebaar, armen wrijven: 10,12,6)
        curl = tuple(float(x) for x in arg("--curl").split(",")) if arg("--curl") else VINGERS["r"]
        curl_fingers(rig, fist, hands[sd], curl)
        fist_rot.update({b: fist[b][1] for b in fingers[sd]})

    tracks = {}
    for sd in sides:
        for b in [f"hand_{sd}"] + fingers[sd]:
            tracks[b] = ([], [])
    bends = []
    for i in range(nkeys):
        loc = local(i)
        for sd in sides:
            hb = f"hand_{sd}"
            if wrist_k > 0:
                memo = {}
                elbow = rig.world(f"lowerarm_{sd}", loc, memo)[0]
                wrist, hr = rig.world(hb, loc, memo)
                forearm = norm(sub(wrist, elbow))
                bends.append(dot(qrot(hr, hands[sd].fingers), forearm))
                target = hands[sd].aim(qrot(hr, hands[sd].thumb), forearm)   # duim blijft, knokkels langs de onderarm
                set_world_rot(rig, loc, hb, slerp(hr, target, wrist_k))
            for b in fingers[sd]:
                loc[b] = (loc[b][0], fist_rot[b])
        for b in tracks:
            p, r = loc[b]
            tracks[b][0].append(unreal.Vector(*p))
            tracks[b][1].append(unreal.Quat(r[0], r[1], r[2], r[3]))

    ctrl = seq.get_editor_property("controller")
    ctrl.open_bracket(unreal.Text("EW greep"), False)
    ones = [unreal.Vector(1, 1, 1)] * nkeys
    for b, (pos, rots) in tracks.items():
        if not ctrl.set_bone_track_keys(b, pos, rots, ones, False):
            unreal.log_warning(f"[EW] greep: sleutels voor {b} niet gezet")
    ctrl.close_bracket(False)
    eal.save_loaded_asset(seq, only_if_is_dirty=False)
    import math
    knik = ""
    if bends:
        ang = [math.degrees(math.acos(max(-1.0, min(1.0, c)))) for c in bends]
        knik = f"; polsknik was {min(ang):.0f}-{max(ang):.0f} graden (gem. {sum(ang) / len(ang):.0f})"
    unreal.log_warning(f"[EW] greep: {name}: handen {sides} vuist, pols {wrist_k:.0%} recht{knik}, {nkeys} beelden")


try:
    main()
finally:
    if "--quit" in sys.argv:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
