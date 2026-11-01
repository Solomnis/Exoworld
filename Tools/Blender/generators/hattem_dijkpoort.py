"""Genereert Art/Blender/Era1500/Architecture/Hattem_Dijkpoort.blend: de Dijkpoort (binnenpoort) van Hattem zoals in 1535.

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/hattem_dijkpoort.py

Bronnen (referentieboek §2):
- Rijksmonument 20937: bakstenen poortgebouw op vierkante plattegrond (omstreeks 1400?) met spitsbogige doorgang;
  de uitgekraagde bovengeleding met arkeltorentjes is in 1909 door Cuypers herbouwd; de voorpoort is verdwenen.
- Voorloopige lijst (1915): vierkant bakstenen gebouw met doorgang, **sleuf van een valhek**, **overblijfselen van de
  oude uitkraging**; hoektorentjes, bovendeel en vensters nieuw; trap in de dikte van de muur.
- Plattegrond: BAG-pand 0244100000006333 (bouwjaar 1400), kern ~7,2 x 7,8 m, 3,1 graden gedraaid.
Keuze voor 1535: wel de uitkraging (spitsboogfries op consoles, borstwering met kantelen, tentdak met leien), **geen**
hoektorentjes (die zijn van Cuypers en niet zeker voor 1535). Hoogtes, vensters en dak zijn aannames (❓).
Lokaal: X = de doorgang naar buiten (noord, veldzijde), Y = langs de muur (west), Z = omhoog; draaipunt = midden op maaiveld.
"""
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hattem_church as hc  # noqa: E402
from hattem_church import (Group, Openings, bm_box, bm_hull, bm_to_object, cut_object, wall_frame,  # noqa: E402
                           arch_profile, profile_prism, arc_bar, PLINTH)
from scale_refs import reset_scene, material, box_uv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Hattem_Dijkpoort.blend"
NAME = "SM_Poort_Dijkpoort"
HX, HY = 3.9, 3.6            # halve diepte (doorgang) en halve breedte (langs de muur)
TOP = 11.0                   # bovenkant muur, daarboven de uitkraging
JUT = 0.45                   # hoe ver de borstwering uitkraagt
PW, PSPRING = 3.2, 3.4       # doorgang: breedte en aanzet van de spitsboog
SLOT_X = 2.6                 # valhek aan de veldzijde


def build():
    reset_scene()
    for name, rgb in (("MI_Baksteen_Groot", (0.45, 0.2, 0.15)), ("MI_Zandsteen", (0.7, 0.62, 0.45)),
                      ("MI_Leien", (0.18, 0.19, 0.22)), ("MI_GlasInLood", (0.05, 0.07, 0.06)), ("MI_Eiken", (0.3, 0.22, 0.15))):
        hc.MATS[name] = material(name, rgb)
    coll = bpy.data.collections.new(NAME)
    bpy.context.scene.collection.children.link(coll)
    coll.instance_offset = (0, 0, 0)
    g, op = Group(), Openings()
    walls = [(bm_box(-HX, HX, -HY, HY, PLINTH, TOP + 0.6), "MI_Baksteen_Groot")]

    # doorgang (spitsboog) dwars door het gebouw; dagkanten baksteen, aan beide kanten een zandstenen boogrand
    f = wall_frame((-6.0, 0.0), (-1, 0))          # t = -Y ... (frame met normaal -X: d gaat naar +X)
    prof = arch_profile(PW, -0.5, PSPRING, "spits", 12)
    op._cutter(profile_prism(f, prof, 0.0, -12.0), "MI_Baksteen_Groot")
    for xf, n in ((HX, (1, 0)), (-HX, (-1, 0))):
        fr = wall_frame((xf, 0.0), n)
        ring = arch_profile(PW + 0.26, 0.0, PSPRING, "spits", 12)[2:]
        arc_bar(g, fr, ring, 0.06, -0.02, 0.25, "MI_Zandsteen")
    # sleuf van het valhek in de zijwanden en de boog, en het (opgehaalde) valhek zelf
    op._cutter(bm_box(SLOT_X - 0.15, SLOT_X + 0.15, -PW / 2 - 0.25, PW / 2 + 0.25, -0.5, PSPRING + PW * 0.87 + 0.3), "MI_Baksteen_Groot")
    zl = 4.4                                      # onderkant van het opgehaalde valhek
    for k in range(9):                            # staande balken met ijzeren punten
        y = -PW / 2 - 0.15 + k * (PW + 0.3) / 8
        g.add("MI_Eiken", bm_box(SLOT_X - 0.07, SLOT_X + 0.07, y - 0.06, y + 0.06, zl, 7.0))
        g.add("MI_Eiken", bm_hull([(SLOT_X + dx, y + dy, zl) for dx in (-0.05, 0.05) for dy in (-0.05, 0.05)] + [(SLOT_X, y, zl - 0.22)]))
    for z in (zl + 0.25, zl + 0.85, zl + 1.45, zl + 2.05):
        g.add("MI_Eiken", bm_box(SLOT_X - 0.09, SLOT_X + 0.09, -PW / 2 - 0.2, PW / 2 + 0.2, z, z + 0.12))
    # poortdeuren aan de stadszijde, opengedraaid tegen de wanden van de doorgang
    for side in (-1, 1):
        y0 = side * (PW / 2 - 0.02)
        g.add("MI_Eiken", bm_box(-HX + 0.6, -HX + 0.6 + PW / 2, *sorted((y0, y0 - side * 0.12)), 0.02, PSPRING + 0.6))
        for z in (0.5, 1.8, 3.1):                 # ijzeren gehengen (donker eiken als benadering)
            g.add("MI_Eiken", bm_box(-HX + 0.6, -HX + 0.6 + PW / 2 - 0.1, *sorted((y0 - side * 0.12, y0 - side * 0.16)), z, z + 0.08))

    # vensters: schietsleuven aan de veldzijde, kleine spitsboogvensters aan de stadszijde, sleuven opzij
    for t in (-2.0, 2.0):
        q = wall_frame((HX, 0.0), (1, 0))(t, 0, 0)
        op.window(g, (q.x, q.y), (1, 0), 0.22, 7.3, 8.6, kind="rond", depth=0.5, mullion=False)
    q = wall_frame((HX, 0.0), (1, 0))(0, 0, 0)
    op.window(g, (q.x, q.y), (1, 0), 0.7, 8.4, 9.5, kind="spits", depth=0.45, mullion=False)
    for t in (-1.7, 1.7):
        q = wall_frame((-HX, 0.0), (-1, 0))(t, 0, 0)
        op.window(g, (q.x, q.y), (-1, 0), 0.9, 7.2, 8.5, kind="spits", depth=0.45, mullion=False)
    for y, n in ((HY, (0, 1)), (-HY, (0, -1))):
        op.window(g, (0.8, y), n, 0.22, 8.0, 9.2, kind="rond", depth=0.5, mullion=False)

    # uitkraging: consoles (drie verspringende lagen) met spitsboogjes ertussen, borstwering met kantelen
    def face_iter():
        for xf, n, length in ((HX, (1, 0), 2 * HY), (-HX, (-1, 0), 2 * HY), (HY, (0, 1), 2 * HX), (-HY, (0, -1), 2 * HX)):
            p = (xf, 0.0) if n[1] == 0 else (0.0, xf)
            yield wall_frame(p, n), length
    for fr, length in face_iter():
        n_c = int(length / 0.9)
        step = (length + 2 * JUT) / n_c
        for k in range(n_c + 1):
            t = -length / 2 - JUT + k * step
            for i, (dd, z0) in enumerate(((0.15, TOP - 0.9), (0.3, TOP - 0.6), (JUT, TOP - 0.3))):
                g.add("MI_Baksteen_Groot", bm_hull([fr(t + a, d, z) for a in (-0.14, 0.14) for d in (-0.05, dd) for z in (z0, z0 + 0.3)]))
            if k < n_c:                           # boogje tussen twee consoles
                wa = step - 0.28
                arc = arch_profile(wa, 0.0, TOP - 0.1 - wa * 0.87, "spits", 5)[2:]
                arc_bar(g, fr, [(t + step / 2 + a, z) for a, z in arc], JUT, JUT - 0.25, 0.12, "MI_Baksteen_Groot")
        # borstwering op de uitkraging
        g.add("MI_Baksteen_Groot", bm_hull([fr(t, d, z) for t in (-length / 2 - JUT, length / 2 + JUT) for d in (JUT, JUT - 0.55) for z in (TOP, TOP + 1.3)]))
        # kantelen
        n_m = int((length + 2 * JUT) / 1.5)
        mw = (length + 2 * JUT) / n_m
        for k in range(n_m):
            t0 = -length / 2 - JUT + k * mw
            g.add("MI_Baksteen_Groot", bm_hull([fr(t, d, z) for t in (t0 + 0.0, t0 + mw * 0.6) for d in (JUT, JUT - 0.55) for z in (TOP + 1.3, TOP + 2.2)]))
            g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (t0 - 0.03, t0 + mw * 0.6 + 0.03) for d in (JUT + 0.04, JUT - 0.59) for z in (TOP + 2.2, TOP + 2.3)]))
        g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (-length / 2 - JUT, length / 2 + JUT) for d in (JUT + 0.04, JUT - 0.59) for z in (TOP + 1.25, TOP + 1.33)]))
    # tentdak met leien binnen de borstwering, met een smeedijzeren windvaan (staaf)
    ins = 0.1
    g.add("MI_Leien", bm_hull([(x, y, TOP + 1.0) for x in (-HX - ins, HX + ins) for y in (-HY - ins, HY + ins)] + [(0, 0, TOP + 8.0)]), uv="roof")
    g.add("MI_Eiken", bm_box(-0.04, 0.04, -0.04, 0.04, TOP + 7.9, TOP + 9.2))

    # boolean en objecten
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
        cut_object(ob, cutter, "EXACT", self_intersect=True)
    bpy.data.objects.remove(cutter)
    g.to_objects(coll, NAME)

    # collision: twee pijlers, de massa boven de boog, de bovenbouw (doorgang blijft vrij)
    def ucx(i, bm):
        ob = bm_to_object(bm, f"UCX_{NAME}_{i:02d}", None, coll)
        ob.display_type = "WIRE"
        ob.hide_render = True
    ucx(0, bm_box(-HX, HX, PW / 2, HY, PLINTH, TOP))
    ucx(1, bm_box(-HX, HX, -HY, -PW / 2, PLINTH, TOP))
    ucx(2, bm_box(-HX, HX, -PW / 2, PW / 2, PSPRING + PW * 0.87, TOP))
    ucx(3, bm_hull([(x, y, z) for x in (-HX - JUT, HX + JUT) for y in (-HY - JUT, HY + JUT) for z in (TOP, TOP + 2.3)] + [(0, 0, TOP + 8.0)]))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in coll.objects if not o.name.startswith("UCX_"))
    print(f"[EW] Dijkpoort -> {OUT} ({tris} driehoeken)")


if __name__ == "__main__":
    build()
