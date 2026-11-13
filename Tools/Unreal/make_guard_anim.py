"""
Wachthouding voor de poortwachters: rechtop staan met de hellebaard rechtop in de rechterhand, de voet van de steel
naast de rechtervoet op de grond (roadmap "Poortwachters", 2026-11-13).

AS_Spear_Idle (FreeAnimationLibrary) is een gevechtshouding (benen wijd, knieën gebogen, speer dwars) en past niet.
Dit script maakt een eigen animatie uit de sta-animatie van de mannequin (ademen blijft), met dezelfde reken- en
skeletfuncties als make_smith_anim.py: de rechterpols staat vast naast het lichaam (de steel beweegt niet mee met het
ademen), de hand omsluit de steel (vuist), de duimkant omhoog = de steel recht omhoog (UEWHeldPropComponent: de
steel volgt pink -> wijsvinger). Het hoofd kijkt af en toe een andere kant op.

Uitvoer:  /Game/Exoworld/Shared/Animations/Werk/AS_EW_Wacht_Hellebaard + Saved/anim_wacht.txt (hoogte van de greep:
          zo lang moet de steel onder de hand zijn, zie setup_npcs.py HELD["Wacht"])
Gebruik (editor):  py "<repo>/Tools/Unreal/make_guard_anim.py"
"""
import math
import runpy
from pathlib import Path

import unreal

L = runpy.run_path(str(Path(__file__).with_name("make_smith_anim.py")), run_name="ew_lib")
add, sub, mul, dot, cross, norm = L["add"], L["sub"], L["mul"], L["dot"], L["cross"], L["norm"]
qnorm, qaxis, smooth = L["qnorm"], L["qaxis"], L["smooth"]
Rig, Hand, solve_arm, curl_fingers, turn_world = L["Rig"], L["Hand"], L["solve_arm"], L["curl_fingers"], L["turn_world"]

BASE = "/Game/Characters/UEFN_Mannequin/Animations/Idle/M_Neutral_Stand_Idle_Loop"
OUT_DIR = "/Game/Exoworld/Shared/Animations/Werk"
OUT_NAME = "AS_EW_Wacht_Hellebaard"
REPO = Path(__file__).resolve().parents[2]
POLS = (8.0, 31.0, 118.0)         # rechterpols t.o.v. de voeten: (voor, rechts, hoogte) in cm
# de steel volgt de duimkant van de hand; op het lichaam stond hij 14 graden achterover (zij-opname 2026-11-13) ->
# de richting zoveel naar voren kantelen
STEEL_VOOROVER = 14.0
VUIST = (60.0, 85.0, 55.0)
eal = unreal.EditorAssetLibrary
APE = unreal.AnimPoseExtensions
LOCAL = unreal.AnimPoseSpaces.LOCAL


def main():
    base = unreal.load_asset(BASE)
    out_path = f"{OUT_DIR}/{OUT_NAME}"
    seq = eal.load_asset(out_path) if eal.does_asset_exist(out_path) else eal.duplicate_asset(BASE, out_path)
    model = seq.get_editor_property("data_model_interface")
    nkeys = model.get_number_of_keys()
    seconds = seq.get_play_length()

    rig = Rig(base)
    fingers = [f"{f}_0{k}" for f in ("index", "middle", "ring", "pinky") for k in (1, 2, 3)]
    need = []
    for b in ["hand_r", "thumb_03_r", "hand_l", "head", "ball_r"] + [f"{f}_r" for f in fingers]:
        need += rig.chain(b)
    need = list(dict.fromkeys(need))
    opt = unreal.AnimPoseEvaluationOptions()

    def base_local(i):
        pose = APE.get_anim_pose_at_frame(base, min(i, nkeys - 1), opt)
        loc = {}
        for b in need:
            t = APE.get_bone_pose(pose, b, LOCAL)
            p, r = t.translation, t.rotation
            loc[b] = ((p.x, p.y, p.z), qnorm((r.x, r.y, r.z, r.w)))
        return loc

    loc0 = base_local(0)
    memo = {}
    toe = sub(rig.world("ball_r", loc0, memo)[0], rig.world("foot_r", loc0, memo)[0])
    fwd = (1.0, 0.0, 0.0) if abs(toe[0]) > abs(toe[1]) else (0.0, 1.0, 0.0)
    fwd = mul(fwd, 1.0 if dot(fwd, toe) > 0 else -1.0)
    up = (0.0, 0.0, 1.0)
    side_axis = cross(up, fwd)
    hr = sub(rig.world("hand_r", loc0, memo)[0], rig.world("hand_l", loc0, memo)[0])
    right = mul(side_axis, 1.0 if dot(side_axis, hr) > 0 else -1.0)

    def comp(f, r, z):
        return add(add(mul(fwd, f), mul(right, r)), mul(up, z))

    hand = Hand(rig, loc0, "r")
    fist = dict(loc0)
    curl_fingers(rig, fist, hand, VUIST)
    fist_rot = {f"{f}_r": fist[f"{f}_r"][1] for f in fingers}
    wrist = comp(*POLS)
    pole = norm(comp(-0.25, 0.7, -0.65))           # elleboog naar achteren en iets opzij, hangt naar beneden
    a = math.radians(STEEL_VOOROVER)
    steel_dir = norm(add(mul(up, math.cos(a)), mul(fwd, math.sin(a))))

    tracks = {}
    grips = []
    for i in range(nkeys):
        t = i / max(nkeys - 1, 1)
        loc = base_local(i)
        for b, r in fist_rot.items():
            loc[b] = (loc[b][0], r)
        # hoofd: rustig rondkijken (naar links, rechtdoor, naar rechts), lus sluit
        look = 14.0 * math.sin(2 * math.pi * t) * smooth(abs(math.sin(2 * math.pi * t)) * 1.3)
        for b in ("neck_01", "head"):
            turn_world(rig, loc, b, qaxis(up, look / 2))
        w, rot, reach = solve_arm(rig, loc, "r", wrist, pole, hand, steel_dir)
        grips.append((hand.grip(w, rot), reach))
        for b in [f"{x}_r" for x in ("upperarm", "lowerarm", "hand")] + ["neck_01", "head"] + list(fist_rot):
            p, r = loc[b]
            pos, rots = tracks.setdefault(b, ([], []))
            pos.append(unreal.Vector(*p))
            rots.append(unreal.Quat(r[0], r[1], r[2], r[3]))

    ctrl = seq.get_editor_property("controller")
    have = {str(n) for n in model.get_bone_track_names()}
    ctrl.open_bracket(unreal.Text("EW wacht"), False)
    ones = [unreal.Vector(1, 1, 1)] * nkeys
    for b, (pos, rots) in tracks.items():
        if b not in have:
            ctrl.add_bone_curve(b, False)
        if not ctrl.set_bone_track_keys(b, pos, rots, ones, False):
            unreal.log_warning(f"[EW] wacht: sleutels voor {b} niet gezet")
    ctrl.close_bracket(False)
    eal.save_loaded_asset(seq, only_if_is_dirty=False)

    gz = sum(g[0][2] for g in grips) / len(grips)
    gf = sum(dot(g[0], fwd) for g in grips) / len(grips)
    gr = sum(dot(g[0], right) for g in grips) / len(grips)
    reach = max(g[1] for g in grips)
    msg = (f"AS_EW_Wacht_Hellebaard: {seconds:.1f} s, {nkeys} sleutels; greep gemiddeld voor {gf:.1f} rechts {gr:.1f} "
           f"hoogte {gz:.1f} cm (min {min(g[0][2] for g in grips):.1f}, max {max(g[0][2] for g in grips):.1f}); strekking {reach:.2f}")
    (REPO / "Saved/anim_wacht.txt").write_text(msg + "\n", encoding="utf-8")
    unreal.log_warning(f"[EW] wacht: {msg}")


try:
    main()
except Exception as e:  # noqa: BLE001
    import traceback
    unreal.log_error(f"[EW] wacht mislukt: {e}\n{traceback.format_exc()}")
