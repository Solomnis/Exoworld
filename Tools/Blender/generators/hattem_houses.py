"""Genereert Art/Blender/Era1500/Architecture/Hattem_Huizen.blend: één model per huis van de binnenstad van Hattem
(1535), op de maat van het perceel uit Art/Terrain/Hattem_1535/blockout.json (BAG + Tools/Terrain/build_hattem_blockout.py).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/hattem_houses.py [-- --max N]

Opbouw (referentieboek §4): bakstenen zij- en achtermuren (staand verband, plint tot 1 m onder maaiveld), aan de
straatkant een houten voorgevel (eiken stijlen en regels, planken vulling, deur, kruiskozijnen met glas-in-lood
boven en luiken onder, verdieping en topgevel steken over) of een bakstenen trapgevel; dak van riet (dik, afgeronde
nok) of holle pannen (nokvorsten); soms een schoorsteen. Lokaal: X = lengte (straat bij +X), Y = breedte, Z = omhoog,
draaipunt = midden op maaiveld. UV's op wereldmaat (1 UV = 1 m); daken: U langs de nok, V langs de helling.
Materiaalslots = Unreal-instanties: MI_Baksteen_Klein, MI_Eiken, MI_Riet, MI_Pannen, MI_GlasInLood.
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
from scale_refs import reset_scene, material, box_uv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "Art/Terrain/Hattem_1535/blockout.json"
OUT = ROOT / "Art/Blender/Era1500/Architecture/Hattem_Huizen.blend"

T_WALL = 0.33            # anderhalfsteens muur
PLINTH = -1.0            # muren lopen door tot onder het maaiveld (hellingen)
GROUND_FLOOR = 3.0       # hoog voorhuis
MATS = {}


# --- bouwstenen ------------------------------------------------------------------------------------
class Part:
    """Verzamelt geometrie per materiaal; aan het eind één object per materiaal."""
    def __init__(self):
        self.bms = {}

    def bm(self, mat):
        if mat not in self.bms:
            self.bms[mat] = bmesh.new()
        return self.bms[mat]

    def box(self, mat, x0, x1, y0, y1, z0, z1):
        if x1 - x0 < 1e-3 or y1 - y0 < 1e-3 or z1 - z0 < 1e-3:
            return
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @
                            Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
        box_uv(bm)
        self._merge(mat, bm)

    def poly_prism(self, mat, pts_yz, x0, x1, uv="box"):
        """Prisma: veelhoek in het YZ-vlak, uitgerekt van x0 tot x1."""
        bm = bmesh.new()
        a = [bm.verts.new((x0, y, z)) for y, z in pts_yz]
        b = [bm.verts.new((x1, y, z)) for y, z in pts_yz]
        bm.faces.new(list(reversed(a)))
        bm.faces.new(b)
        n = len(pts_yz)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        box_uv(bm)
        self._merge(mat, bm)

    def slab(self, mat, x0, x1, p0, p1, thick, uv_slope=True):
        """Dakvlak: rechthoek van p0 (goot) naar p1 (nok) in het YZ-vlak, dikte naar binnen; UV langs de helling."""
        bm = bmesh.new()
        p0, p1 = Vector((0, *p0)), Vector((0, *p1))
        d = (p1 - p0).normalized()
        nrm = Vector((0, -d.z, d.y)) if p1.y > p0.y else Vector((0, d.z, -d.y))   # naar buiten/boven
        if nrm.z < 0:
            nrm = -nrm
        corners = []
        for off in (Vector((0, 0, 0)), -nrm * thick):
            for p in (p0, p1):
                for x in (x0, x1):
                    corners.append(bm.verts.new(Vector((x, p.y, p.z)) + off))
        o0, o1, o2, o3, i0, i1, i2, i3 = corners
        for f in ((o0, o1, o3, o2), (i0, i2, i3, i1), (o0, o2, i2, i0), (o1, i1, i3, o3), (o0, i0, i1, o1), (o2, o3, i3, i2)):
            bm.faces.new(f)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        uvl = bm.loops.layers.uv.verify()
        length = (p1 - p0).length
        for f in bm.faces:
            for loop in f.loops:
                co = loop.vert.co
                s = (Vector((0, co.y, co.z)) - p0).dot(d)
                loop[uvl].uv = (co.x, length - s if uv_slope else s)
        self._merge(mat, bm)

    def cylinder_x(self, mat, x0, x1, y, z, r, half=False):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=r, radius2=r, depth=x1 - x0)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 4, "Y"))
        bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(((x0 + x1) / 2, y, z)))
        if half:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z - r * 0.2),
                                   plane_no=(0, 0, 1), clear_inner=True)
        box_uv(bm)
        self._merge(mat, bm)

    def hull(self, mat, pts):
        bm = bmesh.new()
        for q in pts:
            bm.verts.new(q)
        bmesh.ops.convex_hull(bm, input=bm.verts)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        box_uv(bm)
        self._merge(mat, bm)

    def _merge(self, mat, src):
        me = bpy.data.meshes.new("tmp")
        src.to_mesh(me)
        src.free()
        self.bm(mat).from_mesh(me)
        bpy.data.meshes.remove(me)

    def to_collection(self, coll):
        for mat, bm in self.bms.items():
            me = bpy.data.meshes.new(f"{coll.name}_{mat}")
            bm.to_mesh(me)
            bm.free()
            me.materials.append(MATS[mat])
            ob = bpy.data.objects.new(me.name, me)
            coll.objects.link(ob)


def window(p, xf, yc, z0, w, h, rng, shutters=True, force_open=False):
    """Kruiskozijn op de gevel (vlak xf, naar +X): eiken kozijn met kruis, glas-in-lood boven, luiken of glas onder."""
    f, d = 0.09, 0.12                       # kozijnhout, diepte
    y0, y1 = yc - w / 2, yc + w / 2
    for (a0, a1, b0, b1) in ((y0, y0 + f, z0, z0 + h), (y1 - f, y1, z0, z0 + h), (y0, y1, z0, z0 + f), (y0, y1, z0 + h - f, z0 + h),
                             (yc - f / 2, yc + f / 2, z0, z0 + h)):
        p.box("MI_Eiken", xf, xf + d, a0, a1, b0, b1)
    zt = z0 + h * 0.58                      # kalf (dwarsregel)
    p.box("MI_Eiken", xf, xf + d, y0, y1, zt - f / 2, zt + f / 2)
    p.box("MI_GlasInLood", xf - 0.02, xf + 0.03, y0 + f, y1 - f, zt, z0 + h - f)
    if shutters:
        open_ = force_open or rng.random() < 0.4
        for side, (a0, a1) in ((-1, (y0 + f, yc - f / 2)), (1, (yc + f / 2, y1 - f))):
            if open_:                        # opengeklapt luik tegen de gevel
                ww = a1 - a0
                b0 = y0 - ww - 0.02 if side < 0 else y1 + 0.02
                p.box("MI_Eiken", xf, xf + 0.04, b0, b0 + ww, z0 + f, zt)
                p.box("MI_GlasInLood", xf - 0.02, xf + 0.03, a0, a1, z0 + f, zt)
            else:
                p.box("MI_Eiken", xf + 0.02, xf + 0.06, a0, a1, z0 + f, zt)
    else:
        p.box("MI_GlasInLood", xf - 0.02, xf + 0.03, y0 + f, y1 - f, z0 + f, zt)


def door(p, xf, yc, w=1.0, h=2.1):
    p.box("MI_Eiken", xf, xf + 0.14, yc - w / 2 - 0.1, yc - w / 2, 0, h + 0.1)
    p.box("MI_Eiken", xf, xf + 0.14, yc + w / 2, yc + w / 2 + 0.1, 0, h + 0.1)
    p.box("MI_Eiken", xf, xf + 0.14, yc - w / 2 - 0.1, yc + w / 2 + 0.1, h, h + 0.12)
    p.box("MI_Eiken", xf - 0.05, xf + 0.02, yc - w / 2, yc + w / 2, 0, h)          # deur (iets terug)


def smithy_ground(p, xf, W, rng):
    """Smidse: open werkplaats op de begane grond (4,5 m diep) met haard, kap, plafond, luiken als luifel en toonbank,
    en een hoefstal (travalje) op straat om paarden te beslaan."""
    hw = W / 2
    depth = 4.5
    xb = xf - depth
    p.box("MI_Baksteen_Klein", xb, xb + 0.25, -hw, hw, PLINTH, GROUND_FLOOR)              # achterwand werkplaats
    p.box("MI_Leem", xb, xf, -hw, hw, -0.3, 0.03)                                        # aangestampte vloer
    for i in range(int(depth / 0.6)):                                                  # balken + plafond
        x = xb + 0.3 + i * 0.6
        p.box("MI_Eiken", x - 0.08, x + 0.08, -hw, hw, GROUND_FLOOR - 0.45, GROUND_FLOOR - 0.25)
    p.box("MI_Eiken", xb, xf, -hw, hw, GROUND_FLOOR - 0.25, GROUND_FLOOR - 0.2)
    # haard (gemetseld, vuur op werkhoogte) met trekkap naar de schoorsteen
    p.box("MI_Baksteen_Klein", xb + 0.25, xb + 1.45, -0.8, 0.8, 0.0, 0.8)
    p.box("MI_Leem", xb + 0.35, xb + 1.25, -0.55, 0.55, 0.8, 0.86)                       # vuurbed (as)
    p.hull("MI_Baksteen_Klein", [(xb + 0.25, s * 1.0, 1.9) for s in (-1, 1)] + [(xb + 1.65, s * 1.0, 1.9) for s in (-1, 1)] +
           [(xb + 0.25, s * 0.4, GROUND_FLOOR - 0.45) for s in (-1, 1)] + [(xb + 0.7, s * 0.4, GROUND_FLOOR - 0.45) for s in (-1, 1)])
    p.box("MI_Baksteen_Klein", xb + 1.45, xb + 1.75, -1.05, 1.05, 1.75, 1.9)              # rand van de kap
    # aambeeld op een eiken blok, bak met bluswater
    p.box("MI_Eiken", xb + 2.2, xb + 2.6, -0.2, 0.2, 0.0, 0.55)
    p.box("MI_Pannen", xb + 2.1, xb + 2.7, -0.13, 0.13, 0.55, 0.75)                      # (metaal: later eigen materiaal)
    p.box("MI_Eiken", xb + 0.4, xb + 1.0, 1.0, 1.6, 0.0, 0.5)
    # opening met twee stijlen; luiken: bovenste als luifel omhoog, onderste als toonbank omlaag (alleen rechts)
    p.box("MI_Baksteen_Klein", xf - T_WALL, xf, -hw, hw, PLINTH, 0.04)
    post = 0.22
    for y in (-hw + post / 2, hw - post / 2):
        p.box("MI_Eiken", xf - 0.04, xf + 0.14, y - post / 2, y + post / 2, 0.0, GROUND_FLOOR)
    p.box("MI_Eiken", xf - 0.04, xf + 0.18, -hw, hw, GROUND_FLOOR - 0.3, GROUND_FLOOR)
    zt = GROUND_FLOOR - 0.3
    p.hull("MI_Eiken", [(x, y, z) for y in (-hw + 0.25, hw - 0.25) for x, z in ((xf + 0.15, zt), (xf + 0.15, zt + 0.05),
                                                                              (xf + 1.15, zt - 0.45), (xf + 1.15, zt - 0.4))])
    for y in (-hw + 0.4, hw - 0.4):                                                    # schoren onder de luifel
        p.hull("MI_Eiken", [(xf + 0.14, y + d, 1.6) for d in (-0.03, 0.03)] + [(xf + 1.1, y + d, zt - 0.42) for d in (-0.03, 0.03)] +
               [(xf + 0.18, y + d, 1.6) for d in (-0.03, 0.03)])
    p.box("MI_Eiken", xf + 0.14, xf + 0.8, 0.15, hw - 0.25, 0.85, 0.9)                     # toonbank
    p.box("MI_Eiken", xf + 0.7, xf + 0.76, 0.2, 0.26, 0.0, 0.85)
    p.box("MI_Eiken", xf + 0.7, xf + 0.76, hw - 0.36, hw - 0.3, 0.0, 0.85)
    # hoefstal (travalje) op straat
    x0, x1, y0, y1 = xf + 1.6, xf + 4.0, hw - 0.7, hw + 0.3          # aan de kant weg van de herberg (buurpand -Y)
    for x in (x0, x1):
        for y in (y0, y1):
            p.box("MI_Eiken", x - 0.08, x + 0.08, y - 0.08, y + 0.08, 0.0, 2.1)
    for y in (y0, y1):
        for z in (0.95, 1.95):
            p.box("MI_Eiken", x0 - 0.1, x1 + 0.1, y - 0.06, y + 0.06, z, z + 0.12)
    for x in (x0, x1):
        p.box("MI_Eiken", x - 0.06, x + 0.06, y0 - 0.1, y1 + 0.1, 1.95, 2.07)


def inn_extras(p, xf, W, z_beam, door_y):
    """Herberg: uithangbord aan een eiken arm met schoor, een krans (hier wordt geschonken) en een bank."""
    hw = W / 2
    y0 = hw - 0.45
    p.box("MI_Eiken", xf, xf + 1.7, y0 - 0.05, y0 + 0.05, z_beam, z_beam + 0.1)              # arm
    p.hull("MI_Eiken", [(x, y0 + d, z) for d in (-0.04, 0.04) for x, z in ((xf, z_beam - 0.9), (xf + 0.07, z_beam - 0.9),
                                                                          (xf + 1.1, z_beam), (xf + 1.17, z_beam))])
    for x in (xf + 0.75, xf + 1.45):                                                     # kettinkjes
        p.box("MI_Eiken", x - 0.01, x + 0.01, y0 - 0.01, y0 + 0.01, z_beam - 0.18, z_beam)
    p.box("MI_Eiken", xf + 0.65, xf + 1.55, y0 - 0.025, y0 + 0.025, z_beam - 0.85, z_beam - 0.18)   # bord (beschildering later)
    p.box("MI_Eiken", xf + 0.62, xf + 1.58, y0 - 0.035, y0 + 0.035, z_beam - 0.88, z_beam - 0.83)
    cx, cz, r = xf + 1.62, z_beam - 0.45, 0.28                                          # krans
    for k in range(10):
        a0, a1 = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10
        p.hull("MI_Riet", [(cx + r * math.cos(a) + dx, y0 + dy, cz + r * math.sin(a))
                           for a in (a0, a1) for dx in (-0.06, 0.06) for dy in (-0.06, 0.06)] +
               [(cx + r * math.cos(a), y0, cz + r * math.sin(a) + dz) for a in (a0, a1) for dz in (-0.06, 0.06)])
    p.box("MI_Riet", cx - 0.02, cx + 0.02, y0 - 0.02, y0 + 0.02, cz + r, z_beam)
    b0, b1 = door_y + 0.9, hw - 0.3                                                     # bank tegen de gevel
    if b1 - b0 > 1.0:
        p.box("MI_Eiken", xf + 0.18, xf + 0.55, b0, b1, 0.42, 0.48)
        for y in (b0 + 0.15, b1 - 0.15):
            p.box("MI_Eiken", xf + 0.25, xf + 0.48, y - 0.04, y + 0.04, 0.0, 0.42)


def timber_front(p, L, W, E, ridge_h, rng, role=None):
    """Houten voorgevel aan +X: stijlen en regels, planken vulling, verdieping en topgevel steken over."""
    xf = L / 2
    jet1, jet2 = 0.25, 0.4                  # overstek verdieping, topgevel
    post = 0.22
    hw = W / 2
    if role == "smidse":
        smithy_ground(p, xf, W, rng)
    else:
        p.box("MI_Baksteen_Klein", xf - T_WALL, xf, -hw, hw, PLINTH, 0.35)              # stoep/plint
        # begane grond: vulling (planken) iets terug, stijlen en regels ervoor
        p.box("MI_Eiken", xf - 0.08, xf - 0.04, -hw, hw, 0.35, GROUND_FLOOR)
        for y in (-hw + post / 2, hw - post / 2):
            p.box("MI_Eiken", xf - 0.04, xf + 0.14, y - post / 2, y + post / 2, 0.0, GROUND_FLOOR)
        p.box("MI_Eiken", xf - 0.04, xf + 0.18, -hw, hw, GROUND_FLOOR - 0.3, GROUND_FLOOR)   # bovendorpel
        dy = -hw + (1.1 if role == "herberg" else 0.9)
        door(p, xf, dy, w=1.4 if role == "herberg" else 1.0)
        if W > 3.6:
            if role == "herberg":
                window(p, xf, (dy + 0.8 + hw) / 2, 0.9, min(1.8, hw - dy - 1.1), 1.7, rng, force_open=True)
            else:
                window(p, xf, (dy + 0.6 + hw) / 2, 0.9, min(1.5, hw - dy - 0.9), 1.7, rng)
        if role == "herberg":
            inn_extras(p, xf + 0.14, W, GROUND_FLOOR - 0.75, dy)
    # verdieping steekt over
    x2 = xf + jet1
    for y in (-hw, hw):                      # korbelen onder de overstek
        for yy in ((y + 0.15) if y < 0 else (y - 0.15),):
            p.box("MI_Eiken", xf, x2, yy - 0.08, yy + 0.08, GROUND_FLOOR - 0.5, GROUND_FLOOR)
    p.box("MI_Eiken", xf - 0.1, x2 + 0.05, -hw - 0.05, hw + 0.05, GROUND_FLOOR, GROUND_FLOOR + 0.25)   # vloerbalk
    p.box("MI_Eiken", x2 - 0.08, x2 - 0.04, -hw, hw, GROUND_FLOOR + 0.25, E)
    for y in (-hw + post / 2, hw - post / 2):
        p.box("MI_Eiken", x2 - 0.04, x2 + 0.12, y - post / 2, y + post / 2, GROUND_FLOOR + 0.25, E)
    p.box("MI_Eiken", x2 - 0.04, x2 + 0.14, -hw, hw, E - 0.2, E)
    n_up = max(1, int(W / 2.6))
    for i in range(n_up):
        yc = -hw + W * (i + 0.5) / n_up
        window(p, x2, yc, GROUND_FLOOR + 0.8, min(1.2, W / n_up - 0.7), 1.3, rng)
    # zijkanten van de overstek dichtmaken (planken)
    for y0, y1 in ((-hw, -hw + 0.06), (hw - 0.06, hw)):
        p.box("MI_Eiken", xf, x2, y0, y1, GROUND_FLOOR, E)
    # topgevel: driehoek van planken, steekt nog verder over
    x3 = x2 + 0.15
    tri = [(-hw - 0.05, E), (hw + 0.05, E), (0.0, E + ridge_h)]
    p.poly_prism("MI_Eiken", tri, x3 - 0.12, x3)
    p.box("MI_Eiken", x2, x3, -hw, hw, E - 0.05, E + 0.12)                          # voetregel topgevel
    window(p, x3, 0.0, E + 0.6, 0.8, 0.9, rng, shutters=True)                         # zolderluik
    return x3


def stepped_front(p, L, W, E, ridge_h, rng, role=None):
    """Bakstenen trapgevel aan +X met kruiskozijnen en een deur in een natuurstenen/houten omlijsting."""
    xf = L / 2
    hw = W / 2
    p.box("MI_Baksteen_Klein", xf - T_WALL, xf, -hw, hw, PLINTH, E)
    steps = max(3, min(6, int(ridge_h / 1.1)))
    for i in range(steps):
        z0 = E + ridge_h * i / steps
        z1 = E + ridge_h * (i + 1) / steps + 0.35
        half = hw * (1 - i / steps)
        p.box("MI_Baksteen_Klein", xf - T_WALL, xf, -half, half, z0, z1)
        p.box("MI_Baksteen_Klein", xf - T_WALL - 0.05, xf + 0.05, -half - 0.03, -half + 0.32, z1 - 0.08, z1)  # afdekking
        p.box("MI_Baksteen_Klein", xf - T_WALL - 0.05, xf + 0.05, half - 0.32, half + 0.03, z1 - 0.08, z1)
    door(p, xf, -hw + (1.15 if role == "herberg" else 1.0), w=1.4 if role == "herberg" else 1.0)
    if role == "herberg":
        inn_extras(p, xf, W, GROUND_FLOOR + 0.2, -hw + 1.15)
    n_down = max(1, int((W - 2.0) / 2.4))
    for i in range(n_down):
        yc = -hw + 2.0 + (W - 2.0) * (i + 0.5) / n_down
        window(p, xf, yc, 0.9, min(1.6, (W - 2.0) / n_down - 0.6), 1.8, rng)
    n_up = max(1, int(W / 2.6))
    for i in range(n_up):
        window(p, xf, -hw + W * (i + 0.5) / n_up, GROUND_FLOOR + 0.7, min(1.3, W / n_up - 0.7), 1.4, rng)
    window(p, xf, 0.0, E + 0.8, 0.8, 1.0, rng)
    return xf


def roof(p, L, W, E, ridge_h, kind, x_front, x_back, front_overhang):
    hw = W / 2
    over = 0.45 if kind == "riet" else 0.28
    thick = 0.38 if kind == "riet" else 0.07
    mat = "MI_Riet" if kind == "riet" else "MI_Pannen"
    slope = math.atan2(ridge_h, hw)
    gy, gz = hw + over * math.cos(slope), E - over * math.sin(slope)
    x0, x1 = x_back, x_front + front_overhang
    for side in (-1, 1):
        p.slab(mat, x0, x1, (side * gy, gz), (0.0, E + ridge_h + thick * 0.5), thick)
    if kind == "riet":
        p.cylinder_x("MI_Riet", x0, x1, 0.0, E + ridge_h + 0.05, 0.32, half=True)      # afgeronde nok
    else:
        p.cylinder_x("MI_Pannen", x0, x1, 0.0, E + ridge_h + 0.05, 0.14, half=True)    # nokvorsten


def house(h):
    rng = random.Random(h["seed"])
    L, W, E = h["length"], h["width"], h["eave"]
    ridge_h = W / 2 * math.tan(math.radians(h["pitch"]))
    p = Part()
    hw = W / 2
    # zij- en achtermuren (baksteen); de voorgevel is apart
    x_front_wall = L / 2 - (0.0 if h["facade"] == "trapgevel" else 0.1)
    for y0, y1 in ((-hw, -hw + T_WALL), (hw - T_WALL, hw)):
        p.box("MI_Baksteen_Klein", -L / 2, x_front_wall, y0, y1, PLINTH, E)
    p.box("MI_Baksteen_Klein", -L / 2, -L / 2 + T_WALL, -hw, hw, PLINTH, E)
    p.poly_prism("MI_Baksteen_Klein", [(-hw, E - 0.01), (hw, E - 0.01), (0.0, E + ridge_h)], -L / 2, -L / 2 + T_WALL)
    if h["facade"] == "trapgevel":
        xf = stepped_front(p, L, W, E, ridge_h, rng, h.get("role"))
        roof(p, L, W, E, ridge_h, h["roof"], L / 2 - T_WALL, -L / 2 + T_WALL, 0.0)
    else:
        xf = timber_front(p, L, W, E, ridge_h, rng, h.get("role"))
        roof(p, L, W, E, ridge_h, h["roof"], xf, -L / 2 - 0.25, 0.3)
    if h["chimney"]:
        if h.get("role") == "smidse":            # brede schoorsteen boven de haard (achterwand werkplaats)
            cx, sx, sy, z0 = L / 2 - 4.5 + 0.5, 0.5, 0.65, GROUND_FLOOR - 0.45
        else:
            cx, sx, sy, z0 = -L / 4, 0.35, 0.5, E
        top = E + ridge_h + 1.0
        p.box("MI_Baksteen_Klein", cx - sx, cx + sx, -sy, sy, z0, top)
        p.box("MI_Baksteen_Klein", cx - sx - 0.07, cx + sx + 0.07, -sy - 0.07, sy + 0.07, top - 0.15, top + 0.05)
    return p


def build(max_n=None):
    reset_scene()
    for name, rgb in (("MI_Baksteen_Klein", (0.45, 0.2, 0.15)), ("MI_Eiken", (0.3, 0.22, 0.15)), ("MI_Riet", (0.45, 0.4, 0.3)),
                      ("MI_Pannen", (0.6, 0.25, 0.12)), ("MI_GlasInLood", (0.05, 0.07, 0.06)),
                      ("MI_Leem", (0.6, 0.5, 0.35))):
        MATS[name] = material(name, rgb)
    data = json.loads(DATA.read_text(encoding="utf-8"))
    houses = data["houses"][:max_n] if max_n else data["houses"]
    for h in houses:
        coll = bpy.data.collections.new(f"SM_Huis_{h['id'][-6:]}")
        bpy.context.scene.collection.children.link(coll)
        coll.instance_offset = (0, 0, 0)
        house(h).to_collection(coll)
        # collision: romp en dak als twee convexe vormen
        L, W, E = h["length"], h["width"], h["eave"]
        ridge = W / 2 * math.tan(math.radians(h["pitch"]))
        for i, pts in enumerate(([(-W / 2, 0), (W / 2, 0), (W / 2, E), (-W / 2, E)], [(-W / 2, E), (W / 2, E), (0, E + ridge)])):
            bm = bmesh.new()
            a = [bm.verts.new((-L / 2, y, z)) for y, z in pts]
            b = [bm.verts.new((L / 2, y, z)) for y, z in pts]
            bmesh.ops.convex_hull(bm, input=bm.verts)
            me = bpy.data.meshes.new(f"UCX_{coll.name}_{i:02d}")
            bm.to_mesh(me); bm.free()
            ob = bpy.data.objects.new(me.name, me)
            ob.display_type = "WIRE"; ob.hide_render = True
            coll.objects.link(ob)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    print(f"[EW] {len(houses)} huizen -> {OUT}")


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
build(int(argv[argv.index("--max") + 1]) if "--max" in argv else None)
