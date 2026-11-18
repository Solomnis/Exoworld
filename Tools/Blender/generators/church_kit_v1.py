"""Bouwdoos van de kerk v1 (bevroren kopie van hattem_church.py van vóór kerk v3, commit 8c597d8^).

Waarom: kerk v3 (2026-11-18) bouwde hattem_church.py om naar hattem_walls.Part/finish; daarbij verdwenen bm_to_object en
Group() zonder Part, en Openings.window/door en saddle_roof kregen nieuwe details (schuine dagkant, brugstaven,
plankendeur, loden nok). De oudere generators (props_1535, poorten, Dijkpoort, voorpoort, bolwerk, poortomgeving,
poortdelen, boerderijen) zijn op deze v1-bouwdoos gemaakt en importeren hem nu hieruit, zodat ze precies hetzelfde
blijven maken. Niet aanpassen; een generator naar v3 overzetten = overstappen op hattem_church + hattem_walls.finish.
Geen build() meer: de kerk zelf komt uit hattem_church.py.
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
