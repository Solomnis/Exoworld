"""Genereert Art/Blender/Era1500/Architecture/Hattem_Kasteel.blend: het kasteel Sint-Lucia ("de Dikke Tinne") van
Hattem zoals het er in 1535 gestaan kan hebben. Vervangt de blokkendoos uit setup_hattem_blockout.py (v2 + v3 ineen).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/hattem_castle.py [-- --out pad.blend]

Bronnen (zie docs/research/REFERENTIEBOEK_1500.md §2.1):
- Gebouwd in 1404 door de hertog van Gelre, officieel Sint-Lucia, bijnaam "Dikke Tinne" naar de zeer dikke muren
  (bronnen noemen 6-7 m); rond 1580 deels gesloopt, in 1778 afgebroken. Bij opgravingen zijn de omtrekken van de
  **twee grote torens** gevonden (nu in de bestrating van het Tinneplein).
- Alles daarbuiten is een keuze (❓): vierkante burcht van ~34 x 30 m (voetprint uit blockout.json) met een eigen gracht;
  de twee grote ronde torens (doorsnede 14 m, massief op een paar kamers na: niet betreedbaar) op de hoeken aan de
  veldzijde, twee kleinere hoektorens aan de stadszijde, een poortgebouw in de stadszijde, een weergang achter kantelen
  en een zaalbouw ("Huis des hertogs") met trapgevels tegen de zuidmuur. Baksteen op een tufstenen voet, leien daken,
  zoals de stadsmuur (hattem_walls.py).
v3-afwerking (roadmap "Alle modellen v3"): kantelen van ongelijke hoogte en hier en daar afgebrokkeld, ruwe tufblokken
in de voet, vlekkerige verwering, een vloeiende vervorming over het hele kasteel (niets kaarsrecht), daken iets uit
het lood.

Lokaal: X = naar de stad (poortzijde), Y = links daarvan, Z = omhoog; draaipunt = midden van het binnenplein op
maaiveld. Eén asset: SM_Kasteel_DikkeTinne (materialen MI_Baksteen_Groot, MI_Tufsteen, MI_Zandsteen, MI_Leien,
MI_Eiken, MI_IJzer, MI_GlasInLood), UCX-collision in convexe stukken (plein en poortdoorgang begaanbaar).
Nog niet: brug over de kasteelgracht, valhek, interieur, trap naar de weergang.
"""
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hattem_walls as hw  # noqa: E402
from hattem_walls import BRICK, TUF, STONE, SLATE, OAK, IRON, clamp, smooth  # noqa: E402
from scale_refs import reset_scene, material  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Hattem_Kasteel.blend"
BLOCKOUT = ROOT / "Art/Terrain/Hattem_1535/blockout.json"
NAME = "SM_Kasteel_DikkeTinne"
GLASS = "MI_GlasInLood"

Z_FOOT = -5.0                # tot onder de bodem van de kasteelgracht
Z_BASE = 1.4                 # bovenkant tufstenen voet
Z_WALK = 8.0                 # weergang
Z_PARA = 9.1                 # borstwering
T_WALL = 2.0                 # ringmuur
R_BIG, H_BIG = 7.0, 19.0     # de twee "dikke tinnen"
R_SMALL, H_SMALL = 3.3, 13.0


def merge(p, q, M):
    """Zet deelgeometrie q (in een eigen assenstelsel) met matrix M in p."""
    for mat, bm in q.bms.items():
        bmesh.ops.transform(bm, verts=bm.verts, matrix=M)
        me = bpy.data.meshes.new("tmp")
        bm.to_mesh(me)
        bm.free()
        p.bm(mat).from_mesh(me)
        bpy.data.meshes.remove(me)
    for pts in q.ucx:
        p.ucx.append([tuple(M @ Vector(v)) for v in pts])


def slice_x(q, xs):
    for bm in q.bms.values():
        for x in xs:
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=(x, 0, 0), plane_no=(1, 0, 0))


def merlons(q, xa, xb, y_in, y_out, z0, rng, unit=2.4, mw=1.45, h=1.0):
    """Kantelen met schietsleuf en zandstenen dekplaat langs x (ongelijk hoog, soms een afgebrokkelde helft)."""
    n = max(1, int(round((xb - xa) / unit)))
    step = (xb - xa) / n
    for k in range(n):
        xc = xa + (k + 0.5) * step
        zm = z0 + h + rng.uniform(-0.09, 0.05)
        broken = rng.choice((-1, 1)) if rng.random() < 0.15 else 0
        for side, (a, b) in ((-1, (xc - mw / 2, xc - 0.06)), (1, (xc + 0.06, xc + mw / 2))):
            if side == broken:
                zb = zm - rng.uniform(0.35, 0.65)
                q.hull(BRICK, [(x, y, z0) for x in (a, b) for y in (y_in, y_out)] +
                       [(x, y, zb + rng.uniform(-0.13, 0.13)) for x in (a, (a + b) / 2, b) for y in (y_in, y_out)])
            else:
                q.box(BRICK, a, b, y_in, y_out, z0, zm)
        q.box(BRICK, xc - 0.07, xc + 0.07, y_in, y_out, z0, z0 + 0.25)
        ca, cb = xc - mw / 2 - 0.03, xc + mw / 2 + 0.03
        if broken:
            ca, cb = (xc + 0.03, cb) if broken < 0 else (ca, xc - 0.03)
        else:
            q.box(BRICK, xc - 0.07, xc + 0.07, y_in, y_out, zm - 0.28, zm)
        tilt = rng.uniform(-0.025, 0.025)
        q.hull(STONE, [(x, y, z + (tilt if x == cb else -tilt)) for x in (ca, cb)
                       for y, z in ((y_in - 0.04, zm), (y_in - 0.04, zm + 0.14), (y_out + 0.05, zm), (y_out + 0.05, zm + 0.08))])
        q.collide_box(xc - mw / 2, xc + mw / 2, y_in, y_out, z0, zm + 0.1)


def tuf_blocks(q, n, rng, face):
    """Ruwe, uitstekende tufblokken; face(u, z) -> punt op het voetvlak, face(u, z, d) -> d naar buiten."""
    for _ in range(n):
        u, zc = rng.random(), rng.uniform(-1.0, Z_BASE - 0.25)
        w, h, d = rng.uniform(0.35, 0.75), rng.uniform(0.2, 0.34), rng.uniform(0.03, 0.07)
        pts = []
        for su in (-1, 1):
            for sz in (-1, 1):
                z = zc + sz * h / 2
                pts.append(face(u, z, -0.06, su * w / 2))
                pts.append(face(u, z - sz * rng.uniform(0.02, 0.05), d * rng.uniform(0.7, 1.0), su * (w / 2 - rng.uniform(0.02, 0.06))))
        q.hull(TUF, pts)


def curtain(p, a, b, rng, x0, x1):
    """Ringmuur van a naar b (met de klok mee: buiten = links); lokaal x langs de muur van x0 tot x1, +y = buiten."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    M = Matrix.Translation((a.x, a.y, 0.0)) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z")
    q = hw.Part()
    hi, ho = -T_WALL / 2, T_WALL / 2
    foot = [(hi, Z_FOOT), (ho + 0.75, Z_FOOT), (ho + 0.12, Z_BASE), (hi, Z_BASE)]
    q.prism_yz(TUF, foot, x0, x1)
    q.prism_yz(STONE, [(ho + 0.16, Z_BASE - 0.04), (ho + 0.16, Z_BASE + 0.06), (ho, Z_BASE + 0.26), (ho, Z_BASE - 0.04)], x0, x1)
    q.box(BRICK, x0, x1, hi, ho - 0.55 + 0.01, Z_BASE, Z_WALK)
    q.box(BRICK, x0, x1, ho - 0.55, ho, Z_BASE, Z_PARA)
    q.box(BRICK, x0, x1, hi, hi + 0.3, Z_WALK, Z_WALK + 0.9)                     # lage borstwering aan de pleinzijde
    q.hull(STONE, [(x, y, z) for x in (x0, x1) for y, z in ((ho - 0.59, Z_PARA - 0.02), (ho - 0.59, Z_PARA + 0.08),
                                                             (ho + 0.06, Z_PARA - 0.02), (ho + 0.06, Z_PARA + 0.03))])
    merlons(q, x0, x1, ho - 0.55, ho, Z_PARA, rng)
    L = x1 - x0

    def face(u, z, dd=0.0, du=0.0):
        yf = ho + 0.75 + (0.12 - 0.75) * (z - Z_FOOT) / (Z_BASE - Z_FOOT)
        return (x0 + 0.6 + u * (L - 1.2) + du, yf + dd, z)
    tuf_blocks(q, int(L / 1.3), rng, face)
    for k in range(int(L / 4.5)):                                                # spuwers van de weergang
        xs = x0 + (k + 0.5) * L / max(1, int(L / 4.5))
        q.hull(STONE, [(x, y, z) for x in (xs - 0.11, xs + 0.11) for y, z in
                       ((ho - 0.1, Z_WALK - 0.28), (ho - 0.1, Z_WALK - 0.02), (ho + 0.42, Z_WALK - 0.2), (ho + 0.42, Z_WALK - 0.08))])
    q.ucx.append([(x, y, z) for x in (x0, x1) for y, z in ((hi, Z_FOOT), (ho + 0.75, Z_FOOT), (ho, Z_BASE), (ho, Z_WALK), (hi, Z_WALK))])
    q.collide_box(x0, x1, ho - 0.55, ho, Z_WALK, Z_PARA + 0.08)
    q.collide_box(x0, x1, hi, hi + 0.3, Z_WALK, Z_WALK + 0.9)
    slice_x(q, [x0 + i * L / max(2, int(L / 2.5)) for i in range(1, max(2, int(L / 2.5)))])
    merge(p, q, M)


def slit(q, R, ang_deg, z, h=1.3, w=0.16):
    """Schietsleuf als donkere nis in een zandstenen omlijsting (de toren is massief: geen echte opening)."""
    a = math.radians(ang_deg)
    ax, ay = math.cos(a), math.sin(a)

    def blk(mat, r0, r1, hw_, z0, z1):
        q.hull(mat, [(al * ax - la * ay, al * ay + la * ax, zz) for al in (r0, r1) for la in (-hw_, hw_) for zz in (z0, z1)])
    blk(STONE, R - 0.2, R + 0.035, w / 2 + 0.16, z - 0.14, z + h + 0.14)
    blk(GLASS, R - 0.1, R + 0.05, w / 2, z, z + h)


def round_tower(p, cx, cy, R, top, apex_h, rng, slits, segs=40):
    q = hw.Part()
    Rf = R + 0.85
    hw.revolve(q, TUF, [(0.0, Z_FOOT), (Rf, Z_FOOT), (R + 0.3, -1.0), (R, Z_BASE), (0.0, Z_BASE)], segs)
    zs = [z for z in (4.0, 6.5, 9.0, 11.5, 14.0, 16.5) if z < top - 1.6]
    hw.revolve(q, BRICK, [(0.0, Z_BASE), (R, Z_BASE)] + [(R, z) for z in zs] +
               [(R, top - 1.0), (R + 0.3, top - 0.55), (R + 0.3, top), (0.0, top)], segs)
    hw.revolve(q, STONE, [(R - 0.05, Z_BASE - 0.05), (R + 0.14, Z_BASE - 0.05), (R + 0.14, Z_BASE + 0.05), (R - 0.05, Z_BASE + 0.24)], segs)
    nk = int(2 * math.pi * R / 1.05)                                             # consoles onder de uitkraging
    for k in range(nk):
        th = 2 * math.pi * (k + 0.5) / nk
        ax, ay = math.cos(th), math.sin(th)
        q.hull(BRICK, [(al * ax - la * ay, al * ay + la * ax, z) for al, z in
                       ((R - 0.05, top - 1.55), (R - 0.05, top - 0.95), (R + 0.07, top - 1.4), (R + 0.26, top - 0.95))
                       for la in (-0.14, 0.14)])
    apex = top + apex_h
    Re = R + 0.2
    slope = (apex - (top + 0.42)) / Re
    outer = [(R + 0.75, top - 0.2), (R + 0.5, top + 0.05), (Re, top + 0.42)] + \
            [(Re * f, top + 0.42 + (Re - Re * f) * slope) for f in (0.86, 0.71, 0.55, 0.36, 0.19, 0.05)]
    prof = [(0.0, apex)] + list(reversed(outer)) + [(R + 0.66, top - 0.28), (0.0, top - 0.28)]
    hw.revolve(q, SLATE, prof, segs, slant=lambda r, z: (apex - z) * 1.1)
    q.box(IRON, -0.05, 0.05, -0.05, 0.05, apex - 0.4, apex + 1.5)
    q.hull(IRON, [(x, dy, z) for x in (0.07, 0.7) for dy in (-0.012, 0.012) for z in (apex + 0.95, apex + 1.35)])
    for ang, z in slits:
        slit(q, R, ang, z)

    def face(u, z, dd=0.0, du=0.0):
        rr = (Rf + (R + 0.3 - Rf) * (z - Z_FOOT) / (-1.0 - Z_FOOT) if z < -1.0 else
              R + 0.3 + (R - R - 0.3) * (z + 1.0) / (Z_BASE + 1.0)) + dd
        th = 2 * math.pi * u + du / R
        return (rr * math.cos(th), rr * math.sin(th), z)
    tuf_blocks(q, int(R * 4), rng, face)
    ring = [(math.cos(2 * math.pi * k / 12), math.sin(2 * math.pi * k / 12)) for k in range(12)]
    q.ucx.append([(rr * c, rr * s, z) for c, s in ring for rr, z in ((Rf, Z_FOOT), (R, Z_BASE), (R + 0.2, top))])
    q.ucx.append([(rr * c, rr * s, z) for c, s in ring for rr, z in ((R + 0.7, top - 0.28), (Re, top + 0.42))] + [(0, 0, apex)])
    # dak iets uit het lood (v3)
    la, lr = rng.uniform(0, 6.28), rng.uniform(0.1, 0.25)
    for mat in (SLATE, IRON):
        for v in q.bms[mat].verts:
            t = clamp((v.co.z - top) / apex_h, 0.0, 1.3)
            v.co.x += lr * math.cos(la) * t * t
            v.co.y += lr * math.sin(la) * t * t
    merge(p, q, Matrix.Translation((cx, cy, 0.0)))


def gatehouse(p, a, b, rng, top=13.0):
    """Poortgebouw midden in de muur a-b (zelfde assen als curtain): doorgang langs lokaal y."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    mid = (a + b) / 2
    M = Matrix.Translation((mid.x, mid.y, 0.0)) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z")
    q = hw.Part()
    W, y0, y1, pw, spring, crown = 3.6, -2.6, 3.2, 1.6, 2.7, 4.3
    arch = [(-pw * math.cos(math.pi * i / 12), spring + (crown - spring) * math.sin(math.pi * i / 12)) for i in range(13)]
    pts = [(-W, Z_FOOT), (-pw, Z_FOOT)] + arch + [(pw, Z_FOOT), (W, Z_FOOT), (W, top), (-W, top)]
    q.prism_xz(BRICK, pts, y0, y1)
    for s in (-1, 1):                                                            # tufstenen voet + hoekblokken
        xa, xb = sorted((s * (W + 0.12), s * (pw + 0.0)))
        q.hull(TUF, [(x, y, z) for x in (xa, xb) for y, z in ((y0 - 0.1, Z_FOOT), (y0 - 0.1, Z_BASE), (y1 + 0.7, Z_FOOT), (y1 + 0.1, Z_BASE))])
        for z in (2.4, 4.0, 5.6, 7.2):
            xa, xb = sorted((s * (W + 0.03), s * (W - 0.55)))
            q.box(TUF, xa, xb, y1 - 0.5, y1 + 0.03, z, z + 0.3)
    for i in range(12):                                                          # zandstenen boogrand (veldzijde en plein)
        (xa, za), (xb, zb) = arch[i], arch[i + 1]
        for yy in (y1, y0):
            ya, yb = (yy - 0.05, yy + 0.05)
            q.hull(STONE, [(x * k, y, spring + (z - spring) * k if z > spring else z) for (x, z) in ((xa, za), (xb, zb))
                           for k in (1.0, 1.0 + 0.3 / pw) for y in (ya, yb)])
    q.box(STONE, -pw, pw, y0, y1, -0.7, 0.0)                                     # drempel/vloer van de doorgang
    for s in (-1, 1):                                                            # open eiken poortdeuren tegen de wand
        xa, xb = sorted((s * (pw - 0.03), s * (pw - 0.13)))
        q.box(OAK, xa, xb, -1.7, 0.0, 0.03, 3.5)
        for z in (0.6, 1.8, 3.0):
            q.box(IRON, xa - 0.01, xb + 0.01, -1.65, -0.05, z, z + 0.07)
    q.box(STONE, -W - 0.05, W + 0.05, y1 - 0.02, y1 + 0.06, top - 1.5, top - 1.3)   # waterlijst
    for xs, z in ((-1.9, 6.2), (1.9, 6.2), (0.0, 9.2)):                          # sleuven en een venster boven de poort
        q.box(STONE, xs - 0.26, xs + 0.26, y1 - 0.1, y1 + 0.035, z - 0.14, z + 1.44)
        q.box(GLASS, xs - 0.08, xs + 0.08, y1 - 0.05, y1 + 0.05, z, z + 1.3)
    q.box(STONE, -0.75, 0.75, y0 - 0.035, y0 + 0.1, 6.0, 7.9)                    # venster aan de pleinzijde
    q.box(GLASS, -0.6, 0.6, y0 - 0.05, y0 + 0.05, 6.15, 7.75)
    q.box(STONE, -0.05, 0.05, y0 - 0.06, y0 + 0.05, 6.15, 7.75)
    q.box(STONE, -0.6, 0.6, y0 - 0.06, y0 + 0.05, 7.1, 7.2)
    merlons(q, -W, W, y1 - 0.5, y1, top, rng, unit=2.4)
    ym = (y0 + y1) / 2
    q.hull(SLATE, [(x, y, top + 0.02) for x in (-W - 0.2, W + 0.2) for y in (y0 - 0.25, y1 - 0.6)] +
           [(x, ym - 0.3, top + 4.4) for x in (-1.3, 1.3)])
    q.collide_box(-W, -pw, y0, y1, Z_FOOT, top)
    q.collide_box(pw, W, y0, y1, Z_FOOT, top)
    q.collide_box(-pw, pw, y0, y1, crown, top)
    q.collide_box(-pw, pw, y0, y1, -0.7, 0.0)
    q.ucx.append([(x, y, top) for x in (-W, W) for y in (y0, y1 - 0.6)] + [(x, ym - 0.3, top + 4.4) for x in (-1.3, 1.3)])
    merge(p, q, M)
    return W


def hall(p, x0, x1, y0, y1, rng, eave=9.5, rise=5.6):
    """Zaalbouw ("Huis des hertogs"): twee bouwlagen, leien zadeldak tussen twee trapgevels, vensters naar het plein."""
    q = hw.Part()
    q.box(BRICK, x0, x1, y0, y1, -0.6, eave)
    q.box(TUF, x0 - 0.06, x1 + 0.06, y1 - 0.2, y1 + 0.07, -0.6, 0.55)
    ym, hwd = (y0 + y1) / 2, (y1 - y0) / 2
    # dak: massief prisma, UV langs de helling
    bm = bmesh.new()
    prof = [(y0 - 0.25, eave - 0.2), (y1 + 0.3, eave - 0.25), (ym, eave + rise)]
    va = [bm.verts.new((x0 + 0.4, y, z)) for y, z in prof]
    vb = [bm.verts.new((x1 - 0.4, y, z)) for y, z in prof]
    bm.faces.new(list(reversed(va)))
    bm.faces.new(vb)
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new((va[i], va[j], vb[j], vb[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for loop in f.loops:
            co = loop.vert.co
            loop[uv].uv = (co.x, math.hypot(co.y - ym, (eave + rise) - co.z)) if abs(f.normal.x) < 0.5 else (co.y, co.z)
    q.add(SLATE, bm, uv=False)
    q.box(SLATE, x0 + 0.5, x1 - 0.5, ym - 0.12, ym + 0.12, eave + rise - 0.1, eave + rise + 0.12)     # nokvorst
    steps = 6
    for xa, xb in ((x0, x0 + 0.55), (x1 - 0.55, x1)):                           # trapgevels
        for i in range(steps):
            z0, zn = eave + rise * i / steps, eave + rise * (i + 1) / steps
            half = (hwd + 0.05) * (1 - i / steps)
            q.box(BRICK, xa, xb, ym - half, ym + half, z0 - 0.02, zn + 0.5)
            hn = (hwd + 0.05) * (1 - (i + 1) / steps) if i < steps - 1 else -0.05
            for s in (-1, 1):
                ya, yb = sorted((ym + s * (half + 0.04), ym + s * (hn - 0.04)))
                q.box(STONE, xa - 0.05, xb + 0.05, ya, yb, zn + 0.5, zn + 0.6)
        q.box(STONE, xa - 0.05, xb + 0.05, ym - 0.3, ym + 0.3, eave + rise + 0.5, eave + rise + 0.62)
    n = max(3, int((x1 - x0) / 3.4))
    door_i = rng.randrange(1, n - 1)
    for i in range(n):                                                           # kruisvensters naar het plein
        xc = x0 + (i + 0.5) * (x1 - x0) / n
        for z, hgt in ((1.5, 1.9), (5.7, 2.1)):
            if i == door_i and z < 3:
                q.box(STONE, xc - 0.85, xc + 0.85, y1 - 0.05, y1 + 0.09, -0.1, 2.75)
                q.box(OAK, xc - 0.65, xc + 0.65, y1, y1 + 0.12, 0.0, 2.5)
                for zz in (0.5, 1.9):
                    q.box(IRON, xc - 0.62, xc + 0.3, y1 + 0.11, y1 + 0.135, zz, zz + 0.06)
                q.box(STONE, xc - 1.0, xc + 1.0, y1, y1 + 0.5, -0.4, 0.0)       # stoep
                continue
            q.box(STONE, xc - 0.72, xc + 0.72, y1 - 0.05, y1 + 0.07, z - 0.12, z + hgt + 0.12)
            q.box(GLASS, xc - 0.58, xc + 0.58, y1, y1 + 0.085, z, z + hgt)
            q.box(STONE, xc - 0.05, xc + 0.05, y1, y1 + 0.1, z, z + hgt)
            q.box(STONE, xc - 0.58, xc + 0.58, y1, y1 + 0.1, z + hgt * 0.58, z + hgt * 0.58 + 0.1)
            q.box(STONE, xc - 0.8, xc + 0.8, y1 - 0.02, y1 + 0.13, z - 0.2, z - 0.1)
        for z in (4.6,):                                                         # muurankers
            q.box(IRON, xc + 1.2, xc + 1.26, y1, y1 + 0.03, z - 0.3, z + 0.3)
    for xc in (x0 + (x1 - x0) * 0.3, x0 + (x1 - x0) * 0.72):                     # schoorstenen
        q.box(BRICK, xc - 0.45, xc + 0.45, ym - 1.6, ym - 0.9, eave + 1.5, eave + rise + 1.3)
        q.box(STONE, xc - 0.52, xc + 0.52, ym - 1.67, ym - 0.83, eave + rise + 1.3, eave + rise + 1.42)
    q.collide_box(x0, x1, y0, y1, -0.6, eave)
    q.ucx.append([(x, y, z) for x in (x0, x1) for y, z in ((y0, eave), (y1, eave), (ym, eave + rise + 0.5))])
    slice_x(q, [x0 + i * (x1 - x0) / 8 for i in range(1, 8)])
    merge(p, q, Matrix.Identity(4))


def build(out=OUT):
    reset_scene()
    for name, rgb in {**hw.MAT_RGB, GLASS: (0.05, 0.07, 0.06)}.items():
        hw.MATS[name] = material(name, rgb)
    c = json.loads(BLOCKOUT.read_text(encoding="utf-8"))["castle"]
    HX, HY = c["size"][0] / 2, c["size"][1] / 2
    rng = random.Random(1404)
    coll = hw.new_asset(NAME, Vector((0.0, 0.0, 0.0)))
    p = hw.Part()
    # hoeken met de klok mee (buiten = links van de looprichting): stadszijde = +X
    NE, SE, SW, NW = (HX, HY), (HX, -HY), (-HX, -HY), (-HX, HY)
    curtain(p, SE, SW, rng, R_SMALL - 0.5, 2 * HX - R_BIG + 0.5)                 # zuid
    curtain(p, SW, NW, rng, R_BIG - 0.5, 2 * HY - R_BIG + 0.5)                   # west (veld), tussen de twee tinnen
    curtain(p, NW, NE, rng, R_BIG - 0.5, 2 * HX - R_SMALL + 0.5)                 # noord
    gw = gatehouse(p, NE, SE, rng)
    curtain(p, NE, SE, rng, R_SMALL - 0.5, HY - gw + 0.05)                       # oost (stad), links en rechts van de poort
    curtain(p, NE, SE, rng, HY + gw - 0.05, 2 * HY - R_SMALL + 0.5)
    big_slits = [(a, z) for a in range(0, 360, 45) for z in (3.2, 9.0, 14.2)]
    round_tower(p, SW[0], SW[1], R_BIG, H_BIG, 9.5, rng, big_slits)
    round_tower(p, NW[0], NW[1], R_BIG, H_BIG - 1.2, 8.6, rng, [(a + 20, z) for a, z in big_slits if z < 14])
    small = [(a, z) for a in range(0, 360, 60) for z in (3.4, 9.6)]
    round_tower(p, NE[0], NE[1], R_SMALL, H_SMALL, 5.6, rng, small, segs=28)
    round_tower(p, SE[0], SE[1], R_SMALL, H_SMALL - 0.8, 6.3, rng, small, segs=28)
    hall(p, -HX + 7.6, HX - 5.2, -HY + T_WALL / 2 - 0.05, -HY + 10.2, rng)

    ph = [rng.uniform(0, 6.28) for _ in range(8)]

    def weather(co, n, mat):
        x, y, z = co
        r = 1.0 - smooth(-0.3, 1.5, z)
        g = 0.12 * (1.0 - smooth(-0.2, 3.0, z))
        if mat == TUF:
            g += 0.45 * (1.0 - smooth(-0.5, 1.6, z))
        if mat == SLATE:
            g = 0.14 + 0.2 * (0.5 + 0.5 * math.sin(x * 0.5 + ph[0]) * math.sin(y * 0.5 + ph[1]))
        elif mat in (OAK, IRON, GLASS):
            g, r = 0.05, 0.25
        else:
            if n.z > 0.6 and z > 1.0:
                g = max(g, 0.4)
            g += 0.16 * (0.5 + 0.5 * math.sin(x * 0.45 + y * 0.3 + ph[2]) * math.sin(z * 0.6 + ph[3]))
            g += 0.15 * clamp(-n.y * 0.6 + n.x * -0.4) * (1.0 - smooth(1.0, 8.0, z))     # schaduwkant natter
            r += 0.12 * (0.5 + 0.5 * math.sin(x * 0.3 - y * 0.5 + z * 0.8 + ph[4]))
        return (clamp(r), clamp(g), 0.0, 0.8)

    def warp(co):
        x, y, z = co
        k = smooth(0.3, 3.5, z)
        a = 0.05
        return Vector((x + a * k * math.sin(y * 0.33 + z * 0.3 + ph[5]),
                       y + a * k * math.sin(x * 0.29 + z * 0.33 + ph[6]),
                       z + 0.035 * smooth(5.0, 10.0, z) * math.sin(x * 0.5 + y * 0.4 + ph[7])))

    hw.finish(p, coll, weather, (-0.3, 0.5, 2.6, 4.6, 6.4), deform=warp, mid_cut=False)
    dg = bpy.context.evaluated_depsgraph_get()
    tris = 0
    for ob in coll.objects:
        if ob.type == "MESH" and not ob.name.startswith("UCX_"):
            me = ob.evaluated_get(dg).to_mesh()
            tris += sum(len(pp.vertices) - 2 for pp in me.polygons)
            ob.evaluated_get(dg).to_mesh_clear()
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print(f"[EW] {NAME}: {tris} driehoeken, {sum(1 for ob in coll.objects if ob.name.startswith('UCX_'))} UCX -> {out}")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build(Path(argv[argv.index("--out") + 1]) if "--out" in argv else OUT)
