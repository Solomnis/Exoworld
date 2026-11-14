"""Genereert Art/Blender/Era1500/Architecture/Hattem_Poorten_1535.blend: de vijf stadspoorten van Hattem die nog blokmodel
waren (roadmap "Poorten v3", 2026-11-14). De Dijkpoort heeft een eigen generator (hattem_dijkpoort.py).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/hattem_gates_1535.py

Wat bekend is (referentieboek §2): van deze vijf poorten staat niets meer. De Hoenwaardsche poort is in de 15e eeuw
herbouwd **naar het voorbeeld van de Sassenpoort in Zwolle** (poortgebouw met achtkante hoektorens en spitsen); voor
de Nieuwstadpoort kocht de stad hakesteen (natuursteen); de Waterpoort gaf via een trap toegang tot de Streng; de
Slotpoort lag tussen het kasteel en de stad. Al het andere (maten, daken, vensters) is een keuze (❓), in de stijl
van de Dijkpoort en de stadsmuur.

Alle poorten hebben dezelfde doorgang als de Dijkpoort (spitsboog 3,2 m breed, aanzet 3,4 m), zodat de deuren en
valhekken van gate_parts_1535.py (SM_Poort_Deur_Spits_*, SM_Poort_Valhek_Spits) erin passen. Per poort staan
DOOR_X (deuren, stadszijde) en SLOT_X (valheksleuf, veldzijde) in GATES hieronder; dezelfde getallen staan in
Tools/Terrain/build_hattem_blockout.py (GATE_MODELS) en gaan via blockout.json naar setup_hattem_gates.py.

Lokaal: X = de doorgang naar buiten (veldzijde), Y = langs de muur, Z = omhoog; draaipunt = midden op maaiveld.
"""
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hattem_church as hc  # noqa: E402
from hattem_church import (Group, Openings, bm_box, bm_hull, bm_prism, bm_to_object, cut_object, wall_frame,  # noqa: E402
                           arch_profile, profile_prism, arc_bar, saddle_roof, gable_wall, PLINTH)
from scale_refs import reset_scene, material, box_uv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Hattem_Poorten_1535.blend"
PW, PSPRING = 3.2, 3.4               # doorgang (zelfde als de Dijkpoort en de poortdelen)
ARCH_TOP = PSPRING + PW * 0.87       # top van de spitsboog

# hx = halve diepte (doorgang), hy = halve breedte (langs de muur), top = bovenkant van de muren
GATES = {
    "SM_Poort_Hoenwaard":   dict(hx=5.5, hy=4.6, top=12.0, style="sassen"),
    "SM_Poort_Nieuwstad":   dict(hx=4.2, hy=4.0, top=12.5, style="kantelen"),
    "SM_Poort_Dorppoort":   dict(hx=4.0, hy=3.8, top=10.0, style="trapgevel"),
    "SM_Poort_Slotpoort":   dict(hx=3.4, hy=3.4, top=8.0, style="zadeldak"),
    "SM_Poort_Waterpoort":  dict(hx=3.0, hy=3.3, top=7.4, style="weergang"),
}
for _p in GATES.values():
    _p["door_x"] = round(-_p["hx"] + 0.6, 2)
    _p["slot_x"] = round(_p["hx"] - 1.3, 2)


def faces(hx, hy):
    """De vier gevels: (frame, lengte langs de gevel)."""
    for xf, n, length in ((hx, (1, 0), 2 * hy), (-hx, (-1, 0), 2 * hy), (hy, (0, 1), 2 * hx), (-hy, (0, -1), 2 * hx)):
        p = (xf, 0.0) if n[1] == 0 else (0.0, xf)
        yield wall_frame(p, n), length


def battlements(g, fr, length, z, jut, merlon=1.5, h_par=1.2, h_mer=0.9, extend=True):
    """Borstwering met kantelen langs een gevel; jut = hoe ver hij uitsteekt voorbij de gevel."""
    e = jut if extend else 0.0
    g.add("MI_Baksteen_Groot", bm_hull([fr(t, d, zz) for t in (-length / 2 - e, length / 2 + e) for d in (jut, jut - 0.5)
                                        for zz in (z, z + h_par)]))
    n_m = max(2, int((length + 2 * e) / merlon))
    mw = (length + 2 * e) / n_m
    for k in range(n_m):
        t0 = -length / 2 - e + k * mw
        g.add("MI_Baksteen_Groot", bm_hull([fr(t, d, zz) for t in (t0, t0 + mw * 0.6) for d in (jut, jut - 0.5)
                                            for zz in (z + h_par, z + h_par + h_mer)]))
        g.add("MI_Zandsteen", bm_hull([fr(t, d, zz) for t in (t0 - 0.03, t0 + mw * 0.6 + 0.03) for d in (jut + 0.04, jut - 0.54)
                                       for zz in (z + h_par + h_mer, z + h_par + h_mer + 0.1)]))
    g.add("MI_Zandsteen", bm_hull([fr(t, d, zz) for t in (-length / 2 - e, length / 2 + e) for d in (jut + 0.04, jut - 0.54)
                                   for zz in (z + h_par - 0.05, z + h_par + 0.03)]))


def corbel_frieze(g, fr, length, z, jut):
    """Rij consoles met spitsboogjes ertussen onder een uitkragende borstwering (zoals de Dijkpoort)."""
    n_c = max(2, int(length / 0.9))
    step = (length + 2 * jut) / n_c
    for k in range(n_c + 1):
        t = -length / 2 - jut + k * step
        for dd, z0 in ((jut * 0.33, z - 0.9), (jut * 0.66, z - 0.6), (jut, z - 0.3)):
            g.add("MI_Baksteen_Groot", bm_hull([fr(t + a, d, zz) for a in (-0.14, 0.14) for d in (-0.05, dd) for zz in (z0, z0 + 0.3)]))
        if k < n_c:
            wa = step - 0.28
            arc = arch_profile(wa, 0.0, z - 0.1 - wa * 0.87, "spits", 5)[2:]
            arc_bar(g, fr, [(t + step / 2 + a, zz) for a, zz in arc], jut, jut - 0.25, 0.12, "MI_Baksteen_Groot")


def dentil_band(g, fr, length, z):
    """Fries van uitstekende koppen (tandlijst) met een zandstenen lijst erboven."""
    n = int(length / 0.35)
    for k in range(n):
        t = -length / 2 + (k + 0.5) * length / n
        g.add("MI_Baksteen_Groot", bm_box(*_xy(fr, t - 0.08, t + 0.08, -0.05, 0.14), z - 0.3, z - 0.1))
    g.add("MI_Zandsteen", bm_hull([fr(t, d, zz) for t in (-length / 2 - 0.2, length / 2 + 0.2) for d in (-0.05, 0.2) for zz in (z - 0.1, z)]))


def _xy(fr, t0, t1, d0, d1):
    a, b = fr(t0, d0, 0), fr(t1, d1, 0)
    return min(a.x, b.x), max(a.x, b.x), min(a.y, b.y), max(a.y, b.y)


def stepped_gable(g, x_face, sign, hy, eave, ridge, steps=5, th=0.45):
    """Trapgevel in het vlak x = x_face (sign = +1 veldzijde, -1 stadszijde), dikte naar binnen."""
    x0, x1 = sorted((x_face, x_face - sign * th))
    for k in range(steps):
        hw = hy * (1 - k / steps)
        z1 = eave + (ridge - eave) * (k + 1) / steps + 0.45
        g.add("MI_Baksteen_Groot", bm_box(x0, x1, -hw, hw, eave - 0.2, z1))
        for s in (-1, 1):                                       # zandstenen afdekking op elke trede
            y_in = hy * (1 - (k + 1) / steps) if k < steps - 1 else 0.0
            ya, yb = sorted((s * hw + s * 0.05, s * y_in))
            g.add("MI_Zandsteen", bm_box(x0 - 0.05, x1 + 0.05, ya, yb, z1, z1 + 0.08))


def octagon(cx, cy, r, phase=math.pi / 8):
    return [(cx + r * math.cos(phase + k * math.pi / 4), cy + r * math.sin(phase + k * math.pi / 4)) for k in range(8)]


def corner_tower(g, cx, cy, r, z_top, spire, slits_dir):
    """Achtkante hoektoren met een zandstenen lijst, een spits met leien en schietsleuven (donkere nissen)."""
    g.add("MI_Baksteen_Groot", bm_prism(octagon(cx, cy, r), PLINTH, z_top))
    g.add("MI_Zandsteen", bm_prism(octagon(cx, cy, r + 0.12), z_top - 0.25, z_top))
    g.add("MI_Leien", bm_hull([(x, y, z_top) for x, y in octagon(cx, cy, r + 0.3)] + [(cx, cy, z_top + spire)]), uv="roof")
    g.add("MI_Eiken", bm_box(cx - 0.04, cx + 0.04, cy - 0.04, cy + 0.04, z_top + spire - 0.2, z_top + spire + 1.0))
    ang = math.atan2(slits_dir[1], slits_dir[0])
    for da in (-math.pi / 4, 0.0, math.pi / 4):
        a = ang + da
        px, py = cx + (r * 0.93) * math.cos(a), cy + (r * 0.93) * math.sin(a)
        fr = wall_frame((px, py), (math.cos(a), math.sin(a)))
        for z0 in (z_top * 0.45, z_top * 0.75):
            g.add("MI_GlasInLood", bm_hull([fr(t, d, z) for t in (-0.09, 0.09) for d in (-0.02, 0.06) for z in (z0, z0 + 0.9)]))
            g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (-0.2, 0.2) for d in (-0.02, 0.1) for z in (z0 - 0.12, z0)]))


def hip_roof(g, hx, hy, eave, pitch_h, over=0.35):
    """Schilddak: goot rondom, nok langs X."""
    ridge = eave + pitch_h
    r = max(hx - hy, 0.2)
    pts = [(x, y, eave - over * 0.8) for x in (-hx - over, hx + over) for y in (-hy - over, hy + over)]
    pts += [(-r, 0.0, ridge), (r, 0.0, ridge)]
    g.add("MI_Leien", bm_hull(pts), uv="roof")
    return ridge


def build_gate(name, p):
    hx, hy, top, style = p["hx"], p["hy"], p["top"], p["style"]
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    coll.instance_offset = (0, 0, 0)
    g, op = Group(), Openings()
    body_top = top + (0.0 if style in ("trapgevel", "zadeldak") else 0.6)
    walls = [(bm_box(-hx, hx, -hy, hy, PLINTH, body_top), "MI_Baksteen_Groot")]
    ucx = [bm_box(-hx, hx, PW / 2, hy, PLINTH, top), bm_box(-hx, hx, -hy, -PW / 2, PLINTH, top),
           bm_box(-hx, hx, -PW / 2, PW / 2, ARCH_TOP, top)]

    # doorgang (spitsboog) dwars door het gebouw, zandstenen boogranden aan beide kanten
    f = wall_frame((-hx - 2.0, 0.0), (-1, 0))
    op._cutter(profile_prism(f, arch_profile(PW, -0.5, PSPRING, "spits", 12), 0.0, -(2 * hx + 4.0)), "MI_Baksteen_Groot")
    for xf, n in ((hx, (1, 0)), (-hx, (-1, 0))):
        ring = arch_profile(PW + 0.26, 0.0, PSPRING, "spits", 12)[2:]
        arc_bar(g, wall_frame((xf, 0.0), n), ring, 0.06, -0.02, 0.25, "MI_Zandsteen")
        # tweede, bredere boog als omlijsting (spaarnis) bij de grotere poorten
        if style in ("sassen", "kantelen"):
            ring2 = arch_profile(PW + 1.0, 0.0, PSPRING + 0.2, "spits", 12)[2:]
            arc_bar(g, wall_frame((xf, 0.0), n), ring2, 0.04, -0.03, 0.18, "MI_Baksteen_Groot")
    op._cutter(bm_box(p["slot_x"] - 0.15, p["slot_x"] + 0.15, -PW / 2 - 0.25, PW / 2 + 0.25, -0.5, ARCH_TOP + 0.3),
               "MI_Baksteen_Groot")
    # zandstenen plint (stootrand) langs de voet
    for fr, length in faces(hx, hy):
        g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (-length / 2 - 0.08, length / 2 + 0.08) for d in (-0.05, 0.08) for z in (PLINTH, 0.35)]))

    # vensters: schietsleuven aan de veldzijde, spitsboogvensters aan de stadszijde, sleuven opzij
    upper = max(ARCH_TOP + 1.2, top - 3.6)
    fx, cx_ = wall_frame((hx, 0.0), (1, 0)), wall_frame((-hx, 0.0), (-1, 0))
    if top - upper > 1.6:
        for t in (-hy * 0.55, hy * 0.55):
            q = fx(t, 0, 0)
            op.window(g, (q.x, q.y), (1, 0), 0.22, upper, upper + 1.2, kind="rond", depth=0.5, mullion=False)
        q = fx(0, 0, 0)
        op.window(g, (q.x, q.y), (1, 0), 0.7, upper + 1.0, upper + 2.0, kind="spits", depth=0.45, mullion=False)
        for t in ((-hy * 0.45, hy * 0.45) if hy > 3.5 else (0.0,)):
            q = cx_(t, 0, 0)
            op.window(g, (q.x, q.y), (-1, 0), 0.9, upper, upper + 1.3, kind="spits", depth=0.45, mullion=False)
        for y, n in ((hy, (0, 1)), (-hy, (0, -1))):
            op.window(g, (0.8, y), n, 0.22, upper + 0.6, upper + 1.8, kind="rond", depth=0.5, mullion=False)
    else:                                             # lage poort: alleen sleuven aan de veldzijde
        for t in (-hy * 0.6, hy * 0.6):
            q = fx(t, 0, 0)
            op.window(g, (q.x, q.y), (1, 0), 0.2, ARCH_TOP - 1.0, ARCH_TOP + 0.2, kind="rond", depth=0.5, mullion=False)

    if style == "kantelen":
        # Nieuwstadpoort: hakesteen (natuursteen) op de hoeken, tandlijst, borstwering met kantelen, tentdak
        for sx in (-1, 1):
            for sy in (-1, 1):
                for k in range(int(top / 0.5)):           # om en om lang langs X en langs Y, 2 cm uit de gevel
                    lx, ly = (0.7, 0.35) if k % 2 == 0 else (0.35, 0.7)
                    xa, xb = sorted((sx * (hx + 0.02), sx * (hx - lx)))
                    ya, yb = sorted((sy * (hy + 0.02), sy * (hy - ly)))
                    g.add("MI_Zandsteen", bm_box(xa, xb, ya, yb, k * 0.5 + 0.02, k * 0.5 + 0.48))
        for fr, length in faces(hx, hy):
            dentil_band(g, fr, length, top)
            battlements(g, fr, length, top, 0.2)
        g.add("MI_Leien", bm_hull([(x, y, top + 0.9) for x in (-hx + 0.4, hx - 0.4) for y in (-hy + 0.4, hy - 0.4)] + [(0, 0, top + 7.5)]),
              uv="roof")
        g.add("MI_Eiken", bm_box(-0.04, 0.04, -0.04, 0.04, top + 7.4, top + 8.6))
        ucx.append(bm_hull([(x, y, z) for x in (-hx - 0.2, hx + 0.2) for y in (-hy - 0.2, hy + 0.2) for z in (top, top + 2.2)] + [(0, 0, top + 7.5)]))

    elif style == "weergang":
        # Waterpoort: op muurhoogte, uitkragende borstwering met kantelen rondom (de weergang loopt erover)
        for fr, length in faces(hx, hy):
            corbel_frieze(g, fr, length, top, 0.3)
            battlements(g, fr, length, top, 0.3)
        ucx.append(bm_hull([(x, y, z) for x in (-hx - 0.3, hx + 0.3) for y in (-hy - 0.3, hy + 0.3) for z in (top, top + 2.1)]))

    elif style == "trapgevel":
        # Dorppoort: zadeldak met de nok langs de doorgang, trapgevels naar het veld en de stad
        ridge = top + hy * 1.5
        th = 0.45
        for xf, s in ((hx, 1), (-hx, -1)):
            stepped_gable(g, xf, s, hy, top, ridge, steps=5, th=th)
            fr = wall_frame((xf, 0.0), (s, 0))
            op.window(g, (xf, 0.0), (s, 0), 0.6, top + 1.0, top + 2.0, kind="spits", depth=0.4, mullion=False)
        dentil = wall_frame((0.0, hy), (0, 1)), wall_frame((0.0, -hy), (0, -1))
        for fr in dentil:
            dentil_band(g, fr, 2 * hx, top)
        saddle_roof(g, -hx + th, hx - th, -hy, hy, top, ridge, over=0.35, gable_over=0.0)
        ucx.append(bm_hull([(x, y, z) for x in (-hx, hx) for y, z in ((-hy - 0.35, top), (hy + 0.35, top), (0.0, ridge + 0.6))]))

    elif style == "zadeldak":
        # Slotpoort: lager poortgebouw, zadeldak met de nok langs de doorgang, eenvoudige topgevels met een luik
        ridge = top + hy * 1.3
        for xf, s in ((hx, 1), (-hx, -1)):
            x0, x1 = sorted((xf, xf - s * 0.45))
            gable_wall(g, x0, x1, -hy, hy, top, ridge)
            fr = wall_frame((xf, 0.0), (s, 0))
            g.add("MI_Eiken", bm_hull([fr(t, d, z) for t in (-0.45, 0.45) for d in (0.0, 0.05) for z in (top + 0.7, top + 1.7)]))
            g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (-0.6, 0.6) for d in (0.0, 0.12) for z in (top + 0.55, top + 0.68)]))
        for fr in (wall_frame((0.0, hy), (0, 1)), wall_frame((0.0, -hy), (0, -1))):
            g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (-hx - 0.1, hx + 0.1) for d in (-0.05, 0.15) for z in (top - 0.15, top)]))
        saddle_roof(g, -hx, hx, -hy, hy, top, ridge, over=0.45, gable_over=0.25)
        ucx.append(bm_hull([(x, y, z) for x in (-hx - 0.25, hx + 0.25) for y, z in ((-hy - 0.45, top), (hy + 0.45, top), (0.0, ridge + 0.4))]))

    elif style == "sassen":
        # Hoenwaardsche poort naar de Sassenpoort: vier achtkante hoektorens (de twee aan de veldzijde groter en
        # hoger), een uitkragende borstwering met kantelen tussen de torens, een schilddak met een dakruiter
        for fr, length in faces(hx, hy):
            dentil_band(g, fr, length, top)
        ridge = hip_roof(g, hx - 0.6, hy - 0.6, top + 0.6, hy * 1.45, over=0.2)
        for fr, length in ((wall_frame((hx, 0.0), (1, 0)), 2 * hy - 3.6), (wall_frame((-hx, 0.0), (-1, 0)), 2 * hy - 2.8)):
            battlements(g, fr, length, top, 0.15, extend=False)
        # dakruiter: achtkant lantaarntje met spits op de nok
        rz = ridge - 0.3
        g.add("MI_Eiken", bm_prism(octagon(0, 0, 0.55), rz, rz + 1.6))
        g.add("MI_Leien", bm_hull([(x, y, rz + 1.6) for x, y in octagon(0, 0, 0.75)] + [(0, 0, rz + 5.0)]), uv="roof")
        g.add("MI_Eiken", bm_box(-0.04, 0.04, -0.04, 0.04, rz + 4.8, rz + 6.0))
        for sy in (-1, 1):
            corner_tower(g, hx - 0.3, sy * (hy - 0.3), 2.1, top + 3.5, 8.5, (1, sy))       # veldzijde
            corner_tower(g, -hx + 0.3, sy * (hy - 0.3), 1.5, top + 2.0, 6.0, (-1, sy))     # stadszijde (traptorens)
            for cx, cy, r in ((hx - 0.3, sy * (hy - 0.3), 2.1), (-hx + 0.3, sy * (hy - 0.3), 1.5)):
                ucx.append(bm_prism(octagon(cx, cy, r), PLINTH, top + 3.5 if r > 2 else top + 2.0))
        ucx.append(bm_hull([(x, y, z) for x in (-hx, hx) for y in (-hy, hy) for z in (top, top + 0.6)] +
                           [(-0.2, 0, ridge), (0.2, 0, ridge)]))

    # boolean (doorgang, sleuf, vensters) en objecten
    cut_me = bpy.data.meshes.new("cutters")
    op.cut.to_mesh(cut_me)
    op.cut.free()
    for m in op.cut_mats:
        cut_me.materials.append(hc.MATS[m])
    cutter = bpy.data.objects.new("cutters", cut_me)
    bpy.context.scene.collection.objects.link(cutter)
    for i, (bm, mat) in enumerate(walls):
        box_uv(bm)
        ob = bm_to_object(bm, f"{name}_Muur{i:02d}", mat, coll)
        cut_object(ob, cutter, "EXACT", self_intersect=True)
    bpy.data.objects.remove(cutter)
    g.to_objects(coll, name)
    for i, bm in enumerate(ucx):
        ob = bm_to_object(bm, f"UCX_{name}_{i:02d}", None, coll)
        ob.display_type = "WIRE"
        ob.hide_render = True
    tris = sum(sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o in coll.objects if not o.name.startswith("UCX_"))
    print(f"[EW] {name}: {tris} driehoeken, deuren x={p['door_x']}, valhek x={p['slot_x']}, breedte {2 * hy} m")


def build():
    reset_scene()
    for nm, rgb in (("MI_Baksteen_Groot", (0.45, 0.2, 0.15)), ("MI_Zandsteen", (0.7, 0.62, 0.45)),
                    ("MI_Leien", (0.18, 0.19, 0.22)), ("MI_GlasInLood", (0.05, 0.07, 0.06)), ("MI_Eiken", (0.3, 0.22, 0.15))):
        hc.MATS[nm] = material(nm, rgb)
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    for name, p in GATES.items():
        if not only or name in only:
            build_gate(name, p)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    print(f"[EW] poorten -> {OUT}")


if __name__ == "__main__":
    build()
