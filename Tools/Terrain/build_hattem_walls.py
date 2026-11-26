"""
Plaatsingsdata voor de stadsmuur en muurtorens van Hattem 1535 (v2): Art/Terrain/Hattem_1535/walls.json.

Invoer: blockout.json (muurlijn 'ring', poorten, torens; Tools/Terrain/build_hattem_blockout.py) en de hoogtekaart
(heightmap.json + .r16). De muurlijn zelf verandert NIET; dit script verdeelt hem in modulaire stukken uit
Tools/Blender/generators/hattem_walls.py:
  * SM_Muur_Recht_10 / _5 / _2 (10, 5 en 2,5 m), met een kleine X-schaal (meestal < 5%) zodat een stuk lijn precies vol is;
  * SM_Muur_Hoek_R<graden>/_L<graden> op de knikken van de ring (2,5 m, in stappen van 5 graden; R = naar rechts);
  * SM_Muur_Eind_L / _R waar de muur tegen een poort stopt (eindpijler);
  * SM_Toren_Rond (hol, met deur en weergangdeuren) op de torenplekken, 1,0 m naar buiten geschoven.
Hoogte: de muur volgt een 'kruinlijn' (hoogste maaiveld in een venster van +-12 m, daarna uitgemiddeld), zodat hij over
dipjes (de kasteelgracht kruist de ring) heen loopt; elk stuk kantelt (pitch) zodat de weergang doorloopt.

Lokaal assenstelsel van alle stukken (Blender en dus dit bestand): X = langs de muur in looprichting van de ring
(met de klok mee), +Y = naar buiten (veld/gracht), Z = omhoog, draaipunt = op de muurlijn op 'maaiveld' (kruinlijn).
De binnenkant van de muur (pijlers onder de weergang) ligt op Y = -0,75: dezelfde binnenkant als het oude blokmodel
(1,5 m dik, gecentreerd), dus huizen die vrij staan van het blokmodel staan ook vrij van deze muur. Naar buiten is
de muur dikker (talud tot Y = +2,35 onder de grond).

Gebruik:  python Tools/Terrain/build_hattem_walls.py [--preview]
Uitvoer:  Art/Terrain/Hattem_1535/walls.json (+ walls_preview.png met --preview)
Daarna:   blender -b --factory-startup -P Tools/Blender/generators/hattem_walls.py   (leest de benodigde hoeken hieruit)
          in Unreal: Tools/Unreal/setup_hattem_walls.py
"""
import json
import math
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"

UNIT = 2.5                      # m: kleinste module; 10 = 4 eenheden, 5 = 2 eenheden
CORNER_HALF = 1.25              # m: een hoekstuk is 2 x 1,25 m (geknikt in het midden)
CORNER_STEP = 1                 # graden: hoekstukken per graad (was 5: tot 2,5 graden fout gaf een spleet, feedback 8-11-2026)
CORNER_OVERLAP = 0.05           # m: rechte stukken lopen zo ver in het hoekstuk door (geen kier bij de restfout)
PITCH_STEP = 0.8                # graden: max hellingsverschil tussen buurstukken (7 m hoog: 0,1 m, = de overlap)
PIECE_OVERLAP = 0.05            # m: rechte stukken steken zoveel over in hun buren (geen spleet bij een hellingsverschil)
CORNER_MIN = 2.5                # graden: kleinere knikken krijgen geen hoekstuk (de stukken overlappen een paar cm)
TOWER_OFFSET = 1.0              # m: torenmidden ligt zoveel buiten de muurlijn (zelfde als hattem_walls.py)
TOWER_R_OUT, TOWER_R_IN = 4.0, 2.9
WALL_Y_VISIBLE = (-0.75, 1.85)  # m: zichtbare doorsnede van de muur (binnenkant pijlers .. talud op maaiveld)
CREST_MAX_WIN = 12.0            # m: kruinlijn = hoogste maaiveld binnen +- dit venster ...
CREST_SMOOTH = 10.0             # m: ... daarna uitgemiddeld over +- dit venster
MAX_PITCH = 10.0                # graden


# --- hoogte ----------------------------------------------------------------------------------------
meta = json.loads((TERRAIN / "heightmap.json").read_text(encoding="utf-8"))
raw = (TERRAIN / f"heightmap_{meta['width_px']}x{meta['height_px']}.r16").read_bytes()


def ground(x, y):
    """Bilineair (1 m-raster), m NAP."""
    fx, fy = x - meta["rd_top_left"][0], meta["rd_top_left"][1] - y
    c0, r0 = int(math.floor(fx)), int(math.floor(fy))
    tx, ty = fx - c0, fy - r0

    def px(c, r):
        c = min(max(c, 0), meta["width_px"] - 1)
        r = min(max(r, 0), meta["height_px"] - 1)
        v = struct.unpack_from("<H", raw, (r * meta["width_px"] + c) * 2)[0]
        return (v - 32768) / 128.0 * meta["zscale_cm"] / 100.0
    return ((px(c0, r0) * (1 - tx) + px(c0 + 1, r0) * tx) * (1 - ty) +
            (px(c0, r0 + 1) * (1 - tx) + px(c0 + 1, r0 + 1) * tx) * ty)


# --- ring als functie van booglengte --------------------------------------------------------------
data = json.loads((TERRAIN / "blockout.json").read_text(encoding="utf-8"))
RING = [tuple(map(float, p)) for p in data["ring"]]
N = len(RING)
SEGS = []                       # (start, end, heading_deg, length, s0)
s_acc = 0.0
for i in range(N):
    a, b = RING[i], RING[(i + 1) % N]
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    SEGS.append((a, b, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), L, s_acc))
    s_acc += L
PERIM = s_acc


def at(s):
    s %= PERIM
    for a, b, h, L, s0 in SEGS:
        if s0 <= s <= s0 + L + 1e-9:
            t = (s - s0) / L
            return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
    return RING[0]


# kruinlijn
STEP = 1.0
n_s = int(PERIM / STEP) + 1
g_line = [ground(*at(i * STEP)) for i in range(n_s)]


def window(vals, half, fn):
    k = int(round(half / STEP))
    n = len(vals)
    return [fn([vals[(i + j) % n] for j in range(-k, k + 1)]) for i in range(n)]


crest_vals = window(window(g_line, CREST_MAX_WIN, max), CREST_SMOOTH, lambda v: sum(v) / len(v))


def crest(s):
    s %= PERIM
    f = s / STEP
    i = int(f)
    t = f - i
    return crest_vals[i % n_s] * (1 - t) + crest_vals[(i + 1) % n_s] * t


# --- uitsparingen: poorten en torens (in booglengte per segment) -------------------------------------
def gate_half_width(g):        # zelfde regel als Tools/Unreal/setup_hattem_blockout.py
    if g.get("model"):
        return g.get("half_width", 3.0)
    return 6.0 if g["name"].startswith("Hoenwaard") else 4.5


def project(p):
    """Dichtstbijzijnde punt op de ring: (s, afstand, segmentindex)."""
    best = None
    for i, (a, b, h, L, s0) in enumerate(SEGS):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (L * L)))
        d = math.hypot(p[0] - (a[0] + dx * t), p[1] - (a[1] + dy * t))
        if best is None or d < best[1]:
            best = (s0 + t * L, d, i)
    return best


def outward(h_deg):
    """Ring loopt met de klok mee -> buiten = links van de looprichting."""
    a = math.radians(h_deg)
    return -math.sin(a), math.cos(a)


cuts = []          # (s_begin, s_end, soort, naam)
gates_out = []
for g in data["gates"]:
    s, d, i = project(g["pos"])
    hw = gate_half_width(g)
    cuts.append((s - hw, s + hw, "poort", g["name"]))
    gates_out.append({"name": g["name"], "s": round(s, 2), "half_width": hw})

# kasteeltorens (2026-11-21, roadmap "Weergang rond lopen"): de ring liep op 3,3 m van het midden van de grote SW-toren
# van het kasteel (hattem_castle.py: "dikke tinnen" op de veldhoeken, straal R_BIG) dwars door die toren heen; de
# weergang botste daar op het metselwerk. Nu stopt de stadsmuur tegen het kasteel (eindpijlers, net als bij een poort)
# vanaf waar de zichtbare doorsnede (WALL_Y_VISIBLE) binnen straal + marge van een tinne komt.
CASTLE_R_BIG = 7.0              # zelfde als hattem_castle.py R_BIG
CASTLE_MARGIN = 0.3
castle_cuts = []
c_ = data.get("castle")
if c_:
    ca = math.radians(c_["yaw_deg"])
    hx, hy = c_["size"][0] / 2, c_["size"][1] / 2
    for corner, (u, v) in (("SW", (-hx, -hy)), ("NW", (-hx, hy))):
        tx = c_["center"][0] + u * math.cos(ca) - v * math.sin(ca)
        ty = c_["center"][1] + u * math.sin(ca) + v * math.cos(ca)
        hit = []
        for i in range(int(PERIM * 10)):
            s_ = i / 10.0
            px_, py_ = at(s_)
            seg_ = next(k for k, (a2, b2, h2, L2, s02) in enumerate(SEGS) if s02 <= s_ <= s02 + L2 + 1e-9)
            ox_, oy_ = outward(SEGS[seg_][2])
            if any(math.hypot(px_ + ox_ * yy - tx, py_ + oy_ * yy - ty) < CASTLE_R_BIG + CASTLE_MARGIN
                   for yy in WALL_Y_VISIBLE):
                hit.append(s_)
        if hit:
            castle_cuts.append((min(hit), max(hit), corner))
    # tussen de twee tinnen ligt de westmuur van het kasteel op de ring: daar is het kasteel zelf de verdediging,
    # dus één onderbreking van de eerste tot de laatste toren
    if castle_cuts:
        c0_, c1_ = min(c[0] for c in castle_cuts), max(c[1] for c in castle_cuts)
        cuts.append((c0_, c1_, "poort", "Kasteel"))
        print(f"  kasteel ({', '.join(c[2] for c in castle_cuts)}): stadsmuur onderbroken van s {c0_:.1f} tot {c1_:.1f}")
        castle_cuts = [{"name": "Kasteel", "s": round((c0_ + c1_) / 2, 2), "half_width": round((c1_ - c0_) / 2, 2)}]

towers_out = []
for t in data["towers"]:
    s, d, i = project(t["pos"])
    # vlak bij een knik: op de knik zetten en de bissectrice als 'buiten' nemen
    a, b, h, L, s0 = SEGS[i]
    if s - s0 < 6.0 and abs(SEGS[i - 1][2] - h) > 1:
        s, hdg = s0, (SEGS[i - 1][2] + ((h - SEGS[i - 1][2] + 180) % 360 - 180) / 2)
    elif s0 + L - s < 6.0:
        nh = SEGS[(i + 1) % N][2]
        s, hdg = s0 + L, h + ((nh - h + 180) % 360 - 180) / 2
    else:
        hdg = h
    px, py = at(s)
    ox, oy = outward(hdg)
    cx, cy = px + ox * TOWER_OFFSET, py + oy * TOWER_OFFSET
    # per segment in de buurt: hoe ver vanaf het voetpunt de muur moet stoppen, zodat de hele zichtbare doorsnede
    # in het metselwerk van de toren eindigt (straal TOWER_R_IN..TOWER_R_OUT)
    for j, (a2, b2, h2, L2, s02) in enumerate(SEGS):
        dx, dy = (b2[0] - a2[0]) / L2, (b2[1] - a2[1]) / L2
        u = (cx - a2[0]) * dx + (cy - a2[1]) * dy                   # voetpunt langs het segment
        yc = (cx - a2[0]) * -dy + (cy - a2[1]) * dx                  # torenmidden t.o.v. de lijn (+ = buiten/links)
        if abs(yc) > TOWER_R_OUT or u < -TOWER_R_OUT - 2 or u > L2 + TOWER_R_OUT + 2:
            continue
        lo, hi = WALL_Y_VISIBLE[0] - yc, WALL_Y_VISIBLE[1] - yc
        m = 0.0 if lo <= 0.0 <= hi else min(abs(lo), abs(hi))
        reach = math.sqrt(max(0.0, (TOWER_R_IN + 0.08) ** 2 - m * m))
        far = math.hypot(reach, max(abs(lo), abs(hi)))
        if far > TOWER_R_OUT + 0.05:
            print(f"  let op: {t['name']} segment {j}: muurhoek steekt {far - TOWER_R_OUT:.2f} m buiten de toren uit")
        c0, c1 = max(s02 + u - reach, s02), min(s02 + u + reach, s02 + L2)     # alleen binnen dit segment
        if c1 > c0:
            cuts.append((c0, c1, "toren", t["name"]))
    towers_out.append({"name": t["name"], "rd": [round(cx, 3), round(cy, 3)], "z": round(crest(s), 3),
                       "yaw_rd": round(hdg, 3), "s": round(s, 2)})


def in_cut(s, margin=0.0):
    for c0, c1, kind, name in cuts:
        for k in (-PERIM, 0.0, PERIM):
            if c0 + k - margin <= s <= c1 + k + margin:
                return (kind, name)
    return None


# --- hoeken ------------------------------------------------------------------------------------------
def corner_name(turn):
    b = int(round(abs(turn) / CORNER_STEP)) * CORNER_STEP
    return f"SM_Muur_Hoek_{'L' if turn > 0 else 'R'}{b:02d}", (b if turn > 0 else -b)


corners = {}        # ringindex -> (naam, gebinde hoek)
for i in range(N):
    h_in, h_out = SEGS[i - 1][2], SEGS[i][2]
    turn = (h_out - h_in + 180) % 360 - 180
    if abs(turn) < CORNER_MIN:
        continue
    s = SEGS[i][4]
    if in_cut(s, CORNER_HALF + 0.3):
        continue
    corners[i] = corner_name(turn) + (h_in, turn)


# --- stukken -----------------------------------------------------------------------------------------
pieces = []
chain_dev = []                  # m: afwijking van de ketting t.o.v. de kruinlijn (rapport)


def piece(asset, s_a, s_b, seg, scale_x=1.0, note="", za=None, zb=None):
    a, b, h, L, s0 = SEGS[seg]
    sm = (s_a + s_b) / 2
    x, y = at(sm)
    za = crest(s_a) if za is None else za
    zb = crest(s_b) if zb is None else zb
    pitch = math.degrees(math.atan2(zb - za, s_b - s_a))
    pitch = max(-MAX_PITCH, min(MAX_PITCH, pitch))
    pieces.append({"asset": asset, "rd": [round(x, 3), round(y, 3)], "z": round((za + zb) / 2, 3),
                   "yaw_rd": round(h, 3), "pitch": round(pitch, 3), "scale_x": round(scale_x, 4),
                   "s": [round(s_a, 2), round(s_b, 2)], "seg": seg, **({"note": note} if note else {})})


def fill(seg, s_a, s_b, end_a, end_b):
    """Vult [s_a, s_b] op segment seg; end_a/end_b = 'poort' als dat uiteinde tegen een poort stopt (eindpijler)."""
    S = s_b - s_a
    if S < 1.4:            # snippers (< 1,4 m) tussen een knik en een poort/toren: die dekt de poort of toren af
        return
    n = max(1, int(round(S / UNIT)))
    k = S / (n * UNIT)
    units = []                           # lijst van (asset, eenheden)
    rest = n
    lead = 1 if end_a == "poort" else 0
    tail = 1 if end_b == "poort" and rest - lead >= 1 else 0
    rest -= lead + tail
    while rest >= 4:
        units.append(("SM_Muur_Recht_10", 4)); rest -= 4
    if rest >= 2:
        units.append(("SM_Muur_Recht_5", 2)); rest -= 2
    if rest >= 1:
        units.append(("SM_Muur_Recht_2", 1)); rest -= 1
    # de korte stukken in het midden, zodat de lange rij regelmatig oogt
    if len(units) > 2:
        shorts = [u for u in units if u[1] < 4]
        longs = [u for u in units if u[1] == 4]
        half = len(longs) // 2
        units = longs[:half] + shorts + longs[half:]
    if lead:
        units.insert(0, ("SM_Muur_Eind_L", 1))
    if tail:
        units.append(("SM_Muur_Eind_R", 1))
    # hoogte als ketting (2026-11-26, controle stadsmuur: stukken draaien om hun midden, dus een hellingsverschil van 7 graden
    # tussen buren gaf bovenaan een wig van ~0,85 m): hoogtes op de naden zo, dat buren hooguit PITCH_STEP graden van
    # elkaar verschillen. Vooruit vanaf het begin en achteruit vanaf het eind (elk mikt op de kruinlijn), lineair gemengd;
    # tegen een toren beginnen/eindigen we op de torenvloer (= kruinlijn op het torenmidden), zodat de nabewerking
    # hieronder niets meer hoeft te kantelen. Te hoog = meer fundering zichtbaar (loopt 4,5 m door), te laag = muur iets
    # lager; beide zonder kier.
    lens = [u * UNIT * k for _, u in units]
    joints = [s_a]
    for ln in lens:
        joints.append(joints[-1] + ln)

    def end_z(s_end, kind):
        if kind == "toren":
            t = min(towers_out, key=lambda t: min(abs(t["s"] - s_end), PERIM - abs(t["s"] - s_end)), default=None)
            if t is not None and min(abs(t["s"] - s_end), PERIM - abs(t["s"] - s_end)) < 8.0:
                return crest(t["s"])
        return crest(s_end)

    # beginnen op de kruinlijn, dan naden met een te grote hellingssprong (> PITCH_STEP) bijtrekken tot het klopt. Uiteinden
    # zijn vrij (v2 met vaste uiteinden was op korte, steile stukken onoplosbaar): tegen een hoek/toren/poort geeft dat
    # hooguit een kleine verticale trede in de weergang, geen spleet. Naast een hoekstuk (vlak) moet het stuk ook bijna vlak.
    a0, a1, ah, aL, as0 = SEGS[seg]
    corner_a = seg in corners and abs(s_a - (as0 + CORNER_HALF - CORNER_OVERLAP)) < 1e-6
    corner_b = (seg + 1) % N in corners and abs(s_b - (as0 + aL - CORNER_HALF + CORNER_OVERLAP)) < 1e-6
    zj = [crest(js) for js in joints]
    lim = math.tan(math.radians(PITCH_STEP)) * 0.95
    # zachte trek van de uiteinden naar de hoogte van hun buur (hoek: kruinlijn op de knik; toren: kruinlijn op het
    # torenmidden = vloer), zodat de trede daar klein blijft
    tgt_a = crest(as0) if corner_a else end_z(s_a, end_a)
    tgt_b = crest(as0 + aL) if corner_b else end_z(s_b, end_b)
    for it in range(4000):
        worst = 0.0
        if it < 3000:
            zj[0] += 0.3 * (tgt_a - zj[0])
            zj[-1] += 0.3 * (tgt_b - zj[-1])
        for q in range(1, len(zj) - 1):
            l0, l1 = lens[q - 1], lens[q]
            d = (zj[q + 1] - zj[q]) / l1 - (zj[q] - zj[q - 1]) / l0
            if abs(d) > lim:
                excess = abs(d) - lim
                # helft via de naad zelf, helft via de buren (sneller en zonder de uiteinden vast te zetten)
                dz = excess / (1.0 / l0 + 1.0 / l1) * 0.5
                zj[q] += dz if d > 0 else -dz
                zj[q - 1] -= (dz if d > 0 else -dz) * 0.5
                zj[q + 1] -= (dz if d > 0 else -dz) * 0.5
                worst = max(worst, excess)
        for flag, e, nb, ln in ((corner_a, 0, 1, lens[0]), (corner_b, len(zj) - 1, len(zj) - 2, lens[-1])):
            m = (zj[nb] - zj[e]) / ln
            if flag and abs(m) > lim:
                mid, half = (zj[nb] + zj[e]) / 2, math.copysign(lim, m) * ln / 2
                zj[e], zj[nb] = mid - half, mid + half
                worst = max(worst, abs(m) - lim)
        if worst < 1e-5:
            break
    for q, (asset, u) in enumerate(units):
        pos, length = joints[q], lens[q]
        chain_dev.append(max(abs(zj[q] - crest(pos)), abs(zj[q + 1] - crest(pos + length))))
        # overlap aan beide kanten: restverschil en afronding geven geen spleet
        piece(asset, pos, pos + length, seg, k * (length + 2 * PIECE_OVERLAP) / length, za=zj[q], zb=zj[q + 1])


def skipped_knick(i):
    """Knik zonder hoekstuk (te dicht bij een poort/toren): daar eindigt de muur met een eindpijler."""
    turn = (SEGS[i][2] - SEGS[i - 1][2] + 180) % 360 - 180
    return i not in corners and abs(turn) >= CORNER_MIN


for seg, (a, b, h, L, s0) in enumerate(SEGS):
    lo = s0 + (CORNER_HALF - CORNER_OVERLAP if seg in corners else 0.0)
    hi = s0 + L - (CORNER_HALF - CORNER_OVERLAP if (seg + 1) % N in corners else 0.0)
    # uitsparingen die dit segment raken, gesorteerd
    hits = []
    for c0, c1, kind, name in cuts:
        for kk in (-PERIM, 0.0, PERIM):
            if c1 + kk > lo and c0 + kk < hi:
                hits.append((max(c0 + kk, lo), min(c1 + kk, hi), kind))
    hits.sort()
    pos, end_kind = lo, ("poort" if skipped_knick(seg) else None)
    for c0, c1, kind in hits:
        if c0 > pos:
            fill(seg, pos, c0, end_kind, kind)
        if c1 > pos:
            pos, end_kind = c1, kind
    if pos < hi:
        fill(seg, pos, hi, end_kind, "poort" if skipped_knick((seg + 1) % N) else None)

for i, (name, binned, h_in, turn) in corners.items():
    s = SEGS[i][4]
    x, y = RING[i]
    # draaipunt op de knik, lokale X = bissectrice; geen pitch (het stuk is kort), z op de kruinlijn
    pieces.append({"asset": name, "rd": [round(x, 3), round(y, 3)], "z": round(crest(s), 3),
                   "yaw_rd": round(h_in + turn / 2, 3), "pitch": 0.0, "scale_x": 1.0, "s": [round(s - CORNER_HALF, 2),
                   round(s + CORNER_HALF, 2)], "turn": round(turn, 2), "turn_binned": binned})

# hoekstuk op het gemiddelde van de weergang van zijn twee buren (2026-11-26: de rechte stukken hebben vrije uiteinden)
for pc in pieces:
    if "Hoek" not in pc["asset"]:
        continue
    k0, k1 = pc["s"]
    nb = [q for q in pieces if "Hoek" not in q["asset"] and (abs(q["s"][1] - (k0 + CORNER_OVERLAP)) < 0.05 or abs(q["s"][0] - (k1 - CORNER_OVERLAP)) < 0.05)]
    if nb:
        ends = [q["z"] + math.tan(math.radians(q["pitch"])) * ((k0 + k1) / 2 - (q["s"][0] + q["s"][1]) / 2) * 0 +
                math.tan(math.radians(q["pitch"])) * ((q["s"][1] if q["s"][1] < k1 else q["s"][0]) - (q["s"][0] + q["s"][1]) / 2)
                for q in nb]
        pc["z"] = round(sum(ends) / len(ends), 3)


# torenvloer = weergang van de buurstukken (2026-11-21, roadmap "Weergang rond lopen"): bij een steile muur (pitch begrensd
# op MAX_PITCH) liggen de uiteinden van de stukken niet op de kruinlijn; bij de Bolwerkstoren lag de weergang zo links
# 0,4 m hoger en rechts 0,4 m lager dan de torenvloer. Nu: de twee stukken die tegen een toren stoppen houden hun verre
# uiteinde en hellen zo dat hun torenkant op de vloer uitkomt; de vloer zelf schuift zo nodig binnen het bereik waarin
# beide stukken <= MAX_PITCH blijven (begin: gemiddelde van de oude uiteinden).
def piece_end_z(pc, s):
    sa, sb = pc["s"]
    return pc["z"] + math.tan(math.radians(pc["pitch"])) * (s - (sa + sb) / 2)


TAN_MAX = math.tan(math.radians(MAX_PITCH))
for t in towers_out:
    sides = []
    for side in (-1, 1):
        near = [(abs(pc["s"][1 if side < 0 else 0] - t["s"]), pc) for pc in pieces
                if "Hoek" not in pc["asset"] and (pc["s"][1] <= t["s"] if side < 0 else pc["s"][0] >= t["s"])]
        if near:
            d_, pc = min(near, key=lambda q: q[0])
            if d_ < TOWER_R_OUT + 1.0:
                sides.append((side, pc))
    if not sides:
        continue
    near_z = [piece_end_z(pc, pc["s"][1 if side < 0 else 0]) for side, pc in sides]
    lo, hi = -1e9, 1e9
    for side, pc in sides:
        far_s = pc["s"][0] if side < 0 else pc["s"][1]
        L = pc["s"][1] - pc["s"][0]
        zf = piece_end_z(pc, far_s)
        lo, hi = max(lo, zf - L * TAN_MAX), min(hi, zf + L * TAN_MAX)
    z_t = min(max(sum(near_z) / len(near_z), lo), hi) if lo <= hi else sum(near_z) / len(near_z)
    # 2026-11-26: niet meer kantelen (gaf een wig met het volgende stuk); de vloer op het gemiddelde, rest = trede
    z_t = sum(near_z) / len(near_z)
    steps = [z - z_t for z in near_z]
    if max(abs(v) for v in steps) > 0.15:
        print(f"  toren {t['name']}: trede weergang-vloer {', '.join(f'{v:+.2f}' for v in steps)} m")
    t["z"] = round(z_t, 3)

scales = [p["scale_x"] for p in pieces]
assets = sorted({p["asset"] for p in pieces})
out = {
    "source": "Tools/Terrain/build_hattem_walls.py (uit blockout.json 'ring' + hoogtekaart)",
    "frame": "RD (m); yaw_rd = hoek van lokaal +X tegen de klok in vanaf oost; lokaal +Y = buiten; z = m NAP (kruinlijn)",
    "unreal": "Rotator(pitch, -yaw_rd, 0), schaal (scale_x, 1, 1), plek world(rd, z) zoals setup_hattem_blockout.py",
    "perimeter_m": round(PERIM, 1),
    "corner_assets": sorted({p["asset"] for p in pieces if "Hoek" in p["asset"]}),
    "assets": assets,
    "pieces": pieces,
    "towers": towers_out,
    "gates": gates_out,
    "castle_cuts": castle_cuts,
}
(TERRAIN / "walls.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"[EW] muur: {len(pieces)} stukken ({len(towers_out)} torens), omtrek {PERIM:.0f} m, "
      f"schaal X {min(scales):.3f}..{max(scales):.3f}; assets: {', '.join(assets)}")
print(f"     kruinlijn {min(crest_vals):.2f}..{max(crest_vals):.2f} m NAP; pitch max "
      f"{max(abs(p['pitch']) for p in pieces):.1f} graden")
print(f"     ketting: max afwijking van de kruinlijn {max(chain_dev):.2f} m (fundering 4,5 m), "
      f"{sum(d > 1.0 for d in chain_dev)} stukken > 1 m")

if "--preview" in sys.argv:
    from PIL import Image, ImageDraw
    x0, y0, x1, y1, sc = 201120, 498580, 201560, 498910, 2.0
    im = Image.new("RGB", (int((x1 - x0) * sc), int((y1 - y0) * sc)), (40, 60, 40))
    d = ImageDraw.Draw(im)

    def P(x, y):
        return ((x - x0) * sc, (y1 - y) * sc)
    d.line([P(*p) for p in RING + RING[:1]], fill=(90, 90, 90), width=1)
    col = {"Recht_10": (200, 80, 60), "Recht_5": (230, 150, 60), "Recht_2": (240, 220, 60), "Hoek": (80, 160, 255),
           "Eind": (255, 255, 255)}
    for p in pieces:
        a = math.radians(p["yaw_rd"])
        half = (p["s"][1] - p["s"][0]) / 2
        cx, cy = p["rd"]
        c = next(v for k, v in col.items() if k in p["asset"])
        if "Hoek" in p["asset"]:
            d.ellipse([P(cx - 1.2, cy + 1.2), P(cx + 1.2, cy - 1.2)], outline=c, width=2)
            continue
        d.line([P(cx - math.cos(a) * half, cy - math.sin(a) * half), P(cx + math.cos(a) * half, cy + math.sin(a) * half)],
               fill=c, width=4)
        ox, oy = outward(p["yaw_rd"])
        d.line([P(cx, cy), P(cx + ox * 3, cy + oy * 3)], fill=c, width=1)
    for t in towers_out:
        cx, cy = t["rd"]
        d.ellipse([P(cx - TOWER_R_OUT, cy + TOWER_R_OUT), P(cx + TOWER_R_OUT, cy - TOWER_R_OUT)], outline=(255, 120, 255), width=2)
    im.save(TERRAIN / "walls_preview.png")
    print(f"     voorbeeld: {TERRAIN / 'walls_preview.png'}")
