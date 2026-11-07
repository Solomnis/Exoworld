"""Genereert Art/Blender/Shared/Vegetation/Veg_Wildflowers.blend: inheemse grassen, kruiden en struikjes rond
Hattem (1535) als losse assets SM_Veg_<Soort>_<nn> (één collectie per variant).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/wildflowers_1535.py
Export:   Tools/Scripts/Export-BlenderAssets.ps1 -Path Art/Blender/Shared/Vegetation/Veg_Wildflowers.blend
          -> Art/Export/Shared/Vegetation/SM_Veg_*.fbx/.json, unreal_path /Game/Exoworld/Shared/Vegetation/SM_Veg_*

Opzet (zoals de takjes in twigs_1535.py): alles echte geometrie (geen alfa-masker, dus goed voor Nanite en zonder
overdraw), laag-poly (< 1500 driehoeken per variant), ware grootte in meters, draaipunt midden onderaan (stengels
steken 1,5 cm in de grond zodat ze op hellingen niet zweven). Geen textures nodig:
  * Vertexkleur 'Col' (sRGB) = basiskleur, met een donkere voet (ingebakken AO) en kleurvariatie per deel.
  * Vertex-alfa = relatieve hoogte (0 voet .. 1 top): windmasker voor het Unreal-materiaal.
  * UV: u dwars / v langs elk deel in meters (texeldichtheid ~2048 px/m) voor een eventuele ruis-/detailtextuur.
Materiaalslots: MI_Veg_Wild_Blad (stengels, bladeren, aren, hout) en MI_Veg_Wild_Bloem (bloemblaadjes, bloemhoofdjes).
In Unreal: twee instanties van een tweezijdig Two-Sided-Foliage-materiaal dat BaseColor uit VertexColor.RGB haalt.

Soorten (kenmerken die het silhouet bepalen; maten uit Heukels' Flora / FLORON-soortbeschrijvingen):
  Raaigras      Engels raaigras: lage pol glanzend groen blad, aren 40-60 cm, aartjes plat tweerijig op de spil
  Kropaar       grove blauwgroene pol, halmen 60-100 cm, eenzijdige pluim met dichte kluwens
  Struisgras    fijne pol, ijle open pluim (roodpaars waas) op 30-60 cm
  Zuring        veldzuring: pijlvormige wortelbladeren, stengel 50-80 cm, roodbruine vertakte bloeiwijze
  Pitrus        dichte pol ronde donkergroene stengels 50-100 cm, bruine bloemkluwen zijdelings op ~2/3
  Riet          riet-pol aan de oever: halmen 1,6-2,4 m, brede overhangende bladeren, paarsbruine pluim
  Boterbloem    scherpe boterbloem: vertakte stengel 30-70 cm, glanzend gele komvormige bloem (5 kroonblaadjes)
  Madeliefje    rozet spatelvormige bladeren plat op de grond, hoofdjes ~2 cm wit (rozerode punten) met geel hart
  RodeKlaver    drietallig blad met lichte V-vlek, roze-paarse bolle hoofdjes 2-3 cm, 20-40 cm
  WitteKlaver   kruipend, blad op lange stelen, witte hoofdjes op 10-15 cm
  Weegbree      smalle weegbree: rozet lancetvormige nervige bladeren, kale stelen met donkere aar en witte meeldradenkrans
  Duizendblad   fijn geveerd blad, vlakke schermen van kleine witte bloempjes, 30-60 cm
  Klaproos      grote rode bloem (4 kroonbladen, zwarte vlek), knikkende knoppen, 30-70 cm (akkerrand)
  Korenbloem    dunne grijsgroene stengels, blauwe hoofdjes met uitstaande trechterbloempjes (akkerrand)
  Struikhei     brede platte heidepol 38-52 cm, donker loof, gedempt mauve en uitgebloeid paarsbruin (herfst)
  Jeneverbes    jonge jeneverbes 0,8-1,4 m, zuilvormig, blauwgrijs-groen naaldenpakket
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scale_refs import reset_scene, material  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Shared/Vegetation/Veg_Wildflowers.blend"
MAT_BLAD, MAT_BLOEM = "MI_Veg_Wild_Blad", "MI_Veg_Wild_Bloem"
BLAD, BLOEM = 0, 1
MAX_TRIS = 1500
SINK = 0.015                     # stengels zoveel in de grond
UP = Vector((0, 0, 1))
DOWN = Vector((0, 0, -1))


# --------------------------------------------------------------------------- hulpjes

def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def jitter(rgb, rng, amt=0.06):
    k = 1 + rng.uniform(-amt, amt)
    return tuple(min(1.0, max(0.0, c * k + rng.uniform(-amt, amt) * 0.3)) for c in rgb)


def smooth(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def rot_z(v, a):
    c, s = math.cos(a), math.sin(a)
    return Vector((v.x * c - v.y * s, v.x * s + v.y * c, v.z))


def direction(azimuth, tilt):
    """Eenheidsvector: tilt = hoek vanaf verticaal (rad), azimuth rond Z."""
    return Vector((math.sin(tilt) * math.cos(azimuth), math.sin(tilt) * math.sin(azimuth), math.cos(tilt)))


def arc(base, d, length, n, droop=0.0, curl=None):
    """Punten van een buigende steel/spriet: begint langs d, zakt met droop * lengte * t^2 (zwaartekracht)."""
    d = d.normalized()
    pts = []
    for i in range(n + 1):
        t = i / n
        p = base + d * length * t + DOWN * droop * length * t * t
        if curl is not None:
            p += curl * length * t * t * t
        pts.append(p)
    return pts


def frame(pts, i):
    a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
    return (b - a).normalized()


def perp(v, ref):
    s = ref - v * ref.dot(v)
    if s.length < 1e-5:
        s = v.orthogonal()
    return s.normalized()


class Plant:
    """Bouwt één asset in een bmesh met UV, vertexkleur en twee materiaalslots."""

    def __init__(self, name, rng):
        self.name = name
        self.rng = rng
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.col = self.bm.loops.layers.color.new("Col")

    # -- vlakken
    def face(self, verts, uvs, cols, mat):
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = mat
        for loop, uv, c in zip(f.loops, uvs, cols):
            loop[self.uv].uv = uv
            loop[self.col] = (*c[:3], 1.0)
        return f

    def _connect(self, rows, mat):
        """rows: lijst van [(vert, uv, kleur), ...]; rijen met gelijke lengte -> quads, rij van 1 -> waaier."""
        for r0, r1 in zip(rows, rows[1:]):
            if len(r0) == len(r1):
                for k in range(len(r0) - 1):
                    q = [r0[k], r0[k + 1], r1[k + 1], r1[k]]
                    self.face([x[0] for x in q], [x[1] for x in q], [x[2] for x in q], mat)
            elif len(r1) == 1:
                for k in range(len(r0) - 1):
                    q = [r0[k], r0[k + 1], r1[0]]
                    self.face([x[0] for x in q], [x[1] for x in q], [x[2] for x in q], mat)
            elif len(r0) == 1:
                for k in range(len(r1) - 1):
                    q = [r0[0], r1[k], r1[k + 1]]
                    self.face([x[0] for x in q], [x[1] for x in q], [x[2] for x in q], mat)

    def ribbon(self, pts, widths, side_ref, colf, mat=BLAD, fold=0.0, normal_ref=None):
        """Strook langs pts (blad, spriet, kroonblad). widths per punt (0 = punt). fold > 0 = V-vorm (middennerf).
        side_ref: richting waarin de breedte ligt (wordt loodrecht op de strook gezet).
        colf(t, lat) -> rgb, met t langs (0..1) en lat dwars (-1..1)."""
        rows = []
        dist = 0.0
        n = len(pts) - 1
        for i, p in enumerate(pts):
            if i:
                dist += (p - pts[i - 1]).length
            tan = frame(pts, i)
            side = perp(tan, side_ref)
            nrm = tan.cross(side)
            if normal_ref is not None and nrm.dot(normal_ref) < 0:
                nrm = -nrm
            w = widths[i]
            t = i / n
            if w <= 1e-5:
                rows.append([(self.bm.verts.new(p), (0.0, dist), colf(t, 0.0))])
                continue
            lats = (-1.0, 0.0, 1.0) if fold else (-1.0, 1.0)
            row = []
            for lat in lats:
                q = p + side * (lat * w / 2) + nrm * (abs(lat) * fold * w)
                row.append((self.bm.verts.new(q), (lat * w / 2, dist), colf(t, lat)))
            rows.append(row)
        self._connect(rows, mat)

    def tube(self, pts, radii, sides, colf, mat=BLAD, cap=False):
        """Taps toelopende buis; radius 0 aan het eind = spitse punt. colf(t) -> rgb."""
        rows = []
        dist = 0.0
        n = len(pts) - 1
        for i, p in enumerate(pts):
            if i:
                dist += (p - pts[i - 1]).length
            tan = frame(pts, i)
            s = perp(tan, Vector((0.31, 0.77, 0.12)))
            u = tan.cross(s)
            r = radii[i]
            c = colf(i / n)
            if r <= 1e-5:
                rows.append([(self.bm.verts.new(p), (0.0, dist), c)])
                continue
            row = []
            for k in range(sides + 1):
                a = 2 * math.pi * (k % sides) / sides
                v = row[0][0] if k == sides else self.bm.verts.new(p + (s * math.cos(a) + u * math.sin(a)) * r)
                row.append((v, (2 * math.pi * r * k / sides, dist), c))
            rows.append(row)
        self._connect(rows, mat)
        if cap and len(rows[-1]) > 1:
            last = rows[-1][:-1]
            self.face([x[0] for x in last], [x[1] for x in last], [x[2] for x in last], mat)

    def blob(self, center, radii, colf, mat=BLAD, seg=6, rings=4, axis=None, jag=0.0):
        """Laag-poly ellipsoïde (bloemhoofdje, knop, kluwen). colf(t) met t = 0 onder .. 1 boven (langs axis)."""
        axis = (axis or UP).normalized()
        side = perp(axis, Vector((1, 0.13, 0.07)))
        up2 = axis.cross(side)
        rx, ry, rz = radii
        rows = []
        for i in range(rings + 1):
            t = i / rings
            phi = math.pi * (1 - t)            # van onder naar boven
            z = math.cos(phi) * rz
            r = math.sin(phi)
            c = colf(t)
            if i in (0, rings):
                rows.append([(self.bm.verts.new(center + axis * z), (0.0, t * rz * 2), c)])
                continue
            row = []
            for k in range(seg + 1):
                a = 2 * math.pi * (k % seg) / seg
                j = 1 + self.rng.uniform(-jag, jag) if jag else 1.0
                v = row[0][0] if k == seg else self.bm.verts.new(
                    center + axis * z + side * (math.cos(a) * r * rx * j) + up2 * (math.sin(a) * r * ry * j))
                row.append((v, (k / seg * 2 * math.pi * max(rx, ry), t * rz * 2), c))
            rows.append(row)
        self._connect(rows, mat)

    def disc(self, center, normal, radius, colf, mat=BLOEM, seg=6, dome=0.0):
        """Plat schijfje/koepeltje (hart van een bloem, bloempje in een scherm)."""
        normal = normal.normalized()
        side = perp(normal, Vector((1, 0.2, 0.1)))
        up2 = normal.cross(side)
        top = (self.bm.verts.new(center + normal * dome), (0.0, 0.0), colf(1.0))
        ring = []
        for k in range(seg + 1):
            a = 2 * math.pi * (k % seg) / seg
            v = ring[0][0] if k == seg else self.bm.verts.new(center + (side * math.cos(a) + up2 * math.sin(a)) * radius)
            ring.append((v, (math.cos(a) * radius, math.sin(a) * radius), colf(0.0)))
        self._connect([ring, [top]], mat)

    # -- afronden
    def finish(self, height=None, ao_h=0.12, ao_min=0.5):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        zs = [v.co.z for v in bm.verts]
        zmin, zmax = min(zs), max(zs)
        h = height or max(zmax, 0.01)
        ao_h = min(ao_h, max(0.03, zmax * 0.3))           # lage planten (klaver, madelief) niet zwart
        for f in bm.faces:
            for loop in f.loops:
                z = loop.vert.co.z
                ao = ao_min + (1 - ao_min) * smooth(-SINK, ao_h, z)
                c = loop[self.col]
                loop[self.col] = (c[0] * ao, c[1] * ao, c[2] * ao, min(1.0, max(0.0, z / h)))
        # draaipunt midden onderaan: x/y gecentreerd op de voet (z = 0 is maaiveld)
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(bpy.data.materials[MAT_BLAD])
        me.materials.append(bpy.data.materials[MAT_BLOEM])
        for p in me.polygons:
            p.use_smooth = True
        if "Col" in me.color_attributes:
            me.color_attributes.active_color = me.color_attributes["Col"]
            me.color_attributes.render_color_index = me.color_attributes.find("Col")
        coll = bpy.data.collections.new(self.name)
        bpy.context.scene.collection.children.link(coll)
        coll.instance_offset = (0, 0, 0)
        coll["ew_nanite"] = 1
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        xs = [v.co for v in me.vertices]
        dims = [max(v[k] for v in xs) - min(v[k] for v in xs) for k in range(3)]
        return tris, dims


# --------------------------------------------------------------------------- bouwstenen

def grass_blade(P, base, azim, tilt, length, width, c0, c1, droop=0.35, segs=4, fold=0.18, curl=0.0):
    rng = P.rng
    d = direction(azim, tilt)
    pts = arc(base, d, length, segs, droop=droop * math.sin(tilt + 0.25),
              curl=rot_z(Vector((curl, 0, 0)), azim + 1.57) if curl else None)
    ws = [width * (0.75 + 0.25 * math.sin(math.pi * min(1, i / segs * 1.6))) * (1 - (i / segs) ** 2.2) for i in range(segs)]
    ws.append(0.0)
    c0, c1 = jitter(c0, rng), jitter(c1, rng)
    P.ribbon(pts, ws, rot_z(Vector((1, 0, 0)), azim + math.pi / 2 + rng.uniform(-0.4, 0.4)),
             lambda t, lat: mix(c0, c1, t), BLAD, fold=fold)


def tuft(P, n, h, width, c0, c1, radius=0.025, tilt=(0.05, 0.6), droop=0.35, segs=4, fold=0.18):
    rng = P.rng
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi)
        r = radius * math.sqrt(rng.random())
        base = Vector((math.cos(a) * r, math.sin(a) * r, -SINK))
        tl = rng.uniform(*tilt) * (0.6 + 0.6 * r / max(radius, 1e-4))
        grass_blade(P, base, a + rng.uniform(-0.3, 0.3), tl, h * rng.uniform(0.55, 1.1), width * rng.uniform(0.8, 1.15),
                    c0, c1, droop=droop, segs=segs, fold=fold)


def stem(P, base, d, length, r0, r1, colf, n=4, droop=0.0, sides=3, curl=None):
    pts = arc(base, d, length, n, droop=droop, curl=curl)
    P.tube(pts, [r0 + (r1 - r0) * i / n for i in range(n + 1)], sides, colf, BLAD)
    return pts


def leaf(P, base, d, length, width, side_ref, c0, c1, profile=None, segs=4, droop=0.25, fold=0.15, mid=None,
         normal_ref=None, mat=BLAD):
    """Blad met breedteprofiel (lijst van segs+1 factoren). mid = kleur middennerf/vlek (lat == 0)."""
    pts = arc(base, d, length, segs, droop=droop)
    prof = profile or [0.25 + 0.75 * math.sin(math.pi * min(1, (i / segs) * 1.15)) for i in range(segs)] + [0.0]
    ws = [width * f for f in prof]

    def colf(t, lat):
        c = mix(c0, c1, t)
        if mid is not None and lat == 0.0:
            c = mix(c, mid, 0.6)
        return c
    P.ribbon(pts, ws, side_ref, colf, mat, fold=fold, normal_ref=normal_ref)
    return pts


def petal_ring(P, center, axis, n, length, width, cup, c_in, c_out, profile=None, segs=3, twist=0.0, fold=0.0,
               offset=0.0, spot=None):
    """Kroonbladen in een krans rond axis. cup = hoek omhoog (rad) t.o.v. het vlak loodrecht op axis."""
    rng = P.rng
    axis = axis.normalized()
    side0 = perp(axis, Vector((1, 0.1, 0)))
    for k in range(n):
        a = 2 * math.pi * k / n + offset + rng.uniform(-0.12, 0.12)
        out = (side0 * math.cos(a) + axis.cross(side0) * math.sin(a))
        c = cup + rng.uniform(-0.12, 0.12)
        d = (out * math.cos(c) + axis * math.sin(c)).normalized()
        pts = []
        for i in range(segs + 1):
            t = i / segs
            bend = axis * (math.sin(c * 0.6) * length * 0.25 * t * t)
            pts.append(center + d * length * t + bend)
        prof = profile or [0.35, 0.9, 1.0, 0.0][: segs + 1]
        ws = [width * f for f in prof]
        sref = axis.cross(d)
        ci, co = jitter(c_in, rng, 0.04), jitter(c_out, rng, 0.04)
        if spot is None:
            colf = lambda t, lat, ci=ci, co=co: mix(ci, co, t)
        else:                                                    # vlek alleen aan de voet (eerste rij)
            colf = lambda t, lat, ci=ci, co=co: spot if t == 0 else mix(ci, co, t)
        P.ribbon(pts, ws, sref, colf, BLOEM, fold=fold, normal_ref=axis)


# --------------------------------------------------------------------------- soorten

GREEN = (0.24, 0.40, 0.12)
GREEN_TIP = (0.42, 0.56, 0.20)


def raaigras(P, v):
    rng = P.rng
    tuft(P, 26 + 4 * v, 0.24 + 0.04 * v, 0.0045, (0.18, 0.34, 0.08), (0.36, 0.55, 0.16), radius=0.035)
    for s in range(2 + v):
        a = rng.uniform(0, 2 * math.pi)
        tilt = rng.uniform(0.05, 0.25)
        L = rng.uniform(0.38, 0.58)
        base = Vector((math.cos(a) * 0.015, math.sin(a) * 0.015, -SINK))
        pts = stem(P, base, direction(a, tilt), L, 0.0013, 0.0008, lambda t: mix((0.30, 0.42, 0.15), (0.45, 0.52, 0.22), t),
                   n=5, droop=0.06)
        # stengelblad
        leaf(P, pts[1], direction(a + 0.4, 0.7), 0.10, 0.004, Vector((0, 0, 1)).cross(direction(a, 1)), GREEN, GREEN_TIP,
             segs=3, droop=0.3)
        # aar: aartjes plat tweerijig, afwisselend links/rechts, met de smalle kant naar de spil
        top, tan = pts[-1], frame(pts, len(pts) - 1)
        spike_len = rng.uniform(0.12, 0.20)
        k = 14
        side = perp(tan, rot_z(Vector((1, 0, 0)), a))
        spil = [top + tan * spike_len * i / k + DOWN * 0.02 * (i / k) ** 2 for i in range(k + 1)]
        P.tube(spil[::3] + [spil[-1]], [0.0008] * (len(spil[::3]) + 1), 3, lambda t: (0.45, 0.50, 0.22), BLAD)
        for i in range(1, k):
            sgn = 1 if i % 2 else -1
            p = spil[i]
            d = (tan * 0.75 + side * sgn * 0.66).normalized()
            P.ribbon([p, p + d * 0.007, p + d * 0.014], [0.0035, 0.004, 0.0],
                     side.cross(tan), lambda t, lat: mix((0.38, 0.48, 0.18), (0.58, 0.60, 0.30), t), BLAD)


def kropaar(P, v):
    rng = P.rng
    tuft(P, 22 + 3 * v, 0.40 + 0.05 * v, 0.008, (0.16, 0.30, 0.15), (0.32, 0.47, 0.30), radius=0.05, droop=0.5,
         fold=0.25)
    for s in range(2 + (v > 1)):
        a = rng.uniform(0, 2 * math.pi)
        L = rng.uniform(0.60, 0.95)
        pts = stem(P, Vector((0, 0, -SINK)), direction(a, rng.uniform(0.05, 0.22)), L, 0.0018, 0.001,
                   lambda t: mix((0.26, 0.38, 0.22), (0.45, 0.50, 0.30), t), n=5, droop=0.05)
        leaf(P, pts[2], direction(a + 0.6, 0.8), 0.16, 0.007, rot_z(Vector((1, 0, 0)), a), (0.18, 0.32, 0.17),
             (0.33, 0.46, 0.30), segs=3, droop=0.4)
        top, tan = pts[-1], frame(pts, len(pts) - 1)
        side = perp(tan, rot_z(Vector((1, 0, 0)), a))
        # eenzijdige pluim: 3-4 zijtakken met kluwen + eindkluwen
        nb = 3 + (v == 3)
        for b in range(nb):
            t = 0.2 + 0.25 * b
            p = top - tan * 0.10 * (1 - t)
            br = (tan * 0.4 + side * (0.9 if b % 2 else 0.6) + Vector((0, 0, -0.1))).normalized()
            bl = 0.03 + 0.05 * (nb - b) / nb
            end = p + br * bl
            P.tube([p, end], [0.0007, 0.0005], 3, lambda t: (0.40, 0.48, 0.28), BLAD)
            P.blob(end + br * 0.010, (0.010, 0.008, 0.014), lambda t: mix((0.30, 0.40, 0.26), (0.48, 0.52, 0.34), t),
                   BLAD, seg=5, rings=3, axis=br)
        P.blob(top + tan * 0.018, (0.010, 0.009, 0.022), lambda t: mix((0.30, 0.40, 0.26), (0.50, 0.53, 0.33), t),
               BLAD, seg=5, rings=3, axis=tan)


def struisgras(P, v):
    rng = P.rng
    tuft(P, 34 + 6 * v, 0.16 + 0.03 * v, 0.0025, (0.20, 0.36, 0.10), (0.40, 0.55, 0.18), radius=0.03, segs=3, fold=0.0,
         droop=0.3)
    for s in range(3 + v):
        a = rng.uniform(0, 2 * math.pi)
        L = rng.uniform(0.32, 0.55)
        pts = stem(P, Vector((math.cos(a) * 0.01, math.sin(a) * 0.01, -SINK)), direction(a, rng.uniform(0.08, 0.3)), L,
                   0.0010, 0.0006, lambda t: mix((0.30, 0.42, 0.14), (0.45, 0.35, 0.28), t), n=4, droop=0.08)
        top, tan = pts[-1], frame(pts, len(pts) - 1)
        plen = rng.uniform(0.10, 0.16)
        for w in range(4):                                      # kransen van ijle zijtakjes
            t = w / 4
            p = top - tan * plen * (1 - t) + tan * 0.0
            for b in range(4 - w // 2):
                az = 2 * math.pi * b / (4 - w // 2) + w * 0.8 + rng.uniform(-0.4, 0.4)
                out = perp(tan, rot_z(Vector((1, 0, 0)), az))
                d = (tan * 0.55 + out * 0.85).normalized()
                bl = plen * (0.55 - 0.35 * t) * rng.uniform(0.8, 1.2)
                q = [p, p + d * bl * 0.5 + DOWN * 0.003, p + d * bl + DOWN * 0.01]
                cA, cB = (0.42, 0.30, 0.22), jitter((0.50, 0.26, 0.30), rng, 0.08)
                P.ribbon(q, [0.0012, 0.0012, 0.0012], out.cross(tan), lambda tt, lat: mix(cA, cB, tt), BLAD)
                for e in (q[1], q[2]):                          # aartjes
                    P.ribbon([e, e + d * 0.004, e + d * 0.008], [0.002, 0.0025, 0.0], out.cross(tan),
                             lambda tt, lat: cB, BLAD)
        P.ribbon([top, top + tan * 0.012], [0.002, 0.0], perp(tan, Vector((1, 0, 0))),
                 lambda tt, lat: (0.50, 0.26, 0.30), BLAD)


def zuring(P, v):
    rng = P.rng
    # pijlvormige wortelbladeren
    for i in range(5 + v):
        a = 2 * math.pi * i / (5 + v) + rng.uniform(-0.3, 0.3)
        d = direction(a, rng.uniform(0.6, 1.0))
        L = rng.uniform(0.11, 0.17)
        steel = arc(Vector((0, 0, -SINK)), d, L * 0.45, 2, droop=0.05)
        P.tube(steel, [0.0015, 0.0013, 0.0011], 3, lambda t: (0.40, 0.30, 0.15), BLAD)
        leaf(P, steel[-1], (d + DOWN * 0.25).normalized(), L, L * 0.30, rot_z(Vector((1, 0, 0)), a + math.pi / 2),
             (0.20, 0.36, 0.10), (0.30, 0.46, 0.14), profile=[0.9, 1.0, 0.85, 0.6, 0.0], segs=4, droop=0.1,
             mid=(0.45, 0.28, 0.15), fold=0.12)
    for s in range(1 + (v == 3)):
        a = rng.uniform(0, 2 * math.pi)
        H = rng.uniform(0.50, 0.80)
        cstem = lambda t: mix((0.30, 0.38, 0.14), (0.55, 0.22, 0.14), t ** 1.5)
        pts = stem(P, Vector((0, 0, -SINK)), direction(a, rng.uniform(0.0, 0.12)), H, 0.003, 0.0012, cstem, n=6,
                   droop=0.02, sides=4)
        for j in (1, 2):                                        # smalle stengelbladeren
            leaf(P, pts[j + 1], direction(a + j * 2.4, 0.9), 0.08, 0.018, rot_z(Vector((1, 0, 0)), a + j * 2.4 + 1.57),
                 (0.22, 0.38, 0.11), (0.30, 0.44, 0.14), segs=3, droop=0.15)
        # bloeiwijze: hoofdas + zijtakken met kransjes vruchtjes
        racemes = []
        top, tan = pts[-1], frame(pts, len(pts) - 1)
        racemes.append((pts[-2] + (top - pts[-2]) * 0.0, tan, H * 0.40, pts[-2]))
        for b in range(3 + v // 2):
            p = pts[-2].lerp(pts[-1], 0.15 + 0.2 * b)
            out = perp(tan, rot_z(Vector((1, 0, 0)), a + b * 2.2))
            d = (tan * 0.75 + out * 0.6).normalized()
            racemes.append((p, d, H * rng.uniform(0.14, 0.22), None))
        for p, d, L, skip in racemes:
            rp = arc(p, d, L, 3, droop=0.04)
            if skip is None:
                P.tube(rp, [0.0011, 0.0009, 0.0007, 0.0004], 3, lambda t: (0.52, 0.22, 0.14), BLAD)
            nw = 7
            for w in range(nw):
                t = 0.2 + 0.8 * w / nw
                q = rp[min(int(t * 3), 2)].lerp(rp[min(int(t * 3), 2) + 1], (t * 3) % 1)
                tn = frame(rp, min(int(t * 3), 2))
                sd = perp(tn, Vector((1, 0.3, 0)))
                c = jitter((0.55, 0.18, 0.12), rng, 0.1)
                cc = mix(c, (0.40, 0.42, 0.18), rng.random() * 0.3)
                for sgn in (1, -1):                              # kruisje van twee vruchtjes
                    sd2 = sd if sgn > 0 else tn.cross(sd)
                    P.ribbon([q - sd2 * 0.004, q + sd2 * 0.004], [0.004, 0.004], tn, lambda tt, lat: cc, BLAD)


def pitrus(P, v):
    rng = P.rng
    n = 46 + 8 * v
    R = 0.05 + 0.015 * v
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi)
        r = R * math.sqrt(rng.random())
        base = Vector((math.cos(a) * r, math.sin(a) * r, -SINK))
        tilt = 0.04 + 0.35 * (r / R) ** 1.3 + rng.uniform(0, 0.08)
        L = rng.uniform(0.50, 0.95) * (1.05 - 0.25 * r / R)
        c0 = (0.30, 0.22, 0.12)
        c1 = jitter((0.20, 0.36, 0.11), rng, 0.08)
        ct = (0.42, 0.40, 0.22) if rng.random() < 0.3 else c1          # verdorde topjes
        pts = arc(base, direction(a, tilt), L, 3, droop=0.10 * tilt)
        P.tube(pts, [0.0022, 0.0019, 0.0013, 0.0], 3,
               lambda t, c0=c0, c1=c1, ct=ct: mix(c0, c1, smooth(0.0, 0.25, t)) if t < 0.8 else mix(c1, ct, (t - 0.8) * 5),
               BLAD)
        if rng.random() < 0.28:                                  # bloemkluwen zijdelings op ~2/3
            p = pts[1].lerp(pts[2], rng.uniform(0.6, 1.0))
            out = rot_z(Vector((1, 0, 0)), a)
            P.blob(p + out * 0.010, (0.010, 0.008, 0.014), lambda t: mix((0.35, 0.28, 0.14), (0.55, 0.45, 0.22), t),
                   BLAD, seg=4, rings=3, axis=(out + UP).normalized())


def riet(P, v):
    rng = P.rng
    n = 4 + v
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi)
        r = 0.08 * math.sqrt(rng.random())
        base = Vector((math.cos(a) * r, math.sin(a) * r, -SINK))
        H = rng.uniform(1.6, 2.4)
        cc = (0.48, 0.48, 0.30)
        pts = stem(P, base, direction(a, rng.uniform(0.02, 0.12)), H, 0.0045, 0.0022,
                   lambda t: mix((0.35, 0.32, 0.18), cc, t), n=5, droop=0.03, sides=4)
        # bladeren in twee rijen, breed en overhangend
        for j in range(5):
            t = 0.18 + 0.14 * j
            k = int(t * 5)
            p = pts[k].lerp(pts[k + 1], t * 5 - k)
            az = a + (math.pi if j % 2 else 0) + rng.uniform(-0.5, 0.5)
            L = rng.uniform(0.28, 0.40) * (1.1 - 0.4 * t)
            dried = j == 0 and rng.random() < 0.6
            c0 = (0.45, 0.42, 0.28) if dried else (0.26, 0.38, 0.20)
            c1 = (0.52, 0.48, 0.32) if dried else (0.38, 0.48, 0.30)
            leaf(P, p, direction(az, rng.uniform(0.6, 0.95)), L, 0.026, rot_z(Vector((1, 0, 0)), az + math.pi / 2),
                 c0, c1, profile=[0.8, 1.0, 0.9, 0.55, 0.0], segs=4, droop=0.55, fold=0.1)
        # pluim: as + zijtakken naar één kant hangend
        top, tan = pts[-1], frame(pts, len(pts) - 1)
        lean = rot_z(Vector((1, 0, 0)), a + rng.uniform(-0.4, 0.4))
        plen = rng.uniform(0.22, 0.32)
        cp0, cp1 = (0.38, 0.28, 0.22), jitter((0.42, 0.28, 0.30), rng, 0.08)
        for b in range(7):
            t = b / 7
            p = top + tan * plen * t * 0.7
            az = b * 2.4
            d = (tan * 0.5 + perp(tan, rot_z(Vector((1, 0, 0)), az)) * 0.35 + lean * 0.4).normalized()
            L = plen * (0.75 - 0.45 * t)
            q = arc(p, d, L, 3, droop=0.25)
            P.ribbon(q, [0.010, 0.016, 0.012, 0.0], perp(d, UP.cross(d) if UP.cross(d).length > 0.1 else lean),
                     lambda tt, lat: mix(cp0, cp1, tt), BLAD, fold=0.25)
        P.ribbon(arc(top, (tan + lean * 0.3).normalized(), plen * 0.8, 3, droop=0.15), [0.012, 0.016, 0.01, 0.0],
                 perp(tan, lean.cross(UP)), lambda tt, lat: mix(cp0, cp1, tt), BLAD, fold=0.25)


def boterbloem(P, v):
    rng = P.rng
    # handvormig ingesneden wortelbladeren: 3-5 lobben op een lange steel
    for i in range(4 + v):
        a = 2 * math.pi * i / (4 + v) + rng.uniform(-0.3, 0.3)
        steel = arc(Vector((0, 0, -SINK)), direction(a, rng.uniform(0.5, 0.9)), rng.uniform(0.07, 0.13), 2, droop=0.1)
        P.tube(steel, [0.0013, 0.0011, 0.0009], 3, lambda t: (0.28, 0.40, 0.14), BLAD)
        tip = steel[-1]
        for lob in range(-2, 3):
            az = a + lob * 0.55
            leaf(P, tip, (direction(az, 1.25)), 0.032 * (1 - abs(lob) * 0.12), 0.020,
                 rot_z(Vector((1, 0, 0)), az + math.pi / 2), (0.16, 0.32, 0.08), (0.22, 0.40, 0.11),
                 profile=[0.3, 0.9, 1.0, 0.0], segs=3, droop=0.05, fold=0.1, normal_ref=UP)
    for s in range(1 + (v > 1)):
        a = rng.uniform(0, 2 * math.pi)
        H = rng.uniform(0.32, 0.62)
        cs = lambda t: mix((0.26, 0.38, 0.12), (0.34, 0.48, 0.16), t)
        pts = stem(P, Vector((0, 0, -SINK)), direction(a, rng.uniform(0.0, 0.15)), H * 0.62, 0.0022, 0.0016, cs, n=3)
        branches = [(pts[-1], frame(pts, 3), H * 0.38)]
        for b in range(2 + (v == 3)):
            p = pts[2].lerp(pts[3], 0.3 * b)
            az = a + b * 2.3 + rng.uniform(-0.3, 0.3)
            branches.append((p, direction(az, rng.uniform(0.35, 0.6)), H * rng.uniform(0.25, 0.38)))
            leaf(P, p, direction(az + 1.2, 1.1), 0.035, 0.008, rot_z(Vector((1, 0, 0)), az), (0.20, 0.36, 0.10),
                 (0.26, 0.42, 0.12), segs=2, profile=[0.6, 1.0, 0.0], droop=0.1)
        for p, d, L in branches:
            bp = stem(P, p, d, L, 0.0016, 0.0010, cs, n=3, droop=0.04)
            top, tan = bp[-1], frame(bp, 3)
            if rng.random() < 0.25:                              # knop
                P.blob(top, (0.004, 0.004, 0.005), lambda t: mix((0.30, 0.42, 0.12), (0.75, 0.70, 0.12), t), BLOEM,
                       seg=5, rings=3, axis=tan)
                continue
            fa = (tan + UP * 0.6).normalized()
            P.disc(top + fa * 0.002, fa, 0.0035, lambda t: mix((0.70, 0.66, 0.10), (0.55, 0.62, 0.15), t), BLOEM,
                   seg=6, dome=0.004)
            petal_ring(P, top, fa, 5, 0.012, 0.012, 0.55, (0.85, 0.62, 0.02), (1.0, 0.86, 0.12),
                       profile=[0.4, 0.95, 0.85, 0.0], segs=3, fold=0.12)


def madeliefje_rozet(P, center, nflowers, scale=1.0):
    rng = P.rng
    for i in range(8 + rng.randrange(4)):
        a = 2 * math.pi * i / 10 + rng.uniform(-0.3, 0.3)
        d = direction(a, rng.uniform(1.25, 1.45))
        leaf(P, center + Vector((0, 0, 0.002)), d, rng.uniform(0.035, 0.055) * scale, 0.016 * scale,
             rot_z(Vector((1, 0, 0)), a + math.pi / 2), (0.16, 0.32, 0.09), (0.25, 0.42, 0.13),
             profile=[0.15, 0.45, 0.9, 1.0, 0.0], segs=4, droop=0.04, fold=0.08, normal_ref=UP)
    for f in range(nflowers):
        a = rng.uniform(0, 2 * math.pi)
        H = rng.uniform(0.04, 0.10) * scale
        pts = stem(P, center + Vector((0, 0, -0.005)), direction(a, rng.uniform(0.05, 0.4)), H, 0.0011, 0.0009,
                   lambda t: (0.30, 0.42, 0.18), n=3, droop=0.02)
        top = pts[-1]
        fa = (frame(pts, 3) + UP * 1.5).normalized()
        if rng.random() < 0.2:                                    # gesloten knopje
            P.blob(top, (0.004, 0.004, 0.003), lambda t: mix((0.35, 0.45, 0.20), (0.85, 0.65, 0.70), t), BLOEM,
                   seg=5, rings=2, axis=fa)
            continue
        tipc = (0.92, 0.62, 0.70) if rng.random() < 0.5 else (0.97, 0.95, 0.93)
        petal_ring(P, top, fa, 16, 0.009, 0.0026, 0.08, (0.96, 0.96, 0.94), tipc, profile=[0.6, 1.0, 0.0], segs=2)
        P.disc(top + fa * 0.0008, fa, 0.0035, lambda t: mix((0.92, 0.70, 0.05), (0.98, 0.82, 0.15), t), BLOEM, seg=6,
               dome=0.0025)


def madeliefje(P, v):
    rng = P.rng
    madeliefje_rozet(P, Vector((0, 0, 0)), 2 + v)
    for k in range(v - 1):                                      # pollen groeien in plekjes
        a = rng.uniform(0, 2 * math.pi)
        madeliefje_rozet(P, Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(0.07, 0.11), 1 + rng.randrange(2),
                         scale=rng.uniform(0.75, 0.95))


def klaverblad(P, base, a, size, c_leaf, c_mark):
    """Drietallig blad met lichte V-vlek (middelste vertexrij)."""
    rng = P.rng
    for k in range(3):
        az = a + (k - 1) * 2.1 + rng.uniform(-0.15, 0.15)
        d = direction(az, rng.uniform(1.15, 1.40))
        leaf(P, base, d, size, size * 0.62, rot_z(Vector((1, 0, 0)), az + math.pi / 2), c_leaf, c_leaf,
             profile=[0.2, 0.75, 1.0, 0.8, 0.0], segs=4, droop=0.02, fold=0.12, mid=c_mark, normal_ref=UP)


def rode_klaver(P, v):
    rng = P.rng
    for s in range(3 + v):
        a = 2 * math.pi * s / (3 + v) + rng.uniform(-0.4, 0.4)
        H = rng.uniform(0.18, 0.36)
        pts = stem(P, Vector((0, 0, -SINK)), direction(a, rng.uniform(0.25, 0.55)), H, 0.0018, 0.0014,
                   lambda t: mix((0.35, 0.30, 0.16), (0.30, 0.44, 0.16), t), n=4, droop=0.1)
        for j in (1, 2):
            p = pts[j + 1]
            sp = arc(p, direction(a + j * 2.2, 0.9), 0.04, 1)
            P.tube(sp, [0.0009, 0.0008], 3, lambda t: (0.28, 0.42, 0.15), BLAD)
            klaverblad(P, sp[-1], a + j * 2.2, rng.uniform(0.022, 0.032), jitter((0.20, 0.38, 0.12), rng),
                       (0.55, 0.62, 0.42))
        top = pts[-1]
        if s % 2 == 0 or s == 1:
            P.blob(top + Vector((0, 0, 0.010)), (0.012, 0.012, 0.013),
                   lambda t: mix((0.55, 0.28, 0.35), jitter((0.80, 0.36, 0.58), rng, 0.05), smooth(0.0, 0.5, t)), BLOEM,
                   seg=7, rings=4)
            klaverblad(P, top, a, 0.018, (0.20, 0.36, 0.12), (0.45, 0.55, 0.35))
    for i in range(3):                                          # wortelbladeren op lange stelen
        a = rng.uniform(0, 2 * math.pi)
        sp = arc(Vector((0, 0, -SINK)), direction(a, 0.7), rng.uniform(0.08, 0.14), 2, droop=0.05)
        P.tube(sp, [0.001, 0.0009, 0.0008], 3, lambda t: (0.28, 0.40, 0.15), BLAD)
        klaverblad(P, sp[-1], a, 0.028, (0.19, 0.36, 0.11), (0.55, 0.62, 0.42))


def witte_klaver(P, v):
    rng = P.rng
    # kruipende uitlopers met bladeren en hoofdjes op lange stelen
    for s in range(2 + (v > 1)):
        a = 2 * math.pi * s / (2 + (v > 1)) + rng.uniform(-0.5, 0.5)
        L = rng.uniform(0.14, 0.22)
        run = [Vector((math.cos(a) * L * t, math.sin(a) * L * t, 0.002 + 0.003 * math.sin(math.pi * t))) +
               rot_z(Vector((0, 0.008 * math.sin(t * 6), 0)), a) for t in (0, 0.33, 0.66, 1.0)]
        P.tube(run, [0.0015, 0.0014, 0.0013, 0.0012], 3, lambda t: (0.42, 0.50, 0.30), BLAD)
        for j in range(5):
            jj = 0.15 + 0.85 * j / 4
            k = min(int(jj * 3), 2)
            p = run[k].lerp(run[k + 1], jj * 3 - k)
            H = rng.uniform(0.04, 0.10)
            sp = arc(p, direction(rng.uniform(0, 6.28), rng.uniform(0.1, 0.4)), H, 2, droop=0.05)
            P.tube(sp, [0.0008, 0.0007, 0.0007], 3, lambda t: (0.30, 0.42, 0.18), BLAD)
            klaverblad(P, sp[-1], rng.uniform(0, 6.28), rng.uniform(0.016, 0.022), jitter((0.18, 0.36, 0.11), rng),
                       (0.62, 0.68, 0.55))
        if s < 1 + v // 2 or (v == 3 and s == 2):
            p = run[2]
            sp = arc(p, direction(a, 0.15), rng.uniform(0.10, 0.15), 3, droop=0.03)
            P.tube(sp, [0.0009, 0.0008, 0.0008, 0.0007], 3, lambda t: (0.35, 0.45, 0.22), BLAD)
            P.blob(sp[-1] + Vector((0, 0, 0.007)), (0.009, 0.009, 0.0085),
                   lambda t: mix((0.62, 0.52, 0.40), (0.95, 0.94, 0.88), smooth(0.15, 0.55, t)), BLOEM, seg=7, rings=4)


def weegbree(P, v):
    rng = P.rng
    for i in range(7 + v):
        a = 2 * math.pi * i / (7 + v) + rng.uniform(-0.25, 0.25)
        L = rng.uniform(0.12, 0.22)
        leaf(P, Vector((0, 0, -SINK * 0.5)), direction(a, rng.uniform(0.6, 1.1)), L, 0.016,
             rot_z(Vector((1, 0, 0)), a + math.pi / 2), (0.18, 0.32, 0.10), (0.27, 0.42, 0.14),
             profile=[0.25, 0.6, 0.95, 1.0, 0.7, 0.0], segs=5, droop=0.3, fold=0.18, mid=(0.36, 0.48, 0.22))
    for s in range(2 + v):
        a = rng.uniform(0, 2 * math.pi)
        H = rng.uniform(0.20, 0.42)
        pts = stem(P, Vector((0, 0, -SINK)), direction(a, rng.uniform(0.05, 0.35)), H, 0.0014, 0.0011,
                   lambda t: mix((0.30, 0.38, 0.16), (0.36, 0.44, 0.20), t), n=4, droop=0.05, sides=4)
        top, tan = pts[-1], frame(pts, 4)
        L = rng.uniform(0.018, 0.030)
        sp = [top + tan * L * k / 3 for k in range(4)]
        P.tube(sp, [0.0035, 0.0042, 0.0038, 0.0], 5, lambda t: mix((0.28, 0.20, 0.10), (0.18, 0.14, 0.08), t), BLAD)
        # krans meeldraden (onderste deel van de aar bloeit)
        mc = rng.uniform(0.15, 0.55)
        c = top + tan * L * mc
        ring = [c + perp(tan, rot_z(Vector((1, 0, 0)), k * 2 * math.pi / 6)) * 0.0045 for k in range(6)]
        for k in range(6):
            d = perp(tan, rot_z(Vector((1, 0, 0)), k * 2 * math.pi / 6))
            P.ribbon([ring[k], ring[k] + d * 0.004 - tan * 0.001], [0.004, 0.003], tan,
                     lambda t, lat: (0.92, 0.90, 0.78), BLOEM)


def duizendblad(P, v):
    rng = P.rng
    feather = [0.3, 1.0, 0.45, 1.0, 0.45, 1.0, 0.45, 0.9, 0.35, 0.0]   # fijn geveerd: zigzag in de breedte
    for i in range(5 + v):
        a = rng.uniform(0, 2 * math.pi)
        leaf(P, Vector((0, 0, -SINK * 0.5)), direction(a, rng.uniform(0.4, 0.9)), rng.uniform(0.08, 0.14), 0.016,
             rot_z(Vector((1, 0, 0)), a + math.pi / 2), (0.18, 0.32, 0.12), (0.30, 0.44, 0.18), profile=feather,
             segs=9, droop=0.25, fold=0.0)
    for s in range(1 + (v > 1) + (v == 3)):
        a = rng.uniform(0, 2 * math.pi)
        H = rng.uniform(0.32, 0.58)
        pts = stem(P, Vector((0, 0, -SINK)), direction(a, rng.uniform(0.0, 0.18)), H, 0.0022, 0.0015,
                   lambda t: mix((0.35, 0.36, 0.20), (0.32, 0.42, 0.20), t), n=5, droop=0.02, sides=4)
        for j in range(1, 5):
            az = a + j * 2.4
            leaf(P, pts[j], direction(az, 0.95), 0.06 - 0.008 * j, 0.012, rot_z(Vector((1, 0, 0)), az + math.pi / 2),
                 (0.20, 0.34, 0.12), (0.30, 0.44, 0.18), profile=feather[:7] + [0.0], segs=7, droop=0.15, fold=0.0)
        # vlak scherm: steeltjes vanaf de top naar een koepel van bloempjes
        top = pts[-1]
        R = rng.uniform(0.030, 0.045)
        nf = 16 + 2 * v
        for k in range(nf):
            r = R * math.sqrt((k + 0.5) / nf)
            ang = k * 2.39996
            p = top + Vector((math.cos(ang) * r, math.sin(ang) * r, 0.012 + 0.01 * (1 - (r / R) ** 2)))
            if k % 2 == 0:
                P.ribbon([top - Vector((0, 0, 0.004)), p], [0.0012, 0.0010], Vector((-math.sin(ang), math.cos(ang), 0)),
                         lambda t, lat: (0.40, 0.44, 0.25), BLAD)
            c = (0.95, 0.94, 0.90) if rng.random() > 0.12 else (0.92, 0.82, 0.84)
            P.disc(p, UP, 0.0028, lambda t, c=c: mix(c, (0.85, 0.80, 0.55), t * 0.4), BLOEM, seg=5, dome=0.001)


def klaproos(P, v):
    rng = P.rng
    pin = [0.3, 0.8, 0.45, 1.0, 0.5, 0.9, 0.35, 0.0]                # veerdelig blad
    for i in range(4 + v):
        a = rng.uniform(0, 2 * math.pi)
        leaf(P, Vector((0, 0, -SINK * 0.5)), direction(a, rng.uniform(0.7, 1.1)), rng.uniform(0.08, 0.13), 0.030,
             rot_z(Vector((1, 0, 0)), a + math.pi / 2), (0.20, 0.36, 0.12), (0.30, 0.44, 0.16), profile=pin, segs=7,
             droop=0.2, fold=0.1, normal_ref=UP)
    for s in range(1 + v):
        a = rng.uniform(0, 2 * math.pi)
        H = rng.uniform(0.32, 0.65)
        kind = "bloem" if s < max(1, v - 1) or rng.random() < 0.5 else "knop"
        pts = stem(P, Vector((0, 0, -SINK)), direction(a, rng.uniform(0.0, 0.25)), H, 0.0022, 0.0016,
                   lambda t: mix((0.30, 0.38, 0.16), (0.36, 0.48, 0.20), t), n=5,
                   droop=0.0 if kind == "bloem" else 0.0, sides=4,
                   curl=(rot_z(Vector((0.08, 0, -0.25)), a) if kind == "knop" else None))
        leaf(P, pts[1], direction(a + 2.0, 1.0), 0.06, 0.02, rot_z(Vector((1, 0, 0)), a + 3.6), (0.22, 0.38, 0.13),
             (0.30, 0.44, 0.16), profile=pin[:5] + [0.0], segs=5, droop=0.2, fold=0.1)
        top, tan = pts[-1], frame(pts, 5)
        if kind == "knop":                                        # knikkende behaarde knop
            P.blob(top + tan * 0.008, (0.006, 0.006, 0.010), lambda t: mix((0.30, 0.40, 0.18), (0.40, 0.50, 0.25), t),
                   BLAD, seg=6, rings=3, axis=tan)
            continue
        fa = (tan + UP).normalized()
        # zaaddoos + zwarte meeldraden
        P.blob(top + fa * 0.006, (0.0045, 0.0045, 0.006), lambda t: mix((0.40, 0.48, 0.30), (0.25, 0.22, 0.25), t),
               BLAD, seg=6, rings=3, axis=fa)
        petal_ring(P, top + fa * 0.002, fa, 8, 0.006, 0.0018, 0.6, (0.05, 0.04, 0.05), (0.10, 0.08, 0.08),
                   profile=[1.0, 0.8, 0.0], segs=2)
        R = rng.uniform(0.028, 0.040)
        prof = [0.35, 0.85, 1.05, 1.1, 0.9, 0.0]
        off = rng.uniform(0, 3)
        petal_ring(P, top, fa, 2, R, R * 1.25, 0.42, (0.80, 0.06, 0.04), (0.90, 0.12, 0.05), profile=prof, segs=5,
                   fold=0.18, offset=off, spot=(0.05, 0.03, 0.04))
        petal_ring(P, top + fa * 0.002, fa, 2, R * 0.95, R * 1.2, 0.55, (0.82, 0.07, 0.04), (0.92, 0.14, 0.06),
                   profile=prof, segs=5, fold=0.2, offset=off + math.pi / 2, spot=(0.05, 0.03, 0.04))
        # zwarte vlek: kleur per lengte loopt van zwart (voet) naar rood; versterken in de eerste rij
    # (vlek zit al in c_in van de kroonbladen)


def korenbloem(P, v):
    rng = P.rng
    cs = lambda t: mix((0.36, 0.42, 0.28), (0.44, 0.52, 0.36), t)
    for s in range(1 + (v > 1)):
        a = rng.uniform(0, 2 * math.pi)
        H = rng.uniform(0.40, 0.75)
        pts = stem(P, Vector((0, 0, -SINK)), direction(a, rng.uniform(0.0, 0.12)), H * 0.65, 0.0018, 0.0013, cs, n=4)
        for j in range(1, 4):                                    # lijnvormige grijsgroene bladeren
            az = a + j * 2.5
            leaf(P, pts[j], direction(az, 0.6), 0.09 - 0.015 * j, 0.004, rot_z(Vector((1, 0, 0)), az + math.pi / 2),
                 (0.32, 0.40, 0.26), (0.42, 0.50, 0.34), segs=3, droop=0.25, fold=0.1)
        branches = [(pts[-1], frame(pts, 4), H * 0.35)]
        for b in range(1 + v):
            p = pts[2].lerp(pts[4], 0.25 + 0.25 * b)
            az = a + b * 2.4 + 1
            branches.append((p, direction(az, rng.uniform(0.3, 0.55)), H * rng.uniform(0.18, 0.32)))
        for i, (p, d, L) in enumerate(branches):
            bp = stem(P, p, d, L, 0.0013, 0.0010, cs, n=3, droop=0.03)
            top, tan = bp[-1], frame(bp, 3)
            fa = (tan + UP * 0.5).normalized()
            # omwindsel: grijsgroen bekertje
            P.tube([top, top + fa * 0.006, top + fa * 0.011], [0.0025, 0.0045, 0.0042], 6,
                   lambda t: mix((0.35, 0.42, 0.28), (0.45, 0.48, 0.35), t), BLAD, cap=True)
            if i > 0 and rng.random() < 0.35:
                continue                                          # alleen knop
            c = top + fa * 0.011
            blue = jitter((0.18, 0.32, 0.85), rng, 0.05)
            petal_ring(P, c, fa, 9, 0.013, 0.006, 0.35, (0.25, 0.25, 0.60), blue, profile=[0.25, 0.6, 1.0, 1.1],
                       segs=3, fold=0.25)
            P.disc(c + fa * 0.001, fa, 0.004, lambda t: mix((0.30, 0.18, 0.50), (0.38, 0.22, 0.60), t), BLOEM, seg=6,
                   dome=0.003)


def struikhei(P, v):
    """Struikhei (Calluna) als brede, platte pol. 2026-11-07 (opname: 'hei te bleek en te schaars'): breder en voller
    (38-52 cm, was 27-36 cm), en de kleur van een Veluwse heide in de herfst: donker olijfgroen loof met gedempt
    mauve bloei en veel uitgebloeide, roestig paarsbruine trossen (was fel roze-paars 0.60/0.33/0.58).
    Variant 3 is het meest uitgebloeid (bruin)."""
    rng = P.rng
    H = 0.24 + 0.07 * v
    W = 0.36 + 0.10 * v
    wood = lambda t: mix((0.18, 0.13, 0.09), (0.28, 0.20, 0.13), t)
    tips = []
    for b in range(5 + v):                                       # houtige gesteltakken
        a = 2 * math.pi * b / (5 + v) + rng.uniform(-0.3, 0.3)
        d = direction(a, rng.uniform(0.7, 1.1))
        pts = arc(Vector((0, 0, -SINK)), d, rng.uniform(0.10, 0.16) * (W / 0.3), 2, droop=-0.2)
        P.tube(pts, [0.006, 0.004, 0.003], 4, wood, BLAD)
        tips.append((pts[-1], a))
    n = 58 + 6 * v
    # kans per twijg op (bloei, uitgebloeid); de rest is alleen groen loof
    p_bloei, p_uit = ((0.40, 0.35), (0.28, 0.45), (0.14, 0.56))[v - 1]
    for i in range(n):
        # twijgjes over een platte koepel verdeeld, richting naar buiten/boven
        u = (i + 0.5) / n
        phi = math.acos(1 - u * 0.97)                              # bovenste kap van een bol
        ang = i * 2.39996 + rng.uniform(-0.2, 0.2)
        dirv = Vector((math.sin(phi) * math.cos(ang), math.sin(phi) * math.sin(ang), math.cos(phi) * 1.0))
        surf = Vector((dirv.x * W / 2, dirv.y * W / 2, dirv.z * H * 0.85))
        base = surf * rng.uniform(0.35, 0.6) + Vector((0, 0, H * 0.04))
        d = (dirv * 0.7 + UP * 0.5).normalized()
        L = rng.uniform(0.07, 0.11) * (W / 0.45) ** 0.5
        pts = arc(base, d, L, 3, droop=-0.1)
        s = rng.random()
        state = 0 if s < p_bloei else 1 if s < p_bloei + p_uit else 2
        ctip = (jitter((0.50, 0.30, 0.46), rng, 0.06),             # bloei: gedempt mauve
                jitter((0.42, 0.27, 0.25), rng, 0.06),             # uitgebloeid: roestig paarsbruin
                jitter((0.17, 0.22, 0.11), rng, 0.05))[state]      # alleen loof: donker olijfgroen
        cgreen = jitter((0.15, 0.20, 0.10), rng, 0.05)
        r = rng.uniform(0.010, 0.015)

        def colf(t, cg=cgreen, cp=ctip):
            return mix(mix((0.11, 0.14, 0.08), cg, smooth(0.0, 0.35, t)), cp, smooth(0.35, 0.75, t))
        P.tube(pts, [r * 0.6, r, r * 0.9, r * 0.3], 3, colf, BLOEM if state < 2 else BLAD)


def jeneverbes(P, v):
    """Jonge jeneverbes: zuil-/kegelvormig naaldenpakket uit grove, gekartelde 'vlammen' over een omhullende."""
    rng = P.rng
    H = 0.70 + 0.20 * v
    W = 0.38 + 0.08 * v
    wood = lambda t: mix((0.25, 0.18, 0.12), (0.38, 0.28, 0.20), t)
    stems = []
    for s in range(2 + (v > 1)):
        a = 2 * math.pi * s / 3 + rng.uniform(-0.4, 0.4)
        pts = arc(Vector((math.cos(a) * 0.02, math.sin(a) * 0.02, -SINK)), direction(a, rng.uniform(0.04, 0.15)),
                  H * rng.uniform(0.55, 0.8), 3)
        P.tube(pts, [0.018, 0.013, 0.008, 0.004], 5, wood, BLAD)
        stems.append(pts)

    def env(z):                                   # straal van de omhullende op hoogte z (breedst op ~25 %)
        t = z / H
        return W / 2 * (0.55 + 0.45 * math.sin(math.pi * min(1, t * 2))) * (1 - t ** 1.6) + 0.02
    nb = 22 + 3 * v
    for k in range(nb):
        t = 0.10 + 0.80 * ((k + 0.5) / nb) ** 0.85
        z = H * t
        ang = k * 2.39996 + rng.uniform(-0.3, 0.3)
        r = env(z) * rng.uniform(0.45, 0.75)
        c = Vector((math.cos(ang) * r, math.sin(ang) * r, z))
        Lb = H * rng.uniform(0.16, 0.24) * (1.1 - 0.4 * t)
        R = env(z) * rng.uniform(0.42, 0.55)
        axis = (UP + Vector((math.cos(ang), math.sin(ang), 0)) * 0.25).normalized()
        c0 = jitter((0.12, 0.20, 0.14), rng, 0.08)
        c1 = jitter((0.28, 0.38, 0.34), rng, 0.08)
        P.blob(c, (R, R * rng.uniform(0.8, 1.0), Lb), lambda tt, c0=c0, c1=c1: mix(c0, c1, tt), BLAD, seg=6, rings=4,
               axis=axis, jag=0.28)
    # topscheut
    P.blob(Vector((0, 0, H * 0.93)), (0.035, 0.035, H * 0.09), lambda tt: mix((0.18, 0.28, 0.20), (0.34, 0.44, 0.38), tt),
           BLAD, seg=5, rings=3, jag=0.2)
    # blauwberijpte bessen her en der aan de buitenkant
    for b in range(6 + 2 * v):
        z = H * rng.uniform(0.2, 0.8)
        ang = rng.uniform(0, 6.28)
        r = env(z) * rng.uniform(0.85, 1.0)
        P.blob(Vector((math.cos(ang) * r, math.sin(ang) * r, z)), (0.0045, 0.0045, 0.0045),
               lambda tt: mix((0.15, 0.18, 0.30), (0.40, 0.45, 0.58), tt), BLOEM, seg=4, rings=2)


SPECIES = [
    ("Raaigras", raaigras), ("Kropaar", kropaar), ("Struisgras", struisgras), ("Zuring", zuring),
    ("Pitrus", pitrus), ("Riet", riet), ("Boterbloem", boterbloem), ("Madeliefje", madeliefje),
    ("RodeKlaver", rode_klaver), ("WitteKlaver", witte_klaver), ("Weegbree", weegbree), ("Duizendblad", duizendblad),
    ("Klaproos", klaproos), ("Korenbloem", korenbloem), ("Struikhei", struikhei), ("Jeneverbes", jeneverbes),
]
VARIANTS = 3


def build():
    reset_scene()
    m = material(MAT_BLAD, (0.25, 0.40, 0.14))
    m = material(MAT_BLOEM, (0.9, 0.8, 0.2))
    report = []
    over = []
    for soort, fn in SPECIES:
        for v in range(1, VARIANTS + 1):
            name = f"SM_Veg_{soort}_{v:02d}"
            rng = random.Random(sum(map(ord, soort)) * 31 + v)     # reproduceerbaar
            P = Plant(name, rng)
            fn(P, v)
            tris, dims = P.finish()
            report.append((name, tris, dims))
            print(f"[EW] {name}: {tris} driehoeken, {dims[0]*100:.0f} x {dims[1]*100:.0f} x {dims[2]*100:.0f} cm")
            if tris > MAX_TRIS:
                over.append(name)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    print(f"[EW] {len(report)} wilde planten -> {OUT}")
    if over:
        print(f"[EW] LET OP: boven {MAX_TRIS} driehoeken: {', '.join(over)}")


if __name__ == "__main__":
    build()
