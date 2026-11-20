"""Schuttersdoelen tussen de grachten, Hattem 1535 (docs/research/OPEN_RUIMTES_1535.md §3, 2026-11-20).

Achtergrond: de oude schutters (kruisboog) en de jonge schutters (handboog/haakbus) oefenden op een baan tussen de
binnen- en buitengracht bij de Dorppoort. Aan het eind van elke baan een aarden doelheuvel met plaggen, ervoor een
strobaal met een geschilderde schijf of een "blaas"; verder een schutterskeet, schragen met een ton bier en een hoge
papegaaistang (wip) met een houten vogel voor het jaarlijkse papegaaischieten.

Assen (alle assets): draaipunt = maaiveld in het midden, Z omhoog, lange as langs X. Schietrichting = +X: de schutter
staat aan -X en schiet naar +X, dus doelen kijken naar -X. Wat in de grond zit, loopt ~0,3 m onder 0 door.

Assets (Art/Blender/Era1500/Props/Doelen_1535.blend -> Export-BlenderAssets.ps1 -> import_assets.py --filter SM_Doelen_):
  SM_Doelen_Heuvel     aarden doelheuvel 4,0 (X) x 6,0 (Y) x 2,5 m; steile voorkant (70 graden) naar -X, bekleed met
                       gestapelde plaggen (aarde MI_Graf met een grasrand MI_Graszode per laag); vlakkere grasrug
                       (~48 graden) naar +X, zijkanten ~65 graden. Voorteen op x = -2,0.
  SM_Doelen_Schijf     ronde strobaal (Ø 1,1 m, 0,34 m dik, gewonden strotouw) op een houten bok (twee voorpoten + een
                       achterpoot naar +X), 12 graden achterover; geschilderde linnen schijf (wit, zwarte ring, rode
                       kern, Ø 0,64 m) kijkt naar -X; midden van de schijf op ~1,15 m. ~1,3 (X) x 1,1 (Y) x 1,85 m.
  SM_Doelen_Blaas      eenvoudig doel: kleinere strobaal (Ø 0,9 m) op twee liggers tegen twee staken, ervoor (-X) een
                       staak met een witte blaas (varkensblaas) op ~0,75 m. ~0,9 x 0,9 x 1,0 m.
  SM_Doelen_Keet       schutterskeet 5,0 (X) x 4,0 (Y) m: eiken stijlen en regels, planken wanden aan drie kanten
                       (achter +Y, links -X, rechts +X); de OPEN VOORKANT kijkt naar -Y (de baan loopt langs X ernaast).
                       Lessenaarsdak van planken met latten over de naden: hoog aan de open voorkant (3,0 m), laag achter
                       (2,35 m), 1,0 m overstek voor de open kant. Binnen: bank langs de achterwand, een rek op de
                       linkerwand (-X) met 3 handbogen (ongespannen, op pennen) en 2 kruisbogen (aan de stijgbeugel),
                       een kist met ijzeren banden rechts (+X). Buitenmaat met dak ~5,5 x 5,3 x 3,1 m.
  SM_Doelen_Wip        papegaaistang: taps toelopende paal van 16 m in drie stukken (lassen met ijzeren banden), vier
                       schoren aan de voet, dwarsarm op 15,55 m, houten papegaai (~0,55 m, groen met rode kop) op een
                       ijzeren pin bovenop, kijkt naar -X; drie tuien naar paaltjes op 5,8 m straal (in de grond).
  SM_Doelen_Schragen   schragentafel 2,5 m (X) x 0,75 m (twee bokken + plankenblad, 0,78 m hoog) met een liggende ton bier
                       (kraan naar -X) op klossen en twee steengoed kroezen.
  SM_Doelen_Bank       lange bank, 3,0 m langs X, zithoogte 0,45 m, zes ronde gespreide poten.
  SM_Doelen_Schutting  plankenschutting, 4,0 m langs X, 1,8 m hoog: planken aan de -Y kant, regels en palen aan +Y.
  SM_Doelen_Pijlen     drie verloren pijlen en twee kruisboogbouten schuin in de grond (punt naar +X), ~0,8 x 0,5 m;
                       verzamelobject, geen collision.
  SM_Doelen_Schietpaal schietstreep: paal (1,2 m boven maaiveld) met een plankje en een vork als steun voor de
                       kruisboog; de schutter staat aan -X.
Materiaalslots: MI_Eiken, MI_Eikenbalk, MI_EikenbalkGrijs, MI_HoutGrijs, MI_IJzer, MI_Stro, MI_Linnen, MI_Kleed, MI_Wilg,
  MI_Glazuur, MI_Laken_Rood, MI_Ei (blaas), MI_Graf (aarde van de plaggen), MI_Graszode, MI_Kalk (witte schijf);
  nieuw: MI_Verf_Zwart (zwarte ring, ogen), MI_Verf_Groen (papegaai).

Gebruik: blender -b --factory-startup -P Tools/Blender/generators/doelen_1535.py
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import market_1535 as mk  # noqa: E402
import organic_1535 as og  # noqa: E402
from scale_refs import reset_scene  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Props/Doelen_1535.blend"
TAU = 2 * math.pi
Asset, balk, stok, blob, xf, bm_box, revolve, rod, tube = (mk.Asset, mk.balk, mk.stok, mk.blob, mk.xf, mk.bm_box,
                                                           mk.revolve, mk.rod, mk.tube)
_KEEP = ("MI_Eiken", "MI_HoutGrijs", "MI_Eikenbalk", "MI_EikenbalkGrijs", "MI_IJzer", "MI_Stro", "MI_Linnen", "MI_Kleed",
         "MI_Wilg", "MI_Glazuur", "MI_Laken_Rood", "MI_Ei")
MAT_DEFS = {nm: mk.MAT_DEFS[nm] for nm in _KEEP}
MAT_DEFS.update({
    "MI_Graf": ((0.30, 0.24, 0.17), (0.40, 0.32, 0.23), (0.85, 0.95), 0.0, 14.0, 0.35),       # = kerkhof_1535 (aarde)
    "MI_Graszode": ((0.25, 0.32, 0.12), (0.33, 0.38, 0.17), (0.8, 0.95), 0.0, 22.0, 0.4),     # slotnaam van de bolwerken
    "MI_Kalk": ((0.80, 0.77, 0.68), (0.74, 0.71, 0.62), (0.7, 0.9), 0.0, 8.0, 0.1),           # slotnaam van de huizen
    "MI_Verf_Zwart": ((0.07, 0.065, 0.06), (0.11, 0.10, 0.09), (0.55, 0.8), 0.0, 8.0, 0.05),  # nieuw
    "MI_Verf_Groen": ((0.20, 0.40, 0.17), (0.27, 0.48, 0.22), (0.45, 0.7), 0.0, 8.0, 0.05),   # nieuw
})


# --- hulpjes -------------------------------------------------------------------------------------
def ttube(pts, radii, sides=6):
    """Buis langs een polylijn met een straal per punt (boogstaven, snavel); dichte uiteinden. Box-UV bij add()."""
    pts = [Vector(p) for p in pts]
    bm = bmesh.new()
    rings, a = [], None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.orthogonal().normalized() if a is None else (a - d * a.dot(d)).normalized()
        b = d.cross(a)
        r = max(radii[i], 0.0008)
        rings.append([bm.verts.new(p + (a * math.cos(t) + b * math.sin(t)) * r) for t in [TAU * k / sides for k in range(sides)]])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new((r0[k], r0[(k + 1) % sides], r1[(k + 1) % sides], r1[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def hull(pts):
    return mk.bm_hull([tuple(p) for p in pts])


def boss(a, C, theta, R, T, face=True, seed=1):
    """Strobaal (gewonden strotouw): schijf met as langs de normaal n = (-cos th, 0, sin th) (kijkt naar -X, th graden
    achterover). Spiraal van strotouw op voor- en achterkant, bindtouwtjes om de rand, optioneel een linnen schijf."""
    rng = random.Random(seed)
    ry = -(math.pi / 2 - theta)                          # lokale +Z -> n
    C = tuple(C)

    def put(bm):
        return xf(bm, C, ry=ry)
    prof = [(R - 0.05, -T / 2), (R - 0.015, -T / 2 + 0.02), (R, -T / 2 + 0.06), (R + 0.004, 0.0), (R, T / 2 - 0.06),
            (R - 0.015, T / 2 - 0.02), (R - 0.05, T / 2)]
    a.add("MI_Stro", put(revolve(prof, seg=40, cap_bottom=True, cap_top=True,
                                 radial=lambda t, k: 0.008 * math.sin(7 * t + k) * (0 < k < 6))), "zacht")
    pitch, rr = 0.062, 0.033
    for side in (1, -1):
        pts, t = [], 0.0
        while True:
            r = 0.035 + pitch * t / TAU
            if r > R - 0.04:
                break
            pts.append(Vector((r * math.cos(side * t), r * math.sin(side * t),
                               side * (T / 2 - 0.012 + 0.004 * noise.noise(Vector((t * 0.7, seed, side)))))))
            t += 0.028 / max(r, 0.05)
        a.add("MI_Stro", put(og.rope(pts, rr, strands=3, twist=45.0, sides=6)), "zacht", uv="keep")
        a.add("MI_Stro", put(blob((0, 0, side * (T / 2 - 0.012)), 0.04, 0.04, 0.025, seg=8, rings=5, amp=0.2, seed=seed)), "zacht")
    for k in range(14):                                   # bindtouwtjes over de rand
        ang = TAU * k / 14 + rng.uniform(-0.08, 0.08)
        c, s = math.cos(ang), math.sin(ang)
        prs = [(R - 0.09, T / 2 + 0.018), (R - 0.02, T / 2 + 0.012), (R + 0.012, T / 2 - 0.04), (R + 0.014, 0.0),
               (R + 0.012, -T / 2 + 0.04), (R - 0.02, -T / 2 - 0.012), (R - 0.09, -T / 2 - 0.018)]
        a.add("MI_Stro", put(og.rope([(r * c, r * s, z) for r, z in prs], 0.009, strands=2, twist=80.0, sides=5)), "zacht",
              uv="keep")
    if face:                                              # geschilderd linnen, randen iets omgeslagen naar het stro
        zf = T / 2 + 0.024
        a.add("MI_Kalk", put(revolve([(0.322, zf - 0.024), (0.315, zf - 0.008), (0.29, zf - 0.001), (0.15, zf),
                                      (0.0005, zf)], seg=40, cap_bottom=False)), "doek", uv="box")
        a.add("MI_Verf_Zwart", put(revolve([(0.225, zf + 0.005), (0.16, zf + 0.005)], seg=40, cap_bottom=False)), "doek")
        a.add("MI_Laken_Rood", put(revolve([(0.07, zf + 0.005), (0.0005, zf + 0.005)], seg=24, cap_bottom=False)), "doek")
        for k in range(4):                                # houten pennen door het linnen
            ang = math.pi / 4 + k * math.pi / 2
            p = (0.295 * math.cos(ang), 0.295 * math.sin(ang), zf)
            a.add("MI_Eiken", put(blob((p[0], p[1], zf + 0.006), 0.012, 0.012, 0.008, seg=6, rings=4)), "zacht")
            a.add("MI_Eiken", put(rod((p[0], p[1], zf), (p[0], p[1], zf - 0.12), 0.005, 5)), "zacht")


# --- doelheuvel ----------------------------------------------------------------------------------
def heuvel():
    a = Asset("SM_Doelen_Heuvel")
    rng = random.Random(1535)
    H, X0, COT, D = 2.5, -2.0, 0.364, 0.34                # hoogte, voorteen, cot(70 gr), plagdiepte (X)
    wave = lambda y: 0.06 * math.sin(1.1 * y + 0.5) + 0.025 * math.sin(2.7 * y + 1.3)

    def smin(p, q, k=0.18):
        h = max(k - abs(p - q), 0.0) / k
        return min(p, q) - h * h * k * 0.25

    def height(x, y):
        hf = (x - (X0 + 0.2 + wave(y))) / COT             # kern 0,2 m achter de buitenkant van de plaggen
        hb = (2.0 - x) * (H / 2.25)                       # rug naar +X
        hs = (3.0 - abs(y)) * 2.2                         # zijkanten
        h = smin(smin(smin(hf, H), hb), hs)
        h += 0.05 * noise.noise(Vector((x * 0.9, y * 0.9, 3.1))) * max(0.0, min(1.0, h / 0.4))
        return max(h, -0.3)
    nx, ny = 48, 66
    x0, x1, y0, y1 = X0 - 0.05, 2.35, -3.2, 3.2
    a.add("MI_Graszode", og.grid_surface(lambda i, j: (x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny,
                                                       height(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny)),
                                         nx, ny, closed_u=False), "zacht", uv="box")
    # plaggen: rijen van ~0,145 m, blokken van 0,38-0,58 m langs Y, om en om verspringend
    TH = 0.145
    k = 0
    while True:
        z = -0.13 + k * TH
        if z > H - 0.08:
            break
        yend = 3.0 - max(z + TH, 0.0) / 2.2 - 0.06 + rng.uniform(-0.04, 0.04)   # einden onder de zijhelling
        y = -yend - (0.0 if k % 2 == 0 else 0.22) + rng.uniform(-0.05, 0.05)
        row_dx = rng.uniform(-0.02, 0.02)
        while y < yend:
            L = rng.uniform(0.38, 0.58)
            ya, yb = max(y, -yend), min(y + L, yend)
            y += L + rng.uniform(0.008, 0.02)
            if yb - ya < 0.12:
                continue
            ym = (ya + yb) / 2
            xo = X0 + COT * z + wave(ym) + row_dx + rng.uniform(-0.025, 0.025)
            t = TH + rng.uniform(-0.012, 0.006)
            lean = rng.uniform(0.015, 0.04)               # licht achterover gestapeld
            jz = [rng.uniform(-0.012, 0.012) for _ in range(4)]
            g = 0.035                                     # grasrand bovenop de plag
            earth = [(xo + dx * (D if dx else 0) + (lean if zz else 0), yy, z + zz * (t - g) + jz[(yy > ym) * 2 + (dx > 0)])
                     for dx in (0, 1) for yy in (ya, yb) for zz in (0, 1)]
            # in het spel (2026-11-20) las een wand van kale aarde als een donkere houtstapel: oude plaggen zijn
            # begroeid -> ruim de helft van de blokken helemaal gras, onderin meer aarde (vertrapt, uitgespoeld)
            a.add("MI_Graszode" if rng.random() < 0.35 + 0.35 * min(1.0, z / H) else "MI_Graf", hull(earth))
            gr = [(xo + lean + dx * D - 0.006 + rng.uniform(-0.004, 0.004) * (1 - dx), yy,
                   z + t - g + jz[(yy > ym) * 2 + (dx > 0)] + zz * g - 0.002)
                  for dx in (0, 1) for yy in (ya + 0.004, yb - 0.004) for zz in (0, 1)]
            a.add("MI_Graszode", hull(gr))
        k += 1
    xt = X0 + COT * H
    a.ucx(hull([(X0, s * 3.0, 0.0) for s in (-1, 1)] + [(xt, s * 1.9, H) for s in (-1, 1)] +
               [(-0.2, s * 1.9, H) for s in (-1, 1)] + [(2.0, s * 3.0, 0.0) for s in (-1, 1)]))
    a.done()


# --- doelen --------------------------------------------------------------------------------------
def schijf():
    a = Asset("SM_Doelen_Schijf")
    th, R, T = math.radians(12), 0.55, 0.34
    C = Vector((0.0, 0.0, 1.15))
    n = Vector((-math.cos(th), 0.0, math.sin(th)))
    u = Vector((math.sin(th), 0.0, math.cos(th)))
    boss(a, C, th, R, T, face=True, seed=3)
    # bok: twee voorpoten vlak achter de baal, evenwijdig aan de baal; achterpoot naar +X
    base = C - n * (T / 2 + 0.045)
    s_bot = (-0.06 - base.z) / u.z
    tops = []
    for y in (-0.36, 0.36):
        p0 = base + u * s_bot + Vector((0, y, 0))
        p1 = base + u * (R + 0.22) + Vector((0, y, 0))
        balk(a, p0, p1, 0.075, 0.065, "MI_HoutGrijs", wob=0.8, up=tuple(n))
        tops.append(p1)
    for s_ in (R + 0.12, -0.25):                          # dwarsregels achter de poten
        q = base + u * s_ - n * 0.06
        balk(a, q + Vector((0, -0.42, 0)), q + Vector((0, 0.42, 0)), 0.06, 0.04, "MI_HoutGrijs", wob=0.6, up=tuple(-n))
    # draagplank onder de baal, in de poten gelaten
    q = C - u * (R + 0.022)
    balk(a, q - n * (T / 2 + 0.07), q + n * (T / 2 + 0.03), 0.62, 0.04, "MI_HoutGrijs", wob=0.4, up=tuple(u))
    for y in (-0.36, 0.36):                               # klossen onder de draagplank
        q2 = base + u * (-R - 0.09) + Vector((0, y, 0))
        balk(a, q2, q2 + n * 0.3 + u * 0.05, 0.06, 0.06, "MI_HoutGrijs", wob=0.4, up=tuple(u))
    apex = base + u * (R + 0.16) - n * 0.07
    foot = Vector((apex.x + 1.0, 0.0, -0.08))
    balk(a, apex, foot, 0.07, 0.065, "MI_HoutGrijs", wob=1.0)
    a.add("MI_IJzer", rod(apex + Vector((0, -0.42, 0)), apex + Vector((0, 0.42, 0)), 0.012, 6), "zacht")   # scharnierpen
    corners = [C + n * sn * T / 2 + u * su * R + Vector((0, sy * R, 0)) for sn in (-1, 1) for su in (-1, 1) for sy in (-1, 1)]
    a.ucx(hull(corners))
    a.ucx(hull([base + u * s_bot + Vector((0, y, 0)) for y in (-0.4, 0.4)] + [p + Vector((0, 0, 0.05)) for p in tops] +
               [foot + Vector((0, 0, 0.08))]))
    a.done()


def blaas():
    a = Asset("SM_Doelen_Blaas")
    rng = random.Random(7)
    th, R, T = math.radians(9), 0.45, 0.3
    for y in (-0.22, 0.22):                               # twee liggers (ronde houtjes langs X)
        stok(a, (-0.05, y, 0.05), (0.62, y + rng.uniform(-0.02, 0.02), 0.06), 0.075, 8, "MI_HoutGrijs")
    zc = 0.12 + R * math.cos(th) + (T / 2) * math.sin(th) - 0.01
    C = Vector((0.3, 0.0, zc))
    boss(a, C, th, R, T, face=False, seed=9)
    n = Vector((-math.cos(th), 0.0, math.sin(th)))
    u = Vector((math.sin(th), 0.0, math.cos(th)))
    for y in (-0.25, 0.25):                               # staken achter de baal
        p = C - n * (T / 2 + 0.05) + Vector((0, y, 0))
        stok(a, (p.x - 0.3 * u.x / u.z, y, -0.3), (p.x + (1.05 - p.z) * u.x / u.z, y, 1.05), 0.035, 8, "MI_HoutGrijs")
    # staak met de blaas voor de baal
    sx = -0.32
    stok(a, (sx, 0.0, -0.3), (sx + 0.01, 0.0, 0.84), 0.022, 7, "MI_HoutGrijs")
    a.add("MI_Ei", blob((sx + 0.005, 0.0, 0.77), 0.1, 0.09, 0.115, seg=14, rings=10, amp=0.08, seed=2.0, top_pull=0.25),
          "zacht")
    pts = [(sx + 0.005 + 0.03 * math.cos(TAU * k / 10), 0.03 * math.sin(TAU * k / 10), 0.875) for k in range(11)]
    a.add("MI_Linnen", og.rope(pts, 0.004, strands=2, twist=200.0, sides=5), "zacht", uv="keep")   # dichtgebonden hals
    a.add("MI_Ei", blob((sx + 0.005, 0.0, 0.895), 0.022, 0.022, 0.025, seg=8, rings=5, amp=0.2, seed=4.0), "zacht")
    a.ucx(hull([C + n * sn * T / 2 + u * su * R + Vector((0, sy * R, 0)) for sn in (-1, 1) for su in (-1, 1) for sy in (-1, 1)]))
    a.ucx_box(sx - 0.1, sx + 0.1, -0.1, 0.1, 0.0, 0.9)
    a.done()


# --- schutterskeet --------------------------------------------------------------------------------
KX, KY = 2.4, 1.9                    # stijlhartlijnen
SLOPE = 0.171                        # dakhelling (dz per m langs +Y)


def roof_line(y):                    # bovenkant van regels/plaat (onderkant sporen) als functie van y
    return 3.0 - SLOPE * (y + KY)


def longbow(a, x, yc, zp, seed):
    """Ongespannen handboog (iep/taxus, 1,8 m) plat op twee pennen op hoogte zp, langs Y."""
    rng = random.Random(seed)
    L = 1.8
    bend = rng.uniform(0.02, 0.035)
    pts, rad = [], []
    for k in range(25):
        f = -1 + 2 * k / 24
        yy = yc + f * L / 2
        rad.append(0.0165 * (1 - 0.55 * abs(f)))
        pts.append((x, yy, zp + 0.012 + 0.009 + bend * (1 - f * f) - bend * (1 - 0.78 ** 2)))
    a.add("MI_Wilg", ttube(pts, rad, sides=7), "zacht")
    for s in (-1, 1):                                     # hoornen tippen
        p = Vector(pts[0 if s < 0 else -1])
        a.add("MI_Kalk", ttube([p, p + Vector((0, s * 0.04, 0.002))], [0.0085, 0.004], sides=6), "zacht")
    zc = pts[12][2]
    a.add("MI_Kleed", ttube([(x, yc - 0.07, zc), (x, yc + 0.07, zc)], [0.0195, 0.0195], sides=7), "zacht")   # greep


def crossbow(a, o, seed):
    """Kruisboog aan zijn stijgbeugel aan een pen (pen langs X door o); lade hangt naar beneden, boog langs Y."""
    rng = random.Random(seed)
    o = Vector(o)
    c = o + Vector((0, 0, -0.074))
    loop = [c + Vector((0, 0.065 * math.cos(t), 0.065 * math.sin(t))) for t in
            [math.radians(-40 + 260 * k / 14) for k in range(15)]]
    a.add("MI_IJzer", tube(loop, 0.006, 6), "zacht")                                   # stijgbeugel
    balk(a, o + Vector((0, 0, -0.1)), o + Vector((0, 0, -0.82)), 0.05, 0.06, "MI_Eiken", wob=0.4, up=(1, 0, 0))   # lade
    zp = o.z - 0.14
    pts, rad = [], []
    for k in range(13):
        f = -1 + 2 * k / 12
        pts.append((o.x, o.y + f * 0.34, zp - 0.075 * f * f))
        rad.append(0.013 * (1 - 0.45 * abs(f)))
    a.add("MI_IJzer", ttube(pts, rad, 6), "zacht")                                     # stalen boog
    a.add("MI_Linnen", rod(pts[0], pts[-1], 0.0025, 4), "zacht")                       # pees
    for dz in (-0.12, -0.16):                                                          # bindsel boog/lade
        a.add("MI_Linnen", hull([(o.x + dx, o.y + dy, o.z + dz + ddz) for dx in (-0.034, 0.034) for dy in (-0.03, 0.03)
                                 for ddz in (-0.012, 0.012)]))
    a.add("MI_IJzer", hull([(o.x + 0.031 + dx, o.y + dy, o.z - 0.44 + dz) for dx in (0, 0.012) for dy in (-0.012, 0.012)
                            for dz in (-0.014, 0.014)]))                                 # noot
    a.add("MI_IJzer", rod((o.x - 0.031, o.y, o.z - 0.5), (o.x - 0.036, o.y, o.z - 0.76 + rng.uniform(-0.01, 0.01)), 0.006, 5),
          "zacht")                                                                     # trekker


def keet():
    a = Asset("SM_Doelen_Keet")
    rng = a.rng
    W, BW = "MI_Eiken", "MI_HoutGrijs"
    # stijlen (0,3 m in de grond)
    for x in (-KX, KX):
        balk(a, (x, -KY, -0.3), (x, -KY, 2.8), 0.17, 0.17, W, wob=0.6, up=(1, 0, 0))
        balk(a, (x, KY, -0.3), (x, KY, 2.17), 0.16, 0.16, W, wob=0.6, up=(1, 0, 0))
        balk(a, (x, 0.0, -0.3), (x, 0.0, roof_line(0.0) - 0.16), 0.14, 0.14, W, wob=0.6, up=(1, 0, 0))
    balk(a, (0.0, KY, -0.3), (0.0, KY, 2.17), 0.16, 0.16, W, wob=0.6, up=(1, 0, 0))
    # bovenregel voor (open kant), achterplaat, zijplaten
    balk(a, (-KX - 0.25, -KY, 2.9), (KX + 0.25, -KY, 2.9), 0.18, 0.2, W, wob=0.5, up=(0, 0, 1))
    balk(a, (-KX - 0.2, KY, 2.26), (KX + 0.2, KY, 2.26), 0.16, 0.18, W, wob=0.5, up=(0, 0, 1))
    for x in (-KX, KX):
        balk(a, (x, -KY - 0.08, roof_line(-KY - 0.08) - 0.08), (x, KY + 0.08, roof_line(KY + 0.08) - 0.08), 0.14, 0.16, W,
             wob=0.5, up=(0, SLOPE, 1))
        balk(a, (x, -KY, 2.25), (x - math.copysign(0.55, x), -KY, 2.82), 0.1, 0.1, W, wob=0.6, up=(0, 1, 0))
    # regels tussen de stijlen (planken worden erop gespijkerd)
    for z in (0.3, 1.25):
        balk(a, (-KX, KY + 0.03, z), (KX, KY + 0.03, z), 0.1, 0.1, W, wob=0.6, up=(0, 1, 0))
    for x in (-KX, KX):
        sx = math.copysign(1, x)
        for z in (0.3, 1.25, 2.1):
            balk(a, (x + sx * 0.03, -KY, z), (x + sx * 0.03, KY, z), 0.1, 0.1, W, wob=0.6, up=(1, 0, 0))
    # planken wanden: achter (+Y) en beide zijden (verticale planken, buitenkant)
    def planks(along_x, fixed, lo, hi, normal, top_fn):
        p = lo
        while p < hi - 0.05:
            w = rng.uniform(0.2, 0.3)
            w = min(w, hi - p)
            c = p + w / 2
            p += w + rng.uniform(0.003, 0.009)
            top = top_fn(c) + rng.uniform(-0.015, 0.01)
            if along_x:
                q0, q1 = (c, fixed, -0.03), (c + rng.uniform(-0.01, 0.01), fixed, top)
            else:
                q0, q1 = (fixed, c, -0.03), (fixed, c + rng.uniform(-0.01, 0.01), top)
            balk(a, q0, q1, w - 0.004, 0.028, BW, wob=0.6, up=normal)
            for zn in ((0.3, 1.25) if along_x else (0.3, 1.25, 2.1)):
                if zn < top - 0.05:
                    nn = Vector(normal)
                    for d in (-w / 4, w / 4):
                        pn = Vector(q0) + nn * 0.015 + (Vector((d, 0, 0)) if along_x else Vector((0, d, 0)))
                        pn.z = zn + rng.uniform(-0.02, 0.02)
                        a.add("MI_IJzer", og.nail(rng, pn, n=tuple(nn)), "zacht", uv="keep")
    planks(True, KY + 0.095, -KX - 0.08, KX + 0.08, (0, 1, 0), lambda c: roof_line(KY + 0.1) + 0.11)
    for x in (-KX, KX):
        sx = math.copysign(1, x)
        planks(False, x + sx * 0.095, -KY - 0.08, KY + 0.08, (sx, 0, 0), lambda c: roof_line(c) + 0.11)
    # sporen (langs Y) en dakplanken met latten over de naden
    rn = Vector((0, SLOPE, 1)).normalized()
    y_lo, y_hi = -KY - 1.0, KY + 0.35
    for k in range(6):
        x = -KX + 2 * KX * k / 5
        balk(a, (x, y_lo, roof_line(y_lo) + 0.065), (x, y_hi, roof_line(y_hi) + 0.065), 0.1, 0.13, W, wob=0.6, up=tuple(rn))
    x = -KX - 0.35
    xe = KX + 0.35
    seams = []
    while x < xe - 0.05:
        w = min(rng.uniform(0.24, 0.32), xe - x)
        c = x + w / 2
        x += w + rng.uniform(0.006, 0.012)
        seams.append(x)
        dz = 0.13 + 0.013
        balk(a, (c, y_lo - 0.05 + rng.uniform(-0.03, 0.03), roof_line(y_lo - 0.05) + dz),
             (c + rng.uniform(-0.01, 0.01), y_hi + 0.03 + rng.uniform(-0.03, 0.03), roof_line(y_hi + 0.03) + dz),
             w - 0.004, 0.025, BW, wob=0.5, up=tuple(rn))
    for sx_ in seams[:-1]:
        dz = 0.13 + 0.026 + 0.011
        balk(a, (sx_, y_lo - 0.03, roof_line(y_lo - 0.03) + dz), (sx_, y_hi + 0.01, roof_line(y_hi + 0.01) + dz),
             0.06, 0.022, BW, wob=0.5, up=tuple(rn))
    # bank langs de achterwand
    yb, hb = KY - 0.3, 0.45
    balk(a, (-2.05, yb, hb - 0.03), (1.55, yb, hb - 0.03), 0.32, 0.055, W, wob=0.4, up=(0, 0, 1))
    for xl in (-1.85, -0.25, 1.35):
        for sy in (-1, 1):
            stok(a, (xl, yb + sy * 0.07, hb - 0.04), (xl + rng.uniform(-0.04, 0.04), yb + sy * 0.15, 0.0), 0.028, 7, W)
    # rek op de linkerwand (-X): drie handbogen op pennen, twee kruisbogen aan de stijgbeugel
    xr = -KX + 0.04
    for y in (-1.6, -0.2):
        balk(a, (xr, y, 0.95), (xr, y, 2.15), 0.06, 0.04, W, wob=0.3, up=(1, 0, 0))
        for zp in (1.3, 1.6, 1.9):
            stok(a, (xr + 0.01, y, zp), (xr + 0.17, y, zp + 0.012), 0.012, 6, W)
    for i, zp in enumerate((1.3, 1.6, 1.9)):
        longbow(a, xr + 0.12, -0.9, zp, seed=20 + i)
    balk(a, (xr, 0.05, 2.05), (xr, 1.7, 2.05), 0.08, 0.035, W, wob=0.3, up=(1, 0, 0))
    for y in (0.45, 1.25):
        stok(a, (xr + 0.01, y, 2.03), (xr + 0.18, y, 2.045), 0.012, 6, W)
        crossbow(a, (xr + 0.12, y, 2.04), seed=int(y * 10))
    # kist rechts (+X) tegen de zijwand
    kx, ky0, ky1 = KX - 0.36, 0.35, 1.35
    balk(a, (kx, ky0, 0.27), (kx, ky1, 0.27), 0.5, 0.36, "MI_Eiken", wob=0.2, up=(0, 0, 1))
    balk(a, (kx, ky0 - 0.015, 0.505), (kx, ky1 + 0.015, 0.505), 0.53, 0.09, "MI_Eiken", wob=0.2, up=(0, 0, 1))
    for y in (ky0 + 0.05, ky1 - 0.05):
        balk(a, (kx - 0.27, y, 0.04), (kx + 0.27, y, 0.04), 0.07, 0.08, "MI_Eiken", wob=0.3, up=(0, 0, 1))
    for y in (ky0 + 0.18, (ky0 + ky1) / 2, ky1 - 0.18):                                   # ijzeren banden
        a.add("MI_IJzer", hull([(kx + dx, y + dy, z) for dx in (-0.27, 0.27) for dy in (-0.022, 0.022) for z in (0.1, 0.556)]))
    a.add("MI_IJzer", hull([(kx - 0.268 - dx, (ky0 + ky1) / 2 + dy, z) for dx in (0, 0.012) for dy in (-0.03, 0.03)
                            for z in (0.33, 0.5)]))                                       # overval
    # collision
    a.ucx_box(-KX - 0.12, KX + 0.12, KY - 0.08, KY + 0.12, 0.0, 2.35)
    for x in (-KX, KX):
        a.ucx_box(x - 0.12, x + 0.12, -KY - 0.09, KY + 0.12, 0.0, 2.3)
    a.ucx_box(-2.05, 1.55, yb - 0.17, yb + 0.17, 0.0, hb)
    a.ucx_box(kx - 0.27, kx + 0.27, ky0, ky1, 0.0, 0.55)
    a.done()


# --- papegaaistang --------------------------------------------------------------------------------
def papegaai(a, c):
    """Houten vogel (~0,55 m), kop naar -X, op een pin; groen geverfd, rode kop, lichte snavel."""
    x, y, z = c
    a.add("MI_Verf_Groen", blob((x + 0.02, y, z), 0.15, 0.085, 0.1, seg=16, rings=10, amp=0.05, seed=1.0), "zacht")
    a.add("MI_Verf_Groen", blob((x - 0.06, y, z + 0.08), 0.07, 0.065, 0.07, seg=12, rings=8, amp=0.04, seed=2.0), "zacht")
    a.add("MI_Laken_Rood", blob((x - 0.14, y, z + 0.13), 0.068, 0.058, 0.064, seg=14, rings=9, amp=0.03, seed=3.0), "zacht")
    a.add("MI_Kalk", ttube([(x - 0.195, y, z + 0.14), (x - 0.235, y, z + 0.125), (x - 0.25, y, z + 0.095),
                            (x - 0.24, y, z + 0.075)], [0.024, 0.016, 0.009, 0.003], sides=8), "zacht")   # haaksnavel
    for s in (-1, 1):
        a.add("MI_Verf_Zwart", blob((x - 0.165, y + s * 0.052, z + 0.15), 0.011, 0.006, 0.011, seg=6, rings=4), "zacht")
        a.add("MI_Verf_Groen", xf(blob((0, 0, 0), 0.15, 0.022, 0.07, seg=12, rings=6, amp=0.05, seed=4.0 + s),
                                  (x + 0.06, y + s * 0.085, z + 0.025), rz=s * 0.12, ry=0.35, rx=-s * 0.25), "zacht")
        a.add("MI_Laken_Rood", xf(blob((0, 0, 0), 0.06, 0.012, 0.03, seg=8, rings=5, seed=6.0 + s),
                                  (x + 0.17, y + s * 0.095, z - 0.01), rz=s * 0.15, ry=0.4), "zacht")      # rode vleugelpunt
    a.add("MI_Verf_Groen", hull([(x + 0.12, y + dy, z + dz) for dy in (-0.035, 0.035) for dz in (-0.02, 0.02)] +
                                [(x + 0.33, y + dy, z - 0.09 + dz) for dy in (-0.06, 0.06) for dz in (-0.008, 0.008)]))  # staart
    a.add("MI_Verf_Zwart", hull([(x - 0.02 + dx, y + dy, z - 0.1) for dx in (-0.03, 0.03) for dy in (-0.03, 0.03)] +
                                [(x - 0.02 + dx, y + dy, z - 0.075) for dx in (-0.02, 0.02) for dy in (-0.02, 0.02)]))   # voet/blok


def wip():
    a = Asset("SM_Doelen_Wip")
    rng = a.rng
    secs = ((-0.3, 6.5, 0.18, 0.15), (6.0, 11.6, 0.146, 0.116), (11.1, 16.0, 0.112, 0.075))
    for z0, z1, r0, r1 in secs:
        a.add(og.BEAM, og.pole(rng, (0, 0, z0), (0, 0, z1), r0, segs=14, taper=1 - r1 / r0, cut=0.0, bow=0.015), uv="keep")
    for zj, rj in ((6.0, 0.15), (11.1, 0.116)):                       # lassen: drie ijzeren banden
        for dz in (0.06, 0.27, 0.48):
            a.add("MI_IJzer", og.hoop(rng, lambda z, r=rj: r + 0.004, zj + dz, 0.05, th=0.006, tilt=0.004, seg=20), "zacht",
                  uv="keep")
    a.add("MI_IJzer", og.hoop(rng, lambda z: 0.178, 0.25, 0.06, th=0.006, tilt=0.004, seg=20), "zacht", uv="keep")
    for k in range(4):                                                # schoren aan de voet
        t = math.radians(45 + 90 * k)
        stok(a, (1.35 * math.cos(t), 1.35 * math.sin(t), -0.25), (0.19 * math.cos(t), 0.19 * math.sin(t), 2.1), 0.07, 9, "MI_Eiken")
    # dwarsarm bovenaan (langs Y) met twee schoortjes
    za = 15.55
    balk(a, (0.0, -0.65, za), (0.0, 0.65, za), 0.08, 0.1, "MI_Eiken", wob=0.4, up=(0, 0, 1))
    for s in (-1, 1):
        balk(a, (0.0, s * 0.06, za - 0.4), (0.0, s * 0.42, za - 0.04), 0.05, 0.05, "MI_Eiken", wob=0.4, up=(1, 0, 0))
        a.add("MI_IJzer", rod((0.0, s * 0.6, za - 0.05), (0.0, s * 0.6, za - 0.16), 0.006, 5), "zacht")   # haakjes
    a.add("MI_IJzer", rod((0, 0, 15.9), (0, 0, 16.2), 0.012, 6), "zacht")                          # pin
    papegaai(a, (0.0, 0.0, 16.3))
    # tuien: drie touwen van een kraag op 12 m naar paaltjes op 5,8 m straal (in de grond)
    zk = 12.0
    a.add("MI_Linnen", og.rope([(0.118 * math.cos(TAU * k / 16), 0.118 * math.sin(TAU * k / 16), zk) for k in range(16)],
                               0.014, strands=3, twist=60.0, sides=6, closed=True), "zacht", uv="keep")
    for k in range(3):
        t = math.radians(30 + 120 * k)
        d = Vector((math.cos(t), math.sin(t), 0))
        foot = d * 5.8
        stok(a, foot + Vector((0, 0, -0.3)) - d * 0.05, foot + Vector((0, 0, 0.45)) + d * 0.07, 0.04, 7, "MI_HoutGrijs")
        p0 = d * 0.13 + Vector((0, 0, zk))
        p1 = foot + d * 0.055 + Vector((0, 0, 0.38))
        pts = [p0.lerp(p1, i / 40) - Vector((0, 0, 0.12 * math.sin(math.pi * i / 40))) for i in range(41)]
        a.add("MI_Linnen", og.rope(pts, 0.011, strands=3, twist=30.0, sides=6), "zacht", uv="keep")
        a.add("MI_Linnen", og.rope([p1 + d * 0.055 * math.cos(TAU * j / 10) + Vector((0, 0, 0.0)) +
                                    d.cross(Vector((0, 0, 1))) * 0.05 * math.sin(TAU * j / 10) for j in range(10)],
                                   0.012, strands=3, twist=60.0, sides=5, closed=True), "zacht", uv="keep")    # slag om paal
    a.ucx_box(-0.2, 0.2, -0.2, 0.2, 0.0, 16.0)
    a.done()


# --- schragen, bank, schutting, pijlen, schietpaal ----------------------------------------------
def kroes(a, c, rz):
    x, y, z = c
    prof = [(0.036, 0.0), (0.043, 0.012), (0.047, 0.06), (0.041, 0.12), (0.038, 0.15), (0.041, 0.162), (0.037, 0.162),
            (0.034, 0.15), (0.037, 0.12), (0.042, 0.06), (0.002, 0.012)]
    a.add("MI_Glazuur", revolve(prof, seg=20, cap_bottom=True, center=(x, y, z)), "zacht", uv="keep")
    d = Vector((math.cos(rz), math.sin(rz), 0))
    pts = [Vector((x, y, z)) + d * (0.04 + 0.045 * math.sin(math.pi * k / 8)) + Vector((0, 0, 0.13 - 0.085 * k / 8))
           for k in range(9)]
    a.add("MI_Glazuur", tube(pts, 0.007, 6), "zacht")


def schragen():
    a = Asset("SM_Doelen_Schragen")
    L, D, H = 2.5, 0.75, 0.78
    mk.tafel(a, L, D, H, "MI_Eiken", seed=35, collide=False)
    # ton bier, liggend langs X, kraan naar -X, op twee klossen
    rng = og.rng_for(a.name, "ton")
    h, re, rm = 0.62, 0.19, 0.23
    rad = lambda z: re + (rm - re) * math.sin(math.pi * z / h)
    x0, zc = 0.48, H + rm + 0.004
    put = lambda bm: xf(bm, (x0, 0.0, zc), ry=math.pi / 2)          # lokale Z -> +X
    a.add(og.BEAM, put(og.staves(rng, rad, h, 20, t=0.018, top_jit=0.002, rows=8)), "plat", uv="keep")
    for z in (0.025, h - 0.025):
        a.add(og.BEAM, put(og.board_disc(rng, rad(z) - 0.016, z, 0.02, n=4)), "hard", uv="keep")
    for z, w in ((0.045, 0.04), (0.14, 0.035), (h - 0.14, 0.035), (h - 0.045, 0.04)):
        a.add("MI_IJzer", put(og.hoop(rng, rad, z, w, th=0.004, tilt=rng.uniform(0.003, 0.008))), "plat", uv="keep")
    a.add("MI_Eiken", put(og.pole(rng, (-rm + 0.012, 0.0, h / 2), (-rm - 0.016, 0.0, h / 2), 0.02, segs=8, taper=0.15)),
          uv="keep")                                                  # spon (wijst omhoog)
    zt = zc - 0.07                                                    # kraan in de onderste helft van de kop
    stok(a, (x0 + 0.03, 0.0, zt), (x0 - 0.12, 0.0, zt), 0.018, 8, "MI_Eiken")
    a.add("MI_Eiken", rod((x0 - 0.1, 0.0, zt - 0.005), (x0 - 0.1, 0.0, zt - 0.05), 0.009, 6), "zacht")
    a.add("MI_Eiken", rod((x0 - 0.1, -0.03, zt + 0.03), (x0 - 0.1, 0.03, zt + 0.03), 0.007, 6), "zacht")    # kraantje
    a.add("MI_Eiken", rod((x0 - 0.1, 0.0, zt + 0.0), (x0 - 0.1, 0.0, zt + 0.03), 0.006, 6), "zacht")
    for y in (-0.17, 0.17):                                           # klossen
        balk(a, (x0 + 0.06, y, H + 0.04), (x0 + h - 0.06, y, H + 0.04), 0.07, 0.08, "MI_HoutGrijs", wob=0.3, up=(0, 0, 1))
    kroes(a, (x0 - 0.13, 0.0, H), math.pi / 2)
    kroes(a, (-0.55, 0.12, H), 2.4)
    a.ucx_box(-L / 2, L / 2, -D / 2, D / 2, 0.0, H)
    a.ucx(hull([(x0 + dx, sy * rm, zc + sz * rm) for dx in (0, h) for sy in (-1, 1) for sz in (-1, 1)]))
    a.done()


def bank():
    a = Asset("SM_Doelen_Bank")
    rng = a.rng
    L, h = 3.0, 0.45
    balk(a, (-L / 2, 0.0, h - 0.03), (L / 2, 0.0, h - 0.03), 0.3, 0.06, "MI_Eiken", wob=0.5, up=(0, 0, 1))
    for xl in (-L / 2 + 0.22, 0.0, L / 2 - 0.22):
        for sy in (-1, 1):
            stok(a, (xl + rng.uniform(-0.02, 0.02), sy * 0.06, h - 0.04),
                 (xl + rng.uniform(-0.06, 0.06) + 0.06 * math.copysign(1, xl) * (xl != 0), sy * 0.16, 0.0), 0.03, 7, "MI_Eiken")
            a.add("MI_Eiken", blob((xl, sy * 0.06, h + 0.0005), 0.028, 0.028, 0.004, seg=8, rings=4), "zacht")   # wigkop
    a.ucx_box(-L / 2, L / 2, -0.17, 0.17, 0.0, h)
    a.done()


def schutting():
    a = Asset("SM_Doelen_Schutting")
    rng = a.rng
    L, H = 4.0, 1.8
    for x in (-L / 2 + 0.06, 0.0, L / 2 - 0.06):
        balk(a, (x, 0.115, -0.35), (x, 0.115, H - 0.12), 0.12, 0.12, "MI_HoutGrijs", wob=0.5, up=(0, 1, 0))
    for z in (0.35, 1.45):
        balk(a, (-L / 2, 0.03, z), (L / 2, 0.03, z + rng.uniform(-0.02, 0.02)), 0.1, 0.055, "MI_HoutGrijs", wob=0.6,
             up=(0, 1, 0))
    x = -L / 2
    while x < L / 2 - 0.05:
        w = min(rng.uniform(0.2, 0.3), L / 2 - x)
        c = x + w / 2
        x += w + rng.uniform(0.004, 0.012)
        top = H + rng.uniform(-0.04, 0.01)
        balk(a, (c, -0.015, 0.02 + rng.uniform(0.0, 0.03)), (c + rng.uniform(-0.012, 0.012), -0.015, top), w - 0.004, 0.026,
             "MI_HoutGrijs", wob=0.7, up=(0, -1, 0))
        for z in (0.35, 1.45):
            for d in (-w / 4, w / 4):
                a.add("MI_IJzer", og.nail(rng, (c + d, -0.03, z + rng.uniform(-0.02, 0.02)), n=(0, -1, 0)), "zacht", uv="keep")
    a.ucx_box(-L / 2, L / 2, -0.03, 0.18, 0.0, H)
    a.done()


def pijl(a, tip, d, L, r, vane, bolt=False, rng=None):
    """Pijl/bout schuin in de grond: tip = punt (onder maaiveld), d = richting van de punt naar de nok."""
    tip, d = Vector(tip), Vector(d).normalized()
    nock = tip + d * L
    a.add("MI_Wilg", rod(tip + d * 0.03, nock, r, 6), "zacht")
    a.add("MI_IJzer", hull([tip] + [tip + d * 0.05 + v * r * 1.6 for v in (d.orthogonal().normalized(),
                                                                         -d.orthogonal().normalized(),
                                                                         d.cross(d.orthogonal()).normalized(),
                                                                         -d.cross(d.orthogonal()).normalized())]))
    a.add("MI_Verf_Zwart" if not bolt else "MI_Eiken", rod(nock - d * 0.012, nock + d * 0.003, r * 1.15, 6), "zacht")
    side = d.orthogonal().normalized()
    nv = 2 if bolt else 3
    rot0 = rng.uniform(0, TAU)
    for k in range(nv):
        ang = rot0 + TAU * k / nv
        s = side * math.cos(ang) + d.cross(side) * math.sin(ang)
        t = s.cross(d).normalized()
        b0 = nock - d * (0.02 + vane)
        b1 = nock - d * 0.02
        pts = [b0 + s * r, b1 + s * r, b1 + s * (r + (0.011 if bolt else 0.014)), b0 + s * (r + 0.004) + d * 0.02]
        a.add("MI_Linnen" if bolt else "MI_Kalk", hull([p + t * e for p in pts for e in (-0.0006, 0.0006)]), "zacht")


def pijlen():
    a = Asset("SM_Doelen_Pijlen")
    rng = random.Random(77)
    # vliegrichting +X en omlaag: de nok wijst naar -X en omhoog
    for (x, y, el, az) in ((0.2, -0.12, 32, 8), (0.05, 0.1, 24, -12), (-0.15, -0.02, 38, 20)):
        d = Vector((-math.cos(math.radians(el)) * math.cos(math.radians(az)),
                    -math.cos(math.radians(el)) * math.sin(math.radians(az)), math.sin(math.radians(el))))
        pijl(a, Vector((x, y, 0)) - d * 0.13, d, 0.76, 0.0045, 0.12, rng=rng)
    for (x, y, el, az) in ((0.3, 0.18, 20, -5), (-0.25, 0.2, 28, 15)):
        d = Vector((-math.cos(math.radians(el)) * math.cos(math.radians(az)),
                    -math.cos(math.radians(el)) * math.sin(math.radians(az)), math.sin(math.radians(el))))
        pijl(a, Vector((x, y, 0)) - d * 0.07, d, 0.34, 0.0065, 0.06, bolt=True, rng=rng)
    a.done()


def schietpaal():
    a = Asset("SM_Doelen_Schietpaal")
    rng = a.rng
    H = 1.2
    balk(a, (0.0, 0.0, -0.3), (0.0, 0.0, H - 0.04), 0.14, 0.14, "MI_HoutGrijs", wob=0.5, up=(1, 0, 0))
    balk(a, (-0.16, 0.0, H - 0.02), (0.22, 0.0, H - 0.02), 0.2, 0.04, "MI_HoutGrijs", wob=0.3, up=(0, 0, 1))   # plankje
    for xs in (0.16, -0.12):                                                                                   # klampjes
        balk(a, (0.0, 0.0, H - 0.3), (xs, 0.0, H - 0.05), 0.05, 0.05, "MI_HoutGrijs", wob=0.4, up=(0, 1, 0))
    for sy in (-1, 1):                                                                                           # vork
        stok(a, (0.15, sy * 0.012, H - 0.005), (0.16, sy * 0.055, H + 0.085), 0.014, 6, "MI_Eiken")
    for p in ((0.12, 0.06), (0.12, -0.06), (-0.11, 0.06), (-0.11, -0.06)):
        a.add("MI_IJzer", og.nail(rng, (p[0], p[1], H + 0.002)), "zacht", uv="keep")
    a.ucx_box(-0.16, 0.22, -0.1, 0.1, 0.0, H)
    a.done()


def build():
    reset_scene()
    for nm, dd in MAT_DEFS.items():
        mk.MATS[nm] = mk.pbr(nm, *dd)
    for fn in (heuvel, schijf, blaas, keet, wip, schragen, bank, schutting, pijlen, schietpaal):
        fn()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    print(f"[EW] doelen -> {OUT} ({len([c for c in bpy.data.collections if c.name.startswith('SM_')])} assets)")


if __name__ == "__main__":
    build()
