"""Genereert Art/Blender/Era1500/Architecture/Hattem_Watermolen.blend: de watermolen bij Molecaten zoals in 1535 (eigen ontwerp).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/hattem_watermill.py

Bron (referentieboek §2, [11]): Molecaten aan de Molecatense beek aan de Veluwerand; de naam ("woning bij een molen")
komt al in 1348 voor; de bestaande molen met **bovenslagrad** is van ~1597. Voor 1535 dus een eigen ontwerp in dezelfde
geest: klein molenhuis van baksteen met een rieten dak, een bovenslagrad aan de zijgevel en een houten goot op palen die
het water vanaf de hoge kant (west, de helling van de Veluwe) boven op het rad stort.
Aannames (❓): maten (9 x 6,5 m, goot 4 m hoog), rad 4,6 m doorsnede, riet, positie van rad en goot.
Lokaal: X = oost (goot komt van -X, de helling), Y = noord (het rad zit aan +Y), Z = omhoog; draaipunt = midden op maaiveld.
Het beekwater, de molenvijver en de bedding komen bij het roadmappunt "Water".
"""
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hattem_church as hc  # noqa: E402
from hattem_church import Group, Openings, bm_hull, bm_to_object, cut_object, saddle_roof, gable_wall  # noqa: E402
from hattem_church import bm_box as _bm_box  # noqa: E402
from scale_refs import reset_scene, material, box_uv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Hattem_Watermolen.blend"
NAME = "SM_Watermolen_Molecaten"
L, W, EAVE, RIDGE = 9.0, 6.5, 3.6, 8.2
PLINTH = -1.5
R = 2.3                       # straal van het rad
XW = 1.0                      # middelpunt van het rad (x)
ZW = R + 0.15                 # middelpunt (z): onderkant net boven het maaiveld (bedding volgt bij Water)
WB = 0.9                      # breedte van het rad


def bm_box(x0, x1, y0, y1, z0, z1):
    return _bm_box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))


def ring(g, yc, r_in, r_out, width, seg=28, mat="MI_Eiken"):
    """Velg van het rad: ring in het XZ-vlak rond (XW, ZW), dikte langs Y."""
    for k in range(seg):
        a0, a1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
        pts = [(XW + r * math.cos(a), y, ZW + r * math.sin(a)) for a in (a0, a1) for r in (r_in, r_out)
               for y in (yc - width / 2, yc + width / 2)]
        g.add(mat, bm_hull(pts))


def wheel(g, y0):
    """Bovenslagrad: twee velgen, spaken, emmers (schoepen tussen de velgen), as door de muur."""
    yc = y0 + WB / 2
    for y in (y0 + 0.06, y0 + WB - 0.06):
        ring(g, y, R - 0.18, R, 0.12)
        ring(g, y, 0.55, 0.75, 0.14, seg=16)
    for k in range(8):                                  # spaken
        a = math.pi * k / 4
        for y in (y0 + 0.06, y0 + WB - 0.06):
            c, s = math.cos(a), math.sin(a)
            pts = [(XW + r * c - t * s, yy, ZW + r * s + t * c) for r in (0.6, R - 0.12) for t in (-0.07, 0.07)
                   for yy in (y - 0.06, y + 0.06)]
            g.add("MI_Eiken", bm_hull(pts))
    for k in range(32):                                 # emmers: schuine planken tussen de velgen
        a = 2 * math.pi * k / 32
        b = a + 0.22
        pts = [(XW + r * math.cos(t), y, ZW + r * math.sin(t)) for r, t in ((R - 0.02, a), (R - 0.45, b))
               for y in (y0 + 0.12, y0 + WB - 0.12)]
        pts += [(XW + (R - 0.02) * math.cos(a + 0.03), y, ZW + (R - 0.02) * math.sin(a + 0.03)) for y in (y0 + 0.12, y0 + WB - 0.12)]
        g.add("MI_Eiken", bm_hull(pts))
    # bodem van de emmers (binnenring van planken)
    ring(g, yc, R - 0.5, R - 0.45, WB - 0.24, seg=32)
    # as (achtkant eiken) van het rad tot in de muur
    pts = []
    for k in range(8):
        a = 2 * math.pi * k / 8
        for y in (W / 2 - 0.5, y0 + WB + 0.35):
            pts.append((XW + 0.22 * math.cos(a), y, ZW + 0.22 * math.sin(a)))
    g.add("MI_Eiken", bm_hull(pts))
    # lager (stenen blok) aan de buitenkant op een muurtje
    g.add("MI_Zandsteen", bm_box(XW - 0.4, XW + 0.4, y0 + WB + 0.15, y0 + WB + 0.7, -0.6, ZW - 0.22))
    g.add("MI_Baksteen_Klein", bm_box(XW - R - 0.4, XW + R + 0.4, y0 + WB + 0.25, y0 + WB + 0.6, PLINTH, 0.45))


def flume(g, y0):
    """Houten goot op palen van de helling (-X) tot boven op het rad, met een schuif."""
    yc = y0 + WB / 2
    zt = ZW + R + 0.25                                  # bodem van de goot boven het rad
    x_end = XW - 0.35
    x_start = -18.0
    hw = 0.45
    g.add("MI_Eiken", bm_box(x_start, x_end, yc - hw, yc + hw, zt, zt + 0.08))                        # bodem
    for s in (-1, 1):
        g.add("MI_Eiken", bm_box(x_start, x_end, yc + s * hw - 0.04, yc + s * hw + 0.04, zt, zt + 0.55))   # wanden
    for x in range(int(x_start) + 1, int(x_end), 2):                                               # juk + palen
        g.add("MI_Eiken", bm_box(x - 0.08, x + 0.08, yc - hw - 0.2, yc + hw + 0.2, zt - 0.2, zt))
        for s in (-1, 1):
            g.add("MI_Eiken", bm_box(x - 0.08, x + 0.08, yc + s * (hw + 0.1) - 0.08, yc + s * (hw + 0.1) + 0.08, PLINTH, zt))
    # schuif (om het water af te zetten) vlak voor het rad, met hefboom
    xs = x_end - 1.2
    g.add("MI_Eiken", bm_box(xs - 0.06, xs + 0.06, yc - hw - 0.15, yc + hw + 0.15, zt, zt + 1.3))
    g.add("MI_Eiken", bm_box(xs - 0.04, xs + 0.04, yc - hw, yc + hw, zt + 0.1, zt + 0.5))
    g.add("MI_Eiken", bm_box(xs - 0.03, xs + 0.03, yc - 0.03, yc + 0.03, zt + 1.3, zt + 1.9))


def build():
    reset_scene()
    for nm, rgb in (("MI_Baksteen_Klein", (0.45, 0.2, 0.15)), ("MI_Eiken", (0.3, 0.22, 0.15)), ("MI_Riet", (0.45, 0.4, 0.3)),
                    ("MI_Zandsteen", (0.7, 0.62, 0.45)), ("MI_GlasInLood", (0.05, 0.07, 0.06))):
        hc.MATS[nm] = material(nm, rgb)
    coll = bpy.data.collections.new(NAME)
    bpy.context.scene.collection.children.link(coll)
    coll.instance_offset = (0, 0, 0)
    g, op = Group(), Openings()
    hw = W / 2
    walls = [(bm_box(-L / 2, L / 2, -hw, hw, PLINTH, EAVE), "MI_Baksteen_Klein")]
    gable_wall(g, -L / 2, -L / 2 + 0.45, -hw, hw, EAVE - 0.01, RIDGE - 0.3, "MI_Baksteen_Klein")
    gable_wall(g, L / 2 - 0.45, L / 2, -hw, hw, EAVE - 0.01, RIDGE - 0.3, "MI_Baksteen_Klein")
    saddle_roof(g, -L / 2, L / 2, -hw, hw, EAVE, RIDGE, over=0.5, gable_over=0.35, mat="MI_Riet")
    # deur (zuid, de erfkant) en kleine vensters; luik in de oostgevel om zakken in en uit te takelen
    op.door(g, (-1.5, -hw), (0, -1), 1.3, 2.0, kind="rond", depth=0.45)
    for x in (1.6,):
        op.window(g, (x, -hw), (0, -1), 0.8, 1.2, 2.0, kind="rond", depth=0.35, mullion=False)
    op.window(g, (L / 2, 0.0), (1, 0), 1.0, 1.0, 1.9, kind="rond", depth=0.35, mullion=False)
    op.window(g, (L / 2, 0.0), (1, 0), 1.1, EAVE + 0.4, EAVE + 1.4, kind="rond", depth=0.3, mullion=False, back="MI_Eiken")
    op.window(g, (-2.6, hw), (0, 1), 0.6, 2.4, 3.0, kind="rond", depth=0.35, mullion=False)
    # hijsbalk boven het zolderluik
    g.add("MI_Eiken", bm_box(L / 2 - 0.3, L / 2 + 0.9, -0.08, 0.08, EAVE + 1.8, EAVE + 1.95))
    g.add("MI_Eiken", bm_box(L / 2 + 0.75, L / 2 + 0.79, -0.02, 0.02, EAVE + 1.1, EAVE + 1.8))
    # schoorsteen (de molenaar woont/werkt hier)
    g.add("MI_Baksteen_Klein", bm_box(-L / 2 + 1.0, -L / 2 + 1.7, -hw + 1.2, -hw + 1.9, EAVE, RIDGE - 0.2))
    y0 = hw + 0.9                                   # rad vrij van de dakrand (goot erboven)
    wheel(g, y0)
    flume(g, y0)

    cut_me = bpy.data.meshes.new("cutters")
    op.cut.to_mesh(cut_me)
    op.cut.free()
    for m in op.cut_mats:
        cut_me.materials.append(hc.MATS[m])
    cutter = bpy.data.objects.new("cutters", cut_me)
    bpy.context.scene.collection.objects.link(cutter)
    for i, (bm, mat) in enumerate(walls):
        box_uv(bm)
        ob = bm_to_object(bm, f"{NAME}_Muur{i:02d}", mat, coll)
        cut_object(ob, cutter, "EXACT")
    bpy.data.objects.remove(cutter)
    g.to_objects(coll, NAME)

    def ucx(i, bm):
        ob = bm_to_object(bm, f"UCX_{NAME}_{i:02d}", None, coll)
        ob.display_type = "WIRE"
        ob.hide_render = True
    ucx(0, bm_box(-L / 2, L / 2, -hw, hw, PLINTH, EAVE))
    ucx(1, bm_hull([(x, y, z) for x in (-L / 2, L / 2) for y, z in ((-hw, EAVE), (hw, EAVE), (0, RIDGE))]))
    ucx(2, bm_box(XW - R, XW + R, y0, y0 + WB + 0.7, 0.0, ZW + R))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in coll.objects if not o.name.startswith("UCX_"))
    print(f"[EW] watermolen -> {OUT} ({tris} driehoeken)")


if __name__ == "__main__":
    build()
