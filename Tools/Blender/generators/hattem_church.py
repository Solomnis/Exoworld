"""Genereert Art/Blender/Era1500/Architecture/Hattem_Kerk.blend: de Grote of Sint-Andreaskerk van Hattem zoals in 1535.

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/hattem_church.py

Bronnen (referentieboek §2 en sessielog 2026-11-01):
- Plattegrond: BAG-pand 0244100000006401 (Art/Terrain/Hattem_1535/blockout.json), omgerekend naar de kerkas (AXIS_DEG).
- Spoel (1999) via nl.wikipedia: gotische **basiliek** (hoog middenschip, lagere zijbeuken), nok van het schip ~24 m,
  koor 1407 en vernieuwd tot 1504, toren romaans (~1225) met tufsteen buiten, 16,5 m hoog, verhoogd met ~8 m
  baksteen; het oorspronkelijke **zadeldak** van de toren werd pas in 1611 vervangen door de spits met lantaarn.
- Voorloopige lijst der Nederlandsche monumenten (1915): koor 3/8-gesloten, rechtgesloten Mariakapel ten noorden,
  3/8-gesloten Annakapel ten zuiden van het koor (past op de BAG-plattegrond). De traptoren is 17e-eeuws: niet in 1535.
Aannames (❓): hoogtes van zijbeuken, koor en kapellen, vensterverdeling, leien als dakbedekking, ligging van de
zuidportaal. Lokaal: X = oost langs de kerkas, Y = noord, Z = omhoog, draaipunt = middelpunt van de BAG-rechthoek
op maaiveld. UV's op wereldmaat (1 UV = 1 m); daken: U langs de goot, V de helling af.
Materiaalslots: MI_Baksteen_Groot, MI_Tufsteen, MI_Zandsteen, MI_Leien, MI_GlasInLood, MI_Eiken.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scale_refs import reset_scene, material, box_uv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Hattem_Kerk.blend"
AXIS_DEG = -3.2          # richting van de kerkas in RD (tegen de klok in vanaf oost); ook in setup_hattem_blockout.py
NAME = "SM_Kerk_Hattem"
PLINTH = -1.0
MATS = {}

# --- maten (m, lokaal) uit de BAG-plattegrond -------------------------------------------------------
TOWER = dict(u0=-28.1, u1=-22.5, v0=-1.0, v1=4.5, tuff=16.5, top=24.5, roof=6.0)
NAVE = dict(u0=-22.5, u1=4.0, vs=-8.0, vn=10.4, aisle_eave=8.5, lean_top=12.5, cs=-3.4, cn=5.8, eave=17.0, ridge=24.0)
BAYS = 5
CHOIR = dict(u0=4.0, vc=-0.1, r=4.8, uc=23.2, eave=15.0, ridge=23.0)                 # apsis: middelpunt uc
N_CHAPEL = dict(u0=4.0, u1=16.7, v0=4.7, v1=11.0, eave=8.0, ridge=11.6)            # Mariakapel (rechtgesloten)
S_CHAPEL = dict(u0=4.0, vc=-8.5, r=3.6, uc=17.9, eave=8.5, ridge=12.4)              # Annakapel (3/8-gesloten)
T_TAN = math.tan(math.radians(22.5))


def apse_plan(u_start, uc, vc, r):
    """Plattegrond rechthoek + 3/8-sluiting (tegen de klok in)."""
    s = r * T_TAN
    return [(u_start, vc - r), (uc + s, vc - r), (uc + r, vc - s), (uc + r, vc + s), (uc + s, vc + r), (u_start, vc + r)]


# --- geometrie ---------------------------------------------------------------------------------------
def bm_to_object(bm, name, mat, coll):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if isinstance(mat, str):
        me.materials.append(MATS[mat])
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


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
    """Verzamelt losse stukken per materiaal (zonder booleans)."""
    def __init__(self):
        self.parts = {}

    def add(self, mat, bm, uv="box"):
        (roof_uv if uv == "roof" else box_uv)(bm)
        me = bpy.data.meshes.new("tmp")
        bm.to_mesh(me)
        bm.free()
        self.parts.setdefault(mat, bmesh.new()).from_mesh(me)
        bpy.data.meshes.remove(me)

    def to_objects(self, coll, prefix=NAME):
        for mat, bm in self.parts.items():
            bm_to_object(bm, f"{prefix}_{mat}", mat, coll)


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


def arc_bar(g, f, pts, d0, d1, th, mat="MI_Zandsteen"):
    """Dunne stenen boog langs een lijn van (t, z)-punten."""
    for (t0, z0), (t1, z1) in zip(pts, pts[1:]):
        dt, dz = t1 - t0, z1 - z0
        ln = math.hypot(dt, dz) or 1.0
        nt, nz = -dz / ln * th / 2, dt / ln * th / 2
        g.add(mat, bm_hull([f(t + a * nt, d, z + a * nz) for t, z in ((t0, z0), (t1, z1)) for a in (-1, 1) for d in (d0, d1)]))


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

    def window(self, g, p, n, w, sill, spring, kind="spits", depth=0.55, mullion=None, back="MI_GlasInLood"):
        f = wall_frame(p, n)
        prof = arch_profile(w, sill, spring, kind)
        self._cutter(profile_prism(f, prof, 0.3, -depth), "MI_Zandsteen")
        # glas (of galmborden) achterin, met een stenen middenstijl en een lekdorpel
        g.add(back, profile_prism(f, prof, -depth + 0.06, -depth + 0.02, 0.99))
        if mullion is None:
            mullion = w > 1.3
        if mullion:
            top = spring + (w * 0.433 if kind == "spits" else w * 0.35)
            g.add("MI_Zandsteen", bm_hull([f(t, d, z) for t in (-0.07, 0.07) for d in (-depth + 0.02, -depth + 0.18) for z in (sill, top)]))
            if kind == "spits" and w > 1.3:          # eenvoudig maaswerk: twee spitsboogjes onder de grote boog
                for side in (-1, 1):
                    sub = arch_profile(w / 2, spring, spring, "spits", 8)[2:-1]
                    arc_bar(g, f, [(t + side * w / 4, z) for t, z in sub], -depth + 0.18, -depth + 0.04, 0.09)
        g.add("MI_Zandsteen", bm_hull([f(t, d, z) for t in (-w / 2 - 0.1, w / 2 + 0.1) for d in (0.0, 0.12) for z in (sill - 0.12, sill)]))

    def door(self, g, p, n, w, spring, kind="rond", depth=0.8):
        f = wall_frame(p, n)
        prof = arch_profile(w, 0.0, spring, kind)
        self._cutter(profile_prism(f, prof, 0.3, -depth), "MI_Zandsteen")
        g.add("MI_Eiken", profile_prism(f, prof, -depth + 0.1, -depth + 0.02, 0.99))
        # traptrede van zandsteen
        g.add("MI_Zandsteen", bm_box(*sorted((f(-w / 2 - 0.3, 0, 0).x, f(w / 2 + 0.3, 0.6, 0).x)),
                                     *sorted((f(-w / 2 - 0.3, 0, 0).y, f(w / 2 + 0.3, 0.6, 0).y)), -0.3, 0.12))
        EXTRA_UCX.append([f(t, d, z) for t in (-w / 2 - 0.3, w / 2 + 0.3) for d in (0.0, 0.6) for z in (-0.3, 0.12)])


def cut_object(ob, cutter_ob, solver, self_intersect=False):
    mod = ob.modifiers.new("ramen", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = cutter_ob
    mod.solver = solver
    if self_intersect:                 # snijvormen die elkaar overlappen (bijv. doorgang + valheksleuf)
        mod.use_self = True
    if hasattr(mod, "material_mode"):
        mod.material_mode = "TRANSFER"
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)


# --- onderdelen -------------------------------------------------------------------------------------
EXTRA_UCX = []   # losse collisionvormen (steunberen, traptreden, plint), aangevuld door de onderdelen


def buttress(g, p, n, h, width=0.9, depth=1.1, mat="MI_Baksteen_Groot"):
    """Steunbeer met één versprong en schuine afdekkingen."""
    f = wall_frame(p, n)
    h1 = h * 0.55
    w = width / 2
    lower = [f(t, d, z) for t in (-w, w) for d, z in ((-0.3, PLINTH), (depth, PLINTH), (depth, h1), (-0.3, h1 + 0.55 * depth))]
    g.add(mat, bm_hull(lower))
    d2 = depth * 0.65
    upper = [f(t, d, z) for t in (-w * 0.9, w * 0.9) for d, z in ((-0.3, h1), (d2, h1), (d2, h), (-0.3, h + 0.9 * d2))]
    g.add(mat, bm_hull(upper))
    EXTRA_UCX.append(lower)     # beer apart in de collision (anders loop je erdoorheen)
    EXTRA_UCX.append(upper)
    for (dd, zz) in ((depth, h1), (d2, h)):          # zandstenen afdekking op de schuine kant
        g.add("MI_Zandsteen", bm_hull([f(t, d, z) for t in (-w - 0.03, w + 0.03)
                                       for d, z in ((dd + 0.05, zz - 0.05), (dd + 0.05, zz + 0.02), (-0.25, zz + 0.55 * dd + 0.02 + (0.35 * dd if dd == d2 else 0)))]))


def saddle_roof(g, u0, u1, v0, v1, eave, ridge, over=0.45, gable_over=0.25, mat="MI_Leien", hip_plan=None):
    """Zadeldak als massief: goot op v0/v1 (met overstek), nok in het midden; optioneel een schilddak boven een
    3/8-sluiting (hip_plan = punten van de sluiting op gootniveau, apex boven het middelpunt)."""
    vm = (v0 + v1) / 2
    hw = (v1 - v0) / 2
    slope = (ridge - eave) / hw
    ez = eave - over * slope
    if not hip_plan:
        # twee dakvlakken met dikte (geen massief prisma): zo blijven de topgevels onder de overstek zichtbaar
        thick = 0.35 if mat == "MI_Riet" else 0.18
        for side in (-1, 1):
            ve = vm + side * (hw + over)
            dv, dz = vm - ve, ridge - ez
            ln = math.hypot(dv, dz)
            nv, nz = -dz / ln * side * -1, abs(dv) / ln          # normaal naar buiten/boven
            if nv * side < 0:
                nv = -nv
            pts = [(u, v - nv * t, z - nz * t) for u in (u0 - gable_over, u1 + gable_over)
                   for v, z in ((ve, ez), (vm, ridge + thick * 0.6)) for t in (0.0, thick)]
            g.add(mat, bm_hull(pts), uv="roof")
        return
    pts = []
    for u in (u0 - gable_over, u1 + (0 if hip_plan else gable_over)):
        pts += [(u, v0 - over, ez), (u, v1 + over, ez), (u, vm, ridge)]
    if hip_plan:
        uc, vc, r = hip_plan
        s = (r + over) * T_TAN
        for a, b in ((uc + s, vc - r - over), (uc + r + over, vc - s), (uc + r + over, vc + s), (uc + s, vc + r + over)):
            pts.append((a, b, ez))
        pts.append((uc, vm, ridge))
    g.add(mat, bm_hull(pts), uv="roof")


def lean_to(g, u0, u1, v_out, v_wall, eave, top, over=0.4):
    sgn = 1 if v_out > v_wall else -1
    slope = (top - eave) / abs(v_out - v_wall)
    ez = eave - over * slope
    pts = [(u, v, z) for u in (u0 - 0.2, u1 + 0.2) for v, z in ((v_out + sgn * over, ez), (v_wall, top), (v_wall, ez))]
    g.add("MI_Leien", bm_hull(pts), uv="roof")


def gable_wall(g, u0, u1, v0, v1, eave, ridge, mat="MI_Baksteen_Groot"):
    vm = (v0 + v1) / 2
    g.add(mat, bm_hull([(u, v, z) for u in (u0, u1) for v, z in ((v0, eave), (v1, eave), (vm, ridge))]))


def build():
    EXTRA_UCX.clear()
    reset_scene()
    for name, rgb in (("MI_Baksteen_Groot", (0.45, 0.2, 0.15)), ("MI_Tufsteen", (0.55, 0.52, 0.45)),
                      ("MI_Zandsteen", (0.7, 0.62, 0.45)), ("MI_Leien", (0.18, 0.19, 0.22)),
                      ("MI_GlasInLood", (0.05, 0.07, 0.06)), ("MI_Eiken", (0.3, 0.22, 0.15))):
        MATS[name] = material(name, rgb)
    coll = bpy.data.collections.new(NAME)
    bpy.context.scene.collection.children.link(coll)
    coll.instance_offset = (0, 0, 0)
    g = Group()
    op = Openings()
    walls = []                                       # (bmesh, materiaal) die vensters krijgen

    T, N, C, NC, SC = TOWER, NAVE, CHOIR, N_CHAPEL, S_CHAPEL
    # schip: zijbeuken (lage romp) + lichtbeuk (middenschip)
    walls.append((bm_box(N["u0"], N["u1"], N["vs"], N["vn"], PLINTH, N["aisle_eave"]), "MI_Baksteen_Groot"))
    walls.append((bm_box(N["u0"], N["u1"], N["cs"], N["cn"], N["aisle_eave"] - 0.2, N["eave"]), "MI_Baksteen_Groot"))
    gable_wall(g, N["u0"], N["u0"] + 0.9, N["cs"], N["cn"], N["eave"] - 0.01, N["ridge"])
    gable_wall(g, N["u1"] - 0.9, N["u1"], N["cs"], N["cn"], N["eave"] - 0.01, N["ridge"])
    saddle_roof(g, N["u0"], N["u1"], N["cs"], N["cn"], N["eave"], N["ridge"])
    lean_to(g, N["u0"], N["u1"], N["vs"], N["cs"], N["aisle_eave"], N["lean_top"])
    lean_to(g, N["u0"], N["u1"], N["vn"], N["cn"], N["aisle_eave"], N["lean_top"])
    bay = (N["u1"] - N["u0"]) / BAYS
    for i in range(BAYS):
        uc = N["u0"] + bay * (i + 0.5)
        for v, nv in ((N["vs"], -1), (N["vn"], 1)):
            if nv < 0 and i == 2:
                op.door(g, (uc, v), (0, nv), 2.0, 3.2, kind="spits", depth=0.9)          # zuidportaal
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

    # koor met 3/8-sluiting
    plan = apse_plan(C["u0"], C["uc"], C["vc"], C["r"])
    walls.append((bm_prism(plan, PLINTH, C["eave"]), "MI_Baksteen_Groot"))
    saddle_roof(g, C["u0"] + 0.3, C["uc"], C["vc"] - C["r"], C["vc"] + C["r"], C["eave"], C["ridge"],
                hip_plan=(C["uc"], C["vc"], C["r"]))
    s = C["r"] * T_TAN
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

    # Mariakapel (noord, rechtgesloten)
    walls.append((bm_box(NC["u0"], NC["u1"], NC["v0"], NC["v1"], PLINTH, NC["eave"]), "MI_Baksteen_Groot"))
    saddle_roof(g, NC["u0"] + 0.3, NC["u1"], NC["v0"], NC["v1"], NC["eave"], NC["ridge"], gable_over=0.0)
    gable_wall(g, NC["u1"] - 0.6, NC["u1"], NC["v0"], NC["v1"], NC["eave"] - 0.01, NC["ridge"])
    for u in (7.2, 13.4):
        op.window(g, (u, NC["v1"]), (0, 1), 1.8, 2.6, 5.6)
    op.window(g, (NC["u1"], (NC["v0"] + NC["v1"]) / 2), (1, 0), 2.0, 2.6, 6.0)
    for u in (NC["u0"] + 6.35, NC["u1"] - 0.4):
        buttress(g, (u, NC["v1"]), (0, 1), NC["eave"] - 0.8)

    # Annakapel (zuid, 3/8-gesloten)
    splan = apse_plan(SC["u0"], SC["uc"], SC["vc"], SC["r"])
    walls.append((bm_prism(splan, PLINTH, SC["eave"]), "MI_Baksteen_Groot"))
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

    # toren: tufsteen (romaans) met lisenen, rondboogfries; baksteen erboven; zadeldak met leien
    walls.append((bm_box(T["u0"], T["u1"], T["v0"], T["v1"], PLINTH, T["tuff"]), "MI_Tufsteen"))
    walls.append((bm_box(T["u0"] + 0.1, T["u1"] - 0.1, T["v0"] + 0.1, T["v1"] - 0.1, T["tuff"] - 0.1, T["top"]), "MI_Baksteen_Groot"))
    for (a0, a1, b0, b1) in ((T["u0"] - 0.12, T["u0"] + 0.6, T["v0"] - 0.12, T["v0"] + 0.6),    # lisenen op de hoeken
                             (T["u0"] - 0.12, T["u0"] + 0.6, T["v1"] - 0.6, T["v1"] + 0.12),
                             (T["u1"] - 0.6, T["u1"] + 0.0, T["v0"] - 0.12, T["v0"] + 0.6),
                             (T["u1"] - 0.6, T["u1"] + 0.0, T["v1"] - 0.6, T["v1"] + 0.12)):
        g.add("MI_Tufsteen", bm_box(a0, a1, b0, b1, PLINTH, T["tuff"] - 0.9))
    g.add("MI_Tufsteen", bm_box(T["u0"] - 0.25, T["u1"], T["v0"] - 0.25, T["v1"] + 0.25, PLINTH, 0.6))      # plint
    EXTRA_UCX.append([(u, v, z) for u in (T["u0"] - 0.25, T["u1"]) for v in (T["v0"] - 0.25, T["v1"] + 0.25) for z in (PLINTH, 0.6)])
    g.add("MI_Tufsteen", bm_box(T["u0"] - 0.15, T["u1"], T["v0"] - 0.15, T["v1"] + 0.15, T["tuff"] - 0.9, T["tuff"]))  # lijst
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
            zt, zs = T["tuff"] - 0.9, T["tuff"] - 1.3
            # blokje met een rondboog als onderkant: bovenhoeken + boog van links naar rechts
            prof = [(w / 2, zt), (-w / 2, zt)] + [(w / 2 * math.cos(math.radians(a)), zs + w / 2 * 0.7 * math.sin(math.radians(a)))
                                                   for a in range(180, -1, -20)]
            g.add("MI_Tufsteen", profile_prism(f, prof, 0.1, -0.05))
    tc = (T["v0"] + T["v1"]) / 2
    op.door(g, (T["u0"], tc), (-1, 0), 1.7, 3.0, kind="rond", depth=1.0)          # westportaal
    for p, n in (((T["u0"], tc), (-1, 0)), (((T["u0"] + T["u1"]) / 2, T["v1"]), (0, 1)), (((T["u0"] + T["u1"]) / 2, T["v0"]), (0, -1))):
        op.window(g, p, n, 0.45, 7.5, 8.8, kind="rond", depth=0.6, mullion=False)  # smalle romaanse lichten
        op.window(g, p, n, 0.45, 12.0, 13.3, kind="rond", depth=0.6, mullion=False)
    for p, n in (((T["u0"] - 0.0, tc), (-1, 0)), (((T["u0"] + T["u1"]) / 2, T["v1"] - 0.1), (0, 1)),
                 (((T["u0"] + T["u1"]) / 2, T["v0"] + 0.1), (0, -1))):
        f = wall_frame(p, n)
        for off in (-0.75, 0.75):                     # gekoppelde galmgaten met galmborden
            q = f(off, 0, 0)
            op.window(g, (q.x, q.y), n, 0.75, 19.6, 21.6, kind="rond", depth=0.7, mullion=False, back="MI_Eiken")
    gable_wall(g, T["u0"] + 0.1, T["u0"] + 0.6, T["v0"] + 0.1, T["v1"] - 0.1, T["top"] - 0.01, T["top"] + T["roof"] - 0.3)
    gable_wall(g, T["u1"] - 0.6, T["u1"] - 0.1, T["v0"] + 0.1, T["v1"] - 0.1, T["top"] - 0.01, T["top"] + T["roof"] - 0.3)
    saddle_roof(g, T["u0"] + 0.1, T["u1"] - 0.1, T["v0"] + 0.1, T["v1"] - 0.1, T["top"], T["top"] + T["roof"], over=0.3, gable_over=0.15)
    # smeedijzeren kruis/haan op de nok: later (rekwisieten)

    # muren met vensters: boolean (EXACT) tegen alle snijvormen
    cut_me = bpy.data.meshes.new("cutters")
    op.cut.to_mesh(cut_me)
    op.cut.free()
    for m in op.cut_mats:
        cut_me.materials.append(MATS[m])
    cutter = bpy.data.objects.new("cutters", cut_me)
    bpy.context.scene.collection.objects.link(cutter)
    solver = "EXACT"
    for i, (bm, mat) in enumerate(walls):
        box_uv(bm)
        ob = bm_to_object(bm, f"{NAME}_Muur{i:02d}", mat, coll)
        cut_object(ob, cutter, solver)
    bpy.data.objects.remove(cutter)
    g.to_objects(coll)

    # collision: grove convexe vormen
    def ucx(i, bm):
        ob = bm_to_object(bm, f"UCX_{NAME}_{i:02d}", None, coll)
        ob.display_type = "WIRE"
        ob.hide_render = True
    ucx(0, bm_box(N["u0"], N["u1"], N["vs"], N["vn"], PLINTH, N["aisle_eave"]))
    ucx(1, bm_hull([(u, v, z) for u in (N["u0"], N["u1"]) for v, z in ((N["cs"], N["aisle_eave"]), (N["cn"], N["aisle_eave"]),
                                                                         (N["cs"], N["eave"]), (N["cn"], N["eave"]), ((N["cs"] + N["cn"]) / 2, N["ridge"]))]))
    ucx(2, bm_box(T["u0"], T["u1"], T["v0"], T["v1"], PLINTH, T["top"] + T["roof"]))
    ucx(3, bm_prism(plan, PLINTH, C["eave"]))
    ucx(4, bm_box(NC["u0"], NC["u1"], NC["v0"], NC["v1"], PLINTH, NC["eave"]))
    ucx(5, bm_prism(splan, PLINTH, SC["eave"]))
    for i, pts in enumerate(EXTRA_UCX):        # steunberen, traptreden, plint toren
        ucx(6 + i, bm_hull(pts))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in coll.objects if not o.name.startswith("UCX_"))
    print(f"[EW] kerk -> {OUT} ({tris} driehoeken, {len(coll.objects)} objecten)")


if __name__ == "__main__":
    build()
