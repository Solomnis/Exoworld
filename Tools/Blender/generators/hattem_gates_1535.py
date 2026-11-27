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
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import church_kit_v1 as hc  # noqa: E402
import gate_passage  # noqa: E402
from church_kit_v1 import (Group, Openings, bm_box, bm_hull, bm_prism, bm_to_object, cut_object, wall_frame,  # noqa: E402
                           arch_profile, profile_prism, arc_bar, saddle_roof, gable_wall, PLINTH)
from scale_refs import reset_scene, material, box_uv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Hattem_Poorten_1535.blend"
PW, PSPRING = 3.2, 3.4               # doorgang (zelfde als de Dijkpoort en de poortdelen)
ARCH_TOP = PSPRING + PW * 0.87       # top van de spitsboog

# hx = halve diepte (doorgang), hy = halve breedte (langs de muur), top = bovenkant van de muren
GATES = {
    "SM_Poort_Hoenwaard":   dict(hx=5.5, hy=4.6, top=12.0, style="sassen"),
    # v4 (A4): breder langs de muur (nok langs de muur, topgevels opzij) zodat hij niet meer op de Dijkpoort lijkt
    "SM_Poort_Nieuwstad":   dict(hx=4.0, hy=5.0, top=11.5, style="hourd"),
    "SM_Poort_Dorppoort":   dict(hx=4.0, hy=3.8, top=10.0, style="trapgevel"),
    # Slotpoort (2026-11-15): geen valhek meer; met de nok langs de muur stak het opgetrokken valhek door het dak
    "SM_Poort_Slotpoort":   dict(hx=3.4, hy=3.4, top=8.0, style="zadeldak", portcullis=False),
    # Waterpoort (2026-11-15, B1): smalle doorgang (2,0 m, alleen voetgangers en kruiwagens naar de trap aan de Streng ✅),
    # geen valhek; deuren SM_Poort_Deur_SpitsSmal_* (gate_parts_1535.py)
    "SM_Poort_Waterpoort":  dict(hx=3.0, hy=3.3, top=7.4, style="weergang", pw=2.0, spring=3.0, portcullis=False),
}
for _p in GATES.values():
    _p["door_x"] = round(-_p["hx"] + 0.6, 2)
    _p["slot_x"] = round(_p["hx"] - 1.3, 2)
RNG = random.Random(1535)           # per poort opnieuw gezaaid in build_gate (ongelijke kantelen e.d.)

# --- v4 (2026-11-14, docs/research/POORTEN_1535_VERGELIJKING.md, top-5 punt 1): verwering zoals de muur v3 ----------------
VC_NAME = "Verwering"               # R vuil/vocht, G mos/algen, B roet, A ouderdom (M_EW_Surface, GebruikVerwering)
BEVEL = {"MI_Baksteen_Groot": 0.02, "MI_Tufsteen": 0.025, "MI_Zandsteen": 0.012, "MI_Eiken": 0.008}


def _clamp(v):
    return max(0.0, min(1.0, v))


def _smooth(a, b, x):
    t = _clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def gate_weather(p, seed):
    """Vertexkleur per poort: opspattend vuil onderaan, vuil in de doorgang (wagens, vee), mos op de tufstenen voet en
    op alles wat horizontaal ligt, regenstrepen vanaf de bovenrand, vlekkerig (niet elke gevel even oud)."""
    rng = random.Random(seed)
    PW, ARCH_TOP = p.get("pw", 3.2), p.get("spring", 3.4) + p.get("pw", 3.2) * 0.87
    ph = [rng.uniform(0, 6.28) for _ in range(5)]
    hx, hy, top = p["hx"], p["hy"], p["top"]
    age = rng.uniform(0.55, 0.8)

    def fn(co, n, mat):
        x, y, z = co
        r = 1.0 - _smooth(-0.3, 1.4, z)
        g = 0.1 * (1.0 - _smooth(-0.2, 2.5, z))
        b = 0.0
        in_pass = abs(y) < PW / 2 + 0.15 and abs(x) < hx + 0.05 and z < ARCH_TOP + 0.2
        if in_pass:
            r = max(r, 0.45 * (1.0 - _smooth(1.0, ARCH_TOP, z)) + 0.15)
            if n.z < -0.5:                                       # gewelf: roet van fakkels/lantaarns
                b = 0.35
        if mat == "MI_Tufsteen":
            g += 0.45 * (1.0 - _smooth(-0.5, 1.2, z))
        if n.z > 0.6:
            g = max(g, 0.2 if mat == "MI_Leien" else 0.45)
        elif n.z < -0.6:
            g = max(g, 0.15)
        if abs(n.z) < 0.35 and mat != "MI_Leien":
            t = x if abs(n.y) > 0.5 else y
            band = (0.5 + 0.5 * math.sin(t * 2.3 + ph[0])) * (0.5 + 0.5 * math.sin(t * 0.7 + ph[1]))
            k = _clamp(1.0 - (top - z) / 5.5) if z < top + 1.5 else 1.0
            g = max(g, 0.4 * band * k)
            r = max(r, 0.28 * band * k)
            g += 0.13 * (0.5 + 0.5 * math.sin(t * 1.1 + ph[2]) * math.sin(z * 0.7 + ph[3]))
            r += 0.1 * (0.5 + 0.5 * math.sin(t * 0.6 + z * 0.9 + ph[4]))
        if mat == "MI_Leien":                                    # dak: korstmos/mos aan de goot, iets vuil
            r *= 0.5
            g = max(g, 0.3 * (1.0 - _smooth(top, top + 3.0, z)))
        return (_clamp(r), _clamp(g), _clamp(b), age)
    return fn


def weather_and_finish(coll, p, seed):
    """Alle meshes van een poort: extra snedes in grote vlakken (zodat de vertexkleur verloopt), vertexkleur 'Verwering',
    gladde shading met Bevel + Weighted Normal zoals hattem_walls.finish()."""
    fn = gate_weather(p, seed)
    hx, hy, top = p["hx"], p["hy"], p["top"]
    for ob in [o for o in coll.objects if o.type == "MESH" and not o.name.startswith("UCX_")]:
        me = ob.data
        names = [m.name for m in me.materials]
        bm = bmesh.new()
        bm.from_mesh(me)
        big = max((v.co.z for v in bm.verts), default=0) - min((v.co.z for v in bm.verts), default=0) > 4.0
        if big:                                                  # romp en dak: raster van snedes
            cuts = [((0, 0, z), (0, 0, 1)) for z in (-0.3, 0.3, 0.9, 1.6, 2.6, 3.8, 5.2, 7.0, 9.0, 11.0, 13.0, 15.0)]
            cuts += [((x, 0, 0), (1, 0, 0)) for x in (-hx * 0.5, 0.0, hx * 0.5)]
            cuts += [((0, yy, 0), (0, 1, 0)) for yy in (-hy * 0.5, hy * 0.5)]
            for co, no in cuts:
                geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
                bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=co, plane_no=no)
        bm.normal_update()
        lay = bm.loops.layers.float_color.new(VC_NAME)
        for f in bm.faces:
            mat = names[f.material_index] if f.material_index < len(names) else (names[0] if names else "")
            for loop in f.loops:
                loop[lay] = fn(loop.vert.co, f.normal, mat.split(".")[0])
        bm.to_mesh(me)
        bm.free()
        for poly in me.polygons:
            poly.use_smooth = True
        me.color_attributes.active_color = me.color_attributes[VC_NAME]
        me.color_attributes.render_color_index = me.color_attributes.find(VC_NAME)
        width = max((BEVEL.get(n.split(".")[0], 0.0) for n in names), default=0.0)
        if width > 0:
            m = ob.modifiers.new("Bevel", "BEVEL")
            m.width = width
            m.segments = 2
            m.limit_method = "ANGLE"
            m.angle_limit = math.radians(30)
            m.use_clamp_overlap = True
        else:
            bm2 = bmesh.new()
            bm2.from_mesh(me)
            for e in bm2.edges:
                if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(35):
                    e.smooth = False
            bm2.to_mesh(me)
            bm2.free()
        wn = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
        wn.keep_sharp = True
        wn.weight = 50
        wn.mode = "FACE_AREA"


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
        hm = h_mer + RNG.uniform(-0.09, 0.06)                     # v4: niet elk kanteel even hoog
        broken = RNG.random() < 0.14                               # ~1 op 7 afgebrokkeld, zonder dekplaat
        if broken:
            hm -= RNG.uniform(0.18, 0.35)
        tilt = RNG.uniform(-0.03, 0.03)
        g.add("MI_Baksteen_Groot", bm_hull([fr(t, d, zz + (tilt * (t - t0) if zz > z + h_par else 0.0))
                                            for t in (t0, t0 + mw * 0.6) for d in (jut, jut - 0.5)
                                            for zz in (z + h_par, z + h_par + hm)]))
        if not broken:
            g.add("MI_Zandsteen", bm_hull([fr(t, d, zz + tilt * (t - t0)) for t in (t0 - 0.03, t0 + mw * 0.6 + 0.03)
                                           for d in (jut + 0.04, jut - 0.54) for zz in (z + h_par + hm, z + h_par + hm + 0.1)]))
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


def ngon(cx, cy, r, n, phase=0.0):
    return [(cx + r * math.cos(phase + 2 * math.pi * k / n), cy + r * math.sin(phase + 2 * math.pi * k / n)) for k in range(n)]


def vane(g, x, y, z, h):
    """Windvaan: ijzeren staaf met bol en een vaan (in 1467/68 'vergulde vanen' op de Hoenwaardsche poort ✅; verguld
    materiaal hebben we nog niet, dus ijzer)."""
    g.add("MI_IJzer", bm_box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, z, z + h))
    g.add("MI_IJzer", bm_hull([(x + a, y + b, z + h * 0.5 + c) for a, b, c in
                               ((0.09, 0, 0), (-0.09, 0, 0), (0, 0.09, 0), (0, -0.09, 0), (0, 0, 0.09), (0, 0, -0.09))]))
    g.add("MI_IJzer", bm_hull([(x + t, y + d, z + h * zz) for t, zz in ((0.03, 0.62), (0.03, 0.95), (0.6, 0.86), (0.6, 0.72))
                               for d in (-0.008, 0.008)]))


def tower_slits(g, cx, cy, r, z_list, slits_dir):
    ang = math.atan2(slits_dir[1], slits_dir[0])
    for da in (-math.pi / 4, 0.0, math.pi / 4):
        a = ang + da
        fr = wall_frame((cx + r * 0.95 * math.cos(a), cy + r * 0.95 * math.sin(a)), (math.cos(a), math.sin(a)))
        for z0 in z_list:
            g.add("MI_GlasInLood", bm_hull([fr(t, d, z) for t in (-0.09, 0.09) for d in (-0.02, 0.07) for z in (z0, z0 + 0.9)]))
            g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (-0.2, 0.2) for d in (-0.02, 0.11) for z in (z0 - 0.12, z0)]))


def sassen_tower(g, cx, cy, r, z_mid, z_top, spire, slits_dir):
    """Veldtoren naar de Sassenpoort: onderaan rond, halverwege een uitgekraagde boogfries op consoles, daarboven
    achtkant; bovenaan een zandstenen lijst, een spits met leien en een windvaan."""
    g.add("MI_Baksteen_Groot", bm_prism(ngon(cx, cy, r, 20), PLINTH, z_mid))
    n_c = 16
    for k in range(n_c):                                    # consoles (drie verspringende lagen) rondom
        a = 2 * math.pi * k / n_c
        fr = wall_frame((cx + r * math.cos(a), cy + r * math.sin(a)), (math.cos(a), math.sin(a)))
        for dd, z0 in ((0.1, z_mid - 0.95), (0.2, z_mid - 0.65), (0.32, z_mid - 0.35)):
            g.add("MI_Zandsteen" if dd > 0.3 else "MI_Baksteen_Groot",
                  bm_hull([fr(t, d, z) for t in (-0.13, 0.13) for d in (-0.1, dd) for z in (z0, z0 + 0.3)]))
        # boogje naar de volgende console
        a2 = 2 * math.pi * (k + 0.5) / n_c
        fr2 = wall_frame((cx + r * math.cos(a2), cy + r * math.sin(a2)), (math.cos(a2), math.sin(a2)))
        span = 2 * math.pi * r / n_c - 0.26
        arc = arch_profile(span, 0.0, z_mid - 0.15 - span * 0.87, "spits", 4)[2:]
        arc_bar(g, fr2, arc, 0.3, 0.05, 0.1, "MI_Baksteen_Groot")
    ro = (r + 0.34) / math.cos(math.pi / 8)                 # achtkant omsluit de fries
    g.add("MI_Baksteen_Groot", bm_prism(octagon(cx, cy, ro), z_mid, z_top))
    g.add("MI_Zandsteen", bm_prism(octagon(cx, cy, ro + 0.12), z_mid - 0.06, z_mid + 0.08))
    g.add("MI_Zandsteen", bm_prism(octagon(cx, cy, ro + 0.14), z_top - 0.28, z_top))
    g.add("MI_Leien", bm_hull([(x, y, z_top) for x, y in octagon(cx, cy, ro + 0.3)] + [(cx, cy, z_top + spire)]), uv="roof")
    vane(g, cx, cy, z_top + spire - 0.2, 1.5)
    tower_slits(g, cx, cy, r, (z_mid * 0.35, z_mid * 0.7), slits_dir)
    tower_slits(g, cx, cy, ro * 0.93, ((z_mid + z_top) / 2,), slits_dir)


def hanging_turret(g, cx, cy, r, z0, z1, spire, slits_dir):
    """Hangtorentje (Sassenpoort, stadszijde ✅): rust op een uitgekraagde kegel, staat niet op de grond."""
    oc = octagon(cx, cy, r)
    g.add("MI_Baksteen_Groot", bm_hull([(x, y, z0) for x, y in oc] + [(x, y, z0 - 1.9) for x, y in octagon(cx, cy, 0.22)]))
    for k, zz in enumerate((z0 - 1.25, z0 - 0.6)):           # ringen in de kegel (ziet eruit als verspringende lagen)
        rr = 0.22 + (r - 0.22) * (zz - (z0 - 1.9)) / 1.9 + 0.04
        g.add("MI_Zandsteen" if k else "MI_Baksteen_Groot", bm_prism(octagon(cx, cy, rr), zz - 0.08, zz))
    g.add("MI_Baksteen_Groot", bm_prism(oc, z0, z1))
    g.add("MI_Zandsteen", bm_prism(octagon(cx, cy, r + 0.1), z1 - 0.22, z1))
    g.add("MI_Leien", bm_hull([(x, y, z1) for x, y in octagon(cx, cy, r + 0.25)] + [(cx, cy, z1 + spire)]), uv="roof")
    vane(g, cx, cy, z1 + spire - 0.2, 1.2)
    tower_slits(g, cx, cy, r, ((z0 + z1) / 2 - 0.4,), slits_dir)


def machicolation(g, hx, length, z0, jut=0.6, h=1.7):
    """Mezekouw aan de veldzijde (Sassenpoort ✅): borstwering op consoles, ertussen werpgaten (donker van onderen)."""
    fr = wall_frame((hx, 0.0), (1, 0))
    n_c = max(3, int(length / 0.7))
    step = length / n_c
    for k in range(n_c + 1):
        t = -length / 2 + k * step
        for dd, zc in ((jut * 0.4, z0 - 0.9), (jut * 0.7, z0 - 0.6), (jut, z0 - 0.3)):
            g.add("MI_Zandsteen" if dd >= jut else "MI_Baksteen_Groot",
                  bm_hull([fr(t + a, d, z) for a in (-0.13, 0.13) for d in (-0.05, dd) for z in (zc, zc + 0.3)]))
        if k < n_c:                                         # werpgat: donker vlak tussen de consoles, onder de vloer
            g.add("MI_GlasInLood", bm_hull([fr(tt, d, z) for tt in (t + 0.15, t + step - 0.15) for d in (0.02, jut - 0.15)
                                            for z in (z0 - 0.04, z0)]))
    # vloer (alleen langs de gevel en de voorkant), voorwand, zijwanden, zandstenen dekplaat
    g.add("MI_Baksteen_Groot", bm_hull([fr(t, d, z) for t in (-length / 2, length / 2) for d in (jut - 0.15, jut + 0.05)
                                        for z in (z0, z0 + h)]))
    for s in (-1, 1):
        g.add("MI_Baksteen_Groot", bm_hull([fr(s * length / 2 + a, d, z) for a in (0.0, -s * 0.2) for d in (0.0, jut + 0.05)
                                            for z in (z0, z0 + h)]))
    g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (-length / 2 - 0.05, length / 2 + 0.05) for d in (jut - 0.2, jut + 0.1)
                                   for z in (z0 + h, z0 + h + 0.1)]))
    for t in (-length * 0.3, 0.0, length * 0.3):           # kijkgaten in de voorwand
        g.add("MI_GlasInLood", bm_hull([fr(tt, d, z) for tt in (t - 0.1, t + 0.1) for d in (jut + 0.05, jut + 0.07)
                                        for z in (z0 + 0.6, z0 + 1.2)]))


def niche_with_statue(g, op, xf, n, sill, w=0.75, h=1.6):
    """Spitsboognis met een heiligenbeeld (Sassenpoort: nissen boven de poortbogen ✅; welk beeld ❓)."""
    op.window(g, (xf, 0.0), n, w, sill, sill + h - w * 0.87, kind="spits", depth=0.38, mullion=False, back="MI_Zandsteen")
    fr = wall_frame((xf, 0.0), n)
    g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (-0.2, 0.2) for d in (-0.33, -0.08) for z in (sill, sill + 0.14)]))
    body = [fr(t * s, d, z) for s in (1,) for t, z in ((0.15, sill + 0.14), (0.19, sill + 0.75), (0.17, sill + 1.08))
            for t2 in (1, -1) for d in (-0.3, -0.12) for t in (t * t2,)]
    g.add("MI_Zandsteen", bm_hull(body))
    hz = sill + 1.2
    g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t, d, z in ((0.09, -0.21, hz), (-0.09, -0.21, hz), (0, -0.12, hz),
                                                                (0, -0.3, hz), (0, -0.21, hz + 0.1), (0, -0.21, hz - 0.09))]))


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
    PW, PSPRING = p.get("pw", 3.2), p.get("spring", 3.4)          # doorgang van deze poort
    ARCH_TOP = PSPRING + PW * 0.87
    portcullis = p.get("portcullis", True)
    seed = sum(ord(c) for c in name) * 7 + 1535
    RNG.seed(seed)
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    coll.instance_offset = (0, 0, 0)
    g, op = Group(), Openings()
    body_top = top + (0.0 if style in ("trapgevel", "zadeldak", "hourd") else 0.6)
    walls = [(bm_box(-hx, hx, -hy, hy, PLINTH, body_top), "MI_Baksteen_Groot")]
    ucx = [bm_box(-hx, hx, -PW / 2, PW / 2, ARCH_TOP, top)]   # zijmuren: zie gate_passage hieronder

    # doorgang (spitsboog) dwars door het gebouw, zandstenen boogranden aan beide kanten
    f = wall_frame((-hx - 2.0, 0.0), (-1, 0))
    op._cutter(profile_prism(f, arch_profile(PW, -0.5, PSPRING, "spits", 12), 0.0, -(2 * hx + 4.0)), "MI_Baksteen_Groot")
    for xf, n in ((hx, (1, 0)), (-hx, (-1, 0))):
        ring = arch_profile(PW + 0.26, 0.0, PSPRING, "spits", 12)[2:]
        arc_bar(g, wall_frame((xf, 0.0), n), ring, 0.06, -0.02, 0.25, "MI_Zandsteen")
        # tweede, bredere boog als omlijsting (spaarnis) bij de grotere poorten
        if style == "sassen" or (style == "hourd" and xf > 0):
            ring2 = arch_profile(PW + 1.0, 0.0, PSPRING + 0.2, "spits", 12)[2:]
            arc_bar(g, wall_frame((xf, 0.0), n), ring2, 0.04, -0.03, 0.18, "MI_Baksteen_Groot")
    if portcullis:
        op._cutter(bm_box(p["slot_x"] - 0.15, p["slot_x"] + 0.15, -PW / 2 - 0.25, PW / 2 + 0.25, -0.5, ARCH_TOP + 0.3),
                   "MI_Baksteen_Groot")
    # v4: tufstenen voet met een schuine bovenkant (zoals het talud van de muur v3), i.p.v. een dunne zandstenen rand;
    # niet in de doorgang (daar staan de deuren)
    # 2026-11-27 (feedback 47, "door de muur lopen" bij de Nieuwstadpoort): de voet liep over de volle gevel, dus ook als
    # muurtje dwars door de poortopening (zonder botsing). Op de twee doorgangsgevels (normaal +-X, de eerste twee van
    # faces()) nu in twee stukken naast de opening.
    for i, (fr, length) in enumerate(faces(hx, hy)):
        spans = [(-length / 2 - 0.16, -PW / 2), (PW / 2, length / 2 + 0.16)] if i < 2 else [(-length / 2 - 0.16, length / 2 + 0.16)]
        for t0, t1 in spans:
            g.add("MI_Tufsteen", bm_hull([fr(t, d, z) for t in (t0, t1)
                                          for d, z in ((-0.05, PLINTH), (0.16, PLINTH), (0.16, 0.55), (-0.05, 0.85))]))
    for sx in (-1, 1):                                       # schampstenen tegen de dagkanten van de doorgang
        for sy in (-1, 1):
            cx, cy = sx * (hx - 0.35), sy * (PW / 2 - 0.12)
            g.add("MI_Zandsteen", bm_hull([(cx + a * 0.18, cy + b * 0.12 * (1 - zz / 0.75), zz)
                                           for a in (-1, 1) for b in (-1, 1) for zz in (0.0, 0.75)] + [(cx, cy, 0.85)]))

    # v4 punt 5: gewelfribben, trapdeur, nis met bank en schietgaten in de doorgang (gate_passage.py); de trap zit aan
    # de kant van de traptoren (Nieuwstad: -Y), anders +Y
    side_ucx, feats = gate_passage.build_passage(g, op, p["door_x"], p["slot_x"] if portcullis else hx - 0.1 + gate_passage.SLOT_CLEAR,
                                                 hx, hy, PW, PSPRING, top,
                                                 stair_side=-1 if style == "hourd" else 1, plinth=PLINTH)
    ucx += side_ucx
    print(f"[EW] {name}: doorgang {[(k, s, round(x, 2)) for k, s, x in feats]}")

    # vensters: schietsleuven aan de veldzijde, spitsboogvensters aan de stadszijde, sleuven opzij
    upper = max(ARCH_TOP + 1.2, top - 3.6)
    fx, cx_ = wall_frame((hx, 0.0), (1, 0)), wall_frame((-hx, 0.0), (-1, 0))
    if top - upper > 1.6:
        if style != "sassen":                     # Hoenwaard: daar zit de mezekouw tussen de veldtorens
            for t in (-hy * 0.55, hy * 0.55):
                q = fx(t, 0, 0)
                op.window(g, (q.x, q.y), (1, 0), 0.22, upper, upper + 1.2, kind="rond", depth=0.5, mullion=False)
            q = fx(0, 0, 0)
            if style in ("hourd", "trapgevel"):   # Nieuwstad/Dorppoort: bussengat (geschut bij de poort ✅ [P1]) boven de boog
                op.window(g, (q.x, q.y), (1, 0), 0.5, ARCH_TOP + 1.0, ARCH_TOP + 1.3, kind="rond", depth=0.6, mullion=False)
            else:
                op.window(g, (q.x, q.y), (1, 0), 0.7, upper + 1.0, upper + 2.0, kind="spits", depth=0.45, mullion=False)
        city_ts = (-hy * 0.45, hy * 0.45) if hy > 3.5 else (0.0,)
        if style == "hourd":                      # traptoren op de -Y-helft van de stadsgevel, venster op +Y (t < 0)
            city_ts = (-hy * 0.45,)
        for t in city_ts:
            q = cx_(t, 0, 0)
            op.window(g, (q.x, q.y), (-1, 0), 0.9, upper, upper + 1.3, kind="spits", depth=0.45, mullion=False)
        for y, n in ((hy, (0, 1)), (-hy, (0, -1))):
            op.window(g, (0.8, y), n, 0.22, upper + 0.6, upper + 1.8, kind="rond", depth=0.5, mullion=False)
    else:                                             # lage poort: alleen sleuven aan de veldzijde
        for t in (-hy * 0.6, hy * 0.6):
            q = fx(t, 0, 0)
            op.window(g, (q.x, q.y), (1, 0), 0.2, ARCH_TOP - 1.0, ARCH_TOP + 0.2, kind="rond", depth=0.5, mullion=False)

    if style == "hourd":
        # Nieuwstadpoort v4 (POORTEN_1535_VERGELIJKING.md §3.2, A4): breed poortgebouw met de nok langs de muur en
        # topgevels opzij, een houten weergang (hourd ❓) aan de veldzijde onder de lange goot, hakesteen ✅ alleen in
        # de voet (15e eeuw ⚠️), een traptoren aan de stadszijde (asymmetrie), een hijsluik in het dak en een vaan
        # met wimpel ❓. Zo is hij van ver anders dan de Dijkpoort (vierkant, kantelen, tentdak).
        for sx in (-1, 1):
            for sy in (-1, 1):
                for k in range(8):                        # om en om lang langs X en langs Y, tot ~4,4 m
                    lx, ly = (0.7, 0.35) if k % 2 == 0 else (0.35, 0.7)
                    xa, xb = sorted((sx * (hx + 0.02), sx * (hx - lx)))
                    ya, yb = sorted((sy * (hy + 0.02), sy * (hy - ly)))
                    z0 = 0.85 + k * 0.45 + RNG.uniform(-0.02, 0.02)
                    g.add("MI_Zandsteen", bm_box(xa, xb, ya, yb, z0 + 0.02, z0 + 0.43))
        for fr, length in faces(hx, hy):                  # zandstenen lijst onder de goot (geen tandlijst meer)
            g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (-length / 2 - 0.1, length / 2 + 0.1)
                                           for d in (-0.05, 0.13) for z in (top - 0.2, top)]))
        # dak: twee dakvlakken, de goot aan de veldzijde ver uit (over de weergang), aan de stadszijde gewoon
        he = 1.0                                          # weergang steekt zo ver uit
        ridge = top + 6.2
        xe_f, ez_f = hx + he + 0.35, top + 1.75
        xe_c, ez_c = -hx - 0.4, top - 0.2
        ry = hy - 0.12

        def roof_z(x):                                    # bovenkant dakvlak
            if x >= 0:
                return ridge - (ridge - ez_f) * x / xe_f
            return ridge - (ridge - ez_c) * x / xe_c
        for xe, ez in ((xe_f, ez_f), (xe_c, ez_c)):
            g.add("MI_Leien", bm_hull([(x, yy, z) for yy in (-ry, ry)
                                       for x, z in ((xe, ez), (xe, ez - 0.22), (0.0, ridge), (0.0, ridge - 0.25))]), uv="roof")
        # topgevels in de vlakken y = +-hy, 0,2 m boven het dak, met zandstenen afdekking, schouderstukken en vaan
        for s in (-1, 1):
            y0, y1 = sorted((s * hy, s * (hy - 0.45)))
            prof = [(-hx, top - 0.3), (-hx, roof_z(-hx) + 0.2), (0.0, ridge + 0.2), (hx, roof_z(hx) + 0.2), (hx, top - 0.3)]
            walls.append((bm_hull([(x, y, z) for x, z in prof for y in (y0, y1)]), "MI_Baksteen_Groot"))
            for (xa, za), (xb, zb) in (((-hx - 0.08, roof_z(-hx) + 0.2), (0.0, ridge + 0.2)),
                                       ((0.0, ridge + 0.2), (hx + 0.08, roof_z(hx) + 0.2))):
                g.add("MI_Zandsteen", bm_hull([(x, y, z + dz) for x, z in ((xa, za), (xb, zb)) for dz in (0.0, 0.12)
                                               for y in (y0 - 0.06, y1 + 0.06)]))
            for xs in (-hx, hx):                          # schouderstukken onderaan de afdekking
                xa, xb = sorted((xs, xs - math.copysign(0.55, xs)))
                g.add("MI_Zandsteen", bm_box(xa - 0.05, xb + 0.05, y0 - 0.06, y1 + 0.06, roof_z(xs) - 0.2, roof_z(xs) + 0.38))
            op.window(g, (0.0, s * hy), (0, s), 0.55, top + 1.1, top + 2.0, kind="spits", depth=0.4, mullion=False)
            vane(g, 0.0, s * (hy - 0.22), ridge + 0.3, 1.5)
        # wimpel aan de vaan aan de -Y-kant (zichtbaar van ver; kleur van de stad ❓)
        g.add("MI_Laken_Rood", bm_hull([(0.04, -(hy - 0.22) + d, ridge + 0.3 + z) for d in (-0.01, 0.01)
                                        for z in (1.15, 1.45)] + [(1.3, -(hy - 0.22), ridge + 1.38), (1.3, -(hy - 0.24), ridge + 1.36)]))
        # houten weergang aan de veldzijde: balken met korbelen, vloer, plankwand met schietgaten, zijwanden tot het dak
        fz = top - 0.3
        n_b = int(2 * ry / 1.1)
        for k in range(n_b + 1):
            y = -ry + 0.15 + k * (2 * ry - 0.3) / n_b
            g.add("MI_Eiken", bm_box(hx - 0.25, hx + he + 0.12, y - 0.11, y + 0.11, fz - 0.28, fz))
            g.add("MI_Eiken", bm_hull([(x, y + d, z) for d in (-0.08, 0.08)
                                       for x, z in ((hx, fz - 1.5), (hx, fz - 1.25), (hx + he * 0.8, fz - 0.28), (hx + he * 0.6, fz - 0.28))]))
            g.add("MI_Eiken", bm_box(hx + he - 0.14, hx + he + 0.02, y - 0.08, y + 0.08, fz, roof_z(hx + he) - 0.2))
        g.add("MI_HoutGrijs", bm_box(hx - 0.05, hx + he + 0.05, -ry, ry, fz, fz + 0.08))
        g.add("MI_HoutGrijs", bm_box(hx + he - 0.08, hx + he - 0.02, -ry, ry, fz + 0.08, roof_z(hx + he) - 0.2))
        for s in (-1, 1):
            ya, yb = sorted((s * ry, s * (ry - 0.06)))
            g.add("MI_HoutGrijs", bm_hull([(x, y, z) for y in (ya, yb)
                                           for x, z in ((hx, fz), (hx + he, fz), (hx + he, roof_z(hx + he) - 0.2), (hx, roof_z(hx) - 0.2))]))
        for k in range(int(2 * ry / 1.4)):                # schietgaten: smalle donkere sleuven in de plankwand
            y = -ry + 0.7 + k * 1.4 + RNG.uniform(-0.1, 0.1)
            g.add("MI_GlasInLood", bm_box(hx + he - 0.01, hx + he + 0.005, y - 0.05, y + 0.05, fz + 0.55, fz + 1.25))
        # traptoren aan de stadszijde (achtkant, met spits) met deurtje en klimmende sleufjes
        tcx, tcy, tr = -hx - 0.55, -(hy - 1.7), 1.1
        tz = top + 2.0                                    # boven het dakvlak uit, de spits staat vrij
        g.add("MI_Baksteen_Groot", bm_prism(octagon(tcx, tcy, tr), PLINTH, tz))
        g.add("MI_Tufsteen", bm_hull([(x, y, z) for z, rr in ((PLINTH, tr + 0.16), (0.55, tr + 0.16), (0.85, tr))
                                      for x, y in octagon(tcx, tcy, rr)]))
        g.add("MI_Zandsteen", bm_prism(octagon(tcx, tcy, tr + 0.1), tz - 0.22, tz))
        g.add("MI_Leien", bm_hull([(x, y, tz) for x, y in octagon(tcx, tcy, tr + 0.25)] + [(tcx, tcy, tz + 3.4)]), uv="roof")
        g.add("MI_IJzer", bm_box(tcx - 0.02, tcx + 0.02, tcy - 0.02, tcy + 0.02, tz + 3.2, tz + 3.9))
        ap = tr * math.cos(math.pi / 8)
        dfr = wall_frame((tcx - ap, tcy), (-1, 0))
        g.add("MI_Eiken", bm_hull([dfr(t, d, z) for t in (-0.38, 0.38) for d in (-0.06, 0.03) for z in (0.0, 1.85)]))
        g.add("MI_Zandsteen", bm_hull([dfr(t, d, z) for t in (-0.5, 0.5) for d in (-0.02, 0.08) for z in (1.85, 2.1)]))
        for k, z0 in enumerate((2.9, 5.3, 7.7, 10.1)):    # sleufjes klimmen met de trap mee rond de toren
            a = math.pi + (k - 1.5) * 0.45
            fr = wall_frame((tcx + ap * 0.98 * math.cos(a), tcy + ap * 0.98 * math.sin(a)), (math.cos(a), math.sin(a)))
            g.add("MI_GlasInLood", bm_hull([fr(t, d, z) for t in (-0.08, 0.08) for d in (-0.02, 0.06) for z in (z0, z0 + 0.75)]))
            g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (-0.18, 0.18) for d in (-0.02, 0.1) for z in (z0 - 0.1, z0)]))
        ucx.append(bm_prism(octagon(tcx, tcy, tr + 0.1), PLINTH, tz))
        # hijsluik (dakkapel met hijsbalk) aan de stadszijde, uit het midden
        dx0, dx1, dy = -hx + 1.0, -1.0, (1.2, 2.6)
        dz0, dz1 = roof_z(dx0) - 0.3, roof_z(dx0) + 1.5
        g.add("MI_HoutGrijs", bm_box(dx0, dx1, dy[0], dy[1], dz0, dz1))
        g.add("MI_Eiken", bm_box(dx0 - 0.05, dx0 + 0.02, dy[0] + 0.2, dy[1] - 0.2, dz0 + 0.4, dz1 - 0.15))
        g.add("MI_Leien", bm_hull([(x, y, z) for x in (dx0 - 0.25, dx1) for y, z in ((dy[0] - 0.2, dz1 - 0.1), (dy[1] + 0.2, dz1 - 0.1),
                                                                                     ((dy[0] + dy[1]) / 2, dz1 + 0.75))]), uv="roof")
        g.add("MI_Eiken", bm_box(dx0 - 0.9, dx0 + 0.5, (dy[0] + dy[1]) / 2 - 0.09, (dy[0] + dy[1]) / 2 + 0.09, dz1 + 0.1, dz1 + 0.28))
        ucx.append(bm_hull([(x, y, z) for y in (-hy, hy) for x, z in ((xe_c, ez_c), (xe_c, top - 0.5), (hx + he, top - 0.5),
                                                                       (xe_f, ez_f), (0.0, ridge + 0.2))]))

    elif style == "weergang":
        # Waterpoort: op muurhoogte, uitkragende borstwering met kantelen rondom (de weergang loopt erover)
        for fr, length in faces(hx, hy):
            corbel_frieze(g, fr, length, top, 0.3)
            battlements(g, fr, length, top, 0.3)
        ucx.append(bm_hull([(x, y, z) for x in (-hx - 0.3, hx + 0.3) for y in (-hy - 0.3, hy + 0.3) for z in (top, top + 2.1)]))

    elif style == "trapgevel":
        # Dorppoort v4 (POORTEN_1535_VERGELIJKING.md §3.3, B4): de trapgevel alleen aan de stadszijde (boven de daken van
        # de stad); aan de veldzijde een schild (afgewolfd dak) achter een uitgekraagde borstwering met kantelen en een
        # bussengat ✅ [P1] boven de boog. Eerst trapgevels aan beide kanten: van het veld af leek hij een koopmanshuis.
        ridge = top + hy * 1.5
        th = 0.45
        stepped_gable(g, -hx, -1, hy, top, ridge, steps=5, th=th)
        op.window(g, (-hx, 0.0), (-1, 0), 0.6, top + 1.0, top + 2.0, kind="spits", depth=0.4, mullion=False)
        dentil = wall_frame((0.0, hy), (0, 1)), wall_frame((0.0, -hy), (0, -1))
        for fr in dentil:
            dentil_band(g, fr, 2 * hx, top)
        ffr = wall_frame((hx, 0.0), (1, 0))
        corbel_frieze(g, ffr, 2 * hy, top, 0.3)
        battlements(g, ffr, 2 * hy, top, 0.3)
        # dak: zadeldak vanaf de trapgevel, aan de veldkant een schild met dezelfde helling als de zijvlakken
        over = 0.35
        slope = (ridge - top) / hy
        ez = top - over * slope
        xc, xf = -hx + th, hx - 0.05
        xr = xf - (hy + over)                                   # einde van de nok, begin van het schild
        g.add("MI_Leien", bm_hull([(xc, s_ * (hy + over), ez) for s_ in (-1, 1)] + [(xf, s_ * (hy + over), ez) for s_ in (-1, 1)] +
                                  [(xc, 0.0, ridge), (xr, 0.0, ridge)]), uv="roof")
        ucx.append(bm_hull([(xc, s_ * (hy + over), ez) for s_ in (-1, 1)] + [(xf, s_ * (hy + over), ez) for s_ in (-1, 1)] +
                           [(xc, 0.0, ridge + 0.6), (xr, 0.0, ridge)]))
        ucx.append(bm_box(hx - 0.2, hx + 0.3, -hy - 0.3, hy + 0.3, top, top + 2.1))

    elif style == "zadeldak":
        # Slotpoort v4 (POORTEN_1535_VERGELIJKING.md §3.4, B3): de nok evenwijdig aan de muur (eerst langs de doorgang:
        # met de puntgevel naar voren las hij als kapel of schuur), topgevels opzij boven de weergang, een wapensteen
        # boven de boog aan de kasteelzijde (Gelderse leeuw ⚠️; het wapen zelf komt later als decal) en een vlaggenstok.
        ridge = top + hx * 1.3
        for sy in (-1, 1):                                       # topgevels aan de muurkant, met een luikje
            y0, y1 = sorted((sy * hy, sy * (hy - 0.45)))
            g.add("MI_Baksteen_Groot", bm_hull([(x, y, z) for y in (y0, y1) for x, z in ((-hx, top), (hx, top), (0.0, ridge))]))
            fr = wall_frame((0.0, sy * hy), (0, sy))
            g.add("MI_Eiken", bm_hull([fr(t, d, z) for t in (-0.35, 0.35) for d in (0.0, 0.05) for z in (top + 0.6, top + 1.5)]))
            g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (-0.5, 0.5) for d in (0.0, 0.12) for z in (top + 0.45, top + 0.58)]))
        for fr in (wall_frame((hx, 0.0), (1, 0)), wall_frame((-hx, 0.0), (-1, 0))):   # goot aan veld- en stadszijde
            g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (-hy - 0.1, hy + 0.1) for d in (-0.05, 0.15) for z in (top - 0.15, top)]))
        # dak: saddle_roof legt de nok langs u; bouw hem met u = Y en spiegel X <-> Y terug
        tg = Group()
        saddle_roof(tg, -hy, hy, -hx, hx, top, ridge, over=0.45, gable_over=0.25)
        for mat, bm in tg.parts.items():
            for v in bm.verts:
                v.co.x, v.co.y = v.co.y, v.co.x
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
            me = bpy.data.meshes.new("tmp")
            bm.to_mesh(me)
            bm.free()
            g.parts.setdefault(mat, bmesh.new()).from_mesh(me)
            bpy.data.meshes.remove(me)
        # wapensteen boven de boog (veldzijde = naar het kasteel): zandstenen plaat met lijst, schild in reliëf
        fr = wall_frame((hx, 0.0), (1, 0))
        z0, z1 = ARCH_TOP + 0.35, top - 0.3
        g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (-0.7, 0.7) for d in (0.0, 0.1) for z in (z0, z1)]))
        g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (-0.8, 0.8) for d in (0.0, 0.16) for z in (z0 - 0.12, z0)]))
        g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (-0.8, 0.8) for d in (0.0, 0.16) for z in (z1, z1 + 0.12)]))
        sh_w, sh_t, sh_b = 0.45, z1 - 0.15, z0 + 0.12               # schild: rechte bovenkant, gebogen naar een punt
        shield = [(-sh_w, sh_t), (sh_w, sh_t)] + [(sh_w * math.cos(a * math.pi / 16), sh_b + (sh_t - sh_b) * 0.55 * (1 - math.sin(a * math.pi / 16)))
                                                  for a in range(1, 9)]
        shield += [(-t, z) for t, z in reversed(shield[2:-1])] + [(0.0, sh_b)]
        g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t, z in shield for d in (0.1, 0.17)]))
        g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (-0.55, 0.55) for d in (0.1, 0.2) for z in (sh_t, sh_t + 0.12)]))   # helmband
        # vlaggenstok op de nok, met een vaantje (rood laken ❓; Gelre was blauw met een gouden leeuw)
        g.add("MI_IJzer", bm_prism(ngon(0.0, hy - 0.6, 0.04, 8), ridge - 0.2, ridge + 3.2))
        g.add("MI_Laken_Rood", bm_hull([(x, hy - 0.6 + dy, z) for x, dy, z in ((0.0, 0.0, ridge + 3.1), (0.0, 0.0, ridge + 2.3),
                                                                               (1.4, 0.03, ridge + 2.75), (1.4, -0.03, ridge + 2.68))]))
        ucx.append(bm_hull([(x, y, z) for y in (-hy - 0.25, hy + 0.25) for x, z in ((-hx - 0.45, top - 0.4), (hx + 0.45, top - 0.4), (0.0, ridge + 0.4))]))

    elif style == "sassen":
        # Hoenwaardsche poort naar de Sassenpoort: vier achtkante hoektorens (de twee aan de veldzijde groter en
        # hoger), een uitkragende borstwering met kantelen tussen de torens, een schilddak met een dakruiter
        for fr, length in faces(hx, hy):
            dentil_band(g, fr, length, top)
        ridge = hip_roof(g, hx - 0.6, hy - 0.6, top + 0.6, hy * 1.45, over=0.2)
        # v4 (POORTEN_1535_VERGELIJKING.md §1.1/§3.1): geen kantelen meer (die zijn bij de Sassenpoort van 1898)
        # dakruiter: achtkant lantaarntje met spits op de nok (oudere dakruiter waarschijnlijk ⚠️), met windvaan
        rz = ridge - 0.3
        g.add("MI_Eiken", bm_prism(octagon(0, 0, 0.55), rz, rz + 1.6))
        g.add("MI_Leien", bm_hull([(x, y, rz + 1.6) for x, y in octagon(0, 0, 0.75)] + [(0, 0, rz + 5.0)]), uv="roof")
        vane(g, 0.0, 0.0, rz + 4.8, 1.6)
        r_f = 2.1
        z_mid = top * 0.5 + 0.5
        for sy in (-1, 1):
            # veldzijde: onderaan rond, vanaf halve hoogte achtkant op een uitgekraagde boogfries ✅
            sassen_tower(g, hx - 0.3, sy * (hy - 0.3), r_f, z_mid, top + 3.5, 8.5, (1, sy))
            ucx.append(bm_prism(octagon(hx - 0.3, sy * (hy - 0.3), r_f + 0.25), PLINTH, top + 3.5))
            # stadszijde: hangtorentjes (staan niet op de grond) ✅
            hanging_turret(g, -hx - 0.35, sy * (hy + 0.35), 1.15, top - 4.5, top + 1.8, 5.0, (-1, sy))
        machicolation(g, hx, 2 * (hy - 0.3 - r_f) + 0.6, top - 2.6)
        for xf, n in ((hx, (1, 0)), (-hx, (-1, 0))):            # beeldnissen boven de poortbogen ✅
            niche_with_statue(g, op, xf, n, ARCH_TOP + 0.7)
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
    weather_and_finish(coll, p, seed)
    for i, bm in enumerate(ucx):
        ob = bm_to_object(bm, f"UCX_{name}_{i:02d}", None, coll)
        ob.display_type = "WIRE"
        ob.hide_render = True
    tris = sum(sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o in coll.objects if not o.name.startswith("UCX_"))
    print(f"[EW] {name}: {tris} driehoeken, deuren x={p['door_x']}, valhek x={p['slot_x']}, breedte {2 * hy} m")


# --- Bolwerk voor de Nieuwstadpoort (v4, A4) -------------------------------------------------------------------------
# Rekeningen 1460-1487 ✅ [P1]: "dat bolwerck buten der Nyerstatpoirte gemaict", "dat huysken voir die Nijerstatpoirte",
# een bus bij de poort en een ronneboem ⚠️ (slagboom?). Vorm ❓: een vroeg bolwerk was een aarden wal met een palissade,
# hier met een bakstenen bekleding aan de buitenkant en een tufstenen voet zoals de muur. Het ligt op de strook tussen
# de binnen- en de buitengracht, direct na de Nieuwstadbrug. Lokaal: oorsprong = het veldeinde van de brug (B) op
# maaiveld, +X = van de stad af (zelfde as als de brug), Y langs de gracht. Geplaatst via bridges.json ("outworks").
BOLWERK = "SM_Poort_Nieuwstad_Bolwerk"
BW_SIDE, BW_FRONT, BW_GAP = 8.8, 13.5, 2.1     # halve breedte, voorkant (X), halve breedte van de toegang


def rampart(g, ucx, a, b, center, rng, gap_at=None, ext=(0.6, 0.6)):
    """Wal van a naar b (2D, lokaal): bakstenen bekleding buiten met talud en tufstenen voet, aarden kruin en binnentalud,
    palissade op de buitenrand. gap_at = afstand langs de wal waar een opening in de palissade zit (voor de bus);
    ext = hoe ver de wal voorbij a en b doorloopt (overlap in de hoeken, 0 aan de toegang)."""
    ax, ay = a
    bx, by = b
    L = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / L, (by - ay) / L
    nx, ny = -ty, tx
    mx, my = (ax + bx) / 2, (ay + by) / 2
    if (mx - center[0]) * nx + (my - center[1]) * ny < 0:
        nx, ny = -nx, -ny                                   # normaal naar buiten

    def P(t, d, z):                                         # t langs de wal (0..L), d naar buiten (0 = buitengevel)
        return (ax + tx * t + nx * d, ay + ty * t + ny * d, z)
    t0, t1 = -ext[0], L + ext[1]
    g.add("MI_Baksteen_Groot", bm_hull([P(t, d, z) for t in (t0, t1) for d, z in ((0.3, -1.4), (0.0, 1.3), (-0.9, 1.3), (-0.9, -1.4))]))
    g.add("MI_Tufsteen", bm_hull([P(t, d, z) for t in (t0 - 0.05, t1 + 0.05)
                                  for d, z in ((0.42, -1.4), (0.36, 0.25), (0.1, 0.5), (-0.2, 0.5), (-0.2, -1.4))]))
    g.add("MI_Zandsteen", bm_hull([P(t, d, z) for t in (t0, t1) for d, z in ((0.08, 1.22), (0.08, 1.34), (-0.4, 1.34), (-0.4, 1.22))]))
    g.add("MI_Graszode", bm_hull([P(t, d, z) for t in (t0 + 0.2, t1 - 0.2)        # aarden wal met gras (v4 punt 4)
                              for d, z in ((-0.05, 1.3), (-0.3, 2.0), (-1.7, 2.1), (-3.3, -0.5), (-0.6, -0.5))]))
    ucx.append(bm_hull([P(t, d, z) for t in (t0, t1) for d, z in ((0.3, -1.4), (0.0, 3.3), (-1.0, 3.3), (-3.2, -0.5))]))
    # palissade: gepunte eiken palen, niet allemaal even hoog of recht, met een regel aan de binnenkant
    k, t = 0, 0.12
    while t < L - 0.1:
        if gap_at is None or abs(t - gap_at) > 0.55:
            h = 1.45 + rng.uniform(-0.15, 0.12)
            lean = rng.uniform(-0.04, 0.04)
            r = 0.1 + rng.uniform(-0.015, 0.015)
            base = [P(t + r * math.cos(q), -0.35 + r * math.sin(q), 1.75) for q in (0.4, 2.0, 3.6, 5.2)]
            top_ = [P(t + r * math.cos(q) + lean * h, -0.35 + r * math.sin(q), 1.75 + h) for q in (0.4, 2.0, 3.6, 5.2)]
            tip = P(t + lean * (h + 0.25), -0.35, 1.75 + h + 0.28)
            g.add("MI_HoutGrijs" if k % 5 == 3 else "MI_Eiken", bm_hull(base + top_ + [tip]))
        k += 1
        t += 0.23 + rng.uniform(-0.01, 0.02)
    for zz in (2.25, 2.95):
        g.add("MI_Eiken", bm_hull([P(tt, d, z) for tt in (0.0, L) for d in (-0.47, -0.55) for z in (zz, zz + 0.12)]))
    return P, L


def _loft(rings, seg, cap0=True, cap1=False):
    """Buis langs een rij ringen [(punten-functie)]: rings = lijst van lijsten met seg punten; vierhoeken ertussen."""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    for a, b in zip(vs, vs[1:]):
        for k in range(seg):
            k1 = (k + 1) % seg
            bm.faces.new((a[k], a[k1], b[k1], b[k]))
    if cap0:
        bm.faces.new(list(reversed(vs[0])))
    if cap1:
        bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bus(g, x, y, yaw):
    """Bus (licht geschut, ~1530) op een houten affuit met twee wielen; yaw in radialen (0 = +X).
    v2 (2026-11-27, feedback 2026-11-26 (48) "de kanonnen zien er raar en onaf uit": tienhoekig blok zonder monding op een
    wig): ronde gegoten loop met versterkingsringen, mondingsverdikking, uitgeboorde monding en een knop achteraan;
    draaipennen in twee wangen met dwarsregels; as en twee spaakwielen met ijzeren band. De as van de loop blijft
    u -0,6 .. 1,45 op z = 0,9 + 0,05 u (AEWCannon: monding op u 1,45, setup_cannons.py)."""
    c, s = math.cos(yaw), math.sin(yaw)
    SEG = 24

    def R(u, v, z):
        return (x + c * u - s * v, y + s * u + c * v, z)

    def ring_x(u, r, zc):                                     # ring loodrecht op de loop (as in het u-z-vlak)
        return [R(u - 0.05 * r * math.sin(2 * math.pi * k / SEG), r * math.cos(2 * math.pi * k / SEG),
                  zc + r * math.sin(2 * math.pi * k / SEG)) for k in range(SEG)]

    def zax(u):
        return 0.9 + 0.05 * u
    # loop: (u, straal) van achter naar voren
    prof = [(-0.6, 0.15), (-0.6, 0.175), (-0.5, 0.185), (-0.47, 0.172), (-0.1, 0.16), (-0.07, 0.168), (-0.02, 0.168),
            (0.01, 0.155), (0.6, 0.135), (0.63, 0.143), (0.68, 0.143), (0.71, 0.132), (1.28, 0.112), (1.33, 0.13),
            (1.45, 0.128), (1.45, 0.055), (1.25, 0.05)]
    g.add("MI_IJzer", _loft([ring_x(u, r, zax(u)) for u, r in prof], SEG, cap0=True, cap1=True))
    # knop (cascabel) achteraan
    g.add("MI_IJzer", bm_hull([R(-0.6 - d, rr * math.cos(a), zax(-0.6) + rr * math.sin(a)) for d, rr in
                               ((0.0, 0.05), (0.06, 0.035), (0.1, 0.055), (0.15, 0.04)) for a in
                               [2 * math.pi * k / 12 for k in range(12)]]))
    # draaipennen (tappen) op u 0,25, dwars door de wangen
    ut = 0.25
    for sv in (-1, 1):
        g.add("MI_IJzer", bm_hull([R(ut + 0.045 * math.cos(a), sv * v, zax(ut) + 0.045 * math.sin(a))
                                   for v in (0.1, 0.26) for a in [2 * math.pi * k / 12 for k in range(12)]]))
    # wangen: twee eiken planken, achter (staart) op de grond, voor onder de tappen uitgesneden
    for sv in (-1, 1):
        prof2 = [(-1.45, 0.02), (-1.45, 0.24), (0.05, zax(0.05) - 0.06), (0.17, zax(0.17) - 0.07),
                 (0.33, zax(0.33) - 0.07), (0.5, zax(0.5) - 0.18), (0.55, 0.42), (0.3, 0.3), (-1.2, 0.02)]
        g.add("MI_Eiken", bm_hull([R(u, sv * v, z) for v in (0.17, 0.25) for u, z in prof2]))
        g.add("MI_IJzer", bm_box(*sorted((R(ut - 0.08, sv * 0.255, 0)[0], R(ut + 0.08, sv * 0.255, 0)[0])),
                                 *sorted((R(ut - 0.08, sv * 0.255, 0)[1], R(ut + 0.08, sv * 0.262, 0)[1])),
                                 zax(ut) + 0.03, zax(ut) + 0.06))       # tapdeksel
    for u0, u1, z0, z1 in ((-1.25, -1.1, 0.06, 0.2), (-0.5, -0.38, 0.4, 0.52), (0.38, 0.5, 0.45, 0.6)):   # dwarsregels
        g.add("MI_Eiken", bm_hull([R(u, v, z) for u in (u0, u1) for v in (-0.18, 0.18) for z in (z0, z1)]))
    # as en wielen (spaken, naaf, velg met ijzeren band)
    ua, za, rw = 0.25, 0.42, 0.42
    g.add("MI_Eiken", bm_hull([R(ua + 0.06 * math.cos(a), v, za + 0.06 * math.sin(a))
                               for v in (-0.56, 0.56) for a in [2 * math.pi * k / 10 for k in range(10)]]))
    for sv in (-1, 1):
        v0, v1 = sv * 0.36, sv * 0.47

        def circ(r, v):
            return [R(ua + r * math.cos(2 * math.pi * k / SEG), v, za + r * math.sin(2 * math.pi * k / SEG)) for k in range(SEG)]
        # velg: ring tussen r 0,33 en 0,40 (als buis: buiten, voor, binnen, achter)
        g.add("MI_Eiken", _loft([circ(0.40, v0), circ(0.40, v1), circ(0.33, v1), circ(0.33, v0), circ(0.40, v0)], SEG,
                                cap0=False))
        g.add("MI_IJzer", _loft([circ(rw, v0 + sv * 0.005), circ(rw, v1 - sv * 0.005), circ(0.40, v1 - sv * 0.005),
                                 circ(0.40, v0 + sv * 0.005), circ(rw, v0 + sv * 0.005)], SEG, cap0=False))
        g.add("MI_Eiken", bm_hull([R(ua + 0.1 * math.cos(a), v, za + 0.1 * math.sin(a))     # naaf
                                   for v in (sv * 0.32, sv * 0.52) for a in [2 * math.pi * k / 12 for k in range(12)]]))
        for k in range(10):                                                                  # spaken
            a = 2 * math.pi * k / 10
            ca, sa = math.cos(a), math.sin(a)
            g.add("MI_Eiken", bm_hull([R(ua + rr * ca - t * sa, v, za + rr * sa + t * ca)
                                       for rr in (0.09, 0.34) for t in (-0.022, 0.022)
                                       for v in (sv * 0.39, sv * 0.44)]))


def build_bolwerk():
    rng = random.Random(1468)
    RNG.seed(1468)
    coll = bpy.data.collections.new(BOLWERK)
    bpy.context.scene.collection.children.link(coll)
    g, ucx = Group(), []
    center = (7.0, 0.0)
    corners = [(1.0, -BW_SIDE), (11.5, -BW_SIDE), (BW_FRONT, -4.5), (BW_FRONT, -BW_GAP)]
    for i in range(3):
        ext = (0.3, 0.0) if i == 2 else (0.0 if i == 0 else 0.3, 0.3)   # niet de gracht in, niet de toegang in
        a, b = corners[i], corners[i + 1]
        rampart(g, ucx, a, b, center, rng, ext=ext)
        rampart(g, ucx, (a[0], -a[1]), (b[0], -b[1]), center, rng, ext=ext)
    # toegang: twee eiken stijlen met een bovenregel en een afdakje; de deuren staan overdag open (naar binnen gedraaid)
    for s in (-1, 1):
        g.add("MI_Eiken", bm_box(BW_FRONT - 0.55, BW_FRONT - 0.15, s * BW_GAP - 0.2, s * BW_GAP + 0.2, -0.6, 4.2))
        g.add("MI_Eiken", bm_box(BW_FRONT - 0.5 - 0.06 - 1.95, BW_FRONT - 0.5 - 0.06, s * (BW_GAP - 0.25) - 0.04,
                                 s * (BW_GAP - 0.25) + 0.04, 0.12, 3.0))
        for zz in (0.5, 1.5, 2.5):                          # klampen op de deur
            g.add("MI_IJzer", bm_box(BW_FRONT - 2.4, BW_FRONT - 0.7, s * (BW_GAP - 0.25) - 0.06, s * (BW_GAP - 0.25) + 0.06, zz, zz + 0.07))
        ucx.append(bm_box(BW_FRONT - 0.55, BW_FRONT - 0.15, s * BW_GAP - 0.2, s * BW_GAP + 0.2, -0.6, 4.2))
    g.add("MI_Eiken", bm_box(BW_FRONT - 0.6, BW_FRONT - 0.1, -BW_GAP - 0.5, BW_GAP + 0.5, 3.85, 4.2))
    g.add("MI_HoutGrijs", bm_hull([(x, y, z) for y in (-BW_GAP - 0.3, BW_GAP + 0.3)
                                   for x, z in ((BW_FRONT + 0.2, 4.18), (BW_FRONT - 0.6, 4.45), (BW_FRONT - 0.6, 4.53), (BW_FRONT + 0.2, 4.26))]))
    # huisje (waak-/tolhuisje) tegen de oostwal: bakstenen muurtjes, rieten zadeldak, deur naar de weg, schoorsteen
    hx0, hx1, hy0, hy1, eave, rid = 2.2, 6.4, 3.0, 6.3, 2.3, 5.1
    g.add("MI_Baksteen_Klein", bm_box(hx0, hx1, hy0, hy1, -0.8, eave))
    g.add("MI_Tufsteen", bm_box(hx0 - 0.06, hx1 + 0.06, hy0 - 0.06, hy1 + 0.06, -0.8, 0.3))
    for xg in (hx0, hx1 - 0.3):
        gable_wall(g, xg, xg + 0.3, hy0, hy1, eave, rid - 0.1, mat="MI_Baksteen_Klein")
    saddle_roof(g, hx0 - 0.2, hx1 + 0.2, hy0, hy1, eave, rid, over=0.45, gable_over=0.0, mat="MI_Riet")
    g.add("MI_Eiken", bm_box(3.5, 4.4, hy0 - 0.06, hy0 + 0.02, 0.05, 1.9))                       # deur
    g.add("MI_Zandsteen", bm_box(3.35, 4.55, hy0 - 0.08, hy0 + 0.05, 1.9, 2.05))
    g.add("MI_GlasInLood", bm_box(5.0, 5.7, hy0 - 0.03, hy0 + 0.02, 1.0, 1.7))                    # venstertje + luik
    g.add("MI_Eiken", bm_box(5.72, 5.78, hy0 - 0.75, hy0 - 0.03, 1.0, 1.7))
    g.add("MI_Eiken", bm_box(5.0, 5.7, hy0 - 0.16, hy0 - 0.04, 0.92, 1.0))
    g.add("MI_Baksteen_Klein", bm_box(5.6, 6.1, 4.4, 5.0, 2.0, rid + 0.9))                     # schoorsteen
    g.add("MI_Zandsteen", bm_box(5.55, 6.15, 4.35, 5.05, rid + 0.9, rid + 1.0))
    g.add("MI_Eiken", bm_box(2.4, 3.3, hy0 - 0.55, hy0 - 0.2, 0.42, 0.5))                          # bank bij de deur
    for xb in (2.5, 3.2):
        g.add("MI_Eiken", bm_box(xb - 0.05, xb + 0.05, hy0 - 0.5, hy0 - 0.25, 0.0, 0.42))
    g.add("MI_IJzer", bm_box(4.6, 4.64, hy0 - 0.45, hy0, 2.0, 2.04))                               # haak met lantaarn
    lx, ly, lz = 4.62, hy0 - 0.45, 1.75                    # zelfde punt als LAMPS in setup_hattem_lights.py
    g.add("MI_IJzer", bm_box(lx - 0.005, lx + 0.005, ly - 0.005, ly + 0.005, lz + 0.16, 2.0))
    g.add("MI_IJzer", bm_hull([(lx + dx, ly + dy, lz + 0.16) for dx in (-0.09, 0.09) for dy in (-0.09, 0.09)] + [(lx, ly, lz + 0.24)]))
    g.add("MI_Linnen", bm_box(lx - 0.075, lx + 0.075, ly - 0.075, ly + 0.075, lz - 0.1, lz + 0.15))
    g.add("MI_IJzer", bm_box(lx - 0.09, lx + 0.09, ly - 0.09, ly + 0.09, lz - 0.13, lz - 0.1))
    ucx.append(bm_box(hx0, hx1, hy0, hy1, -0.8, eave))
    ucx.append(bm_hull([(x, y, z) for x in (hx0 - 0.2, hx1 + 0.2) for y, z in ((hy0 - 0.45, eave - 0.3), (hy1 + 0.45, eave - 0.3),
                                                                             ((hy0 + hy1) / 2, rid))]))
    # slagboom (ronneboem ⚠️) bij de brug, open: draaipaal met een tegengewicht, boom schuin omhoog langs de weg
    px_, py_ = 1.6, -2.6
    g.add("MI_Eiken", bm_box(px_ - 0.15, px_ + 0.15, py_ - 0.15, py_ + 0.15, -0.5, 1.15))
    ang = math.radians(30)
    g.add("MI_Eiken", bm_hull([(px_ + dx, py_ + dy, 1.15 + rr * math.sin(ang) + dz)
                               for rr in (-1.2, 4.6) for dx, dz in ((rr * math.cos(ang) - 0.07, 0), (rr * math.cos(ang) + 0.07, 0.12))
                               for dy in (-0.07, 0.07)]))
    cw = (px_ - 1.2 * math.cos(ang), 1.15 - 1.2 * math.sin(ang))
    g.add("MI_Tufsteen", bm_box(cw[0] - 0.25, cw[0] + 0.25, py_ - 0.2, py_ + 0.2, cw[1] - 0.15, cw[1] + 0.25))
    g.add("MI_Eiken", bm_box(px_ - 0.12, px_ + 0.12, -py_ - 0.12, -py_ + 0.12, -0.5, 1.05))       # rustpaal aan de overkant
    # bus achter de toegang, gericht op de opening (verdediging van binnenuit)
    bus(g, 9.0, -4.3, math.radians(18))
    g.to_objects(coll, BOLWERK)
    weather_and_finish(coll, dict(hx=7.0, hy=BW_SIDE, top=2.4), 1468)
    for i, bm in enumerate(ucx):
        ob = bm_to_object(bm, f"UCX_{BOLWERK}_{i:02d}", None, coll)
        ob.display_type = "WIRE"
        ob.hide_render = True
    tris = sum(sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o in coll.objects if not o.name.startswith("UCX_"))
    print(f"[EW] {BOLWERK}: {tris} driehoeken")


# --- Watertrap bij de Waterpoort (2026-11-15) ------------------------------------------------------------------------
# "de Waterpoort gaf via een trap toegang tot de Streng" ✅ [R]; vorm ❓: tufstenen treden tussen bakstenen wangen met
# een zandstenen afdekking, onderaan een eiken steiger op palen met twee meerpalen. De treden komen uit bridges.json
# (Tools/Terrain/build_hattem_bridges.py, water_stair(): per trede de grond eronder), dus eerst dat script draaien.
# Lokaal: oorsprong = bovenste trede (kruin van de oever) op maaiveld, +X = de trap af naar het water, Y = langs de oever.
WATERTRAP = "SM_Poort_Waterpoort_Trap"
BRIDGES_JSON = ROOT / "Art/Terrain/Hattem_1535/bridges.json"


def build_watertrap():
    import json
    data = json.loads(BRIDGES_JSON.read_text(encoding="utf-8"))
    st = next(o for o in data["outworks"] if o["asset"] == WATERTRAP)["stair"]
    run, half, tops, lows = st["run"], st["half"], st["tops"], st["lows"]
    deck, bottom = st["deck"], st["bottom"]
    rng = random.Random(1535)
    coll = bpy.data.collections.new(WATERTRAP)
    bpy.context.scene.collection.children.link(coll)
    g, ucx = Group(), []
    n = len(tops)
    foot = n * run
    for i, (t, lo) in enumerate(zip(tops, lows)):
        x0, x1 = i * run, (i + 1) * run
        base = min(lo, t) - 0.5
        # trede: tufsteen, iets ongelijk (versleten), met een neus die 3 cm uitsteekt
        dz = rng.uniform(-0.012, 0.0)
        g.add("MI_Tufsteen", bm_hull([(x, y, z) for x in (x0 - 0.03, x1) for y in (-half, half)
                                      for z in (t - 0.14 + dz, t + dz)]))
        g.add("MI_Baksteen_Groot", bm_box(x0, x1, -half, half, base, t - 0.14))
        ucx.append(bm_box(x0, x1, -half, half, base, t))         # treden: voor de voet-IK (Visibility), niet de capsule
    # wangen: bakstenen muurtjes langs beide kanten, 0,45 boven de treden, zandstenen afdekking, schuin mee
    prof = [(i * run, t) for i, t in enumerate(tops)] + [(foot, deck)]
    for sgn in (-1, 1):
        y0, y1 = sorted((sgn * half, sgn * (half + 0.36)))
        for i in range(len(prof) - 1):
            (xa, za), (xb, zb) = prof[i], prof[i + 1]
            lo = min(lows[min(i, n - 1)], zb) - 0.5
            g.add("MI_Baksteen_Groot", bm_hull([(x, y, z) for x, zt in ((xa, za), (xb, zb)) for y in (y0, y1)
                                                for z in (lo, zt + 0.38)]))
            g.add("MI_Zandsteen", bm_hull([(x, y, z) for x, zt in ((xa, za), (xb, zb)) for y in (y0 - 0.04, y1 + 0.04)
                                           for z in (zt + 0.38, zt + 0.46)]))
        for k in range(0, len(prof) - 1, 4):                     # collision per 4 treden
            seg = prof[k:k + 5]
            ucx.append(bm_hull([(x, y, z) for x, zt in seg for y in (y0, y1) for z in (zt - 0.6, zt + 0.46)]))
    # steiger: eiken dek op palen, 3 m het water in en 8 m langs de oever
    dx0, dx1, hy_ = foot - 0.2, foot + 3.0, 4.0
    for k in range(int((dx1 - dx0) / 0.24)):                     # planken dwars op de trap
        xa = dx0 + k * 0.24
        g.add("MI_Eiken", bm_box(xa + 0.01, xa + 0.23, -hy_ + rng.uniform(-0.05, 0.05), hy_ + rng.uniform(-0.05, 0.05),
                                 deck - 0.06 + rng.uniform(-0.01, 0.0), deck))
    for y in (-hy_ + 0.3, -1.3, 1.3, hy_ - 0.3):                 # balken onder het dek
        g.add("MI_Eiken", bm_box(dx0, dx1, y - 0.1, y + 0.1, deck - 0.26, deck - 0.06))
    for x in (dx0 + 0.15, (dx0 + dx1) / 2, dx1 - 0.15):
        for y in (-hy_ + 0.3, -1.3, 1.3, hy_ - 0.3):
            g.add("MI_Eiken", bm_prism(ngon(x, y, 0.13, 8), bottom, deck - 0.06))
    for y in (-hy_ + 0.3, hy_ - 0.3):                            # meerpalen boven het dek uit
        g.add("MI_Eiken", bm_prism(ngon(dx1 - 0.15, y, 0.14, 8), deck, deck + 0.85))
        g.add("MI_IJzer", bm_prism(ngon(dx1 - 0.15, y, 0.15, 8), deck + 0.6, deck + 0.66))
    ucx.append(bm_box(dx0, dx1, -hy_, hy_, deck - 0.3, deck))
    g.to_objects(coll, WATERTRAP)
    weather_and_finish(coll, dict(hx=-1.0, hy=4.0, top=0.4), 1535)   # hx < 0: geen 'doorgang'-vuil
    build_watertrap_helling(st, prof, dx0, dx1, hy_)
    for i, bm in enumerate(ucx):
        ob = bm_to_object(bm, f"UCX_{WATERTRAP}_{i:02d}", None, coll)
        ob.display_type = "WIRE"
        ob.hide_render = True
    tris = sum(sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o in coll.objects if not o.name.startswith("UCX_"))
    print(f"[EW] {WATERTRAP}: {n} treden, {tris} driehoeken, {len(ucx)} collision-blokken")


def build_watertrap_helling(st, prof, dx0, dx1, hy_):
    """Onzichtbare helling voor de capsule (CLAUDE.md: trappen = echte treden + helling door de neuzen, profiel
    InvisibleWall). De treden in SM_Poort_Waterpoort_Trap laten Pawn door (setup_hattem_walls.py); deze helling,
    de wangen en het steigerdek houden de speler tegen. Zonder: de capsule stapt per trede en de speler hupt omhoog."""
    run, half, tops = st["run"], st["half"], st["tops"]
    name = WATERTRAP + "_Helling"
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    nose = [(0.0, tops[0])] + [((i + 1) * run, t) for i, t in enumerate(tops)] + [(dx0 + 0.6, st["deck"])]
    ucx = []
    for (xa, za), (xb, zb) in zip(nose, nose[1:]):
        if xb - xa < 1e-3:
            continue
        pts = [(x, y, z) for x, zt in ((xa, za), (xb, zb)) for y in (-half, half) for z in (zt - 0.35, zt)]
        ucx.append(bm_hull(pts))
    for sgn in (-1, 1):                                          # wangen
        y0, y1 = sorted((sgn * half, sgn * (half + 0.36)))
        for k in range(0, len(prof) - 1, 4):
            seg = prof[k:k + 5]
            ucx.append(bm_hull([(x, y, z) for x, zt in seg for y in (y0, y1) for z in (zt - 0.6, zt + 0.46)]))
    ucx.append(bm_box(dx0, dx1, -hy_, hy_, st["deck"] - 0.3, st["deck"]))
    # render-mesh: een dun vlak op de helling (onzichtbaar in het spel; de pipeline wil een mesh met UV en materiaal)
    g = Group()
    g.add("MI_Tufsteen", bm_hull([(x, y, z) for x, zt in (nose[0], nose[-1]) for y in (-0.05, 0.05) for z in (zt - 0.02, zt)]))
    g.to_objects(coll, name)
    for i, bm in enumerate(ucx):
        ob = bm_to_object(bm, f"UCX_{name}_{i:02d}", None, coll)
        ob.display_type = "WIRE"
        ob.hide_render = True
    print(f"[EW] {name}: {len(ucx)} collision-blokken (helling, wangen, steiger)")


def build():
    reset_scene()
    for nm, rgb in (("MI_Baksteen_Groot", (0.45, 0.2, 0.15)), ("MI_Zandsteen", (0.7, 0.62, 0.45)),
                    ("MI_Leien", (0.18, 0.19, 0.22)), ("MI_GlasInLood", (0.05, 0.07, 0.06)), ("MI_Eiken", (0.3, 0.22, 0.15)),
                    ("MI_Tufsteen", (0.55, 0.52, 0.45)), ("MI_IJzer", (0.1, 0.1, 0.11)), ("MI_HoutGrijs", (0.35, 0.33, 0.3)),
                    ("MI_Laken_Rood", (0.5, 0.08, 0.06)), ("MI_Graszode", (0.25, 0.32, 0.12)), ("MI_Linnen", (0.7, 0.62, 0.45)), ("MI_Baksteen_Klein", (0.5, 0.24, 0.17)),
                    ("MI_Riet", (0.45, 0.38, 0.22))):
        hc.MATS[nm] = material(nm, rgb)
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    for name, p in GATES.items():
        if not only or name in only:
            build_gate(name, p)
    if not only or BOLWERK in only:
        build_bolwerk()
    if not only or WATERTRAP in only:
        build_watertrap()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    print(f"[EW] poorten -> {OUT}")


if __name__ == "__main__":
    build()
