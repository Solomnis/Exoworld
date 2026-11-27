"""Genereert Art/Blender/Era1500/Architecture/Hattem_Boerderijen.blend: boerderijen (los hoes / hallehuis) rond 1535.

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/hattem_farm.py

Bron (referentieboek §4.3, [18]): het los hoes is de eenvoudigste vorm van het hallehuis: eiken gebinten op veldkeien,
vlechtwerk met leem tussen de stijlen, strooien zadeldak; mens en vee onder één dak, open vuur zonder schoorsteen
(de rook gaat door het uilengat in de nok). Geen spreuken op de deeldeuren (pas na ~1550).
Aannames (❓): maten (18-24 x 9-11 m), lage goot (~2,2 m), wolfeinden (afgeknotte topgevels) met uilenbord en makelaar,
kleine vensters met luiken (meest zonder glas), hooiberg (kapberg) op het erf.
Lokaal: X = lengte; de deeldeuren (schuurkant) aan -X, het woongedeelte aan +X; Y = breedte; draaipunt = midden op
maaiveld. Varianten: SM_Boerderij_A/B/C (boerderijen met hooiberg), D/E (keuterijen, 2026-11-23: 10-14 m, smallere
deeldeur, zonder hooiberg [GEHUCHTEN_1535.md regel 5]) en SM_Boerderij_Hooiberg (losse kapberg voor op het erf).
SM_Schaapskooi (2026-11-25, referentieboek §4.3/5 [19]: heideschapen 's nachts in de schaapskooi/potstal): 22 x 9 m, lage
wanden (goot 1,4 m) van vlechtwerk met leem op veldkeien, steil strodak met wolfeinden dat bijna tot de grond reikt, een
brede inrijdeur in de kopgevel (-X; schaapherder en mestkar), achterkop dicht. Geen vensters.
"""
import math
import random
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import church_kit_v1 as hc  # noqa: E402
from church_kit_v1 import Group, bm_hull, bm_to_object  # noqa: E402
from church_kit_v1 import bm_box as _bm_box  # noqa: E402


def bm_box(x0, x1, y0, y1, z0, z1):
    return _bm_box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
from scale_refs import reset_scene, material  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Hattem_Boerderijen.blend"
VARIANTS = {"A": dict(L=20.0, W=10.0, seed=1), "B": dict(L=18.0, W=9.0, seed=2), "C": dict(L=24.0, W=11.0, seed=3),
            "D": dict(L=13.0, W=7.5, seed=4, hay=False, dw=2.6), "E": dict(L=10.5, W=6.8, seed=5, hay=False, dw=2.2)}
EAVE = 2.2
PITCH = 52.0
STONE = 0.3              # veldkeien onder de onderdorpel
POST = 0.2


def wall_x(g, x0, x1, y_face, out, rng, openings=()):
    """Lange zijwand langs X (vlak y_face, naar buiten in richting out=+1/-1): onderdorpel op keien, stijlen ~1,6 m,
    leemvakken met een regel halverwege, bovendorpel. openings = [(x0, x1, z0, z1, soort)] waar geen leem komt."""
    yi, yo = (y_face - out * POST, y_face) if out > 0 else (y_face, y_face - out * POST)
    y0, y1 = min(yi, yo), max(yi, yo)
    g.add("MI_Tufsteen", bm_box(x0 - 0.1, x1 + 0.1, y0 - 0.08, y1 + 0.08, -0.6, STONE - 0.05))      # keien (grijs)
    g.add("MI_Eiken", bm_box(x0, x1, y0, y1, STONE, STONE + 0.2))                          # onderdorpel
    g.add("MI_Eiken", bm_box(x0, x1, y0, y1, EAVE - 0.2, EAVE))                            # bovendorpel
    n = max(2, int(round((x1 - x0) / 1.6)))
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    for x in xs:
        g.add("MI_Eiken", bm_box(x - POST / 2, x + POST / 2, y0 - 0.02 * out, y1 + 0.02 * out, STONE + 0.2, EAVE - 0.2))
    for a, b in zip(xs, xs[1:]):
        blocked = [o for o in openings if o[0] < b and o[1] > a]
        # leemvak iets terug in de wand; regel (dwarshout) halverwege
        inset = 0.05
        ly0, ly1 = (y0, y1 - inset) if out > 0 else (y0 + inset, y1)
        zr = (STONE + EAVE) / 2
        if not blocked:
            g.add("MI_Leem", bm_box(a + POST / 2, b - POST / 2, ly0, ly1, STONE + 0.2, EAVE - 0.2))
            g.add("MI_Eiken", bm_box(a, b, y0, y1, zr - 0.07, zr + 0.07))
        else:
            for (ox0, ox1, oz0, oz1, kind) in blocked:
                if oz0 > STONE + 0.25:                    # onder het venster leem
                    g.add("MI_Leem", bm_box(a + POST / 2, b - POST / 2, ly0, ly1, STONE + 0.2, oz0))
                if oz1 < EAVE - 0.25:
                    g.add("MI_Leem", bm_box(a + POST / 2, b - POST / 2, ly0, ly1, oz1, EAVE - 0.2))
                for zz in (oz0, oz1):
                    g.add("MI_Eiken", bm_box(a, b, y0, y1, zz - 0.06, zz + 0.06))
                # binnenkant donker: deur of luik
                if kind == "deur":
                    g.add("MI_Eiken", bm_box(a + POST / 2, b - POST / 2, ly0 - 0.03 * out, ly1 - 0.03 * out, oz0, oz1))
                else:
                    shut_open = rng.random() < 0.35
                    if shut_open:                         # luik opengeklapt tegen de wand, erachter een donker vak
                        g.add("MI_GlasInLood", bm_box(a + POST / 2, b - POST / 2, ly0 - 0.06 * out, ly1 - 0.06 * out, oz0, oz1))
                        sy0, sy1 = (y_face, y_face + 0.04) if out > 0 else (y_face - 0.04, y_face)
                        g.add("MI_Eiken", bm_box(b + POST / 2, b + POST / 2 + (b - a - POST), sy0, sy1, oz0, oz1))
                    else:
                        g.add("MI_Eiken", bm_box(a + POST / 2, b - POST / 2, ly0 + 0.02 * out, ly1 + 0.02 * out, oz0, oz1))


def gable(g, L, W, xg, out, ridge, z_hip, rng, deel, dw=3.4):
    """Kopgevel bij x = xg (naar buiten in richting out): leem/stijlen tot de goot, daarboven een planken topgevel tot
    het wolfeind. deel=True: grote deeldeuren met bovendorpel en middenstijl."""
    hw = W / 2
    x0, x1 = (xg - POST, xg) if out > 0 else (xg, xg + POST)
    spans = [(-hw - 0.1, -dw / 2 - 0.1), (dw / 2 + 0.1, hw + 0.1)] if deel else [(-hw - 0.1, hw + 0.1)]
    for ya, yb in spans:                                # keien + onderdorpel, open in de deeldeur (drempel laag)
        g.add("MI_Tufsteen", bm_box(x0 - 0.08, x1 + 0.08, ya, yb, -0.6, STONE))
        g.add("MI_Eiken", bm_box(x0, x1, max(ya, -hw), min(yb, hw), STONE, STONE + 0.2))
    if deel:
        g.add("MI_Tufsteen", bm_box(x0 - 0.08, x1 + 0.08, -dw / 2 - 0.1, dw / 2 + 0.1, -0.6, 0.04))   # drempel
    zt = z_hip
    yt = hw * (ridge - z_hip) / (ridge - EAVE)            # halve breedte van de topgevel op hoogte z_hip
    door_h = (3.4 if dw >= 3.0 else 2.9) if deel else 0.0
    # stijlen over de hele breedte; bij de deeldeur twee zware deurstijlen
    ys = [-hw + POST / 2 + i * (W - POST) / 5 for i in range(6)]
    for y in ys:
        if deel and abs(y) < dw / 2 + 0.2:
            continue
        g.add("MI_Eiken", bm_box(min(x0 - 0.02 * out, x1 + 0.02 * out), max(x0 - 0.02 * out, x1 + 0.02 * out),
                                 y - POST / 2, y + POST / 2, STONE + 0.2, EAVE))
    g.add("MI_Eiken", bm_box(x0, x1, -hw, hw, EAVE - 0.2, EAVE))
    # leemvakken naast de deur (of over de hele breedte)
    inset = 0.05
    lx0, lx1 = (x0, x1 - inset) if out > 0 else (x0 + inset, x1)
    for a, b in zip(ys, ys[1:]):
        if deel and (abs(a) < dw / 2 + 0.3 or abs(b) < dw / 2 + 0.3 or a < 0 < b):
            continue
        g.add("MI_Leem", bm_box(lx0, lx1, a + POST / 2, b - POST / 2, STONE + 0.2, EAVE - 0.2))
    if deel:
        for s in (-1, 1):                               # zware deurstijlen tot boven de goot
            y = s * (dw / 2 + 0.13)
            g.add("MI_Eiken", bm_box(x0 - 0.04 * out, x1 + 0.04 * out, y - 0.13, y + 0.13, STONE, door_h + 0.3))
            # leem tussen deurstijl en de eerstvolgende stijl
            yb = s * (dw / 2 + 0.26)
            ye = [yy for yy in ys if abs(yy) > dw / 2 + 0.3]
            yn = min(ye, key=lambda q: abs(q - yb)) if ye else yb
            g.add("MI_Leem", bm_box(lx0, lx1, min(yb, yn) + POST / 2 * (0 if s > 0 else 1), max(yb, yn) - POST / 2 * (1 if s > 0 else 0), STONE + 0.2, EAVE - 0.2))
        g.add("MI_Eiken", bm_box(x0 - 0.04 * out, x1 + 0.04 * out, -dw / 2 - 0.3, dw / 2 + 0.3, door_h, door_h + 0.3))   # bovendorpel
        # twee deurvleugels van planken met klampen, OPEN naar binnen tegen de deurstijl (2026-11-27, feedback 52; de
        # middenstijl is uitneembaar en staat er overdag niet)
        xin = x1 if out < 0 else x0                       # binnenkant van de kopgevel
        dirn = -out                                      # naar binnen
        for s in (-1, 1):
            leaf = dw / 2 - 0.08
            yl0, yl1 = sorted((s * (dw / 2 - 0.02), s * (dw / 2 - 0.05)))
            xa, xb = sorted((xin, xin + dirn * leaf))
            g.add("MI_Eiken", bm_box(xa, xb, yl0, yl1, 0.05, door_h))
            for z in (0.5, door_h / 2, door_h - 0.5):
                yk0, yk1 = sorted((s * (dw / 2 - 0.05), s * (dw / 2 - 0.09)))
                g.add("MI_Eiken", bm_box(xa + 0.1, xb - 0.1, yk0, yk1, z - 0.08, z + 0.08))
        # planken boven de deur tot de goot
        g.add("MI_Eiken", bm_box(lx0, lx1, -dw / 2, dw / 2, door_h + 0.3, max(door_h + 0.31, EAVE)))
    # topgevel: verticale planken van de goot tot het wolfeind, met uilengat (rookgat) bovenin
    xp0, xp1 = (xg - 0.06, xg) if out > 0 else (xg, xg + 0.06)
    pts = [(xx, y, z) for xx in (xp0, xp1) for y, z in ((-hw, EAVE), (hw, EAVE), (yt, zt), (-yt, zt))]
    g.add("MI_Eiken", bm_hull(pts))
    for k in range(int(W / 0.25)):                       # naden tussen de planken (latten)
        y = -hw + 0.25 * (k + 0.5)
        zmax = EAVE + (zt - EAVE) * min(1.0, (hw - abs(y)) / max(hw - yt, 0.01))
        if zmax - EAVE > 0.2:
            xo = xp1 + 0.015 if out > 0 else xp0 - 0.015
            g.add("MI_Eiken", bm_box(min(xp1, xo), max(xp1, xo), y - 0.025, y + 0.025, EAVE, zmax - 0.05))
    if not deel:                                         # woonkant: twee kleine vensters met luiken in de topgevel
        for y in (-1.2, 1.2):
            xo = xp1 + 0.03 if out > 0 else xp0 - 0.03
            g.add("MI_Eiken", bm_box(min(xp1, xo), max(xp1, xo), y - 0.35, y + 0.35, EAVE + 0.4, EAVE + 1.1))


def roof(g, L, W, ridge, z_hip, hip_run):
    """Strodak met wolfeinden: massief (convexe hull), goot met overstek; aan de kop vanaf z_hip schuin."""
    hw = W / 2
    over = 0.6
    slope = (ridge - EAVE) / hw
    ez = EAVE - over * slope
    yh = hw * (ridge - z_hip) / (ridge - EAVE)
    # 2026-11-27 (feedback 52 "de boeren kunnen niet in hun huis"): hol dak. v1 was één massieve hull met een platte
    # onderkant op ~1,4 m (van binnen een plafond op hoofdhoogte). Nu: per kant een dakschild van 0,45 m dik van de goot
    # tot z_hip, en daarboven een kap tussen de wolfeinden (onderkant op z_hip = de hilde/zolder).
    t = 0.45
    for sy in (-1, 1):
        pts = [(x, sy * yy, z - dz) for x in (-(L / 2 - 0.02), L / 2 - 0.02) for yy, z in ((hw + over, ez), (yh, z_hip))
               for dz in (0.0, t)]
        g.add("MI_Riet", bm_hull(pts), uv="roof")
    cap = []
    for s in (-1, 1):
        xe = s * (L / 2 - 0.02)
        cap += [(xe, -yh, z_hip), (xe, yh, z_hip), (s * (L / 2 + 0.25 - hip_run), 0.0, ridge)]
    g.add("MI_Riet", bm_hull(cap), uv="roof")
    # nok: dikke afgeronde strorol
    g.add("MI_Riet", bm_hull([(s * (L / 2 + 0.2 - hip_run), y, z) for s in (-1, 1) for y, z in
                              ((-0.35, ridge - 0.2), (0.35, ridge - 0.2), (-0.18, ridge + 0.18), (0.18, ridge + 0.18))]), uv="roof")
    # uilenbord + makelaar aan beide wolfeinden
    for s in (-1, 1):                                    # aan de top van het wolfeind, net voor de nok
        xb = s * (L / 2 + 0.3 - hip_run)
        zb = ridge - 1.1
        g.add("MI_Eiken", bm_hull([(xb + dx, y, z) for dx in (-0.03, 0.03) for y, z in ((-0.65, zb), (0.65, zb), (0.0, ridge + 0.25))]))
        g.add("MI_GlasInLood", bm_hull([(xb + s * 0.035 + dx, y, z) for dx in (-0.01, 0.01) for y, z in ((-0.3, zb + 0.15), (0.3, zb + 0.15), (0.0, zb + 0.6))]))
        g.add("MI_Eiken", bm_box(xb - 0.05, xb + 0.05, -0.06, 0.06, zb - 0.6, ridge + 0.9))   # makelaar


def haystack(g, x, y):
    """Hooiberg (kapberg): vier palen, verschuifbare kap van stro, hooi eronder."""
    hs = 2.2
    for dx in (-hs, hs):
        for dy in (-hs, hs):
            g.add("MI_Eiken", bm_box(x + dx - 0.09, x + dx + 0.09, y + dy - 0.09, y + dy + 0.09, -0.3, 6.5))
    kz = 4.2
    g.add("MI_Riet", bm_hull([(x + dx * (hs + 0.4), y + dy * (hs + 0.4), kz) for dx in (-1, 1) for dy in (-1, 1)] + [(x, y, kz + 2.0)]), uv="roof")
    g.add("MI_Riet", bm_hull([(x + dx * (hs - 0.2), y + dy * (hs - 0.2), z) for dx in (-1, 1) for dy in (-1, 1) for z in (0.0, kz - 0.4)]
                             + [(x + dx * (hs + 0.1), y + dy * (hs + 0.1), 1.5) for dx in (-1, 1) for dy in (-1, 1)]), uv="roof")


def farm(name, L, W, seed, hay=True, dw=3.4):
    rng = random.Random(seed)
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    coll.instance_offset = (0, 0, 0)
    g = Group()
    hw = W / 2
    ridge = EAVE + hw * math.tan(math.radians(PITCH))
    z_hip = EAVE + (ridge - EAVE) * 0.6
    hip_run = (ridge - z_hip) / math.tan(math.radians(PITCH + 5)) + 0.3
    # zijwanden: vensters en een zijdeur aan de woonkant (+X), stalluiken aan de schuurkant
    for side in (-1, 1):
        ops = [(L / 2 - 2.6, L / 2 - 1.6, 0.0 + STONE + 0.2, 2.0, "deur")] if side > 0 else []
        ops += [(L / 2 - 5.2, L / 2 - 4.4, 1.0, 1.7, "venster")]
        ops += [(x, x + 0.6, 1.2, 1.6, "venster") for x in ((-L / 2 + 3.0, -L / 2 + 7.5) if L >= 16 else (-L / 2 + 2.6,))]
        wall_x(g, -L / 2, L / 2, side * hw, side, rng, ops)
    gable(g, L, W, -L / 2, -1, ridge, z_hip, rng, deel=True, dw=dw)
    gable(g, L, W, L / 2, 1, ridge, z_hip, rng, deel=False)
    roof(g, L, W, ridge, z_hip, hip_run)
    if hay:
        haystack(g, -L / 2 - 6.0, hw + 3.5)
    # mestvaalt naast de deel en een paar veldkeien op het erf
    g.add("MI_Leem", bm_hull([(-L / 2 - 2.0 + dx, -hw - 3.0 + dy, z) for dx in (-1.2, 1.2) for dy in (-1.0, 1.0) for z in (-0.2, 0.25)] + [(-L / 2 - 2.0, -hw - 3.0, 0.7)]))
    # lemen vloer (deel + woongedeelte), iets boven het maaiveld
    g.add("MI_Leem", bm_box(-L / 2 + POST, L / 2 - POST, -hw + POST, hw - POST, -0.3, 0.04))
    g.to_objects(coll, name)

    def ucx(i, bm):
        ob = bm_to_object(bm, f"UCX_{name}_{i:02d}", None, coll)
        ob.display_type = "WIRE"
        ob.hide_render = True
    # hol (2026-11-27, feedback 52): wanden, vloer en kap als losse vormen, gat in de deel (-X) voor de open deeldeuren
    T = 0.3
    ucx(0, bm_box(-L / 2, L / 2, -hw, -hw + T, -0.6, EAVE))
    ucx(3, bm_box(-L / 2, L / 2, hw - T, hw, -0.6, EAVE))
    ucx(4, bm_box(L / 2 - T, L / 2, -hw, hw, -0.6, EAVE))
    gap = dw / 2 - 0.1
    ucx(5, bm_box(-L / 2, -L / 2 + T, -hw, -gap, -0.6, EAVE))
    ucx(6, bm_box(-L / 2, -L / 2 + T, gap, hw, -0.6, EAVE))
    ucx(7, bm_box(-L / 2, -L / 2 + T, -gap, gap, (3.4 if dw >= 3.0 else 2.9), EAVE))
    ucx(8, bm_box(-L / 2, L / 2, -hw, hw, -0.6, 0.04))
    ucx(1, bm_hull([(x, y, z) for x in (-L / 2, L / 2) for y, z in ((-hw, EAVE), (hw, EAVE), (0, ridge - 0.5))]))
    if hay:
        ucx(2, bm_box(-L / 2 - 6.0 - 2.3, -L / 2 - 6.0 + 2.3, hw + 3.5 - 2.3, hw + 3.5 + 2.3, 0.0, 4.0))
    return ridge


def hooiberg(name="SM_Boerderij_Hooiberg"):
    """Losse hooiberg (kapberg) voor erven zonder ingebouwde berg; draaipunt = midden op maaiveld."""
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    g = Group()
    haystack(g, 0.0, 0.0)
    g.to_objects(coll, name)
    ob = bm_to_object(bm_box(-2.3, 2.3, -2.3, 2.3, 0.0, 4.0), f"UCX_{name}_00", None, coll)
    ob.display_type = "WIRE"
    ob.hide_render = True


def schaapskooi(name="SM_Schaapskooi", L=22.0, W=9.0, seed=11):
    global EAVE
    old = EAVE
    EAVE = 1.4                                            # lage wanden: het dak draagt de kooi (functies lezen EAVE)
    try:
        rng = random.Random(seed)
        coll = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(coll)
        coll.instance_offset = (0, 0, 0)
        g = Group()
        hw = W / 2
        ridge = EAVE + hw * math.tan(math.radians(PITCH + 4))
        z_hip = EAVE + (ridge - EAVE) * 0.55
        hip_run = (ridge - z_hip) / math.tan(math.radians(PITCH + 8)) + 0.3
        for side in (-1, 1):
            wall_x(g, -L / 2, L / 2, side * hw, side, rng)
        gable(g, L, W, -L / 2, -1, ridge, z_hip, rng, deel=True, dw=2.8)
        gable(g, L, W, L / 2, 1, ridge, z_hip, rng, deel=True, dw=1.2)     # achterkop: smalle deur, geen vensters
        roof(g, L, W, ridge, z_hip, hip_run)
        g.to_objects(coll, name)
        ob = bm_to_object(bm_box(-L / 2, L / 2, -hw, hw, -0.6, EAVE), f"UCX_{name}_00", None, coll)
        ob.display_type = "WIRE"; ob.hide_render = True
        ob = bm_to_object(bm_hull([(x, y, z) for x in (-L / 2, L / 2) for y, z in ((-hw, EAVE), (hw, EAVE), (0, ridge - 0.5))]),
                          f"UCX_{name}_01", None, coll)
        ob.display_type = "WIRE"; ob.hide_render = True
        return ridge
    finally:
        EAVE = old


def build():
    reset_scene()
    for nm, rgb in (("MI_Eiken", (0.3, 0.22, 0.15)), ("MI_Leem", (0.6, 0.5, 0.35)), ("MI_Riet", (0.45, 0.4, 0.3)),
                    ("MI_Tufsteen", (0.5, 0.5, 0.48)), ("MI_GlasInLood", (0.05, 0.07, 0.06))):
        hc.MATS[nm] = material(nm, rgb)
    for key, v in VARIANTS.items():
        r = farm(f"SM_Boerderij_{key}", v["L"], v["W"], v["seed"], v.get("hay", True), v.get("dw", 3.4))
        print(f"[EW] SM_Boerderij_{key}: {v['L']} x {v['W']} m, nok {r:.1f} m")
    hooiberg()
    print(f"[EW] SM_Schaapskooi: nok {schaapskooi():.1f} m")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    print(f"[EW] boerderijen -> {OUT}")


if __name__ == "__main__":
    build()
