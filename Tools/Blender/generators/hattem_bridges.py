"""Genereert Art/Blender/Era1500/Architecture/Hattem_Bruggen.blend: bruggen en beschoeiing rond de gracht van Hattem (1535).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/hattem_bridges.py [-- --out pad.blend] [--only SM_x,SM_y]
Eerst:    python Tools/Terrain/build_hattem_bridges.py  (bridges.json: lengte, dekhoogtes, grondprofiel per brug)

Bronnen en keuzes: zie de docstring van Tools/Terrain/build_hattem_bridges.py. Kort:
- houten **jukbrug**: jukken (3 eiken palen + kesp + schoren) om de ~4,5 m, vier langsliggers, dwarse dekplanken,
  leuning met schoren, landhoofden van planken tussen palen (beschoeiing);
- **ophaalbrug** (soort "ophaal"): het eerste vak aan de stadskant is een beweegbaar val (klep) met een **galg** (twee
  staanders + bovenregel) en een **balans** (twee balken met kettingen), dicht/neergelaten (later animeerbaar: SOCKET_Val);
- **sluisbrug** (soort "sluis"): bakstenen dam op een tufstenen voet met een doorvaart van 6 m onder een segmentboog met
  zandstenen boogrand; in de doorvaart een drempel met **schotbalken** (houdt het grachtpeil 1,7 m vast) en een houten
  stortbed naar de Streng (0,5 m); weg met borstweringen erover.
- SM_Beschoeiing_4m: oeverbeschoeiing van 4 m (palen om de meter, planken aan de landkant, gording), draaipunt op het
  waterpeil, lokaal +Y = waterkant.
v3 (2026-11-16, "organischer"): gehakte, licht kromme eiken balken met nerf in de lengte (MI_Eikenbalk, zoals huizen v3),
ronde palen die scheef staan en ongelijk afgezaagd zijn, dekplanken ongelijk breed/dik met kieren, dek zakt tussen de
jukken, spijkers aan de plankeinden, ijzeren beugels, leuningregels per vak, ketting met schakels, rijsporen in de
verwering. Beschoeiing in drie varianten (SM_Beschoeiing_4m, _4m_B met losgeraakte plank, _4m_C met schoorpaal).
Lokaal (bruggen): X = over het water (A = -X = stadskant), Y = dwars, Z = omhoog; draaipunt = midden, z = gemiddelde van de
dekhoogtes aan de uiteinden (sluis: z = dek). Afwerking zoals hattem_walls.py (Bevel + Weighted Normal, 'Verwering', UCX).
"""
import json
import math
import random
import sys
import zlib
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hattem_walls as hw  # noqa: E402
from hattem_walls import Part, finish, new_asset, BRICK, TUF, STONE, OAK, IRON, clamp, smooth  # noqa: E402
from scale_refs import reset_scene, material  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "Art/Terrain/Hattem_1535/bridges.json"
OUT = ROOT / "Art/Blender/Era1500/Architecture/Hattem_Bruggen.blend"

DECK_W = 3.2               # m: breedte tussen de leuningen (een kar kan erover)
BENT_STEP = 4.5            # m tussen de jukken
PILE_R = 0.15

BEAM = "MI_Eikenbalk"      # v3: gehakt eiken met nerf in de lengte (zelfde texture als huizen v3)
BEAM_STRIP = 0.25          # m: breedte van één naadvrije strook in de balktextuur (tegel 2 m, 8 stroken)
BEAM_RGB = (0.36, 0.30, 0.23)


def rng_for(name):
    return random.Random(zlib.crc32(name.encode("utf-8")))


def hewn(p, rng, a, b, w, d, sag=0.0, wob=1.0, up=None, mat=BEAM):
    """Gehakte eiken balk van a naar b (doorsnede w x d): licht krom, iets taps en getordeerd; de einden blijven op hun
    plek. sag = doorzakking in het midden (m, omlaag langs de 'boven'-as). UV: V langs de balk (nerf), U in één strook."""
    a, b = Vector(a), Vector(b)
    ln = (b - a).length
    if ln < 1e-3:
        return
    t = (b - a) / ln
    upv = Vector(up) if up else (Vector((0, 0, 1)) if abs(t.z) < 0.95 else Vector((1, 0, 0)))
    s = t.cross(upv).normalized()
    u = s.cross(t).normalized()
    n = max(2, int(round(ln / 0.4)))
    bow_s = rng.uniform(-1, 1) * min(0.025, 0.008 * ln) * wob
    bow_u = rng.uniform(-1, 1) * min(0.012, 0.004 * ln) * wob - sag
    ph = [rng.uniform(0, 6.28) for _ in range(4)]
    twist = rng.uniform(-1, 1) * 0.04 * wob
    k_w, k_d, taper = rng.uniform(0.95, 1.05), rng.uniform(0.95, 1.05), rng.uniform(-0.05, 0.05) * wob
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.verify()
    rings = []
    for i in range(n + 1):
        f = i / n
        env = math.sin(math.pi * f)
        cs = bow_s * env + 0.004 * wob * math.sin(f * ln * 2.1 + ph[0]) * env
        cu = bow_u * env + 0.003 * wob * math.sin(f * ln * 2.7 + ph[1]) * env
        ww = w * k_w * (1 + taper * (f - 0.5)) * (1 + 0.04 * math.sin(f * ln * 1.7 + ph[2]) * env)
        dd = d * k_d * (1 + 0.035 * math.sin(f * ln * 1.9 + ph[3]) * env)
        ang = twist * (f - 0.5)
        s2 = s * math.cos(ang) + u * math.sin(ang)
        u2 = u * math.cos(ang) - s * math.sin(ang)
        c0 = a + t * (ln * f) + s * cs + u * cu
        rings.append([bm.verts.new(c0 + s2 * (i_ * ww / 2) + u2 * (j_ * dd / 2))
                      for i_, j_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    v0 = rng.uniform(0.0, 2.0)
    for k in range(4):
        width = w if k % 2 == 0 else d
        u0 = rng.randrange(8) * BEAM_STRIP + rng.uniform(0.0, max(0.0, BEAM_STRIP - width))
        for i in range(n):
            q = (rings[i][k], rings[i][(k + 1) % 4], rings[i + 1][(k + 1) % 4], rings[i + 1][k])
            face = bm.faces.new(q)
            for loop, (du, dv) in zip(face.loops, ((0, i), (1, i), (1, i + 1), (0, i + 1))):
                loop[uvl].uv = (u0 + du * min(width, BEAM_STRIP), v0 + dv * ln / n)
    for ring in (rings[0], rings[-1]):
        face = bm.faces.new(ring)
        for loop, (du, dv) in zip(face.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            loop[uvl].uv = (du * min(w, BEAM_STRIP), v0 + dv * d)
    p.add(mat, bm, uv=False)


def pile(p, rng, a, b, r, segs=9):
    """Ronde eiken paal (geschild): straal golft per ring, licht krom, iets dunner naar boven, kop schuin afgezaagd."""
    a, b = Vector(a), Vector(b)
    ln = (b - a).length
    if ln < 0.05:
        return
    t = (b - a) / ln
    s = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.95 else Vector((1, 0, 0))).normalized()
    u = s.cross(t).normalized()
    n = max(2, int(round(ln / 0.35)))
    bow = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * min(0.03, 0.01 * ln)
    ph = [rng.uniform(0, 6.28) for _ in range(2)]
    tx, ty = rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06)       # schuine zaagsnede (m over de diameter)
    bm = bmesh.new()
    rings = []
    for i in range(n + 1):
        f = i / n
        c = a + t * (ln * f) + bow * math.sin(math.pi * f)
        ring = []
        for j in range(segs):
            ang = 2 * math.pi * j / segs
            rr = r * (1 + 0.07 * math.sin(3 * ang + ph[0] + f * 4) + 0.04 * math.sin(5 * ang + ph[1])) * (1 - 0.08 * f)
            off = s * math.cos(ang) * rr + u * math.sin(ang) * rr
            if i == n:
                off += t * (tx * math.cos(ang) + ty * math.sin(ang)) * r / 0.15
            ring.append(bm.verts.new(c + off))
        rings.append(ring)
    for i in range(n):
        for j in range(segs):
            k = (j + 1) % segs
            bm.faces.new((rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    p.add(OAK, bm)


def nail(p, x, y, z, rng):
    """Smeedijzeren spijkerkop (vierkant, ~2,5 cm), iets gedraaid."""
    h = rng.uniform(0.011, 0.015)
    a = rng.uniform(0, 1.5)
    c, sn = math.cos(a) * h, math.sin(a) * h
    p.hull(IRON, [(x + i * c - j * sn, y + i * sn + j * c, z + dz) for i in (-1, 1) for j in (-1, 1) for dz in (-0.01, 0.008)])


def cyl(p, mat, a, b, r, segs=8):
    a, b = Vector(a), Vector(b)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=d.length)
    rot = d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    from mathutils import Matrix
    bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation((a + b) / 2) @ rot)
    p.add(mat, bm)


def bridge_weather(level, age=0.6):
    def fn(co, n, mat):
        x, y, z = co
        # R: vuil + natte zone rond de waterlijn; G: algen/mos net boven het water en op horizontale planken
        dz = z - level
        r = 0.6 * (1.0 - smooth(-0.2, 0.9, dz)) if dz > -0.3 else 0.75
        g = 0.55 * (1.0 - smooth(0.0, 0.7, abs(dz))) + (0.15 if n.z > 0.6 else 0.0)
        if mat in (BRICK, TUF):
            g += 0.2 * (1.0 - smooth(-0.5, 1.5, dz))
        if mat == IRON:
            r, g = 0.3, 0.0
        if mat == BEAM and n.z > 0.6 and dz > 0.6:
            # rijsporen (wielen op ~1,4 m spoorbreedte) en looplijn in het midden: vuil/modder, geen mos; mos langs de randen
            track = max(1.0 - smooth(0.1, 0.32, abs(abs(y) - 0.7)), 0.6 * (1.0 - smooth(0.05, 0.4, abs(y))))
            r = max(r, 0.55 * track + 0.15)
            g = g * (1.0 - track) + 0.25 * smooth(1.1, 1.6, abs(y))
        return (clamp(r), clamp(g), 0.0, age)
    return fn


# --- houten jukbrug (met of zonder ophaalbrug) --------------------------------------------------------
def wooden_bridge(b, offset):
    coll = new_asset(b["asset"], offset)
    p = Part()
    rng = rng_for(b["asset"])
    L = b["length"]
    xa, xb = -L / 2, L / 2
    za, zb = b["z_a"], b["z_b"]
    prof = b["profile"]
    level = b["level"]

    def deck0(x):                      # bovenkant dek zonder doorzakking (collision volgt deze lijn)
        return za + (zb - za) * (x - xa) / (xb - xa) + 0.05

    def bed(x):                        # maaiveld/bodem onder x
        best = min(prof, key=lambda q: abs(q[0] - x))
        return best[1]
    hw_ = DECK_W / 2
    val = b["kind"] == "ophaal"
    val_x0, val_x1 = xa + 1.2, xa + 1.2 + 4.2                 # klep aan de stadskant (tussen landhoofd en eerste juk)
    span = xb - xa - 2.4
    n_b = max(1, int(round(span / BENT_STEP)))
    bents = [xa + 1.2 + span * (k + 1) / (n_b + 1) for k in range(n_b)]
    if val:                                                   # eerste juk draagt de klep en de galg
        rest = xb - 1.2 - val_x1
        n2 = max(0, int(round(rest / BENT_STEP)) - 1)
        bents = [val_x1] + [val_x1 + rest * (k + 1) / (n2 + 1) for k in range(n2)]
    bents = [bx for bx in bents if deck0(bx) - 0.34 - (bed(bx) - 1.2) >= 0.6]
    supports = [xa + 0.6] + bents + [xb - 0.6]
    spans = list(zip(supports, supports[1:]))
    sags = [min(0.04, 0.008 * (s1 - s0)) * rng.uniform(0.6, 1.2) for s0, s1 in spans]

    def sag(x):
        for (s0, s1), sg in zip(spans, sags):
            if s0 <= x <= s1:
                return -sg * math.sin(math.pi * (x - s0) / (s1 - s0))
        return 0.0

    def deck(x):
        return deck0(x) + sag(x)
    # langsliggers (4) per vak, van juk tot juk (oplegging 12 cm over het juk), zakken mee door
    for (s0, s1), sg in zip(spans, sags):
        for y in (-1.45, -0.5, 0.5, 1.45):
            yj = y + rng.uniform(-0.03, 0.03)
            hewn(p, rng, (s0 - 0.12, yj, deck0(s0) - 0.2), (s1 + 0.12, yj, deck0(s1) - 0.2), 0.22, 0.28, sag=sg, wob=0.6)
    # dekplanken: ongelijk breed (20-26 cm), ongelijke kieren en uitstekende einden, spijkers op de buitenste liggers
    x = xa + 0.05
    while x < xb - 0.08:
        x1 = min(x + rng.uniform(0.20, 0.26), xb - 0.05)
        if x1 - x > 0.08:
            xc = (x + x1) / 2
            zc = deck(xc) + rng.uniform(-0.01, 0.01)
            t = rng.uniform(0.06, 0.08)
            y0 = -hw_ - 0.15 - rng.uniform(-0.04, 0.10)
            y1 = hw_ + 0.15 + rng.uniform(-0.04, 0.10)
            tilt = rng.uniform(-0.008, 0.008)
            hewn(p, rng, (xc - tilt, y0, zc - t / 2), (xc + tilt, y1, zc - t / 2), x1 - x, t,
                 sag=rng.uniform(-0.006, 0.01), wob=0.5, up=(0, 0, 1))
            for yy in (-1.45, 1.45):
                for dx in (-0.25, 0.25):
                    nail(p, xc + dx * (x1 - x), yy + rng.uniform(-0.03, 0.03), zc, rng)
        x = x1 + rng.uniform(0.012, 0.035)
    # jukken: drie palen (scheef, ongelijk dik), kesp met ijzeren beugels, kruisschoren
    for bx in bents:
        zt = deck0(bx) - 0.34
        zbed = bed(bx) - 1.2
        for y in (-1.35, 0.0, 1.35):
            foot = Vector((bx + rng.uniform(-0.05, 0.05), y + rng.uniform(-0.06, 0.06), zbed))
            pile(p, rng, foot, (bx + rng.uniform(-0.015, 0.015), y, zt + rng.uniform(0.0, 0.03)), PILE_R * rng.uniform(0.85, 1.12))
            p.ucx.append([(bx + dx, y + dy, z) for dx in (-PILE_R, PILE_R) for dy in (-PILE_R, PILE_R) for z in (zbed, zt)])
        hewn(p, rng, (bx, -1.8 - rng.uniform(0, 0.12), zt + 0.13), (bx, 1.8 + rng.uniform(0, 0.12), zt + 0.13), 0.28, 0.26, wob=0.7)
        for y in (-1.35, 1.35):
            p.box(IRON, bx - 0.16, bx + 0.16, y - 0.035, y + 0.035, zt + 0.255, zt + 0.27)
            for xs in (bx - 0.16, bx + 0.15):
                p.box(IRON, xs, xs + 0.012, y - 0.035, y + 0.035, zt - 0.12, zt + 0.27)
        if zt - max(bed(bx), level - 0.3) > 1.2:
            zl = max(bed(bx), level - 0.2) + 0.2
            for s_ in (-1, 1):
                hewn(p, rng, (bx + 0.17, -1.35 * s_, zl), (bx + 0.17, 0.0, zt - 0.1), 0.12, 0.08, wob=1.2)
    # leuningen: staanders om de ~2,2 m (hangen iets naar buiten), regels per vak, knieschoren naar buiten
    n_p = max(2, int(round((xb - xa) / 2.2)))
    for s_ in (-1, 1):
        y = s_ * (hw_ + 0.1)
        posts = [xa + 0.3 + (xb - xa - 0.6) * k / n_p for k in range(n_p + 1)]
        tops = {}
        for px in posts:
            if val and val_x0 - 0.1 < px < val_x1 + 0.1:
                continue                                    # boven de klep geen staanders (die moet omhoog kunnen)
            ztop = deck(px) + 1.05 + rng.uniform(-0.03, 0.03)
            lx, ly = rng.uniform(-0.05, 0.05), s_ * rng.uniform(0.0, 0.06)
            hewn(p, rng, (px, y, deck(px) - 0.25), (px + lx, y + ly, ztop), 0.14, 0.14, wob=0.8, up=(1, 0, 0))
            hewn(p, rng, (px + lx * 0.3, y + s_ * 0.05, deck(px) + 0.35), (px, y + s_ * 0.45, deck(px) - 0.3), 0.08, 0.08)
            tops[px] = Vector((px + lx, y + ly, ztop))
        segs = [(xa + 0.3, xb - 0.3)] if not val else [(xa + 0.3, val_x0 - 0.1), (val_x1 + 0.1, xb - 0.3)]
        for s0, s1 in segs:
            if s1 - s0 > 0.3:
                ps = [px for px in posts if s0 - 1e-6 <= px <= s1 + 1e-6 and px in tops]
                for pa, pb in zip(ps, ps[1:]):
                    ta, tb = tops[pa], tops[pb]
                    hewn(p, rng, ta + Vector((-0.06, 0, -0.05)), tb + Vector((0.06, 0, -0.05)), 0.12, 0.1, sag=rng.uniform(0.008, 0.025), wob=1.6)
                    hewn(p, rng, (pa, y, deck(pa) + 0.5), (pb, y, deck(pb) + 0.5), 0.07, 0.07, wob=1.3)
                    nail(p, ta.x, ta.y, ta.z, rng)
                p.ucx.append([(xx, y + dy, deck0(xx) + dz) for xx in (s0, s1) for dy in (-0.08, 0.08) for dz in (0.0, 1.1)])
    # landhoofden: palenrij (ongelijk) + kromme planken met kieren tot onder het dek
    for xe, sgn in ((xa + 0.6, 1), (xb - 0.6, -1)):
        zt = deck0(xe) - 0.3
        zlo = min(bed(xe), level) - 0.8
        for y in [-2.0 + 0.5 * k for k in range(9)]:
            pile(p, rng, (xe + rng.uniform(-0.03, 0.03), y, zlo), (xe, y + rng.uniform(-0.02, 0.02), zt + rng.uniform(0.0, 0.1)),
                 0.1 * rng.uniform(0.85, 1.15), 7)
        z = zlo + 0.3
        while z < zt:
            h = min(rng.uniform(0.19, 0.24), zt - z)
            if h > 0.04:
                hewn(p, rng, (xe + sgn * 0.125, -2.05 - rng.uniform(0, 0.08), z + h / 2),
                     (xe + sgn * 0.125, 2.05 + rng.uniform(0, 0.08), z + h / 2), 0.05, h, wob=1.2, up=(0, 0, 1))
            z += h + rng.uniform(0.005, 0.02)
    # ophaalbrug: galg + balans + kettingen aan de klep
    if val:
        gx = val_x1 + 0.3                                 # galg staat op het eerste vaste juk
        zg = deck0(gx)
        for y in (-hw_ - 0.25, hw_ + 0.25):
            hewn(p, rng, (gx, y, zg - 0.5), (gx, y, zg + 5.6), 0.3, 0.3, wob=0.6, up=(1, 0, 0))
            hewn(p, rng, (gx + 1.2, y, zg), (gx, y, zg + 2.2), 0.15, 0.15)             # schoor achter de staander
        hewn(p, rng, (gx, -hw_ - 0.5, zg + 5.76), (gx, hw_ + 0.5, zg + 5.76), 0.34, 0.32, wob=0.5)   # bovenregel (as)
        bal_len = (val_x1 - val_x0) + 0.8
        for y in (-hw_ - 0.05, hw_ + 0.05):
            hewn(p, rng, (gx - bal_len, y, zg + 4.9), (gx + 3.0, y, zg + 6.6), 0.2, 0.22, wob=0.8)
            p.box(OAK, gx + 2.2, gx + 3.1, y - 0.25, y + 0.25, zg + 6.0, zg + 6.6)   # contragewicht (kist)
            for zz in (6.12, 6.48):                                                    # ijzeren banden om de kist
                p.box(IRON, gx + 2.18, gx + 3.12, y - 0.265, y + 0.265, zg + zz, zg + zz + 0.04)
            ca = Vector((val_x0 + 0.2, y, deck0(val_x0) + 0.05))                       # ketting: korte schakels
            cb = Vector((gx - bal_len + 0.1, y, zg + 4.85))
            nl = max(4, int((cb - ca).length / 0.09))
            for i in range(nl):
                cyl(p, IRON, ca + (cb - ca) * (i / nl), ca + (cb - ca) * ((i + 0.85) / nl), 0.016 if i % 2 else 0.02, 5)
        for y in (-hw_, hw_):                              # klep: zware randbalken
            hewn(p, rng, (val_x0, y, deck(val_x0) - 0.12), (val_x1 - 0.05, y, deck(val_x1) - 0.12), 0.18, 0.2, wob=0.5)
        e = bpy.data.objects.new("SOCKET_Val", None)
        e.location = Vector((val_x1, 0.0, deck0(val_x1))) + offset
        e.empty_display_size = 0.5
        coll.objects.link(e)
    # collision: dek als convexe strook per ~5 m (helt mee; 1 cm onder de rechte dekljn, de doorzakking is <= 4 cm)
    n_c = max(1, int(math.ceil((xb - xa) / 5.0)))
    for k in range(n_c):
        x0 = xa + (xb - xa) * k / n_c
        x1 = xa + (xb - xa) * (k + 1) / n_c
        p.ucx.append([(xx, yy, deck0(xx) + dz) for xx in (x0, x1) for yy in (-hw_ - 0.15, hw_ + 0.15) for dz in (-0.35, -0.01)])
    finish(p, coll, bridge_weather(level), (level - 0.3, level, level + 0.4, level + 1.0), offset=offset)
    return coll


# --- sluisbrug -----------------------------------------------------------------------------------------
def sluice_bridge(b, offset):
    coll = new_asset(b["asset"], offset)
    p = Part()
    rng = rng_for(b["asset"])
    half_x = b["length"] / 2                      # langs het dek
    ph = b["pass_half"]                           # doorvaart halve breedte (langs X)
    hl = b["half_len"]                            # landhoofd halve dikte (langs Y = stroom)
    sill = b["sill_z"]
    lu, ld = b["level_up"], b["level_down"]
    z_bot = ld - 2.0                              # fundering onder de Streng-bodem
    za, zb = b.get("z_a", 0.0), b.get("z_b", 0.0)  # dek helt van oever naar oever (draaipunt = midden)

    def deck(x):
        return za + (zb - za) * (x + half_x) / (2 * half_x)
    spring, crown = sill + 0.35, -0.25            # boog: aanzet net boven de drempel, kruin 0,25 m onder het dek
    # landhoofden (dam) aan weerszijden van de doorvaart, licht taps (talud) met tufstenen voet
    for s in (-1, 1):
        x0, x1 = sorted((s * ph, s * (half_x - 3.0)))
        p.hull(BRICK, [(x, y, z) for x in (x0, x1) for y, z in ((-hl - 0.25, z_bot + 1.6), (-hl, deck(x)), (hl, deck(x)),
                                                                (hl + 0.25, z_bot + 1.6))])
        p.hull(TUF, [(x, y, z) for x in (x0, x1) for y, z in ((-hl - 0.45, z_bot), (-hl - 0.25, z_bot + 1.65), (hl + 0.25, z_bot + 1.65),
                                                              (hl + 0.45, z_bot))])
        p.ucx.append([(x, y, z) for x in (x0, x1) for y in (-hl - 0.3, hl + 0.3) for z in (z_bot, deck(x))])
        # sponningen (zandstenen stijlen) voor de schotbalken aan de bovenstroomse kant
        xs = s * ph
        p.box(STONE, xs - 0.25 if s > 0 else xs - 0.05, xs + 0.05 if s > 0 else xs + 0.25, hl - 1.6, hl - 1.0, sill - 0.3, spring + 0.1)
    # boog: prisma met segmentboog-onderkant over de doorvaart, langs Y (stroom)
    span = 2 * ph
    rise = crown - spring
    rc = (span * span / 4 + rise * rise) / (2 * rise)
    arc = [(x, crown - rc + math.sqrt(max(rc * rc - x * x, 0.0))) for x in [-ph + span * k / 16 for k in range(17)]]
    outline = arc + [(ph + 0.01, deck(ph + 0.01)), (-ph - 0.01, deck(-ph - 0.01))]
    p.prism_xz(BRICK, [(x, z) for x, z in outline], -hl, hl)
    # zandstenen boogrand aan beide gevels
    for yf, d in ((-hl, -1), (hl, 1)):
        for (xa_, za_), (xb_, zb_) in zip(arc, arc[1:]):
            pts = []
            for (xx, zz) in ((xa_, za_), (xb_, zb_)):
                nx, nz = xx / rc, (zz - (crown - rc)) / rc
                for t in (0.0, 0.32):
                    for yy in (yf, yf + d * 0.06):
                        pts.append((xx + nx * t, yy, zz + nz * t))
            p.hull(STONE, pts)
        p.box(STONE, -ph - 0.35, -ph, yf - 0.03 if d < 0 else yf, yf if d < 0 else yf + 0.03, spring - 0.25, spring)
        p.box(STONE, ph, ph + 0.35, yf - 0.03 if d < 0 else yf, yf if d < 0 else yf + 0.03, spring - 0.25, spring)
    # dek (klinkers) en borstweringen met zandstenen dekplaat
    dk = 0.04                                         # dek 4 cm boven het landschap (dat ligt hier vlak op 0)
    p.hull(BRICK, [(x, y, deck(x) + dz) for x in (-half_x, half_x) for y in (-hl - 0.05, hl + 0.05) for dz in (-0.12, dk)])
    for s in (-1, 1):
        y0, y1 = sorted((s * (hl - 0.4), s * (hl + 0.05)))
        p.hull(BRICK, [(x, y, deck(x) + dz) for x in (-half_x + 2.0, half_x - 2.0) for y in (y0, y1) for dz in (dk - 0.01, 0.75)])
        xx = -half_x + 1.95
        while xx < half_x - 1.95 - 0.2:
            x2 = min(xx + rng.uniform(0.8, 1.2), half_x - 1.95)
            if half_x - 1.95 - x2 < 0.3:
                x2 = half_x - 1.95
            jz, jy = rng.uniform(-0.012, 0.012), rng.uniform(-0.015, 0.015)
            p.hull(STONE, [(x, y + jy, deck(x) + dz + jz) for x in (xx, x2 - 0.008) for y in (y0 - 0.05, y1 + 0.05)
                           for dz in (0.75, 0.85 + rng.uniform(-0.008, 0.008))])
            xx = x2
        p.ucx.append([(x, y, deck(x) + dz) for x in (-half_x + 2.0, half_x - 2.0) for y in (y0, y1) for dz in (0.0, 0.85)])
        for xe in (-half_x + 2.0, half_x - 2.0):           # stootpalen (zandsteen) aan de uiteinden
            p.hull(STONE, [(xe + dx, (y0 + y1) / 2 + dy, deck(xe) + z) for dx in (-0.22, 0.22) for dy in (-0.22, 0.22)
                           for z in (0.0, 0.9)])
    p.ucx.append([(x, y, z) for x in (-ph, ph) for y in (-hl, hl) for z in (crown - 0.05, deck(x))])
    p.ucx.append([(x, y, deck(x) + dz) for x in (-half_x, half_x) for y in (-hl - 0.05, hl + 0.05) for dz in (-0.12, dk)])
    # sluis: drempel (eiken), schotbalken bovenstrooms (tot boven het grachtpeil), stortbed naar de Streng
    p.box(OAK, -ph, ph, -hl, hl, sill - 0.25, sill)
    zz = sill
    while zz < lu + 0.3:
        p.box(OAK, -ph - 0.1, ph + 0.1, hl - 1.42, hl - 1.18, zz, zz + 0.22)
        zz += 0.23
    p.ucx.append([(x, y, z) for x in (-ph, ph) for y in (hl - 1.45, hl - 1.15) for z in (sill - 0.25, lu + 0.3)])
    for k in range(10):                               # stortbed: planken schuin omlaag van de drempel naar de Streng
        x0 = -ph + 2 * ph * k / 10
        x1 = x0 + 2 * ph / 10 - 0.02
        p.hull(OAK, [(x, y, z) for x in (x0, x1) for y, z in ((-hl + 0.1, sill - 0.05), (-hl + 0.1, sill - 0.15),
                                                               (-hl - 2.2, ld - 0.25), (-hl - 2.2, ld - 0.35))])
    # windas boven de sluis (om de schotbalken te trekken): twee stijlen + rol op de borstwering bovenstrooms
    for x in (-ph + 0.4, ph - 0.4):
        p.box(OAK, x - 0.08, x + 0.08, hl - 0.3, hl - 0.14, 0.75, 1.55)
    cyl(p, OAK, (-ph + 0.4, hl - 0.22, 1.4), (ph - 0.4, hl - 0.22, 1.4), 0.09, 8)
    ph = [rng.uniform(0, 6.28) for _ in range(3)]

    def organic(co):
        x, y, z = co
        w = math.sin(math.pi * min(1.0, max(0.0, (x + half_x) / (2 * half_x)))) ** 2
        dz = -0.025 * w * smooth(0.0, 0.8, z - deck(x)) * (0.6 + 0.4 * math.sin(x * 0.45 + ph[0]))
        dy = 0.022 * w * max(-1.2, min(1.2, y / hl)) * smooth(-2.5, 0.3, z) * math.sin(x * 0.35 + z * 0.6 + ph[1])
        return Vector((x, y + dy, z + dz))
    cuts = [-half_x + 1.0 * k for k in range(1, int(2 * half_x))]
    finish(p, coll, bridge_weather(ld, 0.7), (ld - 0.3, ld, lu, lu + 0.4, -0.5), deform=organic, cuts_x=cuts, offset=offset)
    return coll


# --- beschoeiing -----------------------------------------------------------------------------------------
REVET_VARIANTS = ("SM_Beschoeiing_4m", "SM_Beschoeiing_4m_B", "SM_Beschoeiing_4m_C")


def revetment(offset, name="SM_Beschoeiing_4m"):
    """v3: palen scheef (door de grond naar het water gedrukt) en ongelijk, kromgetrokken planken met kieren; _B heeft een
    losgeraakte plank, _C een nieuwere herstelplank (minder verweerd) en een schoorpaal. Maat en draaipunt gelijk
    (4 m, draaipunt op het peil, lokaal +Y = waterkant)."""
    coll = new_asset(name, offset)
    p = Part()
    rng = rng_for(name)
    L = 4.0
    # 2026-11-14: bovenkant van 0,4 naar 0,8 m boven het peil; de kade erachter (build_hattem_heightmap.py, QUAY_TOP 0,75)
    # ligt nu tot vlak onder de gording, dus de planken houden echt grond tegen
    top = 0.8
    for k in range(5):
        x = -L / 2 + 0.05 + (L - 0.1) * k / 4 + rng.uniform(-0.05, 0.05)
        pile(p, rng, (x + rng.uniform(-0.03, 0.03), 0.0, -1.6), (x, rng.uniform(0.0, 0.07), top + rng.uniform(0.0, 0.09)),
             0.085 * rng.uniform(0.85, 1.15), 8)
    loose = name.endswith("_B")
    z = -1.15
    i = 0
    while z < top - 0.1:
        h = min(rng.uniform(0.18, 0.23), top - 0.08 - z)
        if h > 0.04:
            yb = -0.11 + 0.04 * smooth(-1.2, top, z)                      # planken volgen de scheve palen
            if loose and i == 3:                                         # losgeraakt: één kant uit de rij gezakt
                hewn(p, rng, (-L / 2 + 0.1, yb + 0.06, z + h / 2 - 0.05), (L / 2 - 0.4, yb, z + h / 2), 0.045, h,
                     wob=1.5, up=(0, 0, 1))
            else:
                hewn(p, rng, (-L / 2, yb, z + h / 2), (L / 2, yb, z + h / 2), 0.045, h, wob=1.4, up=(0, 0, 1))
        z += h + rng.uniform(0.004, 0.02)
        i += 1
    hewn(p, rng, (-L / 2, -0.04, top - 0.04), (L / 2, -0.04, top - 0.04), 0.12, 0.08, wob=0.8)   # gording
    for x in (-1.0, 1.0):
        nail(p, x + rng.uniform(-0.1, 0.1), -0.04, top, rng)
    if name.endswith("_C"):                                              # schoorpaal tegen een uitgezakt stuk
        pile(p, rng, (0.4, 0.55, -1.4), (0.3, 0.08, 0.55), 0.07, 7)
    p.ucx.append([(x, y, z) for x in (-L / 2, L / 2) for y in (-0.15, 0.12) for z in (-1.6, top + 0.05)])
    finish(p, coll, bridge_weather(0.0, 0.45 if name.endswith("_C") else 0.6), (-0.3, 0.0, 0.3), offset=offset)
    return coll


def build(out=OUT, only=None):
    reset_scene()
    for name, rgb in hw.MAT_RGB.items():
        hw.MATS[name] = material(name, rgb)
    hw.MATS[BEAM] = material(BEAM, BEAM_RGB)
    hw.BEVEL[BEAM] = 0.008
    data = json.loads(DATA.read_text(encoding="utf-8"))
    stats = []
    jobs = [(nm, lambda o, nm=nm: revetment(o, nm)) for nm in REVET_VARIANTS]
    for b in data["bridges"]:
        fn = sluice_bridge if b["kind"] == "sluis" else wooden_bridge
        jobs.append((b["asset"], lambda o, b=b, fn=fn: fn(b, o)))
    for k, (name, fn) in enumerate(jobs):
        if only and name not in only:
            continue
        coll = fn(Vector((0.0, k * 30.0, 0.0)))
        dg = bpy.context.evaluated_depsgraph_get()
        tris = 0
        for ob in coll.objects:
            if ob.type == "MESH" and not ob.name.startswith("UCX_"):
                me = ob.evaluated_get(dg).to_mesh()
                tris += sum(len(pp.vertices) - 2 for pp in me.polygons)
                ob.evaluated_get(dg).to_mesh_clear()
        stats.append(f"{name}: {tris} driehoeken, {sum(1 for o in coll.objects if o.name.startswith('UCX_'))} UCX")
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print("[EW] " + "\n[EW] ".join(stats))
    print(f"[EW] bruggen -> {out}")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build(Path(argv[argv.index("--out") + 1]) if "--out" in argv else OUT,
          set(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else None)
