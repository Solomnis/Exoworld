"""
Bruggen en beschoeiing rond de stadsgracht van Hattem 1535: Art/Terrain/Hattem_1535/bridges.json.

Waarom (feedback gebruiker 2026-11-07, `Feedback/7-11-2026/`): "maak hier een brug" (bij de Dorppoort: de weg naar het westen
loopt dood op de binnengracht) en "dit stuk grond moet veranderd worden, maak hier een brug 1535 stijl" (de ronde dam
tussen gracht en Streng bij de Dijkpoort). Sinds de gracht in 1535-breedte gegraven is (2026-11-04) liep geen enkele
poortweg meer over het water.

Bronnen (docs/research/REFERENTIEBOEK_1500.md §2.1 en §5.1):
- de stadsrekeningen noemen de **Hoenwaardse brug** en de **Nieuwstadbrug**; in 1519 bouwde Hattem een brug van **60 voet**
  over de Streng/Voorgang [27]; "den dam in den Streng buten der Dijckpoirt" en sluizen [21];
- hout (wagenschot = eiken, elzenhout) staat veel in de rekeningen; in de IJsselsteden waren grachtbruggen bij de poorten
  meestal houten jukbruggen (palen met een kesp) met een **ophaalbrug** (val-/wipbrug) bij de poort ❓ (Hattem zelf: geen
  afbeelding gevonden). Stenen boogbruggen werden in de 16e eeuw vooral binnen steden gebouwd.
Keuze: houten jukbruggen; bij de drie hoofdpoorten (Dijkpoort, Nieuwstadpoort, Hoenwaardsche poort) met een ophaalbrug
(galg met balans) aan de stadskant; de twee overgangen gracht -> Streng worden **sluisbruggen** van baksteen (dam met een
doorvaart van 6 m en schotbalken, zie SLUICES in build_hattem_heightmap.py), met een weg erover.

Werkwijze: per brug een punt bij de gracht (RD) en het kanaal; de as staat haaks op de middenlijn van het kanaal; vanaf het
water naar buiten lopen tot het maaiveld >= peil + 1,0 m (oever), plus 1,2 m landhoofd. Het grondprofiel langs de as gaat
mee (paallengtes). Beschoeiing: stukken van 4 m langs beide oevers naast elke houten brug, op de waterlijn.

Gebruik:  python Tools/Terrain/build_hattem_bridges.py      (na build_hattem_heightmap.py)
Daarna:   blender -b --factory-startup -P Tools/Blender/generators/hattem_bridges.py ; export ; setup_hattem_walls.py
"""
import json
import math
import struct
from pathlib import Path

# v3 (2026-11-16): drie varianten van de beschoeiing (hattem_bridges.py), afwisselend geplaatst zodat de rij niet herhaalt
REVET_VARIANTS = ("SM_Beschoeiing_4m", "SM_Beschoeiing_4m_B", "SM_Beschoeiing_4m_C")

import build_hattem_heightmap as hm

REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"

# (id, soort, kanaal, punt bij de oversteek (RD), stadskant: punt binnen de stad om te bepalen aan welke kant de poort is)
BRIDGES = [
    ("Brug_Dijkpoort", "ophaal", "binnengracht", (201381, 498906), (201381, 498874)),
    ("Brug_Dorppoort", "hout", "binnengracht", (201132, 498800), (201168, 498800)),
    ("Brug_Dorppoort_Buiten", "hout", "buitengracht", (201053, 498805), (201168, 498800)),
    ("Brug_Nieuwstadpoort", "ophaal", "binnengracht", (201392, 498579), (201392, 498606)),
    ("Brug_Hoenwaard", "ophaal", "Streng", (201560, 498770), (201524, 498768)),
    # 2026-11-28 (feedback 2026-11-26 (28) "er is geen brug naar het huis van de [hertog]"): houten brug over de
    # kasteelgracht in de poortas van het kasteel (hattem_castle: poort op lokaal +X, yaw 35 graden); "stadskant" = de
    # oever buiten de gracht, kant B = de poortdrempel van het kasteel
    ("Brug_Kasteel", "hout", "kasteelgracht", (201279.5, 498723.0), (201300.0, 498738.0)),
]
REVET_RANGE = 14.0          # m langs het kanaal aan weerszijden van een houten brug
REVET_LEN = 4.0

meta = json.loads((TERRAIN / "heightmap.json").read_text(encoding="utf-8"))
raw = (TERRAIN / f"heightmap_{meta['width_px']}x{meta['height_px']}.r16").read_bytes()


def ground(x, y):
    fx, fy = x - meta["rd_top_left"][0], meta["rd_top_left"][1] - y
    c0, r0 = int(math.floor(fx)), int(math.floor(fy))
    tx, ty = fx - c0, fy - r0

    def px(c, r):
        v = struct.unpack_from("<H", raw, (r * meta["width_px"] + c) * 2)[0]
        return (v - 32768) / 128.0 * meta["zscale_cm"] / 100.0
    return ((px(c0, r0) * (1 - tx) + px(c0 + 1, r0) * tx) * (1 - ty) +
            (px(c0, r0 + 1) * (1 - tx) + px(c0 + 1, r0 + 1) * tx) * ty)


CH = {name: (pts, width, level) for name, kind, pts, width, level, dep in hm.CHANNELS}


def nearest_on(pts, p):
    best = None
    for a, b in zip(pts, pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
        q = (a[0] + dx * t, a[1] + dy * t)
        d = math.hypot(p[0] - q[0], p[1] - q[1])
        if best is None or d < best[0]:
            best = (d, q, math.atan2(dy, dx))
    return best[1], best[2]


def walk_out(c, ux, uy, level, extra=1.0, start=2.0, max_d=40.0, quay=False):
    """Vanaf het kanaalmidden langs (ux, uy) naar buiten: eerst tot het maaiveld >= peil + 0,45 m (droge oever), dan
    verder zolang de oever nog oploopt tot peil + 1,3 m (max. 6 m; stopt eerder op een kruin); + extra (landhoofd).
    quay=True: tot de waterlijn van de kade (>= peil + 0,1, stap 0,1 m) en niet verder klimmen."""
    d = start
    if quay:
        while d < max_d and ground(c[0] + ux * d, c[1] + uy * d) < level + 0.1:
            d += 0.1
        return d - 0.05 + extra
    while d < max_d and ground(c[0] + ux * d, c[1] + uy * d) < level + 0.45:
        d += 0.25
    d0, z = d, ground(c[0] + ux * d, c[1] + uy * d)
    while d < d0 + 6.0:
        zn = ground(c[0] + ux * (d + 0.5), c[1] + uy * (d + 0.5))
        if zn < z + 0.04 or z >= level + 1.3:               # kruin, of hoog genoeg (dek ~1,3 m boven het water)
            break
        d, z = d + 0.5, zn
    return d + extra


_BO = json.loads((TERRAIN / "blockout.json").read_text(encoding="utf-8"))
_DIJK = next(x for x in _BO["gates"] if x["name"] == "Dijkpoort")


def dijk_local(x, y):
    """RD -> lokaal stelsel van de Dijkpoort (+X = naar buiten, +Y = links)."""
    a = math.radians(_DIJK["yaw_deg"])
    dx, dy = x - _DIJK["pos"][0], y - _DIJK["pos"][1]
    return dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)


bridges, revets = [], []
for bid, kind, chan, near, city in BRIDGES:
    pts, width, level = CH[chan]
    c, tang = nearest_on(pts, near)
    ax = tang + math.pi / 2                                 # brugas haaks op het kanaal
    ux, uy = math.cos(ax), math.sin(ax)
    # kant A = -X (lokaal) moet de stadskant zijn: de as zo draaien dat +X van de stad af wijst
    if (city[0] - c[0]) * ux + (city[1] - c[1]) * uy > 0:
        ax += math.pi
        ux, uy = -ux, -uy
    # sinds de kades (2026-11-14) staat het landhoofd (0,6 m binnen het brugeinde) precies op de kaderand, in lijn met de
    # beschoeiing: oever = eerste punt >= peil + 0,1, niet verder klimmen (de kade is vlak), + 0,6 m
    da = walk_out(c, -ux, -uy, level, extra=0.6, quay=True)    # stadskant
    db = walk_out(c, ux, uy, level, extra=0.6, quay=True)
    mid_off = (db - da) / 2                                 # midden van de brug t.o.v. het kanaalmidden
    L = da + db
    cx, cy = c[0] + ux * mid_off, c[1] + uy * mid_off
    za, zb = ground(c[0] - ux * da, c[1] - uy * da), ground(c[0] + ux * db, c[1] + uy * db)
    if bid == "Brug_Dijkpoort":                             # stadskant op de oprit (hm.DIJK_RAMP), niet op de kaderand
        za = hm.dijk_ramp_z(dijk_local(c[0] - ux * da, c[1] - uy * da)[0])
    if bid == "Brug_Kasteel":                               # kasteeleinde op de poortdrempel = plein van het kasteel
        _c = _BO["castle"]                                  # (setup_hattem_castle.py: hoogste maaiveld van 9 punten)
        _hx, _hy = _c["size"][0] / 2, _c["size"][1] / 2
        zb = max(ground(_c["center"][0] + u, _c["center"][1] + v)
                 for u in (-_hx * 0.5, 0.0, _hx * 0.5) for v in (-_hy * 0.5, 0.0, _hy * 0.5))
    zm = (za + zb) / 2
    prof = []
    x = -L / 2
    while x <= L / 2 + 1e-6:
        prof.append([round(x, 2), round(ground(cx + ux * x, cy + uy * x) - zm, 3)])
        x += 0.5
    bridges.append({"id": bid, "kind": kind, "asset": f"SM_{bid}", "channel": chan, "rd": [round(cx, 3), round(cy, 3)],
                    "z": round(zm, 3), "yaw_rd": round(math.degrees(ax), 3), "length": round(L, 2),
                    "z_a": round(za - zm, 3), "z_b": round(zb - zm, 3), "level": round(level - zm, 3),
                    "city_end": "A", "profile": prof})
    print(f"  {bid:24s} {kind:7s} lengte {L:5.1f} m, dek {za:+.2f} .. {zb:+.2f} m NAP, peil {level:+.2f}")
    # beschoeiing langs beide oevers, naast de brug
    tx, ty = math.cos(tang), math.sin(tang)
    for side in (-1, 1):                                    # -1 = stadsoever, +1 = overkant
        # aansluitend op het landhoofd van de brug (planken tot +-2,05 m van de as; 2026-11-14: eerst begon de
        # beschoeiing pas op 4 m en zat er een gat met losse grond naast de brug)
        n_side = int((REVET_RANGE - 2.0) / REVET_LEN)
        for t in [s * (2.0 + REVET_LEN / 2 + k * REVET_LEN) for s in (-1, 1) for k in range(n_side)]:
            # het kanaal kan krom zijn: punt op de middenlijn opnieuw zoeken
            q, tg = nearest_on(pts, (c[0] + tx * t, c[1] + ty * t))
            nx, ny = -math.sin(tg), math.cos(tg)
            if (nx * ux + ny * uy) * side < 0:
                nx, ny = -nx, -ny
            d = 1.0
            # waterlijn van de kade (build_hattem_heightmap.py QUAY_*): de grond springt hier binnen ~1 m van peil - 0,7
            # naar peil + 0,75; de palen net op de waterlijn zetten, zodat er geen grondrand voor de planken zichtbaar is
            while d < 25 and ground(q[0] + nx * d, q[1] + ny * d) < level + 0.1:
                d += 0.1
            px, py = q[0] + nx * (d - 0.05), q[1] + ny * (d - 0.05)
            # lokaal +Y = waterkant: X langs de oever zo kiezen dat links (+Y) naar het water wijst
            yaw = math.degrees(math.atan2(nx, -ny))         # lokaal +Y = (-sin, cos)(yaw) = -n: naar het water
            revets.append({"asset": REVET_VARIANTS[(len(revets) * 5 + len(revets) // 3) % 3], "rd": [round(px, 3), round(py, 3)], "z": round(level, 3),
                           "yaw_rd": round(yaw, 2), "bridge": bid})

# sluisbruggen (zelfde getallen als SLUICES in build_hattem_heightmap.py)
sl_decks = json.loads((TERRAIN / "sluices.json").read_text(encoding="utf-8"))      # dekhoogtes uit de hoogtekaart
for i, ((x, y), flow, up, down) in enumerate(hm.SLUICES):
    name = "Sluis_Dijkpoort" if i == 0 else "Sluis_Zuidoost"
    za, zb = sl_decks[i]["z_a"], sl_decks[i]["z_b"]
    zm = (za + zb) / 2
    bridges.append({"id": name, "kind": "sluis", "asset": f"SM_{name}", "rd": [x, y], "z": round(zm, 3),
                    "z_a": round(za - zm, 3), "z_b": round(zb - zm, 3),
                    "yaw_rd": round(flow + 90.0, 3), "length": 2 * hm.SLUICE_ACROSS,
                    "pass_half": hm.SLUICE_PASS, "half_len": hm.SLUICE_HALF_LEN, "sill_half": hm.SLUICE_SILL,
                    "sill_z": round(hm.SLUICE_SILL_Z - zm, 3),
                    "level_up": round(CH[up][2] - zm, 3), "level_down": round(CH[down][2] - zm, 3),
                    "note": "lokaal X = dek (dwars op de stroom), +Y = bovenstrooms (gracht), -Y = Streng"})
    print(f"  {name:24s} sluis   lengte {2 * hm.SLUICE_ACROSS:.0f} m, dek {za:+.2f} .. {zb:+.2f} m NAP")

# Voorwerken aan het veldeinde (B) van een brug, zelfde as (poorten v4, A4; POORTEN_1535_VERGELIJKING.md §3.2):
# "dat bolwerck buten der Nyerstatpoirte" ✅ -> SM_Poort_Nieuwstad_Bolwerk (hattem_gates_1535.py), op de strook tussen
# binnen- en buitengracht. z = maaiveld bij het begin van het binnenplein (de meshes hebben een rok tot 1,4 m diep).
# Poorten v4 punt 4 (gate_surrounds_1535.py): waakhuis ("waeckhuys" bij de Hoenwaardsche poort en buiten de Dorppoort ✅,
# bij de Dijkpoort ❓) met slagboom (hamei/ronneboem ⚠️) aan het veldeinde van de brug, en schampstenen aan beide
# brugeinden. Per regel: (id, brug, asset, einde A/B, dx, dy, extra draaiing in graden, monsterpunten (dx, dy) voor z).
# dx/dy in het brugstelsel: +X = van de stad af, +Y = links daarvan. Het waakhuis staat met zijn voorgevel naar de weg.
WAAK = [(x, y) for x in (-1.5, 0.0, 1.5) for y in (0.3, 1.6, 3.0)]
OUTWORKS = [("Bolwerk_Nieuwstadpoort", "Brug_Nieuwstadpoort", "SM_Poort_Nieuwstad_Bolwerk", "B", 0.0, 0.0, 0.0,
             [(d, s) for d in (2, 5, 8) for s in (-4, 0, 4)])]
def flattest_site(bid):
    """Kies voor het waakhuis de vlakste plek naast de weg (links of rechts, 3-9 m voorbij de brug) die droog ligt:
    (dx, dy, draaiing). Rechts (-Y) betekent 180 graden gedraaid, zodat de voorgevel naar de weg blijft kijken."""
    b = next((x for x in bridges if x["id"] == bid), None)
    if b is None:
        return 4.5, 3.4, 0.0
    a = math.radians(b["yaw_rd"])
    ux, uy = math.cos(a), math.sin(a)
    ex, ey = b["rd"][0] + ux * b["length"] / 2, b["rd"][1] + uy * b["length"] / 2
    level = CH[b["channel"]][2] if b["channel"] in CH else 0.5
    best = None
    for dx in (3.0, 4.5, 6.0, 7.5, 9.0):
        for side in (1, -1):
            dy = side * 3.4
            zs = []
            for px_, py_ in WAAK:
                lx, ly = dx + side * px_, dy + side * py_
                zs.append(ground(ex + ux * lx - uy * ly, ey + uy * lx + ux * ly))
            spread = max(zs) - min(zs)
            if min(zs) < level + 0.4:                       # te dicht bij of in het water
                continue
            score = spread + 0.05 * dx
            if best is None or score < best[0]:
                best = (score, dx, dy, 0.0 if side > 0 else 180.0)
    return best[1:] if best else (4.5, 3.4, 0.0)


for bid, tag in (("Brug_Dorppoort_Buiten", "Dorppoort"), ("Brug_Hoenwaard", "Hoenwaard"), ("Brug_Dijkpoort", "Dijkpoort")):
    wdx, wdy, wrot = flattest_site(bid)
    probe = WAAK if wrot == 0.0 else [(-x, -y) for x, y in WAAK]
    OUTWORKS += [(f"Waakhuis_{tag}", bid, "SM_Poort_Waakhuis", "B", wdx, wdy, wrot, probe),
                 # draaiboom (gate_surrounds_1535.py): open ligt de boom langs +X van de paal af. Gedraaid (180 graden,
                 # waakhuis rechts) wijst +X naar de stad: dan de paal 7,2 m het veld in, anders lag de boom over de brug
                 (f"Slagboom_{tag}", bid, "SM_Poort_Slagboom", "B", 1.6 if wdy > 0 else 7.2, -2.6 if wdy > 0 else 2.6,
                  0.0 if wdy > 0 else 180.0, [(0, 0)])]
for bid in ("Brug_Dijkpoort", "Brug_Dorppoort", "Brug_Dorppoort_Buiten", "Brug_Nieuwstadpoort", "Brug_Hoenwaard"):
    for end, dx in (("A", -0.7), ("B", 0.7)):
        if bid == "Brug_Dijkpoort" and end == "A":       # daar staan nu de eindpijlers van de oprit (2026-11-16)
            continue
        for s in (-1, 1):
            OUTWORKS.append((f"Schampsteen_{bid[5:]}_{end}{'L' if s > 0 else 'R'}", bid, "SM_Poort_Schampsteen", end,
                             dx, s * 2.15, 0.0, [(0, 0)]))
outworks = []
for oid, bid, asset, end, dx, dy, dyaw, probe in OUTWORKS:
    b = next((x for x in bridges if x["id"] == bid), None)
    if b is None:
        continue
    a = math.radians(b["yaw_rd"])
    ux, uy = math.cos(a), math.sin(a)
    sgn = 1 if end == "B" else -1
    ex, ey = b["rd"][0] + sgn * ux * b["length"] / 2, b["rd"][1] + sgn * uy * b["length"] / 2
    ox, oy = ex + ux * dx - uy * dy, ey + uy * dx + ux * dy

    def at(px_, py_):
        return ground(ox + ux * px_ - uy * py_, oy + uy * px_ + ux * py_)
    zs = sorted(at(px_, py_) for px_, py_ in probe)
    z = zs[len(zs) // 2]
    outworks.append({"id": oid, "asset": asset, "rd": [round(ox, 3), round(oy, 3)], "z": round(z, 3),
                     "yaw_rd": round(b["yaw_rd"] + dyaw, 3), "bridge": bid,
                     "ground_range": [round(zs[0], 2), round(zs[-1], 2)]})
    if asset != "SM_Poort_Schampsteen":
        print(f"  {oid:24s} {asset} bij {bid} ({end}), z {z:+.2f} m NAP, maaiveld {zs[0]:+.2f} .. {zs[-1]:+.2f}")


# --- Waterpoort: stenen trap de oever af naar een steiger in de Streng (2026-11-15, roadmap Poorten v4 "Verder") ------
# "de Waterpoort gaf via een trap toegang tot de Streng" ✅ [21]; vorm, maten en steiger ❓. De poort staat op de dijk
# (~4,9 m NAP), 30 m vlak, dan zakt de oever in ~12 m naar het Strengpeil (0,5). De trap volgt dat profiel: per trede
# de hoogste grond onder de trede + 6 cm (nooit onder het maaiveld), hoogstens 24 cm per trede, onderaan een steiger.
STAIR_RUN, STAIR_HALF, STAIR_MAXRISE = 0.42, 1.0, 0.24


def water_stair():
    bo = json.loads((TERRAIN / "blockout.json").read_text(encoding="utf-8"))
    g = next(x for x in bo["gates"] if x["name"] == "Waterpoort")
    a = math.radians(g["yaw_deg"])
    sx, sy = g["pos"][0] + math.cos(a) * 6.0, g["pos"][1] + math.sin(a) * 6.0     # zoals het pad in de landmask
    pts, _width, level = CH["Streng"]
    q, _ = nearest_on(pts, (sx, sy))
    ln = math.hypot(q[0] - sx, q[1] - sy)
    ux, uy = (q[0] - sx) / ln, (q[1] - sy) / ln

    def gz(d, s):
        return ground(sx + ux * d - uy * s, sy + uy * d + ux * s)
    # kruin: waar de oever steiler wordt dan 1:8 (gemeten over 2 m); de trap begint 0,5 m daarvoor
    crest = next(d / 4 for d in range(0, int(ln * 4)) if gz(d / 4, 0) - gz(d / 4 + 2.0, 0) > 0.25) - 0.5
    cx, cy = sx + ux * crest, sy + uy * crest
    z0 = max(gz(crest, s) for s in (-STAIR_HALF, 0, STAIR_HALF))
    deck = level + 0.45
    tops, lows, prev = [], [], z0
    for i in range(80):
        d0 = crest + i * STAIR_RUN
        samples = [gz(d0 + k * STAIR_RUN / 3, s) for k in range(4) for s in (-STAIR_HALF - 0.4, 0, STAIR_HALF + 0.4)]
        t = min(prev, max(max(samples) + 0.06, prev - STAIR_MAXRISE)) if i else z0
        if t <= deck + 0.12:
            break
        tops.append(round(t - z0, 3))
        lows.append(round(min(samples) - z0, 3))
        prev = t
    foot = len(tops) * STAIR_RUN
    print(f"  Watertrap: kruin {crest:.1f} m voorbij het pad, {len(tops)} treden over {foot:.1f} m, "
          f"van {z0:+.2f} naar {z0 + tops[-1]:+.2f} m NAP, steiger op {deck:+.2f}")
    return {"id": "Watertrap_Waterpoort", "asset": "SM_Poort_Waterpoort_Trap", "rd": [round(cx, 3), round(cy, 3)],
            "z": round(z0, 3), "yaw_rd": round(math.degrees(math.atan2(uy, ux)), 3), "bridge": None,
            "stair": {"run": STAIR_RUN, "half": STAIR_HALF, "tops": tops, "lows": lows,
                      "deck": round(deck - z0, 3), "bottom": round(level - 1.5 - z0, 3)}}


outworks.append(water_stair())


# --- Dijkpoort: voorpoort met verbindingsmuren en hofje (2026-11-15, roadmap Poorten v4 "Verder", B2; ✅ er was een
# voorpoort met een verbindingsmuur aan de NW-zijde [P5]). Het asset staat in hetzelfde lokale stelsel als de Dijkpoort
# (oorsprong = midden van de poort op maaiveld, +X = naar buiten/noord, +Y = langs de muur naar het westen) en krijgt
# een hoogteraster mee (1 m, maaiveld - z), zodat de generator de funderingen op het talud kan laten aansluiten.
def dijk_voorpoort():
    bo = json.loads((TERRAIN / "blockout.json").read_text(encoding="utf-8"))
    g = next(x for x in bo["gates"] if x["name"] == "Dijkpoort")
    gx, gy = g["pos"]
    a = math.radians(g["yaw_deg"])
    ux, uy = math.cos(a), math.sin(a)
    z0 = ground(gx, gy)
    xs, ys = list(range(-2, 27)), list(range(-16, 17))
    grid = [[round(ground(gx + ux * x - uy * y, gy + uy * x + ux * y) - z0, 3) for y in ys] for x in xs]
    return {"id": "Voorpoort_Dijkpoort", "asset": "SM_Poort_Dijkpoort_Voorpoort", "rd": [gx, gy], "z": round(z0, 3),
            "yaw_rd": g["yaw_deg"], "bridge": None,
            "grid": {"x0": xs[0], "y0": ys[0], "step": 1.0, "nx": len(xs), "ny": len(ys), "dz": grid}}


outworks.append(dijk_voorpoort())


# --- Dijkpoort: oprit voorpoort -> brug (2026-11-16, roadmap "Dijkpoort vervolg (a)"): bestraat dek met keermuren,
# SM_Poort_Dijkpoort_Oprit (dijkpoort_voorpoort.py), zelfde draaipunt als de voorpoort. De hellinglijn staat in
# build_hattem_heightmap.py (DIJK_RAMP); hier komt het brugeinde (stadskant) in het stelsel van de poort bij.
def dijk_oprit():
    vp = next(o for o in outworks if o["id"] == "Voorpoort_Dijkpoort")
    b = next(x for x in bridges if x["id"] == "Brug_Dijkpoort")
    a = math.radians(b["yaw_rd"])
    ex, ey = b["rd"][0] - math.cos(a) * b["length"] / 2, b["rd"][1] - math.sin(a) * b["length"] / 2
    lx, ly = dijk_local(ex, ey)
    z0 = vp["z"]
    x0, za, x1, zb = hm.DIJK_RAMP
    print(f"  Oprit_Dijkpoort: x {x0} .. {lx:.2f} (brugeinde y {ly:+.2f}), {za - z0:+.2f} .. "
          f"{hm.dijk_ramp_z(lx) - z0:+.2f} m t.o.v. de poort ({(za - zb) / (x1 - x0) * 100:.1f} %)")
    return {"id": "Oprit_Dijkpoort", "asset": "SM_Poort_Dijkpoort_Oprit", "rd": vp["rd"], "z": z0,
            "yaw_rd": vp["yaw_rd"], "bridge": "Brug_Dijkpoort",
            "ramp": {"x0": x0, "z0": round(za - z0, 3), "x1": x1, "z1": round(zb - z0, 3),
                     "bridge_x": round(lx, 3), "bridge_y": round(ly, 3),
                     "bridge_yaw": round(b["yaw_rd"] - vp["yaw_rd"], 3)}}


outworks.append(dijk_oprit())


# --- Dijkpoort: halfrond bolwerk (barbacane) met geschutkelder aan de oostkant van de oprit (2026-11-16, roadmap
# "Dijkpoort vervolg (b)", docs/research/DIJKPOORT_BOLWERK_ONTWERP.md). SM_Poort_Dijkpoort_Bolwerk
# (Tools/Blender/generators/dijkpoort_bolwerk.py) staat in hetzelfde stelsel als de voorpoort en leest diens raster.
def dijk_bolwerk():
    vp = next(o for o in outworks if o["id"] == "Voorpoort_Dijkpoort")
    return {"id": "Bolwerk_Dijkpoort", "asset": "SM_Poort_Dijkpoort_Bolwerk", "rd": vp["rd"], "z": vp["z"],
            "yaw_rd": vp["yaw_rd"], "bridge": None}


outworks.append(dijk_bolwerk())
print(f"  {len(outworks)} voorwerken")

out = {"source": "Tools/Terrain/build_hattem_bridges.py", "frame": "zie walls.json (RD, yaw_rd, z m NAP)",
       "bridges": bridges, "revetments": revets, "outworks": outworks}
(TERRAIN / "bridges.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"[EW] {len(bridges)} bruggen, {len(revets)} stukken beschoeiing -> {TERRAIN / 'bridges.json'}")
