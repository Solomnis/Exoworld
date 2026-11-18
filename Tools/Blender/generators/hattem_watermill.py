"""Genereert Art/Blender/Era1500/Architecture/Hattem_Watermolen.blend: de watermolen bij Molecaten zoals in 1535 (eigen ontwerp).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/hattem_watermill.py [-- --out pad.blend]

Bron (referentieboek §2, [11]): Molecaten aan de Molecatense beek aan de Veluwerand; de naam ("woning bij een molen")
komt al in 1348 voor; de bestaande molen met **bovenslagrad** is van ~1597. Voor 1535 dus een eigen ontwerp in dezelfde
geest: klein molenhuis van baksteen met een rieten dak, een bovenslagrad aan de zijgevel en een houten goot op palen die
het water vanaf de hoge kant (west, de helling van de Veluwe) boven op het rad stort.
Aannames (❓): maten (9 x 6,5 m, goot 5 m hoog), rad 4,6 m doorsnede, riet met een nok van graszoden, positie van rad
en goot, de schoorsteen, een oude molensteen van blauwe (Rijnlandse) basaltlava tegen de gevel.

v3 (roadmap "Alle modellen v3", stap 5, 2026-11-18), zelfde maten, draaipunt en drie grote UCX-vormen als v1:
- afwerking zoals kerk/muren (hattem_walls.finish): Bevel + Weighted Normal, vertexkleur 'Verwering' (R vuil/vocht,
  G mos/algen, A ouderdom) voor M_EW_Surface; het huis golft een paar cm; de rietnok zakt door;
- rietdak als dik pakket (35 cm) met zachte bulten, afgeronde randen en een nok van graszoden; eiken windveren;
- plint van ruwe veldkeien; deur van losse planken met hengsels, schuine dagkanten, lekdorpels, muurankers;
- rad: velgen uit losse, overlappende velgstukken met bouten, gehakte armen, schoepen + bodemplanken, achtkante as met
  ijzeren banden, lager op een zandstenen blok; nat en groen onderaan, spatzone op de noordgevel;
- goot: losse planken met kieren op gehakte langsliggers en U-klampen, jukken van ronde palen met schoren, schuif met
  heugel, spijkers; hijsbalk met katrol, touw en haak.
Lokaal: X = oost (goot komt van -X, de helling), Y = noord (het rad zit aan +Y), Z = omhoog; draaipunt = midden op maaiveld.
UV's op wereldmaat (1 UV = 1 m); riet: U langs de goot, V de helling af; gehakt hout (MI_Eikenbalk): nerf langs V.
Materiaalslots: MI_Baksteen_Klein, MI_Riet, MI_Graszode, MI_Eiken, MI_Eikenbalk, MI_Zandsteen, MI_Tufsteen, MI_IJzer,
MI_Linnen (touw), MI_GlasInLood. Het beekwater, de molenvijver en de bedding komen bij het roadmappunt "Water".
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hattem_walls as hw  # noqa: E402
import hattem_church as hc  # noqa: E402
from hattem_walls import STONE, TUF, OAK, IRON, clamp, smooth  # noqa: E402
from hattem_church import Group, Openings, bm_hull, cut_object, absorb, wall_frame  # noqa: E402
from organic_1535 import hewn, pole, nail, rope  # noqa: E402
from scale_refs import reset_scene, material, box_uv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Hattem_Watermolen.blend"
NAME = "SM_Watermolen_Molecaten"
BRICK, REED, SOD, BEAM, GLASS, ROPE, MORTAR = ("MI_Baksteen_Klein", "MI_Riet", "MI_Graszode", "MI_Eikenbalk",
                                               "MI_GlasInLood", "MI_Linnen", "MI_Kalk")
L, W, EAVE, RIDGE = 9.0, 6.5, 3.6, 8.2
HW = W / 2
PLINTH = -1.5
R = 2.3                       # straal van het rad
XW = 1.0                      # middelpunt van het rad (x)
ZW = R + 0.15                 # middelpunt (z): onderkant net boven het maaiveld (bedding volgt bij Water)
WB = 0.9                      # breedte van het rad
Y0 = HW + 0.9                 # binnenkant van het rad
YC = Y0 + WB / 2
ZT = ZW + R + 0.25            # bodem van de goot boven het rad
REED_T = 0.35                 # dikte van het rietpakket
OVER, GABLE_OVER = 0.55, 0.4  # overstek van het riet (goot / topgevel)
DOOR_X = -1.5
AGE = 0.8
RNG = random.Random(1535)
EXTRA_UCX = []


def bm_box(x0, x1, y0, y1, z0, z1):
    return hc.bm_box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))


def keep(part, mat, bm):
    """bmesh met eigen UV's (organic_1535) toevoegen."""
    if bm.faces:
        part.add(mat, bm, uv=False)
    else:
        bm.free()


def solid(part, mat, pts):
    """Convexe vorm met kubus-UV's."""
    bm = bm_hull(pts)
    box_uv(bm)
    part.add(mat, bm, uv=False)


def box_pts(x0, x1, y0, y1, z0, z1):
    return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]


# --- huis -------------------------------------------------------------------------------------------
def thatch(g):
    """Rietdak: twee dikke pakketten (randen afgerond door de Bevel), nok van graszoden, eiken windveren."""
    slope = (RIDGE - EAVE) / HW
    ez = EAVE - OVER * slope
    top = RIDGE + REED_T * 0.6
    x0, x1 = -L / 2 - GABLE_OVER, L / 2 + GABLE_OVER
    for side in (-1, 1):
        ve = side * (HW + OVER)
        dv, dz = -ve, top - ez
        ln = math.hypot(dv, dz)
        nv, nz = side * dz / ln, abs(dv) / ln                    # normaal naar buiten/boven
        pts = [(x, v - nv * t, z - nz * t) for x in (x0, x1) for v, z in ((ve, ez), (0.0, top)) for t in (0.0, REED_T)]
        pts += [(x, ve, ez - REED_T * 0.45) for x in (x0, x1)]   # dakvoet bijna verticaal afgesneden, zoals bij riet
        g.add(REED, bm_hull(pts), uv="roof")
    # nok van graszoden: halfrond pakket over de nok, in stukken (zakt mee, niet recht)
    n = 9
    for k in range(n):
        xa = x0 + 0.05 + (x1 - x0 - 0.1) * k / n
        xb = x0 + 0.05 + (x1 - x0 - 0.1) * (k + 1) / n + 0.02
        r = 0.42 + RNG.uniform(-0.04, 0.04)
        pts = [(x, r * 1.25 * math.cos(math.radians(a)), top - 0.28 + r * 0.75 * math.sin(math.radians(a)))
               for x in (xa, xb) for a in range(0, 181, 20)]
        g.add(SOD, bm_hull(pts), uv="roof")
    # windveren: planken langs de schuine rand van het riet op de topgevels
    for xg in (x0 + 0.03, x1 - 0.03):
        for side in (-1, 1):
            a = (xg, side * (HW + OVER - 0.15), ez + 0.08)
            b = (xg, side * 0.05, top - 0.22)
            keep(g.p, BEAM, hewn(RNG, a, b, 0.24, 0.04, up=(1, 0, 0), wob=0.6))


def chimney(g):
    """Bakstenen schoorsteen door het riet, iets uit het lood, met een uitkragende kop en afdekplaat."""
    x0, x1, y0, y1 = -L / 2 + 1.0, -L / 2 + 1.7, -HW + 1.2, -HW + 1.9
    top = RIDGE - 0.2
    lean = 0.05
    g.hull(BRICK, [(x + (lean if z > EAVE + 1 else 0), y, z) for x in (x0, x1) for y in (y0, y1) for z in (EAVE, top - 0.35)])
    g.hull(BRICK, [(x + lean, y, z) for x in (x0 - 0.07, x1 + 0.07) for y in (y0 - 0.07, y1 + 0.07) for z in (top - 0.35, top - 0.12)])
    g.hull(BRICK, [(x + lean, y, z) for x in (x0, x1) for y in (y0, y1) for z in (top - 0.12, top)])
    g.hull(STONE, [(x + lean, y, z) for x in (x0 - 0.05, x1 + 0.05) for y in (y0 - 0.05, y1 + 0.05) for z in (top, top + 0.06)])


def rough_stone(rng, c, sx, sy, sz, n=22):
    """Veldkei: ruwe convexe vorm rond c (halve maten sx/sy/sz), afgeplat aan de achterkant (zit in de muur)."""
    pts = []
    for _ in range(n):
        th, ph = rng.uniform(0, math.tau), math.acos(rng.uniform(-1, 1))
        rr = rng.uniform(0.9, 1.0)
        pts.append((c[0] + sx * rr * math.sin(ph) * math.cos(th), c[1] + sy * rr * math.sin(ph) * math.sin(th),
                    c[2] + sz * rr * math.cos(ph)))
    return bm_hull(pts)


def fieldstone_plinth(g, gaps):
    """Plint van veldkeien in kalkmortel langs de vier gevels (drie rijen, dicht op elkaar); gaps = (zijde, t0, t1)."""
    edges = [("z", (-L / 2, -HW), (L / 2, -HW), (0, -1)), ("o", (L / 2, -HW), (L / 2, HW), (1, 0)),
             ("n", (L / 2, HW), (-L / 2, HW), (0, 1)), ("w", (-L / 2, HW), (-L / 2, -HW), (-1, 0))]
    for side, a, b, n in edges:
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        d = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
        spans = [(-0.06, ln + 0.06)]
        for s, g0, g1 in gaps:
            if s == side:
                spans = [(lo, g0) for lo, hi in spans if lo < g0] + [(g1, hi) for lo, hi in spans if hi > g1]
        for t0, t1 in spans:                             # mortelband achter de keien
            g.hull(MORTAR, [(a[0] + d[0] * t + n[0] * e, a[1] + d[1] * t + n[1] * e, z)
                            for t in (t0, t1) for e in (-0.1, 0.035) for z in (-0.3, 0.6)])
        for row, (zc, hz) in enumerate(((0.0, 0.17), (0.3, 0.15), (0.52, 0.11))):
            t = RNG.uniform(-0.15, 0.0)
            while t < ln + 0.1:
                w = RNG.uniform(0.24, 0.46) * (1.0, 0.9, 0.75)[row]
                tc = t + w / 2
                if any(lo - 0.05 < tc < hi + 0.05 for lo, hi in spans):
                    out = RNG.uniform(0.07, 0.13)
                    cx, cy = a[0] + d[0] * tc + n[0] * (out - 0.12), a[1] + d[1] * tc + n[1] * (out - 0.12)
                    sx = w / 2 * abs(d[0]) + 0.13 * abs(n[0])
                    sy = w / 2 * abs(d[1]) + 0.13 * abs(n[1])
                    g.add(TUF, rough_stone(RNG, (cx, cy, zc + RNG.uniform(-0.03, 0.03)), sx, sy, hz * RNG.uniform(0.85, 1.1)))
                t += w * RNG.uniform(0.82, 0.92)


def wall_anchor(g, x, y, n, z):
    """Smeedijzeren muuranker (staaf met een plaatje) op de gevel."""
    f = wall_frame((x, y), n)
    h = RNG.uniform(0.45, 0.6)
    g.hull(IRON, [f(t, d, zz) for t in (-0.025, 0.025) for d in (0.0, 0.018) for zz in (z - h / 2, z + h / 2)])
    g.hull(IRON, [f(t, d, zz) for t in (-0.06, 0.06) for d in (0.0, 0.03) for zz in (z - 0.05, z + 0.05)])


def millstone(part, c, tilt, r=0.62, th=0.2):
    """Oude molensteen (blauwe basaltlava, MI_Tufsteen), schuin tegen de gevel; gat in het midden."""
    seg = 24
    rot = Matrix.Rotation(tilt, 3, "X")
    for k in range(seg):
        a0, a1 = math.tau * k / seg, math.tau * (k + 1) / seg
        pts = [Vector(c) + rot @ Vector((rr * math.cos(a), y, rr * math.sin(a)))
               for a in (a0, a1) for rr in (0.12, r * (1 + 0.012 * math.sin(3 * a))) for y in (-th / 2, th / 2)]
        solid(part, TUF, pts)


# --- rad ---------------------------------------------------------------------------------------------
def rp(r, a, y):
    """Punt op straal r, hoek a (in het XZ-vlak rond de as) op diepte y."""
    return Vector((XW + r * math.cos(a), y, ZW + r * math.sin(a)))


def wheel(part):
    """Bovenslagrad: twee velgen uit losse, overlappende velgstukken, gehakte armen, schoepen, bodemplanken, as."""
    rng = random.Random(1597)
    ph = rng.uniform(0, math.tau)
    for side, yv in ((0, Y0 + 0.06), (1, Y0 + WB - 0.06)):
        out = 1 if side else -1
        # velg: 8 stukken in twee lagen (verspringend), elk uit 5 rechte koorden
        for layer, dy in ((0, -0.035), (1, 0.035)):
            for k in range(8):
                a0 = ph + math.tau * (k + 0.5 * layer) / 8 + 0.004
                a1 = a0 + math.tau / 8 - 0.008
                r_in, r_out = R - 0.2 + rng.uniform(-0.01, 0.01), R + rng.uniform(-0.01, 0.006)
                for j in range(5):
                    b0, b1 = a0 + (a1 - a0) * j / 5, a0 + (a1 - a0) * (j + 1) / 5
                    solid(part, OAK, [rp(r, b, yv + dy + s * 0.034) for b in (b0, b1) for r in (r_in, r_out) for s in (-1, 1)])
                if (layer == 1) == bool(side):                 # bouten op de buitenste laag (2 x 2 per stuk)
                    for b in (a0 + 0.08, a1 - 0.08):
                        for r in (R - 0.06, R - 0.14):
                            keep(part, IRON, nail(rng, rp(r, b, yv + out * 0.069), n=(0, out, 0), size=0.018))
        # armen: vier balken over de as (= acht armen), om en om voor/achter langs elkaar
        for k in range(4):
            a = ph + math.pi / 8 + math.pi * k / 4
            off = (0.06 if k % 2 else -0.06) * out
            for half in (0, 1):
                aa = a + math.pi * half
                keep(part, BEAM, hewn(rng, rp(0.24, aa, yv + off), rp(R - 0.12, aa, yv + off), 0.14, 0.1, up=(0, 1, 0), wob=0.7))
        # naaf: klampen rond de as
        for k in range(4):
            a = ph + math.pi * k / 2
            keep(part, BEAM, hewn(rng, rp(0.3, a - 0.5, yv), rp(0.3, a + 0.5, yv), 0.12, 0.16, up=(0, 1, 0), wob=0.4))
    # schoepen (stoot- en schoepbord) tussen de velgen, en de bodem (planken op de binnenrand, met kieren)
    n_b = 32
    y0, y1 = Y0 + 0.13, Y0 + WB - 0.13
    for k in range(n_b):
        a = ph + math.tau * k / n_b + rng.uniform(-0.012, 0.012)
        b = a + 0.2
        solid(part, OAK, [rp(r, aa, y) for r in (R - 0.48, R - 0.2) for aa in (a, a + 0.012) for y in (y0, y1)])
        solid(part, OAK, [rp(R - 0.2, a, y) for y in (y0, y1)] + [rp(R - 0.02, b, y) for y in (y0, y1)] +
              [rp(R - 0.21, a + 0.01, y) for y in (y0, y1)] + [rp(R - 0.035, b + 0.008, y) for y in (y0, y1)])
        c0, c1 = a + 0.006, a + math.tau / n_b - 0.006
        solid(part, OAK, [rp(r, c, y) for c in (c0, c1) for r in (R - 0.5, R - 0.47) for y in (y0 - 0.03, y1 + 0.03)])
    # as: achtkant eiken, van in de muur tot voorbij het buitenlager, met ijzeren banden
    ya, yb = HW - 0.5, Y0 + WB + 0.5
    keep(part, BEAM, pole(rng, (XW, ya, ZW), (XW, yb, ZW), 0.22, segs=8, taper=0.02, cut=0.0, bow=0.0))
    for y in (Y0 - 0.1, Y0 + 0.2, Y0 + WB - 0.2, Y0 + WB + 0.1, yb - 0.08, HW + 0.15):
        solid(part, IRON, [Vector((XW + 0.24 * math.cos(math.tau * k / 8 + math.pi / 8), yy,
                                   ZW + 0.24 * math.sin(math.tau * k / 8 + math.pi / 8))) for k in range(8) for yy in (y - 0.03, y + 0.03)])
    # wiggen tussen as en naaf
    for y in (Y0 + 0.06, Y0 + WB - 0.06):
        for k in range(4):
            a = math.tau * k / 4 + math.pi / 4
            keep(part, BEAM, hewn(rng, rp(0.23, a, y - 0.12), rp(0.23, a, y + 0.12), 0.08, 0.05,
                                  up=(math.cos(a), 0, math.sin(a)), wob=0.3))


def bearing(g):
    """Buitenlager: bakstenen muurtje met zandstenen afdekking, pijler en een lagersteen onder de as."""
    yb0, yb1 = Y0 + WB + 0.22, Y0 + WB + 0.62
    g.add(BRICK, bm_box(XW - R - 0.4, XW + R + 0.4, yb0, yb1, PLINTH, 0.42))
    for xa, xb in ((XW - R - 0.45, XW - 0.45), (XW + 0.45, XW + R + 0.45)):
        g.hull(STONE, box_pts(xa, xb, yb0 - 0.04, yb1 + 0.04, 0.42, 0.52 + RNG.uniform(-0.01, 0.01)))
    zs = ZW - 0.62
    g.add(BRICK, bm_box(XW - 0.45, XW + 0.45, yb0, yb1, 0.42, zs))
    g.hull(STONE, box_pts(XW - 0.42, XW + 0.42, yb0 - 0.03, yb1 + 0.03, zs, ZW - 0.235))
    EXTRA_UCX.append(box_pts(XW - R - 0.4, XW + R + 0.4, yb0, yb1, PLINTH, 0.52))
    EXTRA_UCX.append(box_pts(XW - 0.45, XW + 0.45, yb0, yb1, 0.42, ZW - 0.235))


# --- goot --------------------------------------------------------------------------------------------
def flume(part):
    """Houten goot op jukken van de helling (-X) tot boven op het rad (net voorbij de top: bovenslag), met een schuif."""
    rng = random.Random(1348)
    x_start, x_end = -18.0, XW + 0.3
    hw_ = 0.45
    trestles = []
    x = x_start + 0.6
    while x < XW - R - 0.3:
        trestles.append(x + rng.uniform(-0.12, 0.12))
        x += 1.95
    trestles[-1] = XW - R - 0.35
    # langsliggers onder de bodem (stukken over twee jukken)
    for s in (-1, 1):
        pts = [x_start] + trestles[1::2] + [x_end - 0.2]
        for a, b in zip(pts, pts[1:]):
            keep(part, BEAM, hewn(rng, (a - 0.15, YC + s * 0.3, ZT - 0.1), (b + 0.15, YC + s * 0.3, ZT - 0.1), 0.16, 0.18,
                                  sag=0.015 * (b - a) / 4, wob=1.0))

    def planks(z_fn, y_fn, w, d, up, nrm_fn, n_rows):
        for row in range(n_rows):
            x = x_start + (rng.uniform(0.6, 1.5) if row % 2 else 0.0)
            if x > x_start:                                    # verspringende naden: eerste stuk korter
                a = Vector((x_start, y_fn(row), z_fn(row)))
                keep(part, BEAM, hewn(rng, a, a + Vector((x - x_start - 0.004, 0, 0)), w, d, up=up, wob=0.6))
            while x < x_end - 0.05:
                xb = min(x + rng.uniform(2.6, 4.2), x_end)
                a = Vector((x, y_fn(row), z_fn(row)))
                keep(part, BEAM, hewn(rng, a, Vector((xb, a.y, a.z)), w, d, up=up, wob=0.8, sag=0.01 * (xb - x) / 3))
                nrm = Vector(nrm_fn(row))
                for xx in (x + 0.1, xb - 0.1):
                    keep(part, IRON, nail(rng, Vector((xx, a.y, a.z)) + nrm * (d / 2), n=nrm, size=0.01))
                x = xb + 0.004
    # bodem: 3 planken naast elkaar; zijwanden: 2 planken boven elkaar
    planks(lambda r: ZT + 0.04, lambda r: YC + (r - 1) * 0.3, 0.29, 0.06, (0, 0, 1), lambda r: (0, 0, 1), 3)
    for s in (-1, 1):
        planks(lambda r: ZT + 0.2 + r * 0.27, lambda r, s=s: YC + s * (hw_ + 0.03), 0.26, 0.06, (0, 1, 0),
               lambda r, s=s: (0, s, 0), 2)
    # U-klampen om de ~1 m (dwarsklos onder, twee staanders tegen de wanden)
    x = x_start + 0.3
    while x < x_end - 0.2:
        xx = x + rng.uniform(-0.06, 0.06)
        keep(part, BEAM, hewn(rng, (xx, YC - hw_ - 0.14, ZT - 0.04), (xx, YC + hw_ + 0.14, ZT - 0.04), 0.09, 0.08, wob=0.5))
        for s in (-1, 1):
            keep(part, BEAM, hewn(rng, (xx, YC + s * (hw_ + 0.1), ZT - 0.08), (xx, YC + s * (hw_ + 0.1), ZT + 0.62), 0.08, 0.07,
                                  up=(1, 0, 0), wob=0.5))
        x += rng.uniform(0.95, 1.1)
    # tuit boven het rad: plankje dat het water een eindje doorschiet
    keep(part, BEAM, hewn(rng, (x_end - 0.05, YC, ZT + 0.03), (x_end + 0.35, YC, ZT - 0.03), 0.7, 0.04, wob=0.3))
    # jukken: twee ronde palen (licht schuin naar buiten), kapbalk, dwarsregel, om het andere juk een schoor
    for i, x in enumerate(trestles):
        top = ZT - 0.19
        for s in (-1, 1):
            foot = (x + rng.uniform(-0.05, 0.05), YC + s * (hw_ + 0.32), PLINTH)
            head = (x, YC + s * (hw_ + 0.16), top)
            keep(part, BEAM, pole(rng, foot, head, 0.11, segs=9, taper=0.12, cut=0.02, bow=0.03))
            EXTRA_UCX.append(box_pts(x - 0.12, x + 0.12, YC + s * (hw_ + 0.24) - 0.12, YC + s * (hw_ + 0.24) + 0.12, PLINTH, top))
        keep(part, BEAM, hewn(rng, (x, YC - hw_ - 0.4, top + 0.09), (x, YC + hw_ + 0.4, top + 0.09), 0.18, 0.18, wob=0.6))
        keep(part, BEAM, hewn(rng, (x, YC - hw_ - 0.42, top * 0.45), (x, YC + hw_ + 0.42, top * 0.45 + rng.uniform(-0.05, 0.05)),
                              0.1, 0.12, wob=0.8))
        if i % 2 == 0 and i + 1 < len(trestles):
            s = 1 if i % 4 == 0 else -1

            def post_y(z):                                 # buitenkant van de (schuine) paal op hoogte z + halve schoor
                return YC + s * (hw_ + 0.32 - 0.16 * (z - PLINTH) / (top - PLINTH) + 0.1 + 0.04)
            za, zb = 0.4, top - 0.3
            keep(part, BEAM, hewn(rng, (x + 0.1, post_y(za), za), (trestles[i + 1] - 0.1, post_y(zb), zb),
                                  0.12, 0.08, up=(0, 1, 0), wob=0.8))
    # kopschoren onder het vrije eind boven het rad
    xl = trestles[-1]
    for s in (-1, 1):
        keep(part, BEAM, hewn(rng, (xl + 0.05, YC + s * 0.3, ZT - 1.4), (xl + 1.3, YC + s * 0.3, ZT - 0.2), 0.12, 0.1,
                              up=(0, 1, 0), wob=0.5))
    # schuif: twee stijlen over de goot, bovenregel, schuifbord (half opgetrokken), heugel met hefboom
    xs = trestles[-2] + 0.5
    for s in (-1, 1):
        keep(part, BEAM, hewn(rng, (xs, YC + s * (hw_ + 0.12), ZT - 0.1), (xs, YC + s * (hw_ + 0.12), ZT + 1.45), 0.13, 0.13,
                              up=(1, 0, 0), wob=0.5))
    keep(part, BEAM, hewn(rng, (xs, YC - hw_ - 0.3, ZT + 1.5), (xs, YC + hw_ + 0.3, ZT + 1.5), 0.14, 0.14, wob=0.5))
    for k in range(3):
        z = ZT + 0.32 + k * 0.2
        keep(part, BEAM, hewn(rng, (xs + 0.08, YC - hw_ + 0.03, z), (xs + 0.08, YC + hw_ - 0.03, z), 0.05, 0.19,
                              up=(0, 0, 1), wob=0.3))
    keep(part, BEAM, hewn(rng, (xs + 0.08, YC, ZT + 0.3), (xs + 0.08, YC, ZT + 2.05), 0.09, 0.06, up=(1, 0, 0), wob=0.3))
    for k in range(7):                                     # tanden van de heugel
        z = ZT + 1.6 + k * 0.06
        solid(part, IRON, box_pts(xs + 0.12, xs + 0.15, YC - 0.03, YC + 0.03, z, z + 0.03))
    keep(part, BEAM, hewn(rng, (xs + 0.18, YC, ZT + 1.75), (xs + 1.4, YC + 0.1, ZT + 1.55), 0.06, 0.06, wob=0.3))


# --- bouwen ------------------------------------------------------------------------------------------
def build(out=OUT):
    EXTRA_UCX.clear()
    hc.EXTRA_UCX.clear()
    reset_scene()
    rgb = {BRICK: (0.45, 0.2, 0.15), OAK: (0.3, 0.22, 0.15), BEAM: (0.32, 0.24, 0.16), REED: (0.45, 0.4, 0.3),
           SOD: (0.25, 0.32, 0.15), STONE: (0.7, 0.62, 0.45), TUF: (0.36, 0.37, 0.38), IRON: (0.1, 0.1, 0.11),
           GLASS: (0.05, 0.07, 0.06), ROPE: (0.55, 0.48, 0.36), MORTAR: (0.72, 0.7, 0.64)}
    for nm, c in rgb.items():
        hw.MATS[nm] = material(nm, c)
    hw.BEVEL.update({BRICK: 0.02, REED: 0.07, SOD: 0.0, BEAM: 0.0, TUF: 0.03, ROPE: 0.0, MORTAR: 0.01})
    coll = hw.new_asset(NAME, Vector((0.0, 0.0, 0.0)))
    house, reed = hw.Part(), hw.Part()
    g, gr, op = Group(house), Group(reed), Openings()

    # muren (de topgevels gaan mee in de boolean: het zolderluik zit in de oostgevel)
    # schuine bovenkant midden in het rietpakket (anders drukken de bulten van het riet de muur erdoorheen)
    prof = [(-HW, PLINTH), (HW, PLINTH), (HW, EAVE - 0.3), (0.0, RIDGE - 0.45), (-HW, EAVE - 0.3)]
    bm = bmesh.new()
    lo = [bm.verts.new((-L / 2, y, z)) for y, z in prof]
    hi = [bm.verts.new((L / 2, y, z)) for y, z in prof]
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(hi)
    for i in range(len(prof)):
        j = (i + 1) % len(prof)
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    walls = [bm]                                     # één gesloten romp: geen naad tussen muur en topgevel
    thatch(gr)
    chimney(g)
    # deur (zuid, de erfkant), vensters, zolderluiken in de oost- en westgevel
    op.door(g, (DOOR_X, -HW), (0, -1), 1.3, 2.0, kind="rond", depth=0.45)
    op.window(g, (1.6, -HW), (0, -1), 0.8, 1.2, 2.0, kind="rond", depth=0.35, mullion=False, splay=0.06)
    op.window(g, (L / 2, 0.0), (1, 0), 1.0, 1.0, 1.9, kind="rond", depth=0.35, mullion=False, splay=0.06)
    op.window(g, (L / 2, 0.0), (1, 0), 1.1, EAVE + 0.4, EAVE + 1.4, kind="rond", depth=0.3, mullion=False, back=OAK, splay=0.0)
    op.window(g, (-2.6, HW), (0, 1), 0.6, 2.4, 3.0, kind="rond", depth=0.35, mullion=False, splay=0.05)
    op.window(g, (-L / 2, 0.8), (-1, 0), 0.5, EAVE + 0.6, EAVE + 1.2, kind="rond", depth=0.35, mullion=False, back=OAK, splay=0.0)
    # askoker: gat in de noordgevel waar de as naar binnen gaat
    f = wall_frame((XW, HW), (0, 1))
    op._cutter(bm_hull([f(t, d, z) for t in (-0.32, 0.32) for d in (0.3, -0.6) for z in (ZW - 0.32, ZW + 0.32)]), STONE)
    # hijsbalk boven het zolderluik, met katrolblok, touw en haak
    xh = L / 2 + 0.95
    keep(house, BEAM, hewn(RNG, (L / 2 - 0.6, 0.0, EAVE + 1.9), (xh, 0.0, EAVE + 1.85), 0.18, 0.2, wob=0.7))
    solid(house, OAK, box_pts(xh - 0.25, xh - 0.11, -0.07, 0.07, EAVE + 1.5, EAVE + 1.76))
    keep(house, ROPE, rope([(xh - 0.18, 0, EAVE + 1.5), (xh - 0.17, 0.01, EAVE + 0.5), (xh - 0.16, 0.0, 2.45)], 0.014))
    keep(house, IRON, rope([(xh - 0.16, 0, 2.47), (xh - 0.16, 0, 2.3), (xh - 0.1, 0, 2.22), (xh - 0.06, 0, 2.3)], 0.012))
    # muurankers op de lange gevels en de topgevels
    for x in (-3.0, 0.3, 3.2):
        wall_anchor(g, x, -HW, (0, -1), EAVE - 0.35)
        if abs(x - XW) > R + 0.3:
            wall_anchor(g, x, HW, (0, 1), EAVE - 0.35)
    for xg, nx in ((-L / 2, -1), (L / 2, 1)):
        for y in (-1.6, 1.6):
            wall_anchor(g, xg, y, (nx, 0), EAVE + 0.15)
    fieldstone_plinth(g, gaps=[("z", DOOR_X + L / 2 - 0.75, DOOR_X + L / 2 + 0.75)])
    bearing(g)
    millstone(house, (2.85, -HW - 0.22, 0.6), math.radians(-12))
    EXTRA_UCX.append(box_pts(2.2, 3.5, -HW - 0.45, -HW, 0.0, 1.2))
    wheel(house)
    flume(house)

    cut_me = bpy.data.meshes.new("cutters")
    op.cut.to_mesh(cut_me)
    op.cut.free()
    for m in op.cut_mats:
        cut_me.materials.append(hw.MATS[m])
    cutter = bpy.data.objects.new("cutters", cut_me)
    bpy.context.scene.collection.objects.link(cutter)
    for i, bm in enumerate(walls):
        box_uv(bm)
        me = bpy.data.meshes.new(f"{NAME}_Muur{i:02d}")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(hw.MATS[BRICK])
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(ob)
        cut_object(ob, cutter, "EXACT", self_intersect=True)
        absorb(ob, house)
    bpy.data.objects.remove(cutter)

    # collision: zelfde drie grote vormen als v1 + losse stukken (jukken, lager, drempel, molensteen)
    small = hw.Part()
    small.ucx.append(box_pts(-L / 2, L / 2, -HW, HW, PLINTH, EAVE))
    small.ucx.append([(x, y, z) for x in (-L / 2, L / 2) for y, z in ((-HW, EAVE), (HW, EAVE), (0, RIDGE))])
    small.ucx.append(box_pts(XW - R, XW + R, Y0, Y0 + WB + 0.7, 0.0, ZW + R))
    small.ucx += EXTRA_UCX + hc.EXTRA_UCX

    ph = [RNG.uniform(0, 6.28) for _ in range(8)]

    def nz(x, y, z, a, b):
        return 0.5 + 0.5 * math.sin(x * a + y * b + ph[0]) * math.sin(z * (a + b) * 0.8 + y * a * 0.5 + ph[1])

    def splash(x, y, z):
        """Spatzone rond het rad (noordgevel): nat en groen."""
        return smooth(R + 1.6, R - 0.2, math.hypot(x - XW, max(0.0, z - ZW) * 0.6)) * smooth(HW - 0.4, HW + 0.2, y)

    def weather(co, n, mat):
        x, y, z = co
        r = 1.0 - smooth(-0.3, 1.2, z)
        g_ = 0.1 * (1.0 - smooth(-0.2, 2.0, z))
        if mat == REED:
            g_ = 0.15 + 0.3 * nz(x, y, z, 0.6, 0.5) + 0.35 * clamp(n.y * 1.4) + 0.2 * (1.0 - smooth(EAVE - 1.2, EAVE + 1.0, z))
            r = 0.2 * nz(x, y, z, 0.25, 0.35) + 0.25 * (1.0 - smooth(EAVE - 1.0, EAVE + 0.5, z))
        elif mat == SOD:
            g_, r = 0.3 + 0.3 * nz(x, y, z, 1.3, 0.9), 0.1
        elif mat in (OAK, BEAM, IRON, GLASS, ROPE):
            if y > HW + 0.4:                                            # rad en goot
                wetz = 1.0 - smooth(ZW - R, ZW + R, z)
                r = 0.55 + 0.35 * wetz
                g_ = 0.15 + 0.45 * wetz + 0.15 * nz(x, y, z, 1.7, 1.1)
                if abs(z - ZT) < 0.7 and x < XW + 0.6:                   # in en onder de goot: lekwater, algen
                    r, g_ = max(r, 0.7), max(g_, 0.4 + 0.2 * nz(x, y, z, 2.3, 0.7))
            else:
                r, g_ = 0.3 + 0.4 * (1.0 - smooth(0.0, 2.0, z)), 0.06
        else:
            if n.z > 0.5 and z > 0.3:
                g_ = max(g_, 0.3 + 0.2 * nz(x, y, z, 1.1, 0.7))
            if mat == TUF:
                g_ += 0.25 * nz(x, y, z, 2.1, 1.7) + 0.2 * clamp(n.y)
            g_ += 0.12 * nz(x, y, z, 0.45, 0.3) + 0.25 * clamp(n.y) * (1.0 - smooth(0.5, 3.0, z))
            r += 0.1 * nz(x, y, z, 0.3, -0.5)
            s = splash(x, y, z)
            r, g_ = r + 0.5 * s, g_ + 0.45 * s
        return (clamp(r), clamp(g_), 0.0, AGE)

    def house_deform(co):
        x, y, z = co
        if y > HW + 0.45:                                    # rad, lager en goot: niet vervormen (rond blijft rond)
            return Vector(co)
        k = smooth(0.2, 3.0, z)
        a = 0.03
        return Vector((x + a * k * math.sin(y * 0.41 + z * 0.33 + ph[2]),
                       y + a * k * math.sin(x * 0.37 + z * 0.29 + ph[3]),
                       z + 0.02 * smooth(2.5, 6.0, z) * math.sin(x * 0.51 + y * 0.43 + ph[4])))

    x_lo, x_hi = -L / 2 - GABLE_OVER, L / 2 + GABLE_OVER

    def reed_deform(co):
        x, y, z = co
        xn = clamp((x - x_lo) / (x_hi - x_lo))
        sag = 0.09 * math.sin(math.pi * xn) * smooth(EAVE - 1.0, RIDGE, z)          # nok zakt meer dan de goot
        bump = 0.045 * noise.noise(Vector((x * 0.55 + 3.1, y * 0.55, z * 0.55))) + \
            0.02 * noise.noise(Vector((x * 1.7, y * 1.7 + 5.0, z * 1.7)))
        eave_wave = 0.05 * math.sin(x * 1.3 + ph[5]) + 0.03 * math.sin(x * 3.1 + ph[6]) * (1.0 - smooth(EAVE - 0.6, EAVE + 0.3, z))
        p = house_deform(Vector((x, y, z)))
        return Vector((p.x, p.y, p.z - sag + bump + eave_wave))

    # riet: raster van 0,5 m (bulten, doorzakken); muren: 1,1-1,2 m; kleine stukken (hout, ijzer, keien): geen raster
    for bm in reed.bms.values():
        for k in range(1, 18):
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=(0, -HW - OVER + 0.5 * k, 0), plane_no=(0, 1, 0))
    hw.finish(reed, coll, weather, (), deform=reed_deform, cuts_x=tuple(x_lo + 0.5 * k for k in range(1, 20)), mid_cut=False)
    for mat in (OAK, BEAM, IRON, GLASS, TUF, ROPE, MORTAR):
        if mat in house.bms:
            small.bms[mat] = house.bms.pop(mat)
    for bm in house.bms.values():
        for k in range(7):
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=(0, -HW + 0.4 + 1.1 * k, 0), plane_no=(0, 1, 0))
    hw.finish(house, coll, weather, (0.3, 0.9, 1.6, 2.4, 3.2, 4.4, 5.6, 6.8), deform=house_deform,
              cuts_x=tuple(-L / 2 + 1.2 * k for k in range(1, 8)), mid_cut=False)
    hw.finish(small, coll, weather, (), deform=house_deform, mid_cut=False)

    dg = bpy.context.evaluated_depsgraph_get()
    tris = 0
    for ob in coll.objects:
        if ob.type == "MESH" and not ob.name.startswith("UCX_"):
            me = ob.evaluated_get(dg).to_mesh()
            tris += sum(len(pp.vertices) - 2 for pp in me.polygons)
            ob.evaluated_get(dg).to_mesh_clear()
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    n_ucx = sum(1 for ob in coll.objects if ob.name.startswith("UCX_"))
    print(f"[EW] watermolen v3 -> {out} ({tris} driehoeken, {n_ucx} UCX, {len(coll.objects)} objecten)")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build(Path(argv[argv.index("--out") + 1]) if "--out" in argv else OUT)
