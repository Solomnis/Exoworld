"""Genereert Art/Blender/Era1500/Architecture/Hattem_Kerk.blend: de Grote of Sint-Andreaskerk van Hattem zoals in 1535.

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/hattem_church.py [-- --out pad.blend]

Bronnen (referentieboek §2 en sessielog 2026-11-01):
- Plattegrond: BAG-pand 0244100000006401 (Art/Terrain/Hattem_1535/blockout.json), omgerekend naar de kerkas (AXIS_DEG).
- Spoel (1999) via nl.wikipedia: gotische **basiliek** (hoog middenschip, lagere zijbeuken), nok van het schip ~24 m,
  koor 1407 en vernieuwd tot 1504, toren romaans (~1225) met tufsteen buiten, 16,5 m hoog, verhoogd met ~8 m
  baksteen; het oorspronkelijke **zadeldak** van de toren werd pas in 1611 vervangen door de spits met lantaarn.
- Voorloopige lijst der Nederlandsche monumenten (1915): koor 3/8-gesloten, rechtgesloten Mariakapel ten noorden,
  3/8-gesloten Annakapel ten zuiden van het koor (past op de BAG-plattegrond). De traptoren is 17e-eeuws: niet in 1535.
Aannames (❓): hoogtes van zijbeuken, koor en kapellen, vensterverdeling, leien als dakbedekking, ligging van de
zuidportaal, de dakruiter op het schip, de haan en kruisen.

v3 (roadmap "Alle modellen v3", stap 4, 2026-11-18), zelfde maten, draaipunt en collision als v1:
- afwerking zoals muren/kasteel (hattem_walls.finish): Bevel + Weighted Normal, vertexkleur 'Verwering' (R vuil/vocht,
  G mos/algen, A ouderdom) voor M_EW_Surface; een vloeiende vervorming (niets kaarsrecht) en doorgezakte nokken;
- zandstenen plint met afgeschuinde waterlijst (open bij de deuren), bakstenen gootlijst met klossen;
- vensters met schuin uitlopende dagkanten en ijzeren brugstaven; galmgaten met schuine galmborden;
- toren: ruwe, uitstekende tufblokken, steigergaten, ijzeren kruis en haan op de nok;
- deuren van losse eiken planken met ijzeren hengsels en spijkers; dakruiter met klokje op het schip; loden nokken.
Lokaal: X = oost langs de kerkas, Y = noord, Z = omhoog, draaipunt = middelpunt van de BAG-rechthoek op maaiveld.
UV's op wereldmaat (1 UV = 1 m); daken: U langs de goot, V de helling af.
Materiaalslots: MI_Baksteen_Groot, MI_Tufsteen, MI_Zandsteen, MI_Leien, MI_GlasInLood, MI_Eiken, MI_IJzer.
"""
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
from scale_refs import reset_scene, material, box_uv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Hattem_Kerk.blend"
AXIS_DEG = -3.2          # richting van de kerkas in RD (tegen de klok in vanaf oost); ook in setup_hattem_blockout.py
NAME = "SM_Kerk_Hattem"
GLASS = "MI_GlasInLood"
PLINTH = -1.0
AGE = 0.85
MATS = hw.MATS

# --- maten (m, lokaal) uit de BAG-plattegrond -------------------------------------------------------
TOWER = dict(u0=-28.1, u1=-22.5, v0=-1.0, v1=4.5, tuff=16.5, top=24.5, roof=6.0)
NAVE = dict(u0=-22.5, u1=4.0, vs=-8.0, vn=10.4, aisle_eave=8.5, lean_top=12.5, cs=-3.4, cn=5.8, eave=17.0, ridge=24.0)
BAYS = 5
CHOIR = dict(u0=4.0, vc=-0.1, r=4.8, uc=23.2, eave=15.0, ridge=23.0)                 # apsis: middelpunt uc
N_CHAPEL = dict(u0=4.0, u1=16.7, v0=4.7, v1=11.0, eave=8.0, ridge=11.6)            # Mariakapel (rechtgesloten)
S_CHAPEL = dict(u0=4.0, vc=-8.5, r=3.6, uc=17.9, eave=8.5, ridge=12.4)              # Annakapel (3/8-gesloten)
T_TAN = math.tan(math.radians(22.5))
RNG = random.Random(1225)
ROOF_SAG = []      # (u0, u1, v0, v1, z0, z1, sag, soort) voor de doorgezakte daken (zie deform)


def apse_plan(u_start, uc, vc, r):
    """Plattegrond rechthoek + 3/8-sluiting (tegen de klok in)."""
    s = r * T_TAN
    return [(u_start, vc - r), (uc + s, vc - r), (uc + r, vc - s), (uc + r, vc + s), (uc + s, vc + r), (u_start, vc + r)]


def edge_normal(a, b):
    """Buitennormaal van rand a -> b van een veelhoek tegen de klok in."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy)
    return (dy / ln, -dx / ln)


# --- geometrie ---------------------------------------------------------------------------------------
def bm_box(x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @
                        Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
    return bm


def bm_prism(plan, z0, z1):
    """Plattegrond-veelhoek (u, v), tegen de klok in, uitgerekt van z0 tot z1."""
    bm = bmesh.new()
    lo = [bm.verts.new((u, v, z0)) for u, v in plan]
    hi = [bm.verts.new((u, v, z1)) for u, v in plan]
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(hi)
    n = len(plan)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_hull(pts):
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    res = bmesh.ops.convex_hull(bm, input=bm.verts)
    for g in res.get("geom_interior", []) + res.get("geom_unused", []):
        if isinstance(g, bmesh.types.BMVert) and g.is_valid:
            bm.verts.remove(g)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def roof_uv(bm):
    """Hellende vlakken: U langs de goot, V de helling af; steile/vlakke vlakken: kubusprojectie."""
    uv = bm.loops.layers.uv.verify()
    z = Vector((0, 0, 1))
    for f in bm.faces:
        n = f.normal
        if 0.12 < abs(n.z) < 0.97:
            h = n.cross(z).normalized()
            up = h.cross(n).normalized()
            if up.z < 0:
                up = -up
            for loop in f.loops:
                p = loop.vert.co
                loop[uv].uv = (p.dot(h), -p.dot(up))
        else:
            ax = max(range(3), key=lambda i: abs(n[i]))
            ui, vi = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[ax]
            for loop in f.loops:
                loop[uv].uv = (loop.vert.co[ui], loop.vert.co[vi])


class Group:
    """Verzamelt losse stukken per materiaal in een hattem_walls.Part (afwerking via hw.finish)."""
    def __init__(self, part):
        self.p = part

    def add(self, mat, bm, uv="box"):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update()
        for f in bm.faces:
            f.material_index = 0
        (roof_uv if uv == "roof" else box_uv)(bm)
        self.p.add(mat, bm, uv=False)

    def hull(self, mat, pts):
        self.add(mat, bm_hull(pts))


# --- vensters en deuren ------------------------------------------------------------------------------
def arch_profile(w, sill, spring, kind, seg=10):
    """Omtrek in (t, z): rechthoek met spitsboog (gelijkzijdig) of rondboog, tegen de klok in vanaf links-onder."""
    pts = [(-w / 2, sill), (w / 2, sill), (w / 2, spring)]
    if kind == "spits":
        for i in range(1, seg + 1):                    # rechterboog: middelpunt links (t=-w/2), straal w
            a = math.radians(0 + 60 * i / seg)
            pts.append((-w / 2 + w * math.cos(a), spring + w * math.sin(a)))
        for i in range(1, seg):                        # linkerboog: middelpunt rechts
            a = math.radians(120 + 60 * i / seg)
            pts.append((w / 2 + w * math.cos(a), spring + w * math.sin(a)))
    else:
        for i in range(1, 2 * seg):
            a = math.radians(180 * i / (2 * seg))
            pts.append((w / 2 * math.cos(a), spring + w / 2 * math.sin(a)))
    pts.append((-w / 2, spring))
    return pts


def arch_top(t, w, spring, kind):
    """Hoogte van de boog boven punt t (|t| <= w/2)."""
    if kind == "spits":
        return spring + math.sqrt(max(w * w - (abs(t) + w / 2) ** 2, 0.0))
    return spring + math.sqrt(max((w / 2) ** 2 - t * t, 0.0))


def wall_frame(p, n):
    """Punt op de buitenkant van een muur + normaal (naar buiten, in het vlak) -> functie (t, d, z) -> 3D."""
    n = Vector((n[0], n[1], 0)).normalized()
    t = Vector((-n.y, n.x, 0))
    base = Vector((p[0], p[1], 0))
    return lambda tt, dd, zz: base + t * tt + n * dd + Vector((0, 0, zz))


def profile_prism(f, prof, d0, d1, scale=1.0):
    bm = bmesh.new()
    a = [bm.verts.new(f(t * scale, d0, z)) for t, z in prof]
    b = [bm.verts.new(f(t * scale, d1, z)) for t, z in prof]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(len(prof)):
        j = (i + 1) % len(prof)
        bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def arc_bar(g, f, pts, d0, d1, th, mat=STONE):
    """Dunne stenen boog langs een lijn van (t, z)-punten."""
    for (t0, z0), (t1, z1) in zip(pts, pts[1:]):
        dt, dz = t1 - t0, z1 - z0
        ln = math.hypot(dt, dz) or 1.0
        nt, nz = -dz / ln * th / 2, dt / ln * th / 2
        g.hull(mat, [f(t + a * nt, d, z + a * nz) for t, z in ((t0, z0), (t1, z1)) for a in (-1, 1) for d in (d0, d1)])


def nail_heads(g, f, pts, d, size=0.018):
    for t, z in pts:
        g.hull(IRON, [f(t + a * size, d + b, z + c * size) for a in (-1, 1) for b in (0.0, 0.008) for c in (-1, 1)])


class Openings:
    def __init__(self):
        self.cut = bmesh.new()          # alle snijvormen (dagkanten krijgen het materiaal van de snijvorm)
        self.cut_mats = []              # materiaal per snijvorm (volgorde = index)

    def _cutter(self, bm, mat):
        if mat not in self.cut_mats:
            self.cut_mats.append(mat)
        idx = self.cut_mats.index(mat)
        for fa in bm.faces:
            fa.material_index = idx
        box_uv(bm)
        me = bpy.data.meshes.new("tmp")
        bm.to_mesh(me)
        bm.free()
        self.cut.from_mesh(me)
        bpy.data.meshes.remove(me)

    def window(self, g, p, n, w, sill, spring, kind="spits", depth=0.55, mullion=None, back=GLASS, reveal=STONE,
               splay=0.1):
        f = wall_frame(p, n)
        prof = arch_profile(w, sill, spring, kind)
        self._cutter(profile_prism(f, prof, 0.3, -depth), reveal)
        if splay > 0:                                   # schuin uitlopende dagkant (v3)
            big = arch_profile(w + 2 * splay, sill, spring, kind)
            self._cutter(bm_hull([f(t, d, z) for t, z in big for d in (0.3, 0.0)] +
                                 [f(t, -splay * 1.4, z) for t, z in prof]), reveal)
        if back == "galm":                              # galmborden: schuine planken, naar buiten aflopend
            self.louvres(g, f, w, sill, spring, kind, depth)
        else:
            g.add(back, profile_prism(f, prof, -depth + 0.06, -depth + 0.02, 0.99))
            if back == GLASS:                           # ijzeren brugstaven (zadelstaven) voor het glas
                z = sill + 0.45
                while z < spring + 0.2:
                    g.hull(IRON, [f(t, d, zz) for t in (-w / 2 - 0.02, w / 2 + 0.02) for d in (-depth + 0.065, -depth + 0.082)
                                  for zz in (z - 0.009, z + 0.009)])
                    z += RNG.uniform(0.5, 0.6)
        if mullion is None:
            mullion = w > 1.3
        if mullion:
            top = spring + (w * 0.433 if kind == "spits" else w * 0.35)
            g.hull(STONE, [f(t, d, z) for t in (-0.07, 0.07) for d in (-depth + 0.02, -depth + 0.18) for z in (sill, top)])
            if kind == "spits" and w > 1.3:          # eenvoudig maaswerk: twee spitsboogjes onder de grote boog
                for side in (-1, 1):
                    sub = arch_profile(w / 2, spring, spring, "spits", 8)[2:-1]
                    arc_bar(g, f, [(t + side * w / 4, z) for t, z in sub], -depth + 0.18, -depth + 0.04, 0.09)
                # oculus (rondje) in de top tussen de boogjes
                rc, zc = w * 0.16, spring + w * 0.62
                ring = [(rc * math.cos(a * math.pi / 8), zc + rc * math.sin(a * math.pi / 8)) for a in range(17)]
                arc_bar(g, f, ring, -depth + 0.18, -depth + 0.04, 0.07)
        # lekdorpel: licht scheef, niet overal even lang
        tilt = RNG.uniform(-0.012, 0.012)
        lw = w / 2 + RNG.uniform(0.07, 0.13)
        g.hull(STONE, [f(t, d, z + (tilt if t > 0 else -tilt)) for t in (-lw, lw) for d in (-0.02, 0.13)
                       for z in (sill - 0.13, sill - 0.01)] + [f(t, -0.02, sill + 0.03) for t in (-lw, lw)])

    def louvres(self, g, f, w, sill, spring, kind, depth):
        z = sill + 0.08
        while z < spring + w * 0.3:
            hw_ = min(w / 2, (arch_top(0, w, spring, kind) - z) * 3.0 if z > spring else w / 2) - 0.01
            if hw_ > 0.08:
                g.hull(OAK, [f(t, d, zz) for t in (-hw_, hw_) for d, zz in ((-depth + 0.38, z + 0.2), (-depth + 0.36, z + 0.23),
                                                                                 (-depth + 0.1, z), (-depth + 0.12, z - 0.02))])
            z += 0.2
        g.add(OAK, profile_prism(f, arch_profile(w, sill, spring, kind), -depth + 0.06, -depth + 0.02, 0.99))

    def door(self, g, p, n, w, spring, kind="rond", depth=0.8):
        f = wall_frame(p, n)
        prof = arch_profile(w, 0.0, spring, kind)
        self._cutter(profile_prism(f, prof, 0.3, -depth), STONE)
        big = arch_profile(w + 0.3, 0.0, spring, kind)          # schuine dagkant (iets dieper dan bij vensters)
        self._cutter(bm_hull([f(t, d, z) for t, z in big for d in (0.3, 0.0)] + [f(t, -0.22, z) for t, z in prof]), STONE)
        # deur van losse eiken planken (ongelijk breed, kieren), ijzeren hengsels met spijkers
        back = -depth + 0.02
        n_pl = max(3, round(w / 0.26))
        edges = [-w / 2] + [-w / 2 + w * (i + RNG.uniform(-0.18, 0.18)) / n_pl for i in range(1, n_pl)] + [w / 2]
        for a, b in zip(edges, edges[1:]):
            a2, b2 = a + 0.004, b - 0.004
            th = RNG.uniform(0.05, 0.065)
            ts = [a2 + (b2 - a2) * k / 4 for k in range(5)]
            pts = [f(t, d, 0.0) for t in (a2, b2) for d in (back, back + th)]
            pts += [f(t, d, arch_top(t, w, spring, kind) * 0.995 - 0.01) for t in ts for d in (back, back + th)]
            g.hull(OAK, pts)
        face = back + 0.065
        hinge_z = [0.45, spring * 0.5, spring - 0.1] if spring > 2.5 else [0.4, spring - 0.3]
        side = RNG.choice((-1, 1))
        for z in hinge_z:
            L = w * RNG.uniform(0.62, 0.78)
            t0, t1 = (-w / 2, -w / 2 + L) if side < 0 else (w / 2 - L, w / 2)
            g.hull(IRON, [f(t, d, zz) for t in (t0, t1) for d in (face, face + 0.012) for zz in (z - 0.035, z + 0.035)])
            tip = t1 if side < 0 else t0                          # gespleten (lelie)einde
            for dz in (-0.07, 0.07):
                g.hull(IRON, [f(tip + side * 0.02, d, z) for d in (face, face + 0.012)] +
                       [f(tip - side * 0.06, d, z + dz) for d in (face, face + 0.012)] +
                       [f(tip - side * 0.03, d, z + dz * 0.6) for d in (face, face + 0.012)])
            nail_heads(g, f, [(t0 + (t1 - t0) * k / 5, z) for k in range(1, 5)], face + 0.012)
        ring_t = -side * w * 0.3
        rz = min(1.05, spring * 0.45)
        ring = [(ring_t + 0.06 * math.sin(a * math.pi / 6), rz - 0.06 + 0.06 * math.cos(a * math.pi / 6)) for a in range(13)]
        arc_bar(g, f, ring, face, face + 0.014, 0.014, IRON)
        # drempel van zandsteen, uitgesleten in het midden
        pts = []
        for t in (-w / 2 - 0.3, -w / 4, 0.0, w / 4, w / 2 + 0.3):
            wear = 0.025 * (1 - (2 * t / (w + 0.6)) ** 2)
            pts += [f(t, d, z) for d in (-0.15, 0.6) for z in (-0.3, 0.12 - wear)]
        for i in range(4):
            g.hull(STONE, pts[i * 4:i * 4 + 8])
        EXTRA_UCX.append([f(t, d, z) for t in (-w / 2 - 0.3, w / 2 + 0.3) for d in (0.0, 0.6) for z in (-0.3, 0.12)])
        return (f(0, 0, 0), w)

    def putlog(self, p, n, t, z, mat, s=0.10):
        """Steigergat: klein vierkant gat in de muur (de steigerbalken zaten erin tijdens de bouw).
        2026-11-27 (feedback 46 "rare vierkante gaten in de toren"): 10 cm i.p.v. 14, 12 cm diep i.p.v. 30, minder."""
        f = wall_frame(p, n)
        s1 = s * RNG.uniform(0.85, 1.1)
        self._cutter(bm_hull([f(tt, d, zz) for tt in (t - s1 / 2, t + s1 / 2) for d in (0.3, -0.12)
                              for zz in (z - s1 / 2, z + s1 / 2)]), mat)


def cut_object(ob, cutter_ob, solver, self_intersect=False):
    mod = ob.modifiers.new("ramen", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = cutter_ob
    mod.solver = solver
    if self_intersect:
        mod.use_self = True
    if hasattr(mod, "material_mode"):
        mod.material_mode = "TRANSFER"
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)


def absorb(ob, part):
    """Gesneden muurobject per materiaal in de Part zetten (dagkanten hebben het materiaal van de snijvorm)."""
    me = ob.data
    for idx, m in enumerate(me.materials):
        bm = bmesh.new()
        bm.from_mesh(me)
        dead = [f for f in bm.faces if f.material_index != idx]
        if dead:
            bmesh.ops.delete(bm, geom=dead, context="FACES")
        if not bm.faces:
            bm.free()
            continue
        for f in bm.faces:
            f.material_index = 0
        part.add(m.name.split(".")[0], bm, uv=True, recalc=False)    # boolean-normalen kloppen al (dagkanten!)
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.meshes.remove(me)


# --- onderdelen -------------------------------------------------------------------------------------
EXTRA_UCX = []   # losse collisionvormen (steunberen, traptreden, plint), aangevuld door de onderdelen


def buttress(g, p, n, h, width=0.9, depth=1.1, mat=BRICK):
    """Steunbeer met één versprong en schuine afdekkingen (iets ongelijk per beer)."""
    f = wall_frame(p, n)
    h = h + RNG.uniform(-0.15, 0.1)
    h1 = h * RNG.uniform(0.52, 0.58)
    w = width / 2
    d2 = depth * 0.65
    # schuine kant alleen voor de bovenste trap (tot d2), daarachter vlak onder de bovenste trap: liep eerst tot de muur
    # door, zodat de afdekking als losse schuine strook naast de bovenste trap omhoog stak (BugIt kerk 2026-11-19)
    hs = h1 + 0.55 * (depth - d2)
    lower = [f(t, d, z) for t in (-w, w) for d, z in ((-0.3, PLINTH), (depth, PLINTH), (depth, h1), (d2, hs), (-0.3, hs))]
    g.hull(mat, lower)
    upper = [f(t, d, z) for t in (-w * 0.9, w * 0.9) for d, z in ((-0.3, h1), (d2, h1), (d2, h), (-0.3, h + 0.9 * d2))]
    g.hull(mat, upper)
    EXTRA_UCX.append(lower)     # beer apart in de collision (anders loop je erdoorheen)
    EXTRA_UCX.append(upper)
    # zandstenen afdekking op de schuine kant (twee blokken per trap), overal even dik: was een wig die naar achteren
    # tot nul dikte uitliep en 3 cm buiten de beer stak -> van opzij een losse schuine plank (BugIt kerk 2026-11-19)
    for (dd, zz, w_, slope, d_end) in ((depth, h1, w, 0.55, d2 - 0.02),
                                       (d2, h, w * 0.9, 0.9 * d2 / (d2 + 0.3), -0.25)):
        def zt(d):
            return zz + slope * (dd - d)
        for t0, t1 in ((-w_ - 0.02, 0.002), (0.002, w_ + 0.02)):
            tl = RNG.uniform(-0.01, 0.01)
            g.hull(STONE, [f(t, d, z + tl) for t in (t0, t1)
                           for d, z in ((dd + 0.05, zt(dd) - 0.07), (dd + 0.05, zt(dd) + 0.06),
                                        (d_end, zt(d_end) + 0.06), (d_end, zt(d_end) - 0.02))])
    # plint om de beer (waterlijst)
    plinth_piece(g, f, -w - 0.1, w + 0.1, STONE, dmax=depth + 0.1, d0=depth - 0.2)


def plinth_piece(g, f, t0, t1, mat, e=0.13, z_top=0.32, dmax=None, d0=-0.3):
    """Plint met afgeschuinde waterlijst: van PLINTH tot z_top uitstekend (e), daarna schuin terug tot de muur."""
    front = e if dmax is None else dmax
    back = 0.0 if dmax is None else dmax - e
    g.hull(mat, [f(t, d, z) for t in (t0, t1) for d, z in ((d0, PLINTH), (front, PLINTH), (front, z_top),
                                                             (back, z_top + 0.16), (d0, z_top + 0.16))])


def plinth_edge(g, a, b, mat=STONE, gaps=(), ucx=True):
    """Plint langs de rand a -> b (veelhoek tegen de klok in), met openingen bij deuren (t-bereiken langs de rand)."""
    nrm = edge_normal(a, b)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    f = wall_frame(mid, nrm)
    # wall_frame: t loopt langs (-n.y, n.x); a ligt op t = -L/2 of +L/2
    ta = (Vector((a[0] - mid[0], a[1] - mid[1], 0))).dot(Vector((-nrm[1], nrm[0], 0)))
    lo, hi = sorted((ta, -ta))
    cuts = [(lo - 0.13, hi + 0.13)]
    for g0, g1 in gaps:
        nxt = []
        for c0, c1 in cuts:
            if g1 <= c0 or g0 >= c1:
                nxt.append((c0, c1))
                continue
            if g0 > c0:
                nxt.append((c0, g0))
            if g1 < c1:
                nxt.append((g1, c1))
        cuts = nxt
    for c0, c1 in cuts:
        # in stukken van ~3 m: dan buigt de plint mee met de vervorming en wisselt de hoogte iets
        n = max(1, int((c1 - c0) / 3.0))
        for k in range(n):
            s0, s1 = c0 + (c1 - c0) * k / n, c0 + (c1 - c0) * (k + 1) / n
            plinth_piece(g, f, s0, s1, mat, z_top=0.32 + RNG.uniform(-0.015, 0.015))
            if ucx:
                EXTRA_UCX.append([f(t, d, z) for t in (s0, s1) for d in (-0.2, 0.13) for z in (PLINTH, 0.48)])
    return L


def cornice_edge(g, a, b, z, mat=BRICK, ext=0.0, step=0.62, skip=()):
    """Gootlijst onder de dakrand: uitkragende laag met klossen eronder (niet boven de vensters: skip = [(u, v, half)])."""
    nrm = edge_normal(a, b)
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    f = wall_frame(mid, nrm)
    tdir = (-nrm[1], nrm[0])
    skip_t = [((u - mid[0]) * tdir[0] + (v - mid[1]) * tdir[1], h) for u, v, h in skip]
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    t0, t1 = -L / 2 - ext, L / 2 + ext
    g.hull(mat, [f(t, d, zz) for t in (t0, t1) for d, zz in ((-0.2, z - 0.3), (0.06, z - 0.3), (0.16, z - 0.12),
                                                             (0.16, z), (-0.2, z))])
    n = max(1, int((t1 - t0) / step))
    for k in range(n):
        tc = t0 + (k + 0.5) * (t1 - t0) / n
        if any(abs(tc - st) < h for st, h in skip_t):
            continue
        g.hull(mat, [f(t, d, zz) for t in (tc - 0.07, tc + 0.07) for d, zz in ((-0.05, z - 0.62), (0.03, z - 0.62),
                                                                              (0.12, z - 0.3), (-0.05, z - 0.3))])


def saddle_roof(g, u0, u1, v0, v1, eave, ridge, over=0.45, gable_over=0.25, mat=SLATE, hip_plan=None, sag=0.0,
                cap=True):
    """Zadeldak: goot op v0/v1 (met overstek), nok in het midden; optioneel een schilddak boven een
    3/8-sluiting (hip_plan = punten van de sluiting op gootniveau, apex boven het middelpunt)."""
    vm = (v0 + v1) / 2
    hw_ = (v1 - v0) / 2
    slope = (ridge - eave) / hw_
    ez = eave - over * slope
    if not hip_plan:
        thick = 0.18
        for side in (-1, 1):
            ve = vm + side * (hw_ + over)
            dv, dz = vm - ve, ridge - ez
            ln = math.hypot(dv, dz)
            nv, nz = -dz / ln * side * -1, abs(dv) / ln          # normaal naar buiten/boven
            if nv * side < 0:
                nv = -nv
            pts = [(u, v - nv * t, z - nz * t) for u in (u0 - gable_over, u1 + gable_over)
                   for v, z in ((ve, ez), (vm, ridge + thick * 0.6)) for t in (0.0, thick)]
            g.add(mat, bm_hull(pts), uv="roof")
        if cap:                                      # loden nokvorst
            zr = ridge + thick * 0.6
            g.hull(IRON, [(u, v, z) for u in (u0 - gable_over - 0.02, u1 + gable_over + 0.02)
                          for v, z in ((vm - 0.11, zr - 0.06), (vm + 0.11, zr - 0.06), (vm - 0.05, zr + 0.05),
                                       (vm + 0.05, zr + 0.05), (vm, zr + 0.07))])
        if sag:
            ROOF_SAG.append((u0 - gable_over, u1 + gable_over, v0 - over, v1 + over, eave - 0.8, ridge + 0.4, sag, "nok"))
        return
    pts = []
    for u in (u0 - gable_over, u1):
        pts += [(u, v0 - over, ez), (u, v1 + over, ez), (u, vm, ridge)]
    uc, vc, r = hip_plan
    s = (r + over) * T_TAN
    for a, b in ((uc + s, vc - r - over), (uc + r + over, vc - s), (uc + r + over, vc + s), (uc + s, vc + r + over)):
        pts.append((a, b, ez))
    pts.append((uc, vm, ridge))
    g.add(mat, bm_hull(pts), uv="roof")
    if cap:
        g.hull(IRON, [(u, v, z) for u in (u0 - gable_over - 0.02, uc) for v, z in
                      ((vm - 0.1, ridge - 0.05), (vm + 0.1, ridge - 0.05), (vm, ridge + 0.07))])


def lean_to(g, u0, u1, v_out, v_wall, eave, top, over=0.4, sag=0.0):
    sgn = 1 if v_out > v_wall else -1
    slope = (top - eave) / abs(v_out - v_wall)
    ez = eave - over * slope
    pts = [(u, v, z) for u in (u0 - 0.2, u1 + 0.2) for v, z in ((v_out + sgn * over, ez), (v_wall, top), (v_wall, ez))]
    g.add(SLATE, bm_hull(pts), uv="roof")
    if sag:
        vlo, vhi = sorted((v_out + sgn * (over + 0.05), v_wall - sgn * 0.05))
        ROOF_SAG.append((u0 - 0.2, u1 + 0.2, vlo, vhi, ez, top, sag, "spant"))


def gable_wall(g, u0, u1, v0, v1, eave, ridge, mat=BRICK):
    vm = (v0 + v1) / 2
    g.hull(mat, [(u, v, z) for u in (u0, u1) for v, z in ((v0, eave), (v1, eave), (vm, ridge))])


def iron_cross(g, x, y, z, h=1.3, yaw=0.0, arm=0.36):
    c, s = math.cos(yaw), math.sin(yaw)

    def P(a, b, zz):
        return (x + a * c - b * s, y + a * s + b * c, zz)
    g.hull(IRON, [P(a, b, zz) for a in (-0.025, 0.025) for b in (-0.025, 0.025) for zz in (z - 0.3, z + h)])
    za = z + h * 0.68
    g.hull(IRON, [P(a, b, zz) for a in (-0.02, 0.02) for b in (-arm, arm) for zz in (za - 0.025, za + 0.025)])
    for b, zz in ((0.0, z + h), (arm, za), (-arm, za)):                 # bolletjes aan de uiteinden
        g.hull(IRON, [P(0.045 * math.cos(k * math.pi / 3), b + 0.045 * math.sin(k * math.pi / 3), zz + dz)
                      for k in range(6) for dz in (-0.04, 0.04)])
    g.hull(IRON, [P(0.09 * math.cos(k * math.pi / 4), 0.09 * math.sin(k * math.pi / 4), zz)        # bol op de voet
                  for k in range(8) for zz in (z - 0.02, z + 0.14)] + [P(0, 0, z + 0.2), P(0, 0, z - 0.08)])


ROOSTER = [(-0.30, 0.00), (0.18, 0.00), (0.22, 0.06), (0.15, 0.13), (0.19, 0.24), (0.26, 0.30), (0.30, 0.31),
           (0.25, 0.35), (0.22, 0.42), (0.17, 0.38), (0.14, 0.33), (0.07, 0.22), (-0.06, 0.18), (-0.15, 0.24),
           (-0.21, 0.44), (-0.27, 0.40), (-0.31, 0.30), (-0.34, 0.16), (-0.28, 0.06)]


def weathercock(g, x, y, z, yaw=0.0, size=1.4):
    """Haan op een stang met bol en windwijzer-kruis (N/O/Z/W-armen weggelaten)."""
    c, s = math.cos(yaw), math.sin(yaw)

    def P(a, b, zz):
        return (x + a * c - b * s, y + a * s + b * c, zz)
    g.hull(IRON, [P(a, b, zz) for a in (-0.02, 0.02) for b in (-0.02, 0.02) for zz in (z - 0.3, z + 1.1)])
    g.hull(IRON, [P(0.11 * math.cos(k * math.pi / 4), 0.11 * math.sin(k * math.pi / 4), zz)
                  for k in range(8) for zz in (z + 0.3, z + 0.48)] + [P(0, 0, z + 0.53), P(0, 0, z + 0.25)])
    bm = bmesh.new()
    zb = z + 0.95
    a = [bm.verts.new(P(px * size, -0.012, zb + pz * size)) for px, pz in ROOSTER]
    b = [bm.verts.new(P(px * size, 0.012, zb + pz * size)) for px, pz in ROOSTER]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(len(a)):
        j = (i + 1) % len(a)
        bm.faces.new((a[i], b[i], b[j], a[j]))
    g.add(IRON, bm)


def roof_turret(g, u, v, ridge):
    """Dakruiter op de nok van het schip: leien voet, open achtkantige lantaarn met klokje, leien spits, haan."""
    def ring(r, z, n=8, rot=math.pi / 8):
        return [(u + r * math.cos(rot + k * 2 * math.pi / n), v + r * math.sin(rot + k * 2 * math.pi / n), z) for k in range(n)]
    zb = ridge + 0.9
    g.hull(SLATE, ring(0.95, ridge - 2.4) + ring(0.95, zb))                       # voet (steekt in het dak)
    g.hull(OAK, ring(1.08, zb) + ring(1.08, zb + 0.14))                          # onderdorpel
    posts = ring(0.86, 0)
    for px, py, _ in posts:
        g.hull(OAK, [(px + a, py + b, z) for a in (-0.06, 0.06) for b in (-0.06, 0.06) for z in (zb + 0.14, zb + 1.9)])
    for k in range(8):                                                           # borstwering tussen de stijlen
        (ax, ay, _), (bx, by, _) = posts[k], posts[(k + 1) % 8]
        g.hull(OAK, [(x, y, z) for x, y in ((ax, ay), (bx, by)) for z in (zb + 0.14, zb + 0.55)] +
               [(x * 0.97 + u * 0.03, y * 0.97 + v * 0.03, z) for x, y in ((ax, ay), (bx, by)) for z in (zb + 0.14, zb + 0.55)])
    g.hull(IRON, ring(0.06, zb + 1.85, 6) + ring(0.06, zb + 1.7, 6))                 # klokje aan een beugel
    g.hull(IRON, ring(0.24, zb + 0.95, 12) + ring(0.15, zb + 1.5, 12) + ring(0.1, zb + 1.7, 12))
    g.hull(OAK, ring(1.1, zb + 1.9) + ring(1.1, zb + 2.08))                      # bovendorpel
    apex = zb + 2.08 + 4.2
    g.add(SLATE, bm_hull(ring(1.18, zb + 2.0) + [(u, v, apex)]), uv="roof")      # spits
    weathercock(g, u, v, apex - 0.15, yaw=0.4, size=1.2)


def tuff_blocks(g, p, n, width, z0, z1, avoid, count):
    """Ruwe, uitstekende tufblokken op een torenvlak (avoid = (t0, t1, z0, z1)-rechthoeken met openingen)."""
    f = wall_frame(p, n)
    lim = width / 2 - 0.75
    made = 0
    tries = 0
    while made < count and tries < count * 6:
        tries += 1
        t, zc = RNG.uniform(-lim, lim), RNG.uniform(z0, z1)
        w, h, d = RNG.uniform(0.32, 0.7), RNG.uniform(0.18, 0.3), RNG.uniform(0.015, 0.045)
        if any(a0 - w / 2 - 0.1 < t < a1 + w / 2 + 0.1 and b0 - h / 2 - 0.1 < zc < b1 + h / 2 + 0.1 for a0, a1, b0, b1 in avoid):
            continue
        pts = []
        for su in (-1, 1):
            for sz in (-1, 1):
                z = zc + sz * h / 2
                pts.append(f(t + su * w / 2, -0.04, z))
                pts.append(f(t + su * (w / 2 - RNG.uniform(0.02, 0.05)), d * RNG.uniform(0.7, 1.0), z - sz * RNG.uniform(0.02, 0.04)))
        g.hull(TUF, pts)
        made += 1


def build(out=OUT):
    EXTRA_UCX.clear()
    ROOF_SAG.clear()
    reset_scene()
    for name, rgb in {**hw.MAT_RGB, GLASS: (0.05, 0.07, 0.06)}.items():
        MATS[name] = material(name, rgb)
    coll = hw.new_asset(NAME, Vector((0.0, 0.0, 0.0)))
    part = hw.Part()
    g = Group(part)
    op = Openings()
    walls = []                                       # (bmesh, materiaal) die vensters krijgen

    T, N, C, NC, SC = TOWER, NAVE, CHOIR, N_CHAPEL, S_CHAPEL
    # schip: zijbeuken (lage romp) + lichtbeuk (middenschip)
    walls.append((bm_box(N["u0"], N["u1"], N["vs"], N["vn"], PLINTH, N["aisle_eave"]), BRICK))
    walls.append((bm_box(N["u0"], N["u1"], N["cs"], N["cn"], N["aisle_eave"] - 0.2, N["eave"]), BRICK))
    gable_wall(g, N["u0"], N["u0"] + 0.9, N["cs"], N["cn"], N["eave"] - 0.01, N["ridge"])
    gable_wall(g, N["u1"] - 0.9, N["u1"], N["cs"], N["cn"], N["eave"] - 0.01, N["ridge"])
    saddle_roof(g, N["u0"], N["u1"], N["cs"], N["cn"], N["eave"], N["ridge"], sag=0.11)
    lean_to(g, N["u0"], N["u1"], N["vs"], N["cs"], N["aisle_eave"], N["lean_top"], sag=0.07)
    lean_to(g, N["u0"], N["u1"], N["vn"], N["cn"], N["aisle_eave"], N["lean_top"], sag=0.07)
    bay = (N["u1"] - N["u0"]) / BAYS
    for v in (N["vs"], N["vn"], N["cs"], N["cn"]):
        a, b = ((N["u0"], v), (N["u1"], v)) if v < 0 else ((N["u1"], v), (N["u0"], v))
        z = (N["aisle_eave"] if v in (N["vs"], N["vn"]) else N["eave"]) - 0.12
        cornice_edge(g, a, b, z, skip=[(N["u0"] + bay * (i + 0.5), v, 1.45) for i in range(BAYS)])
    door_gaps_s = []
    for i in range(BAYS):
        uc = N["u0"] + bay * (i + 0.5)
        for v, nv in ((N["vs"], -1), (N["vn"], 1)):
            if nv < 0 and i == 2:
                op.door(g, (uc, v), (0, nv), 2.0, 3.2, kind="spits", depth=0.9)          # zuidportaal
                door_gaps_s.append((uc - 1.32, uc + 1.32))
                op.window(g, (uc, v), (0, nv), 1.2, 5.6, 6.6, depth=0.45)
            else:
                op.window(g, (uc, v), (0, nv), 2.2, 2.8, 5.9)
        for v, nv in ((N["cs"], -1), (N["cn"], 1)):
            op.window(g, (uc, v), (0, nv), 1.5, N["lean_top"] + 0.4, 15.0, depth=0.45)
        if i:                                         # steunberen tussen de traveeën
            ub = N["u0"] + bay * i
            for v, nv in ((N["vs"], -1), (N["vn"], 1)):
                buttress(g, (ub, v), (0, nv), N["aisle_eave"] - 0.6)
    for v, nv in ((N["vs"], -1), (N["vn"], 1)):       # hoekberen
        buttress(g, (N["u0"] + 0.5, v), (0, nv), N["aisle_eave"] - 0.6)
        buttress(g, (N["u0"], v - nv * 0.5), (-1, 0), N["aisle_eave"] - 0.6)
    for v in (N["vs"] + 2.2, N["vn"] - 2.2):          # westgevel van de zijbeuken
        op.window(g, (N["u0"], v), (-1, 0), 1.6, 3.0, 5.8)
    # plint: zuid (in wall_frame-coördinaten t loopt bij normaal (0,-1) langs +u, midden = midden van de rand)
    mid_s = (N["u0"] + N["u1"]) / 2
    plinth_edge(g, (N["u0"], N["vs"]), (N["u1"], N["vs"]), gaps=[(a - mid_s, b - mid_s) for a, b in door_gaps_s])
    plinth_edge(g, (N["u1"], N["vn"]), (N["u0"], N["vn"]))
    plinth_edge(g, (N["u0"], N["vn"]), (N["u0"], N["vs"]))

    # koor met 3/8-sluiting
    plan = apse_plan(C["u0"], C["uc"], C["vc"], C["r"])
    walls.append((bm_prism(plan, PLINTH, C["eave"]), BRICK))
    saddle_roof(g, C["u0"] + 0.3, C["uc"], C["vc"] - C["r"], C["vc"] + C["r"], C["eave"], C["ridge"],
                hip_plan=(C["uc"], C["vc"], C["r"]))
    apse_faces = [((plan[i][0] + plan[i + 1][0]) / 2, (plan[i][1] + plan[i + 1][1]) / 2, plan[i + 1][1] - plan[i][1], plan[i][0] - plan[i + 1][0])
                  for i in (1, 2, 3)]
    for mu, mv, nu, nv in apse_faces:
        op.window(g, (mu, mv), (nu, nv), 1.8, 4.0, 11.6)
    for k in (1, 2, 3, 4):                            # steunberen op de hoeken van de sluiting
        ang = math.radians(-67.5 + 45 * (k - 1))
        buttress(g, plan[k], (math.cos(ang), math.sin(ang)), C["eave"] - 2.0)
    op.window(g, (21.0, C["vc"] + C["r"]), (0, 1), 1.8, 4.0, 11.6)
    op.window(g, (C["uc"] - 0.4, C["vc"] - C["r"]), (0, -1), 1.4, 4.0, 11.6)
    buttress(g, (C["u0"] + 12.7 + 0.5, C["vc"] + C["r"]), (0, 1), C["eave"] - 2.0)
    for i in range(5):
        plinth_edge(g, plan[i], plan[i + 1])
        cornice_edge(g, plan[i], plan[i + 1], C["eave"] - 0.12, ext=0.12 if 0 < i < 4 else 0.0)
    iron_cross(g, C["uc"] + 0.1, C["vc"], C["ridge"] + 0.05, h=1.5, yaw=0.0)

    # Mariakapel (noord, rechtgesloten)
    walls.append((bm_box(NC["u0"], NC["u1"], NC["v0"], NC["v1"], PLINTH, NC["eave"]), BRICK))
    saddle_roof(g, NC["u0"] + 0.3, NC["u1"], NC["v0"], NC["v1"], NC["eave"], NC["ridge"], gable_over=0.0, sag=0.06)
    gable_wall(g, NC["u1"] - 0.6, NC["u1"], NC["v0"], NC["v1"], NC["eave"] - 0.01, NC["ridge"])
    for u in (7.2, 13.4):
        op.window(g, (u, NC["v1"]), (0, 1), 1.8, 2.6, 5.6)
    op.window(g, (NC["u1"], (NC["v0"] + NC["v1"]) / 2), (1, 0), 2.0, 2.6, 6.0)
    for u in (NC["u0"] + 6.35, NC["u1"] - 0.4):
        buttress(g, (u, NC["v1"]), (0, 1), NC["eave"] - 0.8)
    plinth_edge(g, (NC["u1"], NC["v1"]), (NC["u0"], NC["v1"]))
    plinth_edge(g, (NC["u1"], NC["v0"]), (NC["u1"], NC["v1"]))
    cornice_edge(g, (NC["u1"], NC["v1"]), (NC["u0"], NC["v1"]), NC["eave"] - 0.12)
    # stenen afdekking op de oostgevel + kruis
    vm = (NC["v0"] + NC["v1"]) / 2
    for side in (-1, 1):
        ve = vm + side * (NC["v1"] - NC["v0"]) / 2
        g.hull(STONE, [(u, v, z) for u in (NC["u1"] - 0.65, NC["u1"] + 0.06) for v, z in
                       ((ve + side * 0.08, NC["eave"] - 0.15), (ve + side * 0.08, NC["eave"] + 0.1), (vm, NC["ridge"] + 0.25),
                        (vm, NC["ridge"] - 0.05))])
    iron_cross(g, NC["u1"] - 0.3, vm, NC["ridge"] + 0.2, h=1.1)

    # Annakapel (zuid, 3/8-gesloten)
    splan = apse_plan(SC["u0"], SC["uc"], SC["vc"], SC["r"])
    walls.append((bm_prism(splan, PLINTH, SC["eave"]), BRICK))
    saddle_roof(g, SC["u0"] + 0.3, SC["uc"], SC["vc"] - SC["r"], SC["vc"] + SC["r"], SC["eave"], SC["ridge"],
                hip_plan=(SC["uc"], SC["vc"], SC["r"]))
    for u in (7.6, 12.6):
        op.window(g, (u, SC["vc"] - SC["r"]), (0, -1), 1.8, 2.6, 5.8)
    for i in (1, 2, 3):
        a, b = splan[i], splan[i + 1]
        op.window(g, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (b[1] - a[1], a[0] - b[0]), 1.3, 2.8, 5.8)
    for k in (1, 2, 3):
        ang = math.radians(-67.5 + 45 * (k - 1))
        buttress(g, splan[k], (math.cos(ang), math.sin(ang)), SC["eave"] - 0.8)
    buttress(g, (10.1, SC["vc"] - SC["r"]), (0, -1), SC["eave"] - 0.8)
    for i in range(4):
        plinth_edge(g, splan[i], splan[i + 1])
        cornice_edge(g, splan[i], splan[i + 1], SC["eave"] - 0.12, ext=0.1 if i else 0.0)

    # toren: tufsteen (romaans) met lisenen, rondboogfries; baksteen erboven; zadeldak met leien
    walls.append((bm_box(T["u0"], T["u1"], T["v0"], T["v1"], PLINTH, T["tuff"]), TUF))
    walls.append((bm_box(T["u0"] + 0.1, T["u1"] - 0.1, T["v0"] + 0.1, T["v1"] - 0.1, T["tuff"] - 0.1, T["top"]), BRICK))
    for (a0, a1, b0, b1) in ((T["u0"] - 0.12, T["u0"] + 0.6, T["v0"] - 0.12, T["v0"] + 0.6),    # lisenen op de hoeken
                             (T["u0"] - 0.12, T["u0"] + 0.6, T["v1"] - 0.6, T["v1"] + 0.12),
                             (T["u1"] - 0.6, T["u1"] + 0.0, T["v0"] - 0.12, T["v0"] + 0.6),
                             (T["u1"] - 0.6, T["u1"] + 0.0, T["v1"] - 0.6, T["v1"] + 0.12)):
        g.add(TUF, bm_box(a0, a1, b0, b1, PLINTH, T["tuff"] - 0.9))
    tc = (T["v0"] + T["v1"]) / 2
    um = (T["u0"] + T["u1"]) / 2
    # plint van de toren (tufsteen, open bij het westportaal)
    tplan = [(T["u0"] - 0.12, T["v0"] - 0.12), (T["u1"], T["v0"] - 0.12), (T["u1"], T["v1"] + 0.12), (T["u0"] - 0.12, T["v1"] + 0.12)]
    plinth_edge(g, tplan[0], tplan[1], mat=TUF)
    plinth_edge(g, tplan[2], tplan[3], mat=TUF)
    plinth_edge(g, tplan[3], tplan[0], mat=TUF, gaps=[(-1.2, 1.2)])
    g.add(TUF, bm_box(T["u0"] - 0.15, T["u1"], T["v0"] - 0.15, T["v1"] + 0.15, T["tuff"] - 0.9, T["tuff"]))  # lijst
    for face in range(3):                             # rondboogfries (boogjes onder de lijst), W/N/Z
        for k in range(7):
            if face == 0:
                p, n = (T["u0"], T["v0"] + (k + 0.5) * (T["v1"] - T["v0"]) / 7), (-1, 0)
            elif face == 1:
                p, n = (T["u0"] + (k + 0.5) * (T["u1"] - T["u0"]) / 7, T["v1"]), (0, 1)
            else:
                p, n = (T["u0"] + (k + 0.5) * (T["u1"] - T["u0"]) / 7, T["v0"]), (0, -1)
            f = wall_frame(p, n)
            w = (T["v1"] - T["v0"]) / 7 if face == 0 else (T["u1"] - T["u0"]) / 7
            zt, zs = T["tuff"] - 0.9, T["tuff"] - 1.3 + RNG.uniform(-0.03, 0.03)
            prof = [(w / 2, zt), (-w / 2, zt)] + [(w / 2 * math.cos(math.radians(a)), zs + w / 2 * 0.7 * math.sin(math.radians(a)))
                                                   for a in range(180, -1, -20)]
            g.add(TUF, profile_prism(f, prof, 0.1, -0.05))
    op.door(g, (T["u0"], tc), (-1, 0), 1.7, 3.0, kind="rond", depth=1.0)          # westportaal
    faces = (((T["u0"], tc), (-1, 0)), ((um, T["v1"]), (0, 1)), ((um, T["v0"]), (0, -1)))
    for p, n in faces:
        op.window(g, p, n, 0.45, 7.5, 8.8, kind="rond", depth=0.6, mullion=False, reveal=TUF, splay=0.06)
        op.window(g, p, n, 0.45, 12.0, 13.3, kind="rond", depth=0.6, mullion=False, reveal=TUF, splay=0.06)
    for p, n in (((T["u0"], tc), (-1, 0)), ((um, T["v1"] - 0.1), (0, 1)), ((um, T["v0"] + 0.1), (0, -1))):
        f = wall_frame(p, n)
        for off in (-0.75, 0.75):                     # gekoppelde galmgaten met galmborden
            q = f(off, 0, 0)
            op.window(g, (q.x, q.y), n, 0.75, 19.6, 21.6, kind="rond", depth=0.7, mullion=False, back="galm",
                      reveal=BRICK, splay=0.05)
    # steigergaten (rijen, niet overal even regelmatig) en ruwe tufblokken
    for (p, n), wdt in zip(faces, (T["v1"] - T["v0"], T["u1"] - T["u0"], T["u1"] - T["u0"])):
        avoid = [(-0.6, 0.6, 7.2, 9.4), (-0.6, 0.6, 11.7, 13.9)] + ([(-1.3, 1.3, -1.0, 4.4)] if n == (-1, 0) else [])
        z = 1.9
        while z < T["tuff"] - 1.6:
            for t in (-1.75, 1.75):
                if RNG.random() < 0.5:
                    tt, zz = t + RNG.uniform(-0.08, 0.08), z + RNG.uniform(-0.05, 0.05)
                    op.putlog(p, n, tt, zz, TUF)
                    avoid.append((tt - 0.1, tt + 0.1, zz - 0.1, zz + 0.1))
            z += RNG.uniform(1.3, 1.5)
        for z in (17.4, 18.7, 23.3):
            for t in (-1.6, 0.0, 1.6):
                if RNG.random() < 0.4:
                    op.putlog(p, n, t + RNG.uniform(-0.06, 0.06), z, BRICK, s=0.09)
        tuff_blocks(g, p, n, wdt, 0.4, T["tuff"] - 1.5, avoid, 70)
    gable_wall(g, T["u0"] + 0.1, T["u0"] + 0.6, T["v0"] + 0.1, T["v1"] - 0.1, T["top"] - 0.01, T["top"] + T["roof"] - 0.3)
    gable_wall(g, T["u1"] - 0.6, T["u1"] - 0.1, T["v0"] + 0.1, T["v1"] - 0.1, T["top"] - 0.01, T["top"] + T["roof"] - 0.3)
    saddle_roof(g, T["u0"] + 0.1, T["u1"] - 0.1, T["v0"] + 0.1, T["v1"] - 0.1, T["top"], T["top"] + T["roof"], over=0.3,
                gable_over=0.15, sag=0.05)
    rz = T["top"] + T["roof"] + 0.12
    iron_cross(g, T["u0"] - 0.02, tc, rz, h=1.6, yaw=math.pi / 2, arm=0.45)
    weathercock(g, T["u1"] - 0.2, tc, rz, yaw=0.3)
    # dakruiter op het schip, boven het oostelijke travee
    roof_turret(g, N["u1"] - 2.6, (N["cs"] + N["cn"]) / 2, N["ridge"] + 0.11)

    # muren met vensters: boolean (EXACT) tegen alle snijvormen
    cut_me = bpy.data.meshes.new("cutters")
    op.cut.to_mesh(cut_me)
    op.cut.free()
    for m in op.cut_mats:
        cut_me.materials.append(MATS[m])
    cutter = bpy.data.objects.new("cutters", cut_me)
    bpy.context.scene.collection.objects.link(cutter)
    for i, (bm, mat) in enumerate(walls):
        box_uv(bm)
        me = bpy.data.meshes.new(f"{NAME}_Muur{i:02d}")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(MATS[mat])
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(ob)
        n0 = len(ob.data.polygons)
        cut_object(ob, cutter, "EXACT", self_intersect=True)
        print(f"[EW] muur {i}: {n0} -> {len(ob.data.polygons)} vlakken, materialen {[m.name for m in ob.data.materials]}")
        absorb(ob, part)
    bpy.data.objects.remove(cutter)

    # collision: grove convexe vormen (zelfde als v1) + losse stukken
    def box_pts(x0, x1, y0, y1, z0, z1):
        return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    part.ucx.append(box_pts(N["u0"], N["u1"], N["vs"], N["vn"], PLINTH, N["aisle_eave"]))
    part.ucx.append([(u, v, z) for u in (N["u0"], N["u1"]) for v, z in ((N["cs"], N["aisle_eave"]), (N["cn"], N["aisle_eave"]),
                     (N["cs"], N["eave"]), (N["cn"], N["eave"]), ((N["cs"] + N["cn"]) / 2, N["ridge"]))])
    part.ucx.append(box_pts(T["u0"], T["u1"], T["v0"], T["v1"], PLINTH, T["top"] + T["roof"]))
    part.ucx.append([(u, v, z) for u, v in plan for z in (PLINTH, C["eave"])])
    part.ucx.append(box_pts(NC["u0"], NC["u1"], NC["v0"], NC["v1"], PLINTH, NC["eave"]))
    part.ucx.append([(u, v, z) for u, v in splan for z in (PLINTH, SC["eave"])])
    part.ucx += EXTRA_UCX

    ph = [RNG.uniform(0, 6.28) for _ in range(10)]

    def noise(x, y, z, a, b):
        return 0.5 + 0.5 * math.sin(x * a + y * b + ph[0]) * math.sin(z * (a + b) * 0.8 + y * a * 0.5 + ph[1])

    def weather(co, n, mat):
        x, y, z = co
        r = 1.0 - smooth(-0.3, 1.6, z)                                   # vuil/opspattend vocht onderaan
        g_ = 0.12 * (1.0 - smooth(-0.2, 2.6, z))
        if mat == TUF:
            g_ += 0.4 * (1.0 - smooth(-0.5, 2.2, z)) + 0.18 * noise(x, y, z, 0.7, 0.9)
            r += 0.25 * noise(x, y, z, 0.35, 0.5)                          # zwarte korst op tufsteen
        if mat == SLATE:
            g_ = 0.1 + 0.22 * noise(x, y, z, 0.5, 0.45) + 0.25 * clamp(n.y * 1.5) * (1.0 - smooth(10.0, 26.0, z))
            r = 0.15 * noise(x, y, z, 0.2, 0.3)
        elif mat in (OAK, IRON, GLASS):
            g_, r = 0.05, 0.25 if mat != OAK else 0.45 * (1.0 - smooth(0.0, 2.5, z))
        else:
            if n.z > 0.5 and z > 0.8:                                   # dorpels, afdekkingen, plint
                g_ = max(g_, 0.35 + 0.2 * noise(x, y, z, 1.1, 0.7))
            g_ += 0.14 * noise(x, y, z, 0.45, 0.3)
            g_ += 0.22 * clamp(n.y) * (1.0 - smooth(1.0, 12.0, z))     # noordkant (Y+) natter en groener
            r += 0.12 * noise(x, y, z, 0.3, -0.5)
        return (clamp(r), clamp(g_), 0.0, AGE)

    def deform(co):
        x, y, z = co
        for u0, u1, v0, v1, z0, z1, sag, kind in ROOF_SAG:
            if u0 - 0.05 <= x <= u1 + 0.05 and v0 <= y <= v1 and z0 <= z <= z1:
                xn = clamp((x - u0) / (u1 - u0))
                f = clamp((z - z0) / (z1 - z0))
                if kind == "spant":
                    f = 4 * f * (1 - f)
                z -= sag * math.sin(math.pi * xn) * f
                break
        k = smooth(0.3, 4.0, z)
        a = 0.045
        return Vector((x + a * k * math.sin(y * 0.31 + z * 0.27 + ph[5]),
                       y + a * k * math.sin(x * 0.23 + z * 0.29 + ph[6]),
                       z + 0.03 * smooth(4.0, 9.0, z) * math.sin(x * 0.41 + y * 0.37 + ph[7])))

    # snijraster in drie richtingen (~1,5 m): vlakken met gaten krijgen dan geen lange dunne driehoeken, die na de
    # vervorming als schaduwvegen zichtbaar werden (gezien bij de steigergaten in de toren)
    cuts_z = (-0.3, 0.6) + tuple(1.6 + 1.4 * k for k in range(20))
    cuts_x = tuple(-29.0 + 1.5 * k for k in range(37))
    # alleen de grote vlakken snijden; kleine stukken (maaswerk, dorpels, ijzer, hout) hebben genoeg hoekpunten en
    # kregen anders tienduizenden splinters zonder oppervlak
    # (zandsteen alleen horizontaal: de dagkanten zitten vast aan de baksteen en moeten met de vervorming meebuigen)
    small, stone = hw.Part(), hw.Part()
    for mat in (OAK, IRON, GLASS):
        if mat in part.bms:
            small.bms[mat] = part.bms.pop(mat)
    stone.bms[STONE] = part.bms.pop(STONE)
    for bm in part.bms.values():
        for k in range(18):
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=(0, -12.6 + 1.5 * k, 0), plane_no=(0, 1, 0))
    hw.finish(part, coll, weather, cuts_z, deform=deform, cuts_x=cuts_x, mid_cut=False)
    hw.finish(stone, coll, weather, cuts_z, deform=deform, mid_cut=False)
    hw.finish(small, coll, weather, (), deform=deform, mid_cut=False)

    # gladde shading met scherpe randen vanaf 35 graden (2026-11-27, feedback 2026-11-26 (46) restpunt: onder de galmgaten
    # en dorpels donkere vlakken met schuine randen = platte facetten van de vervormde muur (deform, ~4 cm golf) die bij
    # lage zon elk een eigen tint kregen). Echte hoeken (dagkanten, plint, dakranden) blijven scherp.
    for ob in coll.objects:
        if ob.type == "MESH" and not ob.name.startswith("UCX_"):
            ob.data.shade_smooth()
            ob.data.set_sharp_from_angle(angle=math.radians(35.0))

    dg = bpy.context.evaluated_depsgraph_get()
    tris = 0
    for ob in coll.objects:
        if ob.type == "MESH" and not ob.name.startswith("UCX_"):
            me = ob.evaluated_get(dg).to_mesh()
            tris += sum(len(pp.vertices) - 2 for pp in me.polygons)
            ob.evaluated_get(dg).to_mesh_clear()
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print(f"[EW] kerk v3 -> {out} ({tris} driehoeken, {len(part.ucx)} UCX, {len(coll.objects)} objecten)")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build(Path(argv[argv.index("--out") + 1]) if "--out" in argv else OUT)
