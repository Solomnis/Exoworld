"""Inrichting van de kerk van Hattem, 1535 (2026-12-01, roadmap blok 1.3). Eigen, eenvoudige ontwerpen ❓ (geen kopie van
een bestaand altaar of van het echte doopvont). Onderbouwing: docs/research/KERK_INTERIEUR_1535.md.

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/church_furniture.py [-- --out <pad.blend>]

  SM_Kerk_Altaar_Hoofd      zandstenen altaar op een trede, twee linnen kleden, houten kruis
  SM_Kerk_Altaar_Zij        kleiner altaar zonder trede (zijkapellen)
  SM_Kerk_Doopvont          ronde zandstenen kuip op een voet en een lage trede, met water
  SM_Kerk_Kandelaar         messing kandelaar voor op het altaar (0,27 m, kaars tot 0,52 m)
  SM_Kerk_Kandelaar_Groot   ijzeren staande kandelaar (kaars tot 1,75 m)
  SM_Kerk_Kostertafel       eenvoudige eiken tafel van de koster (blad 0,78 m), 2026-12-02 blok 1.5
  SM_Kerk_Schrift           open schrift van de koster (leer en papier); oorsprong onder het boek, ligt op de tafel
Oorsprong = midden op de vloer (kandelaar: op het blad). Altaren: lange kant langs Y, de priester staat aan de -X-kant
(west), dus met de draaiing van de kerk en zonder extra yaw staan ze goed. Er zitten geen verhaalhints in (KERK_HINTS.md).
Het schrift is het enige voorwerp met een verhaalhint (de tekst, Config/EWGesprekken.json "Schrift_Koster"; KERK_HINTS.md).
Bladhoogte, vlamhoogte en dergelijke staan in SIZES; setup_church_furniture.py gebruikt dezelfde getallen.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
import mathutils
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import props_1535 as pr  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Props/Kerk_1535.blend"
# linnen, was en messing: eigen materialen (Tools/Unreal/setup_church_furniture_materials.py); MI_Linnen en MI_Koper
# waren in de kerk veel te donker (testkaart, 2026-12-01)
STEEN, LINNEN, WAS, KOPER, IJZER = "MI_Zandsteen_Binnen", "MI_Altaarlinnen", "MI_Kaarswas", "MI_Messing", "MI_IJzer"
COLORS = {STEEN: (0.62, 0.55, 0.42), LINNEN: (0.8, 0.77, 0.69), WAS: (0.78, 0.68, 0.45), KOPER: (0.62, 0.45, 0.2), IJZER: (0.12, 0.12, 0.13),
          "MI_Eiken": (0.3, 0.22, 0.15), "MI_EikenProp": (0.3, 0.22, 0.15), "MI_Vlam": (1.0, 0.5, 0.1),
          "MI_Pekel": (0.03, 0.04, 0.04), "MI_Leer": (0.12, 0.07, 0.04), "MI_Papier": (0.7, 0.64, 0.5),
          "MI_Hennep": (0.45, 0.38, 0.27), "MI_Hennep_Vuil": (0.25, 0.20, 0.14)}
# meters; top = bovenkant van de bovenste doek, flame = midden van de vlam
SIZES = {"SM_Kerk_Altaar_Hoofd": {"top": 1.20}, "SM_Kerk_Altaar_Zij": {"top": 1.02},
         "SM_Kerk_Kandelaar": {"flame": 0.55}, "SM_Kerk_Kandelaar_Groot": {"flame": 1.78},
         "SM_Kerk_Kostertafel": {"top": 0.78}}
CLOTH = 0.004                                       # dikte van een doek


def cloth(a, along_y, half_len, half_wid, z_top, hang, folds, phase, half_min=None):
    """Doek over het blad. De baan loopt langs X (of langs Y) over de randen; half_len = halve maat tot de rand van het
    blad, half_wid = halve breedte van de doek. hang = (meters aan de min-kant, meters aan de plus-kant); 0 = niet over
    de rand. De plooien worden naar onderen dieper en wijzen alleen naar buiten (nooit door de steen)."""
    half_min = half_len if half_min is None else half_min
    path = []                                       # (plaats langs de baan, hoogte, meters onder de rand, kant)
    n = 8
    for k in range(n, 0, -1):
        if hang[0]:
            path.append((-half_min - 0.006, z_top - hang[0] * k / n, hang[0] * k / n, -1))
    for k in range(9):
        path.append((-half_min - 0.004 + (half_len + half_min + 0.008) * k / 8, z_top, 0.0, 0))
    for k in range(1, n + 1):
        if hang[1]:
            path.append((half_len + 0.006, z_top - hang[1] * k / n, hang[1] * k / n, 1))
    m = max(24, int(half_wid * 2 * 26))
    bm = bmesh.new()
    rows = []
    for p, z, h, side in path:
        row = []
        for i in range(m + 1):
            t = -1 + 2 * i / m
            w = t * half_wid
            wave = 0.5 + 0.5 * math.sin(folds * t * math.pi + phase + 0.6 * math.sin(2.3 * t + phase))
            out = side * wave * min(0.035, 0.12 * h)
            drop = -0.012 * h * math.sin(3.1 * t + phase)               # onderrand niet kaarsrecht
            q = p + out
            row.append(bm.verts.new((w, q, z + drop) if along_y else (q, w, z + drop)))
        rows.append(row)
    for r0, r1 in zip(rows, rows[1:]):
        for i in range(m):
            f = bm.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
            f.smooth = True
    bm.normal_update()
    mid = min(bm.faces, key=lambda f: (f.calc_center_median() - mathutils.Vector((0, 0, z_top))).length)
    if mid.normal.z < 0:                            # bovenkant naar boven
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
        bm.normal_update()
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=CLOTH)
    a.add(LINNEN, bm)


def block(a, x, y, z0, z1, ch=0.02):
    """Steen met schuine randen: halve maten x en y, randen ch aan boven- en onderkant."""
    a.add(STEEN, pr.bm_hull([(sx * (x - c), sy * (y - c), z) for sx in (-1, 1) for sy in (-1, 1)
                             for z, c in ((z0, ch), (z0 + ch, 0.0), (z1 - ch, 0.0), (z1, ch))]))


def cross(a, x, z, h):
    """Eenvoudig houten kruis op een voetje; staat op het blad."""
    t = 0.016
    for x0, x1, y0, y1, z0, z1 in ((-0.06, 0.06, -0.10, 0.10, 0.0, 0.035), (-0.045, 0.045, -0.07, 0.07, 0.035, 0.065),
                                   (-t, t, -0.024, 0.024, 0.06, h), (-t + 0.002, t - 0.002, -0.19, 0.19, h * 0.66, h * 0.66 + 0.048)):
        a.add("MI_Eiken", pr.bm_box(x + x0, x + x1, y0, y1, z + z0, z + z1))


def altar(name, half_x, half_y, base, step):
    """half_x/half_y = halve maten van het blad, base = vloer onder het blok, step = (x0, x1, halve y) van de trede of None."""
    a = pr.Asset(name)
    top = SIZES[name]["top"]
    stone_top = top - 2 * CLOTH - 0.002
    slab = 0.13
    if step:
        x0, x1, sy = step
        c = 0.015
        a.add(STEEN, pr.bm_hull([(x + dx * k, s * (sy - k), z) for x, dx in ((x0, 1), (x1, -1)) for s in (-1, 1)
                                 for z, k in ((0.0, 0.0), (base - c, 0.0), (base, c))]))
        a.ucx(pr.bm_box(x0, x1, -sy, sy, 0.0, base))
    block(a, half_x - 0.06, half_y - 0.06, base, base + 0.12, 0.015)                      # voetrand
    block(a, half_x - 0.11, half_y - 0.11, base + 0.10, stone_top - slab + 0.01, 0.01)    # blok
    for s in (-1, 0, 1):                                                                  # drie vlakke velden in de voorkant
        y = s * (half_y - 0.11) * 0.64
        w, z0, z1, xf = (half_y - 0.11) * 0.27, base + 0.24, stone_top - slab - 0.10, -(half_x - 0.11)
        for y0, y1, zz0, zz1 in ((y - w, y + w, z0, z0 + 0.03), (y - w, y + w, z1 - 0.03, z1),
                                 (y - w, y - w + 0.03, z0 + 0.03, z1 - 0.03), (y + w - 0.03, y + w, z0 + 0.03, z1 - 0.03)):
            a.add(STEEN, pr.bm_box(xf - 0.014, xf + 0.02, y0, y1, zz0, zz1))
    block(a, half_x, half_y, stone_top - slab, stone_top, 0.018)                          # blad
    # onderste doek: over de voorkant (west); bovenste: smaller, hangt aan beide korte kanten ver omlaag
    cloth(a, False, half_x - 0.03, half_y - 0.04, stone_top + CLOTH + 0.001, (0.20, 0.0), 9, 0.4, half_min=half_x)
    cloth(a, True, half_y, half_x * 0.80, stone_top + 2 * CLOTH + 0.002, (0.52, 0.48), 3, 1.1)
    cross(a, half_x * 0.45, top, 0.78 if step else 0.5)
    a.ucx(pr.bm_box(-half_x, half_x, -half_y, half_y, base, stone_top))
    a.done()


def font():
    a = pr.Asset("SM_Kerk_Doopvont")
    s = 0.12                                        # trede
    a.add(STEEN, pr.lathe([(0.86, 0.0), (0.86, s - 0.015), (0.845, s), (0.0001, s)], seg=48), "keep")
    body = [(0.36, 0.0), (0.36, 0.09), (0.33, 0.12), (0.29, 0.14), (0.24, 0.20), (0.22, 0.28), (0.22, 0.42), (0.25, 0.45),
            (0.25, 0.50), (0.22, 0.53), (0.30, 0.58), (0.40, 0.65), (0.46, 0.74), (0.48, 0.84), (0.48, 0.90), (0.51, 0.91),
            (0.51, 0.97), (0.495, 0.985), (0.385, 0.985), (0.37, 0.97), (0.36, 0.86), (0.31, 0.75), (0.20, 0.69), (0.0001, 0.68)]
    bm = pr.lathe([(r, z + s - 0.002) for r, z in body], seg=48)
    for f in bm.faces:
        f.smooth = abs(f.normal.z) < 0.97
    a.add(STEEN, bm, "keep")
    for k in range(12):                             # rij eenvoudige ronde bogen op de kuip (eigen patroon)
        c = 2 * math.pi * k / 12
        for j in range(8):
            t = [math.pi * (j + i) / 8 for i in (0, 1)]
            pts = []
            for q in t:
                for rr in (0.088, 0.108):
                    ang, z = c + rr * math.cos(q) / 0.48, s + 0.775 + rr * math.sin(q)
                    for rad in (0.465, 0.492):
                        pts.append((rad * math.cos(ang), rad * math.sin(ang), z))
            a.add(STEEN, pr.bm_hull(pts))
    zw = s + 0.91
    water = pr.lathe([(0.0001, zw), (0.364, zw)], seg=48, cap_bottom=False)
    bmesh.ops.reverse_faces(water, faces=list(water.faces))                     # naar boven (zie kuip in props_1535)
    a.add("MI_Pekel", water, "box")
    ring = [2 * math.pi * k / 16 for k in range(16)]
    a.ucx(pr.bm_hull([(0.86 * math.cos(t), 0.86 * math.sin(t), z) for t in ring for z in (0.0, s)]))
    a.ucx(pr.bm_hull([(r * math.cos(t), r * math.sin(t), z) for t in ring for r, z in ((0.36, s), (0.51, s + 0.8), (0.51, s + 0.985))]))
    a.done()


def flame(a, z_mid, scale):
    """Vlam met het profiel van de fakkel: M_EW_Vlam leest de hoogte uit de UV (2,56-2,92 m), dus pas daarna schalen."""
    f = pr.lathe([(0.030, 2.56), (0.050, 2.62), (0.045, 2.70), (0.026, 2.80), (0.004, 2.92)], seg=10, cap_bottom=False, cap_top=True)
    bmesh.ops.scale(f, vec=(scale, scale, scale), space=mathutils.Matrix.Translation((0.0, 0.0, -2.74)), verts=list(f.verts))
    bmesh.ops.translate(f, verts=list(f.verts), vec=(0.0, 0.0, z_mid - 2.74))
    a.add("MI_Vlam", f, "keep")


def wick(a, z0, z1):
    a.add(IJZER, pr.lathe([(0.0016, z0), (0.0012, z1)], seg=6, cap_top=True), "keep")


def candlestick():
    a = pr.Asset("SM_Kerk_Kandelaar")
    a.add(KOPER, pr.smooth(pr.lathe(
        [(0.080, 0.0), (0.080, 0.010), (0.066, 0.022), (0.030, 0.036), (0.014, 0.055), (0.012, 0.090), (0.024, 0.106),
         (0.028, 0.118), (0.024, 0.130), (0.012, 0.146), (0.011, 0.205), (0.018, 0.222), (0.050, 0.232), (0.056, 0.246),
         (0.052, 0.247), (0.046, 0.238), (0.020, 0.236), (0.020, 0.268), (0.0001, 0.268)], seg=24)), "keep")
    a.add(WAS, pr.smooth(pr.lathe([(0.015, 0.262), (0.0145, 0.50), (0.012, 0.515), (0.005, 0.511), (0.0001, 0.510)], seg=14)), "keep")
    wick(a, 0.505, 0.532)
    flame(a, SIZES[a.name]["flame"], 0.16)
    a.ucx(pr.bm_box(-0.08, 0.08, -0.08, 0.08, 0.0, 0.515))
    a.done(nanite=False)


def floor_candlestick():
    a = pr.Asset("SM_Kerk_Kandelaar_Groot")
    for k in range(3):                              # drie gebogen poten
        c, sn = math.cos(2 * math.pi * k / 3), math.sin(2 * math.pi * k / 3)
        pts = [(0.015, 0.30), (0.09, 0.22), (0.17, 0.10), (0.235, 0.022), (0.265, 0.012)]
        for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
            a.add(IJZER, pr.bm_hull([(r * c - d * sn, r * sn + d * c, z + e) for r, z in ((r0, z0), (r1, z1))
                                     for d in (-0.011, 0.011) for e in (-0.012, 0.010)]))
    a.add(IJZER, pr.smooth(pr.lathe(
        [(0.013, 0.20), (0.024, 0.27), (0.026, 0.31), (0.013, 0.34), (0.012, 0.76), (0.026, 0.79), (0.028, 0.81), (0.026, 0.83),
         (0.012, 0.86), (0.012, 1.19), (0.020, 1.21), (0.100, 1.225), (0.112, 1.25), (0.107, 1.252), (0.095, 1.235),
         (0.034, 1.233), (0.034, 1.29), (0.0001, 1.29)], seg=18)), "keep")
    a.add(WAS, pr.smooth(pr.lathe([(0.027, 1.28), (0.025, 1.71), (0.021, 1.732), (0.009, 1.726), (0.0001, 1.724)], seg=16)), "keep")
    wick(a, 1.72, 1.752)
    flame(a, SIZES[a.name]["flame"], 0.2)
    a.ucx(pr.bm_hull([(r * math.cos(t), r * math.sin(t), z) for t in [2 * math.pi * k / 3 for k in range(3)]
                      for r, z in ((0.27, 0.0), (0.06, 0.32))]))
    a.ucx(pr.bm_box(-0.11, 0.11, -0.11, 0.11, 0.30, 1.73))
    a.done(nanite=False)


def koster_table():
    """Eiken tafel, lange kant langs X: blad 1,0 x 0,55 m op 0,78 m, vier poten met regels (eigen eenvoudig ontwerp).
    2026-12-02: eerst lag de lange kant langs Y; de houtnerf (boxprojectie) liep toen dwars en zag er uitgerekt uit.
    setup_church_koster.py draait de tafel 90 graden, zodat hij in de kerk hetzelfde staat."""
    a = pr.Asset("SM_Kerk_Kostertafel")
    hx, hy, top, t = 0.50, 0.275, SIZES["SM_Kerk_Kostertafel"]["top"], 0.04
    a.add("MI_Eiken", pr.bm_box(-hx, hx, -hy, hy, top - t, top))
    lx, ly, w = hx - 0.07, hy - 0.06, 0.025
    for sx in (-1, 1):
        for sy in (-1, 1):
            a.add("MI_Eiken", pr.bm_box(sx * lx - w, sx * lx + w, sy * ly - w, sy * ly + w, 0.0, top - t - 0.002))
    for sy in (-1, 1):                              # regels onder het blad en laag bij de vloer, iets binnen de poten
        a.add("MI_Eiken", pr.bm_box(-lx + w, lx - w, sy * ly - 0.012, sy * ly + 0.012, top - t - 0.10, top - t - 0.03))
        a.add("MI_Eiken", pr.bm_box(-lx + w, lx - w, sy * ly - 0.015, sy * ly + 0.015, 0.10, 0.15))
    a.add("MI_Eiken", pr.bm_box(-0.015, 0.015, -ly + w, ly - w, 0.11, 0.14))
    a.ucx(pr.bm_box(-hx, hx, -hy, hy, 0.0, top))
    a.done()


def koster_book():
    """Open schrift: leren band (twee helften, licht schuin naar de rug) met een blok papier erop. Rug langs X."""
    a = pr.Asset("SM_Kerk_Schrift")
    hw, hd, c = 0.085, 0.11, 0.006                 # halve breedte van een helft (Y), halve diepte (X), dikte band
    # 2026-12-02: de band was van boven bijna niet te zien (8 mm rand); nu 14 mm rand rond het papier
    for s in (-1, 1):
        y0, y1 = (0.004, 0.004 + 2 * hw) if s > 0 else (-0.004 - 2 * hw, -0.004)
        lift = lambda y: 0.008 * (1 - abs(y) / (2 * hw + 0.004))          # naar de rug iets hoger
        a.add("MI_Leer", pr.bm_hull([(x, y, z + lift(y)) for x in (-hd, hd) for y in (y0, y1) for z in (0.0, c)]))
        p0, p1 = (y0 + 0.006, y1 - 0.014) if s > 0 else (y0 + 0.014, y1 - 0.006)
        a.add("MI_Papier", pr.bm_hull([(x, y, z + lift(y)) for x in (-hd + 0.014, hd - 0.014) for y in (p0, p1)
                                       for z in (c + 0.0005, c + 0.011)]))
    a.add("MI_Leer", pr.bm_box(-hd, hd, -0.006, 0.006, 0.0, 0.006))  # rug
    a.ucx(pr.bm_box(-hd, hd, -2 * hw - 0.004, 2 * hw + 0.004, 0.0, 0.025))
    a.done()


# --- klokkentouw (2026-12-08, KERK_HINTS.md hint 1, werklijst punt 5) ------------------------------------------------
# Schrift van de koster: "Klokkentouw nagekeken. Rafelt boven de tweede knoop. Gesplitst en opnieuw gevlochten."
# Drie strengen hennep (~3 cm), twee knopen onderaan, rafels boven de tweede knoop, een dikker gesplitst stuk, een
# uitgeplozen staart; waar de handen trekken donker en glad (MI_Hennep_Vuil). Eigen ontwerp, geen bron. ❓ kenners
TOUW_R, STRENG_R, SLAG = 0.0085, 0.0078, 0.095     # hart van een streng tot de as, dikte streng, slaglengte (m)
KNOPEN = (0.34, 0.74)                               # hoogte van de knopen boven het eind (m)
SPLITS = (1.02, 1.42)                               # gesplitst en opnieuw gevlochten


def _touw_vorm(z, onder):
    """(straalfactor, extra draai) langs het touw; alleen het onderstuk heeft knopen, splits en staart."""
    if not onder:
        return 1.0, 0.0
    f, d = 1.0, 0.0
    for k in KNOPEN:
        t = max(0.0, 1.0 - abs(z - k) / 0.045)
        f += 1.5 * t * t * (3 - 2 * t)
        d += 2.2 * t
    if SPLITS[0] < z < SPLITS[1]:
        t = min(z - SPLITS[0], SPLITS[1] - z) / 0.06
        f += 0.32 * min(1.0, t) * (0.8 + 0.2 * math.sin(z * 70.0))
    if z < 0.07:                                    # staart: strengen wijken uit elkaar
        f += 1.6 * (1 - z / 0.07) ** 2
    return f, d


def _streng(bm, k, z0, z1, onder, seg=8, stap=0.008):
    """Eén streng als buis langs een schroeflijn, van z0 tot z1."""
    n = max(2, int((z1 - z0) / stap))
    rings = []
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n
        f, d = _touw_vorm(z, onder)
        a = 2 * math.pi * (z / SLAG + k / 3) + d
        c = Vector((TOUW_R * f * math.cos(a), TOUW_R * f * math.sin(a), z))
        tan = Vector((-TOUW_R * f * math.sin(a) * 2 * math.pi / SLAG, TOUW_R * f * math.cos(a) * 2 * math.pi / SLAG, 1)).normalized()
        u = Vector((math.cos(a), math.sin(a), 0.0))
        w = tan.cross(u).normalized()
        # strengen groeien mee met de knoop, anders wijken ze uiteen als kettingschakels (touw_a, 2026-12-08)
        r = STRENG_R * f ** 0.85 * (0.92 + 0.08 * math.sin(z * 210.0 + k))
        rings.append([bm.verts.new(c + r * (math.cos(2 * math.pi * j / seg) * u + math.sin(2 * math.pi * j / seg) * w))
                      for j in range(seg)])
    for ra, rb in zip(rings, rings[1:]):
        for j in range(seg):
            bm.faces.new((ra[j], ra[(j + 1) % seg], rb[(j + 1) % seg], rb[j]))
    for ring, rev in ((rings[0], True), (rings[-1], False)):
        bm.faces.new(ring[::-1] if rev else ring)


def _vezels(bm, rnd, z0, z1, n, lmin, lmax):
    """Losse, gebroken vezels die uit het touw steken (rafels)."""
    for _ in range(n):
        z = rnd.uniform(z0, z1)
        a = rnd.uniform(0, 2 * math.pi)
        ln = rnd.uniform(lmin, lmax)
        pts = []
        for i in range(5):
            t = i / 4
            r = TOUW_R + STRENG_R * 0.6 + ln * t * 0.8
            pts.append(Vector((r * math.cos(a + 0.4 * t), r * math.sin(a + 0.4 * t), z - ln * t * rnd.uniform(0.2, 0.6))))
        prev = None
        for p_ in pts:
            ring = [bm.verts.new(p_ + 0.0018 * Vector((math.cos(j * 2.1), math.sin(j * 2.1), 0))) for j in range(3)]
            if prev:
                for j in range(3):
                    bm.faces.new((prev[j], prev[(j + 1) % 3], ring[(j + 1) % 3], ring[j]))
            prev = ring


def klokkentouw():
    """SM_Kerk_Klokkentouw (onderste 3 m, z 0 = eind van de staart) en SM_Kerk_Klokkentouw_Lang (2 m glad, wordt in
    setup_church_koster.py gestapeld tot het gewelf) en SM_Kerk_Touwgat (eiken ring in het gewelf)."""
    rnd = random.Random(15)
    a = pr.Asset("SM_Kerk_Klokkentouw")
    for mat, z0, z1 in (("MI_Hennep", 0.0, 0.26), ("MI_Hennep_Vuil", 0.26, 1.30), ("MI_Hennep", 1.30, 3.0)):
        bm = bmesh.new()
        for k in range(3):
            _streng(bm, k, z0, z1, True)
        if mat == "MI_Hennep_Vuil":
            _vezels(bm, rnd, KNOPEN[1] + 0.05, KNOPEN[1] + 0.24, 26, 0.015, 0.05)   # rafelt boven de tweede knoop
        if z0 == 0.0:
            _vezels(bm, rnd, 0.0, 0.05, 22, 0.02, 0.06)                            # uitgeplozen staart
        for f in bm.faces:
            f.smooth = True
        for v in bm.verts:                          # staart en vezels niet onder de oorsprong (vloercheck)
            v.co.z = min(max(v.co.z, 0.0), 3.0)
        a.add(mat, bm)
    a.ucx(pr.bm_box(-0.02, 0.02, -0.02, 0.02, 0.0, 3.0))
    a.done()
    a = pr.Asset("SM_Kerk_Klokkentouw_Lang")
    bm = bmesh.new()
    for k in range(3):
        _streng(bm, k, 0.0, 2.0, False, seg=6, stap=0.016)     # hangt hoog: grover (7 stukken)
    for f in bm.faces:
        f.smooth = True
    for v in bm.verts:
        v.co.z = min(max(v.co.z, 0.0), 2.0)
    a.add("MI_Hennep", bm)
    a.ucx(pr.bm_box(-0.02, 0.02, -0.02, 0.02, 0.0, 2.0))
    a.done()
    a = pr.Asset("SM_Kerk_Touwgat")
    ring = pr.lathe([(0.03, 0.0), (0.16, 0.0), (0.17, 0.025), (0.15, 0.05), (0.03, 0.05)], seg=24, cap_bottom=False)
    a.add("MI_EikenProp", ring)
    a.ucx(pr.bm_box(-0.17, 0.17, -0.17, 0.17, 0.0, 0.05))
    a.done()


def zonnestreep():
    """SM_Kerk_Zonnestreep (2026-12-08, KERK_HINTS.md hint 4): door de koster in de vloer gekraste streep met een dwarsstreepje
    aan elk eind, waar vroeger om 12 uur de rand van het zonlicht viel. Lengte langs X (1,0 m), 2 mm boven de vloer.
    Eigen ontwerp ❓. setup_church_koster.py legt hem ~40 cm naast de echte lichtrand van nu (zon_b.jpg)."""
    rnd = random.Random(1535)
    a = pr.Asset("SM_Kerk_Zonnestreep")
    bm = bmesh.new()
    n = 24                                          # licht slingerend, met de hand gekrast
    for i in range(n):
        x0, x1 = -0.5 + i / n, -0.5 + (i + 1) / n
        y = 0.004 * math.sin(i * 0.9) + rnd.uniform(-0.0015, 0.0015)
        w = 0.006 + rnd.uniform(-0.001, 0.001)
        bmesh.ops.create_cube(bm, size=1.0)
        new = bm.verts[-8:]
        for v in new:
            v.co = Vector((x0 + (v.co.x + 0.5) * (x1 - x0), y + v.co.y * 2 * w, (v.co.z + 0.5) * 0.002))
    for sx in (-1, 1):                              # dwarsstreepjes aan de einden
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts[-8:]:
            v.co = Vector((sx * 0.5 + v.co.x * 0.01, v.co.y * 0.09, (v.co.z + 0.5) * 0.002))
    # licht: een kras in rode plavuis (of krijt) is lichter dan de tegel; zwart viel weg (streep_c.jpg)
    a.add("MI_Altaarlinnen", bm)
    a.ucx(pr.bm_box(-0.52, 0.52, -0.05, 0.05, 0.0, 0.004))
    a.done()


def bounds(objs):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]


def same_plane(objs):
    """Telt plekken waar twee losse stukken met een gelijk gericht vlak precies op elkaar liggen (flikkert of wordt zwart).
    Alleen rechte vlakken langs de assen (omhullende van elk vlak), overlap van minstens 5 x 5 mm."""
    faces = {}
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        part, n = {}, 0                             # los stuk per vlak
        for f in bm.faces:
            if f.index in part:
                continue
            n += 1
            todo = [f]
            part[f.index] = n
            while todo:
                for e in todo.pop().edges:
                    for g in e.link_faces:
                        if g.index not in part:
                            part[g.index] = n
                            todo.append(g)
        for f in bm.faces:
            ax = max(range(3), key=lambda i: abs(f.normal[i]))
            if abs(f.normal[ax]) < 0.9999:
                continue
            b = [i for i in range(3) if i != ax]
            q = [[v.co[i] for v in f.verts] for i in b]
            key = (ax, f.normal[ax] > 0, round(f.calc_center_median()[ax] * 5000))
            faces.setdefault(key, []).append(((o.name, part[f.index]), min(q[0]), max(q[0]), min(q[1]), max(q[1])))
        bm.free()
    hits = 0
    for lst in faces.values():
        for i, (pa, a0, a1, b0, b1) in enumerate(lst):
            for pb, c0, c1, d0, d1 in lst[:i]:
                if pa != pb and min(a1, c1) - max(a0, c0) > 0.005 and min(b1, d1) - max(b0, d0) > 0.005:
                    hits += 1
    return hits


def check():
    """Maten, vloer, botsvormen (convex) en vlammen nameten. Geeft het aantal fouten terug."""
    limits = {"SM_Kerk_Altaar_Hoofd": (2.8, 4.0, 2.2), "SM_Kerk_Altaar_Zij": (1.1, 2.0, 1.8), "SM_Kerk_Doopvont": (1.75, 1.75, 1.2),
              "SM_Kerk_Kandelaar": (0.2, 0.2, 0.6), "SM_Kerk_Kandelaar_Groot": (0.6, 0.6, 1.9),
              "SM_Kerk_Kostertafel": (1.05, 0.6, 0.8), "SM_Kerk_Schrift": (0.25, 0.37, 0.04),
              "SM_Kerk_Klokkentouw": (0.2, 0.2, 3.05), "SM_Kerk_Klokkentouw_Lang": (0.05, 0.05, 2.05),
              "SM_Kerk_Touwgat": (0.36, 0.36, 0.06), "SM_Kerk_Zonnestreep": (1.03, 0.1, 0.004)}
    bad = 0
    for name, lim in limits.items():
        objs = [o for o in bpy.data.collections[name].objects if o.type == "MESH"]
        vis, ucx = [o for o in objs if not o.name.startswith("UCX_")], [o for o in objs if o.name.startswith("UCX_")]
        lo, hi = bounds(vis)
        size = [hi[i] - lo[i] for i in range(3)]
        errs = []
        if abs(lo[2]) > 0.001:
            errs.append(f"staat niet op z 0 ({lo[2]:.3f})")
        if any(s > m for s, m in zip(size, lim)):
            errs.append("te groot")
        if not ucx:
            errs.append("geen botsvorm")
        for o in ucx:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bm.normal_update()
            worst = max((v.co - f.calc_center_median()).dot(f.normal) for f in bm.faces for v in bm.verts)
            vol = bm.calc_volume()
            bm.free()
            if worst > 0.001 or vol <= 0.0:
                errs.append(f"{o.name} niet convex of binnenstebuiten ({worst:.4f} m, {vol:.4f} m3)")
        flame_z = [(o.matrix_world @ o.data.vertices[i].co).z for o in vis for p in o.data.polygons
                   if o.data.materials and o.data.materials[p.material_index].name.startswith("MI_Vlam") for i in p.vertices]
        dup = same_plane(vis)
        if dup:
            errs.append(f"{dup}x twee vlakken op elkaar")
        want = SIZES.get(name, {}).get("flame")
        if want and (not flame_z or abs((min(flame_z) + max(flame_z)) / 2 - want) > 0.01):
            errs.append(f"vlam zit niet op {want} m")
        tris = sum(len(p.vertices) - 2 for o in vis for p in o.data.polygons)
        mats = sorted({m.name for o in vis for m in o.data.materials if m})
        missing = [m for m in mats if not list((ROOT / "Content").rglob(f"{m}.uasset"))]
        if missing:
            errs.append(f"materiaal bestaat niet in Content: {missing}")
        bad += len(errs)
        print(f"[EW] kerkinrichting {name}: {size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} m, {tris} driehoeken, {len(ucx)} UCX, "
              f"{', '.join(mats)} -> {'; '.join(errs) or 'goed'}")
    return bad


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else OUT
    pr.reset_scene()
    for name, rgb in COLORS.items():
        pr.hc.MATS[name] = pr.material(name, rgb)
    altar("SM_Kerk_Altaar_Hoofd", 0.52, 1.30, 0.16, (-1.70, 0.80, 1.85))
    altar("SM_Kerk_Altaar_Zij", 0.40, 0.80, 0.0, None)
    font()
    candlestick()
    floor_candlestick()
    koster_table()
    koster_book()
    klokkentouw()
    zonnestreep()
    bpy.context.view_layer.update()
    bad = check()
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print(f"[EW] kerkinrichting: 11 assets, {bad} fouten -> {out}")
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
