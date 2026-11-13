"""
Eigen werk-animatie voor de smid: slaan met de hamer op het aambeeld (roadmap fase 3, dagritmes).

Er zit geen hamer-animatie in de pakketten. Dit script maakt er een uit de sta-animatie van de mannequin:
  - kopie van M_Neutral_Stand_Idle_Loop (ademen en staan blijven), daaroverheen per beeld nieuwe sleutels voor rug,
    nek, beide armen en de vingers;
  - de rechterpols volgt een boog van boven het hoofd naar het aambeeld, de steel van de hamer zwaait mee (de pols
    knikt pas op het laatst door); elleboog en schouder volgen met een eigen twee-botten-IK;
  - de stand van de hand wordt uitgerekend uit dezelfde botten als UEWHeldPropComponent (pink -> wijsvinger = steel,
    pols -> knokkels), dus de hamer in de hand wijst waar dit script hem wil hebben, zonder de botassen te kennen;
  - de linkerhand houdt het werkstuk vast (blijft op zijn plek terwijl het lijf beweegt).
Het slagpunt (baan van de hamer bij de klap) wordt zo opgelost dat het op SLAGPUNT ligt: STA_AFSTAND cm voor de
voeten, op de hoogte van het aambeeld (SM_Prop_Aambeeld: baan op 72 cm). setup_npcs.py zet de smid op die afstand.

Uitvoer:  /Game/Exoworld/Shared/Animations/Werk/AS_EW_Smid_Hameren  + Saved/anim_smid.txt (meetwaarden)
Gebruik (editor):  py "<repo>/Tools/Unreal/make_smith_anim.py"
"""
import math
from pathlib import Path

import unreal

BASE = "/Game/Characters/UEFN_Mannequin/Animations/Idle/M_Neutral_Stand_Idle_Loop"
OUT_DIR = "/Game/Exoworld/Shared/Animations/Werk"
OUT_NAME = "AS_EW_Smid_Hameren"
REPO = Path(__file__).resolve().parents[2]

STA_AFSTAND = 50.0               # cm van de voeten tot het midden van het aambeeld (zelfde getal in setup_npcs.py)
AAMBEELD_Z = 72.0 + 1.5          # baan van het aambeeld + werkstuk
SLAG_S = 1.15                    # seconden per slag (ongeveer; afgerond op een heel aantal slagen in de lus)
STEEL_KOP = 19.25                # hamer: van de greep tot het midden van de kop (props_1535.py)
KOP_BAAN = 6.0                   # van de steel tot de baan van de kop
HOEK_KLAP, HOEK_TOP = -18.0, 105.0      # steel t.o.v. horizontaal (graden; 90 = recht omhoog)
VINGERS = {"r": (55.0, 85.0, 55.0), "l": (45.0, 70.0, 45.0)}    # vuist: buiging per vingerkootje

eal = unreal.EditorAssetLibrary
APE = unreal.AnimPoseExtensions
LOCAL = unreal.AnimPoseSpaces.LOCAL


# ---- rekenen (eigen vectoren en quaternionen, zodat de volgorde van vermenigvuldigen vaststaat) ----------------------
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def length(a): return math.sqrt(dot(a, a))
def lerp(a, b, t): return a + (b - a) * t
def vlerp(a, b, t): return add(mul(a, 1 - t), mul(b, t))


def norm(a):
    n = length(a)
    return mul(a, 1.0 / n) if n > 1e-9 else (0.0, 0.0, 1.0)


def qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def qconj(q): return (-q[0], -q[1], -q[2], q[3])


def qnorm(q):
    n = math.sqrt(sum(c * c for c in q))
    return tuple(c / n for c in q)


def qrot(q, v):
    u = (q[0], q[1], q[2])
    t = mul(cross(u, v), 2.0)
    return add(add(v, mul(t, q[3])), cross(u, t))


def qaxis(axis, deg):
    h = math.radians(deg) / 2
    a = norm(axis)
    s = math.sin(h)
    return (a[0] * s, a[1] * s, a[2] * s, math.cos(h))


def qarc(a, b):
    """Kortste draaiing van richting a naar richting b."""
    a, b = norm(a), norm(b)
    d = dot(a, b)
    if d < -0.9999:
        o = cross(a, (1, 0, 0))
        if length(o) < 1e-3:
            o = cross(a, (0, 1, 0))
        return qaxis(o, 180.0)
    c = cross(a, b)
    return qnorm((c[0], c[1], c[2], 1.0 + d))


def qframe(x, y, z):
    """Quaternion van een rechtsdraaiend assenstelsel (kolommen x, y, z)."""
    m00, m10, m20 = x
    m01, m11, m21 = y
    m02, m12, m22 = z
    tr = m00 + m11 + m22
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        q = ((m21 - m12) / s, (m02 - m20) / s, (m10 - m01) / s, 0.25 * s)
    elif m00 > m11 and m00 > m22:
        s = math.sqrt(1.0 + m00 - m11 - m22) * 2
        q = (0.25 * s, (m01 + m10) / s, (m02 + m20) / s, (m21 - m12) / s)
    elif m11 > m22:
        s = math.sqrt(1.0 + m11 - m00 - m22) * 2
        q = ((m01 + m10) / s, 0.25 * s, (m12 + m21) / s, (m02 - m20) / s)
    else:
        s = math.sqrt(1.0 + m22 - m00 - m11) * 2
        q = ((m02 + m20) / s, (m12 + m21) / s, 0.25 * s, (m10 - m01) / s)
    return qnorm(q)


def frame_from(z_axis, x_hint):
    z = norm(z_axis)
    x = norm(sub(x_hint, mul(z, dot(x_hint, z))))
    return x, cross(z, x), z


def smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


# ---- skelet ----------------------------------------------------------------------------------------------------------
class Rig:
    def __init__(self, seq):
        self.seq = seq
        self.parent = {}

    def chain(self, bone):
        """Botten van de wortel tot en met dit bot."""
        path = [str(n) for n in unreal.AnimationLibrary.find_bone_path_to_root(self.seq, bone)]
        if path and path[-1] == bone:
            path.reverse()                                            # altijd [bot, ouder, ..., wortel]
        if not path or path[0] != bone:
            path = [bone] + [p for p in path if p != bone]
        for child, par in zip(path, path[1:]):
            self.parent[child] = par
        self.parent.setdefault(path[-1], None)
        return list(reversed(path))

    def world(self, bone, loc, memo, stop=None):
        """(plek, draaiing) van een bot in de ruimte van het model (of van bot `stop`)."""
        if bone in memo:
            return memo[bone]
        par = self.parent[bone]
        p, r = loc[bone]
        if par is None or bone == stop:
            out = ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0)) if bone == stop else (p, r)
        else:
            pp, pr = self.world(par, loc, memo, stop)
            out = (add(pp, qrot(pr, p)), qnorm(qmul(pr, r)))
        memo[bone] = out
        return out


def turn_world(rig, loc, bone, q, stop=None):
    """Draai een bot met q (in modelruimte); kinderen draaien mee."""
    par = rig.parent[bone]
    pr = rig.world(par, loc, {}, stop)[1] if par and bone != stop else (0.0, 0.0, 0.0, 1.0)
    p, r = loc[bone]
    loc[bone] = (p, qnorm(qmul(qmul(qconj(pr), q), qmul(pr, r))))


def set_world_rot(rig, loc, bone, wr):
    pr = rig.world(rig.parent[bone], loc, {})[1]
    loc[bone] = (loc[bone][0], qnorm(qmul(qconj(pr), wr)))


class Hand:
    """Greep van een hand in de ruimte van het handbot (zelfde botten als UEWHeldPropComponent)."""

    def __init__(self, rig, loc, side):
        self.side = side
        self.bone = f"hand_{side}"
        memo = {}
        pos = {n: rig.world(f"{n}_{side}", loc, memo, self.bone)[0] for n in ("middle_01", "index_01", "pinky_01", "thumb_03")}
        self.knuckle = pos["middle_01"]
        self.fingers = norm(self.knuckle)
        self.thumb = norm(sub(pos["index_01"], pos["pinky_01"]))
        palm = norm(cross(self.fingers, self.thumb))
        self.palm = palm if dot(palm, pos["thumb_03"]) > 0 else mul(palm, -1)
        self.frame = qframe(*frame_from(self.thumb, self.fingers))

    def aim(self, steel, onderarm):
        """Draaiing van de hand (modelruimte): steel langs `steel`, de knokkels zoveel mogelijk in het verlengde van de onderarm."""
        return qnorm(qmul(qframe(*frame_from(steel, onderarm)), qconj(self.frame)))

    def grip(self, wrist, rot):
        return add(add(wrist, qrot(rot, mul(self.knuckle, 0.85))), mul(qrot(rot, self.palm), 3.5))


def curl_fingers(rig, loc, hand, angles):
    """Vuist: elk kootje buigt om de as pink -> wijsvinger, naar de handpalm toe."""
    side = hand.side
    sign = 1.0 if dot(cross(hand.thumb, hand.fingers), hand.palm) > 0 else -1.0
    for finger in ("index", "middle", "ring", "pinky"):
        for k, ang in enumerate(angles, 1):
            turn_world(rig, loc, f"{finger}_0{k}_{side}", qaxis(hand.thumb, sign * ang), stop=hand.bone)


def two_bone(s, w, l1, l2, pole):
    """Elleboog en (zo nodig ingekorte) pols voor schouder s en polsdoel w."""
    d = sub(w, s)
    dist = min(max(length(d), abs(l1 - l2) + 0.5), (l1 + l2) * 0.985)
    dn = norm(d)
    a = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    pp = norm(sub(pole, mul(dn, dot(pole, dn))))
    return add(add(s, mul(dn, a)), mul(pp, h)), add(s, mul(dn, dist)), dist / (l1 + l2)


def solve_arm(rig, loc, side, wrist, pole, hand, steel):
    """Zet bovenarm, onderarm en hand; geeft (pols, draaiing hand, strekking 0..1) terug."""
    up, low, hb = f"upperarm_{side}", f"lowerarm_{side}", f"hand_{side}"
    memo = {}
    s, u0 = rig.world(up, loc, memo)
    l1, l2 = length(loc[low][0]), length(loc[hb][0])
    elbow, wrist, reach = two_bone(s, wrist, l1, l2, pole)
    set_world_rot(rig, loc, up, qmul(qarc(qrot(u0, loc[low][0]), sub(elbow, s)), u0))
    f0 = rig.world(low, loc, {})[1]
    set_world_rot(rig, loc, low, qmul(qarc(qrot(f0, loc[hb][0]), sub(wrist, elbow)), f0))
    rot = hand.aim(steel, sub(wrist, elbow))
    set_world_rot(rig, loc, hb, rot)
    return rig.world(hb, loc, {})[0], rot, reach


# ---- de beweging -----------------------------------------------------------------------------------------------------
def swing(phase, amp):
    """Hoe ver de hamer geheven is (0 = op het aambeeld, 1 = boven) en of hij op de terugweg is."""
    if phase < 0.12:                                   # hamer rust even op het werkstuk (terugvering)
        return 0.0, False
    if phase < 0.60:
        return amp * smooth((phase - 0.12) / 0.48), False
    if phase < 0.68:
        return amp, True
    u = (phase - 0.68) / 0.32
    return amp * (1 - u * u), True


def main():
    base = unreal.load_asset(BASE)
    if not base:
        raise RuntimeError(f"basisanimatie niet gevonden: {BASE}")
    out_path = f"{OUT_DIR}/{OUT_NAME}"
    # bestaat hij al: overschrijven (niet weggooien, anders verliezen de NPC's in de kaarten hun verwijzing)
    seq = eal.load_asset(out_path) if eal.does_asset_exist(out_path) else eal.duplicate_asset(BASE, out_path)
    model = seq.get_editor_property("data_model_interface")
    nkeys = model.get_number_of_keys()
    seconds = seq.get_play_length()
    blows = max(1, round(seconds / SLAG_S))
    amps = [1.0, 0.84, 0.93, 0.8]

    rig = Rig(base)
    need = []
    fingers = [f"{f}_0{k}" for f in ("index", "middle", "ring", "pinky") for k in (1, 2, 3)]
    for side in ("r", "l"):
        for b in [f"hand_{side}", f"thumb_03_{side}"] + [f"{f}_{side}" for f in fingers]:
            need += rig.chain(b)
    need += rig.chain("head") + rig.chain("ball_r")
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

    # richtingen van het model: voor = waar de tenen heen wijzen, rechts = kant van de rechterhand
    loc0 = base_local(0)
    memo = {}
    toe = sub(rig.world("ball_r", loc0, memo)[0], rig.world("foot_r", loc0, memo)[0])
    fwd = (1.0, 0.0, 0.0) if abs(toe[0]) > abs(toe[1]) else (0.0, 1.0, 0.0)
    fwd = mul(fwd, 1.0 if dot(fwd, toe) > 0 else -1.0)
    up = (0.0, 0.0, 1.0)
    side_axis = cross(up, fwd)
    hr = sub(rig.world("hand_r", loc0, memo)[0], rig.world("hand_l", loc0, memo)[0])
    right = mul(side_axis, 1.0 if dot(side_axis, hr) > 0 else -1.0)
    # teken van 'voorover buigen' om de rechts-as: de nek moet naar voren gaan
    test = dict(loc0)
    neck0 = rig.world("neck_01", test, {})[0]
    turn_world(rig, test, "spine_02", qaxis(right, 10.0))
    lean_sign = 1.0 if dot(sub(rig.world("neck_01", test, {})[0], neck0), fwd) > 0 else -1.0
    # teken van 'rechterschouder naar achteren' om de omhoog-as
    test = dict(loc0)
    sh0 = rig.world("upperarm_r", test, {})[0]
    turn_world(rig, test, "spine_02", qaxis(up, 10.0))
    twist_sign = 1.0 if dot(sub(rig.world("upperarm_r", test, {})[0], sh0), fwd) < 0 else -1.0

    hands = {s: Hand(rig, loc0, s) for s in ("r", "l")}
    # vingers: vaste vuist (lokale draaiingen, één keer uitgerekend en in elk beeld gezet)
    fist = dict(loc0)
    for s in ("r", "l"):
        curl_fingers(rig, fist, hands[s], VINGERS[s])
    finger_bones = [f"{f}_{s}" for s in ("r", "l") for f in fingers]
    fist_rot = {b: fist[b][1] for b in finger_bones}

    def comp(f, r, z):
        return add(add(mul(fwd, f), mul(right, r)), mul(up, z))

    def body(loc, s):
        """Rug en nek voor heffing s (0 = klap, 1 = boven)."""
        lean = 38.0 - 26.0 * s                     # bij de klap ver voorover (arm reikt anders niet tot de baan)
        twist = -3.0 + 13.0 * s
        for b in ("spine_02", "spine_04"):
            turn_world(rig, loc, b, qaxis(right, lean_sign * lean / 2))
            turn_world(rig, loc, b, qaxis(up, twist_sign * twist / 2))
        for b in ("neck_01", "head"):
            turn_world(rig, loc, b, qaxis(right, lean_sign * 9.0))
            turn_world(rig, loc, b, qaxis(up, -twist_sign * twist / 2))      # hoofd blijft naar het werk kijken

    def steel(s, back):
        g = s ** (0.6 if back else 1.3)
        a = math.radians(lerp(HOEK_KLAP, HOEK_TOP, g))
        return norm(add(mul(fwd, math.cos(a)), mul(up, math.sin(a))))

    pole_r = comp(-0.35, 0.55, -0.75)
    pole_l = comp(-0.35, -0.55, -0.75)
    left_target = comp(38.0, -16.0, 84.0)              # houdt het werkstuk (tang) links op het aambeeld
    left_steel = norm(comp(1.0, 0.2, -0.25))

    def face(wrist, rot, a, elbow_to_wrist):
        x = frame_from(a, elbow_to_wrist)[0]
        return add(add(hands["r"].grip(wrist, rot), mul(a, STEEL_KOP)), mul(x, KOP_BAAN))

    # polsplek bij de klap zo kiezen dat de baan van de hamer op het aambeeld ligt
    target = comp(STA_AFSTAND, 8.0, AAMBEELD_Z)
    loc = dict(loc0)
    body(loc, 0.0)
    sh_klap = rig.world("upperarm_r", loc, {})[0]
    wrist_klap = add(target, comp(-30.0, 4.0, 14.0))
    a0 = steel(0.0, False)
    reach = 0.0
    for _ in range(8):
        trial = dict(loc)
        w, rot, reach = solve_arm(rig, trial, "r", wrist_klap, pole_r, hands["r"], a0)
        elbow = rig.world("lowerarm_r", trial, {})[0]
        hit = face(w, rot, a0, sub(w, elbow))
        wrist_klap = add(wrist_klap, sub(target, hit))
    off_klap = sub(wrist_klap, sh_klap)
    off_top = comp(14.0, 10.0, 16.0)

    def wrist_offset(s):
        d = norm(vlerp(norm(off_klap), norm(off_top), s))
        return mul(d, lerp(length(off_klap), length(off_top), s))

    tracks = {}
    report = []
    for i in range(nkeys):
        phase_all = (i / max(nkeys - 1, 1)) * blows
        n = int(phase_all) % blows
        phase = phase_all - int(phase_all)
        s, back = swing(phase, amps[n % len(amps)])
        loc = base_local(i)
        for b in finger_bones:
            loc[b] = (loc[b][0], fist_rot[b])
        body(loc, s)
        sh = rig.world("upperarm_r", loc, {})[0]
        a = steel(s, back)
        w, rot, rr = solve_arm(rig, loc, "r", add(sh, wrist_offset(s)), pole_r, hands["r"], a)
        elbow = rig.world("lowerarm_r", loc, {})[0]
        hit = face(w, rot, a, sub(w, elbow))
        jolt = 1.4 * math.exp(-phase / 0.05)          # linkerhand veert mee met de klap
        _, _, rl = solve_arm(rig, loc, "l", add(left_target, mul(up, -jolt)), pole_l, hands["l"], left_steel)
        if phase < 1.0 / max(nkeys / blows, 1) or abs(s - 1.0) < 0.02:
            report.append(f"beeld {i}: heffing {s:.2f}, baan f={dot(hit, fwd):.1f} r={dot(hit, right):.1f} z={hit[2]:.1f}, "
                          f"pols z={w[2]:.1f}, strekking r {rr:.2f} l {rl:.2f}")
        for b in (["spine_02", "spine_04", "neck_01", "head"] + [f"{x}_{sd}" for sd in ("r", "l") for x in ("upperarm", "lowerarm", "hand")]
                  + finger_bones):
            p, r = loc[b]
            pos, rots = tracks.setdefault(b, ([], []))
            pos.append(unreal.Vector(*p))
            rots.append(unreal.Quat(r[0], r[1], r[2], r[3]))

    ctrl = seq.get_editor_property("controller")
    have = {str(n) for n in model.get_bone_track_names()}
    ctrl.open_bracket(unreal.Text("EW hameren"), False)
    ones = [unreal.Vector(1, 1, 1)] * nkeys
    for b, (pos, rots) in tracks.items():
        if b not in have:
            ctrl.add_bone_curve(b, False)
        if not ctrl.set_bone_track_keys(b, pos, rots, ones, False):
            unreal.log_warning(f"[EW] hameren: sleutels voor {b} niet gezet")
    ctrl.close_bracket(False)
    eal.save_loaded_asset(seq, only_if_is_dirty=False)

    head = (f"AS_EW_Smid_Hameren: {seconds:.2f} s, {nkeys} sleutels, {blows} slagen; voor={fwd} rechts={right}; "
            f"slagpunt gevraagd f={STA_AFSTAND} z={AAMBEELD_Z}; strekking bij de klap {reach:.2f}")
    (REPO / "Saved").mkdir(exist_ok=True)
    (REPO / "Saved/anim_smid.txt").write_text("\n".join([head] + report) + "\n", encoding="utf-8")
    unreal.log_warning(f"[EW] hameren: {head}")
    for line in report[:12]:
        unreal.log_warning(f"[EW] hameren: {line}")


# make_guard_anim.py laadt dit bestand met runpy (run_name "ew_lib") voor de reken- en skeletfuncties
if __name__ != "ew_lib":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        import traceback
        unreal.log_error(f"[EW] hameren mislukt: {e}\n{traceback.format_exc()}")
