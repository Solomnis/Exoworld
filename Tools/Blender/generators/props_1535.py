"""Genereert Art/Blender/Era1500/Props/Props_1535.blend: rekwisieten voor 1535 (één collectie per asset).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/props_1535.py

Assets (draaipunt midden onderaan; maten op ware grootte, aannames ❓ uit gangbare 16e-eeuwse vormen, o.a. Bruegel):
  SM_Prop_Ton          eiken ton (duigen, bol), 6 ijzeren hoepels              ~0,6 x 0,9 m
  SM_Prop_Kuip         halve ton met twee oren (water, was, bluswater smidse)
  SM_Prop_Kar          tweewielige kar met zijborden, rustend op de disselbomen
  SM_Prop_Marktkraam   kraam: schragentafel, vier palen, schuin linnen zeil
  SM_Prop_Kruik / SM_Prop_Kan / SM_Prop_Kom / SM_Prop_Grape (driepotige kookpot)  roodbakkend aardewerk
  SM_Prop_Zak          graanzak van linnen, dichtgebonden
  SM_Prop_ZakOpen      open graanzak (rand omgeslagen) met graan (MI_Graan), een beetje gemorst ernaast
  SM_Prop_KuipWater    kuip met water (MI_Pekel: donker en glanzend)
  SM_Prop_KarHooi      kar met een lading hooi (MI_Stro) die boven de zijborden uitbolt, losse sprieten
  SM_Prop_Hooivork, SM_Prop_Schop, SM_Prop_Hakblok (met bijl)
  SM_Prop_Kaars        kaars op een ijzeren pin met druppelschaal
  SM_Prop_Bank         eiken schragenbank, 1,6 m lang (langs Y), zithoogte 45 cm; voor AEWSeat (NPC's en speler zitten erop)
  SM_Prop_Aambeeld     ijzeren aambeeld met hoorn (+X) op een eiken blok, baan op 72 cm
  SM_Prop_Hellebaard   hellebaard van een poortwachter, greep in de oorsprong (steel langs +Z, blad naar +Y)
  SM_Prop_Bezem, SM_Prop_Smidshamer, SM_Prop_Kroes   in de hand van een NPC (UEWHeldPropComponent): steel langs +Z,
                       oorsprong op de plek van de (onderste) hand
  SM_Prop_Fakkel       fakkelpaal: eiken paal (2,2 m), ijzeren korf-houder, fakkel met teerkop en vlam (MI_Vlam)
  SM_Prop_Fakkel_Hand  fakkel om te dragen: greep in de oorsprong, steel langs +Z, vlam ~36-60 cm (licht op 44 cm)
  SM_Prop_Schouw, SM_Prop_Bedstee, SM_Prop_Kist, SM_Prop_Kruk   inboedel huizen van binnen (oorsprong tegen de muur, +X de kamer in)
  SM_Prop_Voetstoof    voetstoof (kistje met kolentestje), SM_Prop_Vuurkorf ijzeren vuurkorf op drie poten (warmtebronnen)
  SM_Prop_TouwRol, SM_Prop_TouwStreng   hennep touw van de touwslager (HQ01): rol op de tafel, streng aan een haak
  SM_Prop_Lantaarn     lantaarnpaal met arm en ijzeren lantaarn met kaarsvlam (licht op x 0,5 m, z 2,62 m)
Materiaalslots: MI_Eiken, MI_IJzer, MI_Aardewerk, MI_Linnen, MI_Vlam (gloeiend, setup_building_materials.py), MI_Eikenbalk.
v3 (2026-11-16, rekwisieten "organischer"): ton en kuip uit losse duigen met scheve hoepels en planken bodems
(bouwstenen in organic_1535.py, hout MI_Eikenbalk met nerf langs de duig).
"""
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import church_kit_v1 as hc  # noqa: E402
from church_kit_v1 import Group, bm_hull, bm_to_object  # noqa: E402
from church_kit_v1 import bm_box as _bm_box  # noqa: E402
from scale_refs import reset_scene, material  # noqa: E402
import organic_1535 as og  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Props/Props_1535.blend"
HELLEBAARD_ONDER = 1.08          # m steel onder de greep (= hoogte van de greep in AS_EW_Wacht_Hellebaard)


def bm_box(x0, x1, y0, y1, z0, z1):
    return _bm_box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))


def lathe(profile, seg=24, cap_top=False, cap_bottom=True, center=(0, 0, 0), axis="z"):
    """Draaivorm uit een profiel [(r, z), ...] van onder naar boven. UV: u = omtrek in m, v = hoogte in m."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    rings = []
    for r, z in profile:
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            x, y = r * math.cos(a), r * math.sin(a)
            p = (x, y, z) if axis == "z" else (x, z, y) if axis == "y" else (z, y, x)
            ring.append(bm.verts.new((p[0] + center[0], p[1] + center[1], p[2] + center[2])))
        rings.append(ring)
    for i in range(len(rings) - 1):
        r0 = max(profile[i][0], profile[i + 1][0])
        for k in range(seg):
            j = (k + 1) % seg
            f = bm.faces.new((rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]))
            for loop, (kk, ii) in zip(f.loops, ((k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1))):
                loop[uv].uv = (2 * math.pi * r0 * kk / seg, profile[ii][1])
    if cap_bottom:
        bm.faces.new(list(reversed(rings[0])))
    if cap_top:
        bm.faces.new(rings[-1])
    # Richting uit de opbouw (geen recalc_face_normals: die draaide open schillen willekeurig om -> doorkijk, feedback
    # 7/8-11-2026): profiel omhoog = normaal naar buiten, omlaag = naar de as. Om de y- of x-as is de vorm gespiegeld.
    if axis != "z":
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    return bm


# Gebruikssporen (rekwisieten v2 b, 2026-11-24): vertexkleur 'Verwering' zoals bij huizen en poorten (M_EW_Surface met
# GebruikVerwering aan op MI_Eiken/MI_Eikenbalk; ijzer/aardewerk/linnen hebben de switch uit). R = vuil/modder onderaan en
# wat stof op bovenvlakken, G = mos (alleen heel laag), B = roet (per rekwisiet), A = ouderdom (vlekkerig, nooit >= 0,985:
# dan geldt de wit-regel = geen verwering).
VC_NAME = "Verwering"
# eigen houtmaterialen voor rekwisieten met sterkere verwering (Tools/Unreal/setup_prop_materials.py)
PROP_MAT = {"MI_Eiken": "MI_EikenProp", "MI_Eikenbalk": "MI_EikenbalkProp"}
VUIL_HOOGTE = 0.6         # m: tot hier modder/vuil van onderen (0,35 was in het spel niet te zien)
ROET = {"SM_Prop_Aambeeld": 0.6, "SM_Prop_Fakkel": 0.5, "SM_Prop_Fakkel_Hand": 0.6, "SM_Prop_Lantaarn": 0.3, "SM_Prop_Smidshamer": 0.4,
        "SM_Prop_Grape": 0.5}
OUD = {"SM_Prop_Kar": 0.75, "SM_Prop_Bank": 0.6, "SM_Prop_Hakblok": 0.7, "SM_Prop_Marktkraam": 0.55}


def weather_props(coll, name):
    from mathutils import Vector, noise as mnoise
    roet = ROET.get(name, 0.0)
    oud0 = OUD.get(name, 0.5)
    for ob in [o for o in coll.objects if o.type == "MESH" and not o.name.startswith("UCX_")]:
        me = ob.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.normal_update()
        lay = bm.loops.layers.float_color.new(VC_NAME)
        for f in bm.faces:
            up = max(f.normal.z, 0.0)
            for loop in f.loops:
                co = ob.matrix_world @ loop.vert.co
                n1 = mnoise.noise(Vector(co) * 4.0)                 # vlekken ~25 cm
                n2 = mnoise.noise(Vector(co) * 13.0 + Vector((7, 3, 1)))
                low = max(0.0, min(1.0, (VUIL_HOOGTE - co.z) / VUIL_HOOGTE))
                # het shadereffect begint pas rond R ~0,3 (VERWERING_BASIS): basisvuil + onderaan + stof bovenop
                # geijkt in de editor bij Verwering_Vuil 3 (MI_EikenProp/MI_EikenbalkProp, setup_prop_materials.py):
                # basis ~0,3 = geloofwaardig grauw, onderaan tot ~0,9, wat stof bovenop
                vuil = 0.3 + 0.1 * n1 + low ** 1.3 * 0.6 * (0.8 + 0.2 * n1) + 0.3 * up * (0.5 + 0.5 * n2)
                mos = 0.25 * max(0.0, min(1.0, (0.12 - co.z) / 0.12)) * max(0.0, n1)
                rt = roet * (0.6 + 0.4 * n2) * (0.5 + 0.5 * max(0.0, min(1.0, co.z / 1.2)))
                oud = oud0 + 0.2 * n1
                loop[lay] = (max(0.0, min(0.97, vuil)), max(0.0, min(0.97, mos)), max(0.0, min(0.97, rt)),
                             max(0.05, min(0.95, oud)))
        bm.to_mesh(me)
        bm.free()
        me.color_attributes.active_color = me.color_attributes[VC_NAME]
        me.color_attributes.render_color_index = me.color_attributes.find(VC_NAME)


class Asset:
    def __init__(self, name):
        self.name = name
        self.coll = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(self.coll)
        self.coll.instance_offset = (0, 0, 0)
        self.g = Group()

    def add(self, mat, bm, uv="box"):
        mat = PROP_MAT.get(mat, mat)
        if uv == "keep":                       # UV's al gezet (draaivorm): direct samenvoegen
            me = bpy.data.meshes.new("tmp")
            bm.to_mesh(me)
            bm.free()
            self.g.parts.setdefault(mat, bmesh.new()).from_mesh(me)
            bpy.data.meshes.remove(me)
        else:
            self.g.add(mat, bm, uv)

    def ucx(self, bm):
        n = sum(1 for o in self.coll.objects if o.name.startswith("UCX_"))
        ob = bm_to_object(bm, f"UCX_{self.name}_{n:02d}", None, self.coll)
        ob.display_type = "WIRE"
        ob.hide_render = True

    def done(self, nanite=True):
        self.g.to_objects(self.coll, self.name)
        weather_props(self.coll, self.name)
        if not nanite:
            # additieve vlam (MI_Vlam) kan niet in Nanite: anders tekent het spel het standaardmateriaal (2026-11-07)
            self.coll["ew_nanite"] = 0


def barrel_profile(r_end, r_mid, h, n=9):
    return [(r_end + (r_mid - r_end) * math.sin(math.pi * i / (n - 1)), h * i / (n - 1)) for i in range(n)]


def ton():
    """v3: 22 losse duigen (ongelijk breed, bovenkant ongelijk), bodem en deksel van vier planken iets verzonken,
    hoepels die scheef liggen, een spon (stop) in de buik."""
    a = Asset("SM_Prop_Ton")
    rng = og.rng_for(a.name)
    h, re, rm = 0.9, 0.26, 0.31
    rad = lambda z: re + (rm - re) * math.sin(math.pi * z / h)
    a.add(og.BEAM, og.staves(rng, rad, h, 22, t=0.022, top_jit=0.003, rows=10), "keep")
    for z in (0.03, h - 0.03):                                                       # bodem/deksel in de kroos
        a.add(og.BEAM, og.board_disc(rng, rad(z) - 0.019, z, 0.024, n=4), "keep")
    for z, w in ((0.05, 0.045), (0.16, 0.04), (0.36, 0.035), (h - 0.36, 0.035), (h - 0.16, 0.04), (h - 0.05, 0.045)):
        a.add("MI_IJzer", og.hoop(rng, rad, z + rng.uniform(-0.01, 0.01), w, th=0.004, tilt=rng.uniform(0.003, 0.012)), "keep")
    a.add("MI_Eiken", og.pole(rng, (rm - 0.015, 0.0, h / 2), (rm + 0.014, 0.0, h / 2), 0.022, segs=8, taper=0.15), "keep")  # spon
    a.ucx(bm_hull([(rm * math.cos(t), rm * math.sin(t), z) for t in [k * math.pi / 4 for k in range(8)] for z in (0, h)]))
    a.done()


def smooth(bm):
    for f in bm.faces:
        f.smooth = True
    return bm


def kuip(name="SM_Prop_Kuip", water=False):
    """v3: 18 duigen met ongelijke bovenrand, twee doorlopende oren (duigen tot 0,58 m met een gat voor de draagstok),
    planken bodem, twee scheve ijzeren hoepels."""
    a = Asset(name)
    rng = og.rng_for("SM_Prop_Kuip")
    h = 0.42
    rad = lambda z: 0.32 + 0.05 * z / h
    a.add(og.BEAM, og.staves(rng, rad, h, 18, t=0.02, top_jit=0.006, rows=5), "keep")
    a.add(og.BEAM, og.board_disc(rng, rad(0.06) - 0.017, 0.06, 0.025, n=4), "keep")
    for z in (0.08, 0.32):
        a.add("MI_IJzer", og.hoop(rng, rad, z, 0.035, th=0.004, tilt=rng.uniform(0.004, 0.012)), "keep")
    for sx in (-1, 1):                                                               # oren met gat
        x0, x1 = sx * (rad(0.3) - 0.008), sx * (rad(h) + 0.006)
        for y0, y1 in ((-0.055, -0.02), (0.02, 0.055)):
            a.add(og.BEAM, og.hewn(rng, ((x0 + x1) / 2, (y0 + y1) / 2, 0.28), ((x0 + x1) / 2, (y0 + y1) / 2, 0.58),
                                   abs(y1 - y0), 0.024, wob=0.4), "keep")
        a.add(og.BEAM, og.hewn(rng, ((x0 + x1) / 2, 0.0, 0.535), ((x0 + x1) / 2, 0.0, 0.585), 0.05, 0.024, wob=0.2), "keep")
    if water:                                  # rekwisieten v2 c (2026-11-25): wateroppervlak ~6 cm onder de rand
        zw = h - 0.065
        wbm = lathe([(0.0, zw), (rad(zw) - 0.012, zw)], seg=24, cap_bottom=False)
        bmesh.ops.reverse_faces(wbm, faces=list(wbm.faces))          # vlak naar boven (lathe: naar buiten = omlaag)
        a.add("MI_Pekel", wbm, "box")                                  # vlak geprojecteerd (lathe-UV gaf radiale strepen)
    a.ucx(bm_box(-0.37, 0.37, -0.37, 0.37, 0, 0.42))
    a.done()


def wheel(a, x, y, r=0.65, w=0.09, rng=None):
    """Spaakwiel in het XZ-vlak (as langs Y). v2 (2026-11-24, rekwisieten v2: het oude wiel was 16-hoekig met een kale
    achthoekige naaf): 6 velgstukken van 8 segmenten met een kier en eigen afwijking, ijzeren band (48 segmenten),
    12 taps toelopende spaken (licht 'schotels' naar buiten), bolle naaf met twee ijzeren banden en een luns."""
    rng = rng or og.rng_for(f"wiel{x:.2f}{y:.2f}")
    seg, fel = 48, 6
    side = 1.0 if y >= 0 else -1.0
    dish = 0.025 * side                                   # velg iets naar buiten t.o.v. de naaf
    for f in range(fel):
        dr = rng.uniform(-0.004, 0.004)
        for k in range(seg // fel):
            kk = f * (seg // fel) + k
            t0, t1 = 2 * math.pi * kk / seg, 2 * math.pi * (kk + 1) / seg
            if k == seg // fel - 1:
                t1 -= 0.004                               # kier tussen de velgstukken
            a.add(og.BEAM, bm_hull([(x + rr * math.cos(t), y + dish + dy, r + rr * math.sin(t)) for t in (t0, t1)
                                    for rr in (r - 0.075 + dr, r - 0.002) for dy in (-w / 2, w / 2)]))
    for k in range(seg):
        t0, t1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
        a.add("MI_IJzer", bm_hull([(x + rr * math.cos(t), y + dish + dy, r + rr * math.sin(t)) for t in (t0, t1)
                                   for rr in (r - 0.002, r + 0.012) for dy in (-w / 2 - 0.003, w / 2 + 0.003)]))
    for k in range(12):
        t = 2 * math.pi * (k + 0.5) / 12 + rng.uniform(-0.01, 0.01)
        a.add(og.BEAM, og.pole(rng, (x + 0.11 * math.cos(t), y, r + 0.11 * math.sin(t)),
                               (x + (r - 0.07) * math.cos(t), y + dish, r + (r - 0.07) * math.sin(t)),
                               0.022, segs=7, taper=0.3, cut=0.0, bow=0.004), "keep")
    a.add(og.BEAM, lathe([(0.075, -0.17), (0.1, -0.13), (0.125, -0.05), (0.13, 0.0), (0.125, 0.05), (0.1, 0.13),
                          (0.075, 0.17)], seg=16, cap_top=True, center=(x, y, r), axis="y"), "keep")
    for z in (-0.09, 0.09):
        a.add("MI_IJzer", lathe([(0.12 + 0.012 * (1 - abs(z) / 0.09) + 0.006, z - 0.012), (0.12 + 0.006, z + 0.012)],
                                seg=16, cap_bottom=False, center=(x, y, r), axis="y"), "keep")
    yl = y + side * 0.19
    a.add("MI_IJzer", bm_box(x - 0.012, x + 0.012, yl - 0.008, yl + 0.008, r - 0.06, r + 0.06))   # luns


def kar(name="SM_Prop_Kar", hooi=False):
    """Tweewielige kar. v2 (2026-11-24): bak uit losse gehakte planken (bodem 5, zijborden 2 hoog, achterschot) met
    spijkers, staanders en langsbalken gehakt, disselbomen als geschilde palen, wielen v2."""
    a = Asset(name)
    rng = og.rng_for("SM_Prop_Kar")
    r = 0.65
    tilt = -math.atan2(r - 0.05, 2.6)                     # bak kantelt naar voren tot de bomen de grond raken
    def rot(p):                                          # kantelen rond de as (x = 0, z = r)
        x, y, z = p
        dz = z - r
        return (x * math.cos(tilt) - dz * math.sin(tilt), y, r + x * math.sin(tilt) + dz * math.cos(tilt))
    up = (-math.sin(tilt), 0.0, math.cos(tilt))           # 'boven' van de gekantelde bak
    fwd = (math.cos(tilt), 0.0, math.sin(tilt))
    def plank(p0, p1, w, d, u=up, mat=og.BEAM):
        a.add(mat, og.hewn(rng, rot(p0), rot(p1), w, d, wob=0.5, up=u, step=0.25), "keep")
    for k in range(5):                                    # bodem: 5 planken langs X
        yc = -0.48 + 0.24 * k
        plank((-1.3, yc, r + 0.075), (1.0, yc, r + 0.075), 0.232, 0.045)
    for s in (-1, 1):
        for zc in (r + 0.2, r + 0.4):                     # zijborden, twee hoog
            plank((-1.3, s * 0.6, zc), (1.0, s * 0.6, zc), 0.035, 0.19)
        plank((-1.3, s * 0.55, r), (1.0, s * 0.55, r), 0.11, 0.1)                       # langsbalken
        a.add(og.BEAM, og.pole(rng, rot((1.0, s * 0.45, r)), rot((2.6, s * 0.43, r)), 0.05, segs=9, taper=0.25,
                               cut=0.03, bow=0.015), "keep")                             # disselbomen
        for x in (-1.2, -0.4, 0.4):                       # staanders buiten tegen de zijborden
            plank((x, s * 0.64, r + 0.08), (x, s * 0.64, r + 0.56), 0.06, 0.05, u=fwd)
            for zc in (r + 0.2, r + 0.4):
                a.add("MI_IJzer", og.nail(rng, rot((x, s * 0.672, zc)), n=(0, s, 0)), "keep")
    for zc in (r + 0.18, r + 0.36):                       # achterschot: twee planken langs Y
        plank((-1.3, -0.6, zc), (-1.3, 0.6, zc), 0.03, 0.17, u=up)
    a.add(og.BEAM, og.pole(rng, rot((2.03, -0.47, r)), rot((2.03, 0.47, r)), 0.03, segs=7, taper=0.1, cut=0.0, bow=0.0),
          "keep")                                         # dwarshout tussen de bomen
    a.add("MI_IJzer", bm_box(-0.04, 0.04, -0.85, 0.85, r - 0.04, r + 0.04))          # as
    for s in (-1, 1):
        wheel(a, 0.0, s * 0.78, rng=rng)
    if hooi:
        load_hay(a, rot, r)
    a.ucx(bm_box(-1.35, 1.0, -0.85, 0.85, 0.0, r + (1.0 if hooi else 0.55)))
    a.done()


def load_hay(a, rot, r):
    """Lading hooi (rekwisieten v2 c, 2026-11-25): bolle hoop in de bak (binnen x -1,28..0,98, y +-0,57), bolt tot ~0,45 m
    boven de zijborden uit en hangt er aan de zijkant iets overheen; plukken en losse sprieten op het oppervlak."""
    from mathutils import Vector, noise as mnoise
    hrng = og.rng_for("SM_Prop_KarHooi")
    x0, x1, yw, zb, top = -1.28, 0.98, 0.57, r + 0.1, 0.95       # top: hoogte van de kruin boven de bodem
    cx = (x0 + x1) / 2
    def height(x, y):
        u, v = (x - cx) / ((x1 - x0) / 2), y / yw
        dome = max(0.0, 1.0 - 0.55 * u ** 4 - 0.7 * v ** 4)
        n = mnoise.noise(Vector((x * 2.2, y * 2.2, 0.3))) * 0.07 + mnoise.noise(Vector((x * 7.0, y * 7.0, 1.7))) * 0.025
        return zb + top * dome ** 0.6 + n
    nu, nv = 28, 12
    def pt(i, j):
        x = x0 + (x1 - x0) * i / nu
        y = -yw + 2 * yw * j / nv
        z = height(x, y)
        # bovenkant bolt over de zijborden (z boven de borden): iets naar buiten
        over = max(0.0, min(1.0, (z - (r + 0.5)) / 0.15)) * (abs(y) / yw) ** 3
        return rot((x, y * (1.0 + 0.09 * over), z))
    top_bm = og.grid_surface(pt, nu, nv, closed_u=False, uv=lambda i, j: (i * 0.08, j * 0.1))
    a.add("MI_Stro", smooth(top_bm), "box")
    # zijkanten van de hoop (tegen de borden; boven de borden zichtbaar): verticale stroken van bodem tot oppervlak
    for side in (-1, 1):
        def sp(i, j, side=side):
            x = x0 + (x1 - x0) * i / nu
            y = side * yw
            z1 = height(x, y)
            return rot((x, y * (1.0 + 0.09 * max(0.0, min(1.0, (z1 - (r + 0.5)) / 0.15))), zb + (z1 - zb) * j / 4))
        a.add("MI_Stro", smooth(og.grid_surface(sp, nu, 4, closed_u=False, flip=side < 0)), "box")
    for x, fl in ((x0, True), (x1, False)):
        def ep(i, j, x=x):
            y = -yw + 2 * yw * i / nv
            return rot((x, y, zb + (height(x, y) - zb) * j / 4))
        a.add("MI_Stro", smooth(og.grid_surface(ep, nv, 4, closed_u=False, flip=fl)), "box")
    import market_1535 as mk
    for k in range(18):                                    # plukken
        x, y = hrng.uniform(x0 + 0.2, x1 - 0.2), hrng.uniform(-yw + 0.1, yw - 0.1)
        a.add("MI_Stro", smooth(mk.blob(rot((x, y, height(x, y) - 0.05)), hrng.uniform(0.14, 0.24), hrng.uniform(0.1, 0.17),
                                        0.1, seg=10, rings=6, amp=0.45, seed=k * 1.7)), "box")
    for k in range(320):                                   # losse sprieten, ook over de rand
        x, y = hrng.uniform(x0, x1), hrng.uniform(-yw, yw)
        if k % 5 == 0:
            y = math.copysign(yw * hrng.uniform(0.95, 1.05), y)
        p = Vector(rot((x, y, height(x, y))))
        b = hrng.uniform(0, 2 * math.pi)
        L = hrng.uniform(0.12, 0.3)
        d = Vector((math.cos(b), math.sin(b), hrng.uniform(-0.5, 0.25))) * (L / 2)
        if abs(y) > yw * 0.9:                              # aan de rand: naar buiten en omlaag hangen
            d = Vector((hrng.uniform(-0.3, 0.3), math.copysign(0.6, y), -0.8)).normalized() * (L / 2)
            p += d
        a.add("MI_Stro", mk.rod(p - d, p + d, 0.0035, 3), "box")


def marktkraam():
    a = Asset("SM_Prop_Marktkraam")
    L, D = 2.4, 1.0
    for x in (-L / 2, L / 2):                              # schragen + blad
        for s in (-1, 1):
            a.add("MI_Eiken", bm_hull([(x + dx, s * 0.35 * dy, z) for dx in (-0.03, 0.03) for dy, z in ((1, 0.0), (0.2, 0.85))] +
                                      [(x + dx, s * 0.35 * 0.2 + s * 0.02, 0.85) for dx in (-0.03, 0.03)]))
    a.add("MI_Eiken", bm_box(-L / 2 - 0.1, L / 2 + 0.1, -D / 2, D / 2, 0.85, 0.9))
    for x in (-L / 2 - 0.05, L / 2 + 0.05):                 # palen voor het zeil: voor laag, achter hoog
        for y, hgt in ((-D / 2 - 0.15, 2.0), (D / 2 + 0.3, 2.4)):
            a.add("MI_Eiken", bm_box(x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.0, hgt))
    # zeil (linnen) schuin van achter naar voren, iets doorhangend in het midden
    for k in range(6):
        y0 = D / 2 + 0.3 - (D + 0.45) * k / 6
        y1 = D / 2 + 0.3 - (D + 0.45) * (k + 1) / 6
        z0 = 2.4 - 0.4 * k / 6 - 0.05 * math.sin(math.pi * k / 6)
        z1 = 2.4 - 0.4 * (k + 1) / 6 - 0.05 * math.sin(math.pi * (k + 1) / 6)
        a.add("MI_Linnen", bm_hull([(x, y, z + dz) for x in (-L / 2 - 0.15, L / 2 + 0.15) for y, z in ((y0, z0), (y1, z1)) for dz in (0, 0.01)]))
    a.add("MI_Linnen", bm_box(-L / 2 - 0.15, L / 2 + 0.15, -D / 2 - 0.17, -D / 2 - 0.15, 1.6, 2.0))       # valletje voor
    a.add("MI_Eiken", bm_box(-L / 2, L / 2, D / 2 + 0.15, D / 2 + 0.2, 0.1, 0.85))                         # achterbord
    a.ucx(bm_box(-L / 2 - 0.1, L / 2 + 0.1, -D / 2, D / 2, 0, 0.9))
    a.done()


def pottery_items():
    for name, prof, extra in (
        ("SM_Prop_Kruik", [(0.05, 0.0), (0.09, 0.05), (0.12, 0.16), (0.11, 0.26), (0.05, 0.33), (0.04, 0.38), (0.05, 0.4)], "oor"),
        ("SM_Prop_Kan", [(0.055, 0.0), (0.075, 0.04), (0.085, 0.12), (0.07, 0.2), (0.065, 0.26), (0.075, 0.28)], "oor"),
        ("SM_Prop_Kom", [(0.06, 0.0), (0.09, 0.02), (0.15, 0.07), (0.17, 0.1)], None),
        ("SM_Prop_Grape", [(0.06, 0.08), (0.12, 0.12), (0.15, 0.2), (0.14, 0.3), (0.12, 0.33), (0.13, 0.35)], "poten"),
    ):
        a = Asset(name)
        # v2 (rekwisieten v2 d, 2026-11-25): og.pot = licht ovaal/scheef, draairibbels, ongelijke rand met schilfers,
        # binnen geglazuurd (loodglazuur), buiten een glazuurrand met druppels (grape: buiten onbeglazuurd, roet)
        rng = og.rng_for(name, "pot")
        pt = og.pot(rng, prof, glaze_out={"SM_Prop_Grape": 0.0, "SM_Prop_Kom": 0.4}.get(name, 0.3))
        a.add("MI_Aardewerk", pt["buiten"], "keep")
        a.add("MI_Glazuur", pt["binnen"], "keep")
        if pt["glazuur"].faces:
            a.add("MI_Glazuur", pt["glazuur"], "keep")
        top = prof[-1][1]
        if extra == "oor":                                # oor (lus) aan de zijkant
            r = prof[len(prof) // 2][0]
            for k in range(6):
                t0, t1 = math.pi * k / 6 - math.pi / 2, math.pi * (k + 1) / 6 - math.pi / 2
                a.add("MI_Aardewerk", bm_hull([(r + 0.04 * math.cos(t) + 0.01, dy, top * 0.6 + 0.07 * math.sin(t) + dz)
                                               for t in (t0, t1) for dy in (-0.012, 0.012) for dz in (-0.008, 0.008)]))
        if extra == "poten":
            for k in range(3):
                t = 2 * math.pi * k / 3
                a.add("MI_Aardewerk", bm_hull([(0.1 * math.cos(t) + dx, 0.1 * math.sin(t) + dy, z) for dx in (-0.015, 0.015)
                                               for dy in (-0.015, 0.015) for z in (0.0, 0.1)]))
        rmax = max(r for r, _ in prof)
        a.ucx(bm_box(-rmax, rmax, -rmax, rmax, 0, top))
        a.done()


def zak_open():
    """Open graanzak (rekwisieten v2 c, 2026-11-25): lijf als de dichte zak, bovenrand ~8 cm naar buiten omgeslagen,
    binnenwand tot het graan; graan als bolle hoop net onder de rand, een klein hoopje gemorst graan ervoor."""
    a = Asset("SM_Prop_ZakOpen")
    import market_1535 as mk
    # profiel omhoog (buiten), over de omgeslagen rand, dan omlaag aan de binnenkant tot het graan
    prof = [(0.18, 0.0), (0.24, 0.08), (0.255, 0.28), (0.235, 0.44), (0.265, 0.47), (0.27, 0.53), (0.245, 0.55),
            (0.225, 0.53), (0.22, 0.47)]
    bm = lathe(prof, seg=20, cap_top=False)
    for v in bm.verts:
        t = math.atan2(v.co.y, v.co.x)
        v.co.x *= 1.1
        v.co.y *= 0.86
        v.co.z *= 1.0 - 0.04 * math.cos(3 * t) + 0.02 * math.sin(5 * t)
    a.add("MI_Linnen", smooth(bm), "keep")
    a.add("MI_Graan", smooth(mk.blob((0.0, 0.0, 0.45), 0.23 * 1.1, 0.215 * 0.86, 0.07, seg=18, rings=8, amp=0.06,
                                     seed=3.1, flat=0.43)), "box")
    a.add("MI_Graan", smooth(mk.blob((0.31, 0.12, -0.03), 0.13, 0.09, 0.055, seg=12, rings=6, amp=0.3, seed=1.2,
                                     flat=0.0)), "box")
    a.ucx(bm_box(-0.3, 0.3, -0.22, 0.22, 0, 0.56))
    a.done()


def zak():
    a = Asset("SM_Prop_Zak")
    prof = [(0.18, 0.0), (0.24, 0.08), (0.25, 0.3), (0.21, 0.5), (0.08, 0.62), (0.05, 0.66), (0.09, 0.74)]
    bm = lathe(prof, seg=14, cap_top=True)
    for v in bm.verts:                                    # plat en ongelijk: zakt in
        v.co.x *= 1.15
        v.co.y *= 0.8
        v.co.z *= 1.0 - 0.05 * math.cos(3 * math.atan2(v.co.y, v.co.x))
    a.add("MI_Linnen", bm, "keep")
    a.add("MI_Linnen", lathe([(0.055, 0.6), (0.055, 0.65)], seg=10, cap_bottom=False), "keep")   # touw
    a.ucx(bm_box(-0.29, 0.29, -0.2, 0.2, 0, 0.7))
    a.done()


def gereedschap():
    a = Asset("SM_Prop_Hooivork")                         # staande tegen een muur: lokaal langs Z
    a.add("MI_Eiken", lathe([(0.018, 0.0), (0.018, 1.45)], seg=8, cap_top=True), "keep")
    for s in (-1, 1):
        a.add("MI_Eiken", bm_hull([(dx, 0.0, 1.4) for dx in (-0.015, 0.015)] + [(s * 0.12 + dx, 0.0, 1.85) for dx in (-0.01, 0.01)] +
                                  [(dx, 0.015, 1.45) for dx in (-0.015, 0.015)]))
    a.ucx(bm_box(-0.13, 0.13, -0.03, 0.03, 0, 1.85))
    a.done()
    a = Asset("SM_Prop_Schop")
    a.add("MI_Eiken", lathe([(0.018, 0.4), (0.018, 1.35)], seg=8, cap_top=True), "keep")
    a.add("MI_Eiken", bm_box(-0.11, 0.11, -0.012, 0.012, 0.05, 0.42))
    a.add("MI_IJzer", bm_box(-0.115, 0.115, -0.014, 0.014, 0.0, 0.07))          # ijzeren beslag aan de snede
    a.ucx(bm_box(-0.12, 0.12, -0.03, 0.03, 0, 1.35))
    a.done()
    # Hak/schoffel (2026-11-23, roadmap "Eigen animaties maken": de tuinvrouw schoffelt, AS_KM_schoffelen_02). Zelfde
    # afspraak als de schop: oorsprong onderaan bij het blad, steel langs +Z (twee handen; setup_npcs.py HELD["Schoffelen"]).
    # Ijzeren blad (16 cm breed langs X) haaks op de steel naar -Y, iets naar beneden, met een dop om de steel.
    a = Asset("SM_Prop_Schoffel")
    a.add("MI_Eiken", lathe([(0.016, 0.1), (0.017, 1.0), (0.015, 1.55)], seg=8, cap_top=True), "keep")
    a.add("MI_IJzer", lathe([(0.021, 0.06), (0.019, 0.17)], seg=8, cap_top=True, cap_bottom=True), "keep")   # dop
    a.add("MI_IJzer", bm_hull([(x, y, z) for x in (-0.08, 0.08) for y, z in
                               ((-0.02, 0.1), (-0.02, 0.07), (-0.15, 0.0), (-0.15, 0.012))]))             # blad
    a.add("MI_IJzer", bm_box(-0.01, 0.01, -0.03, 0.0, 0.07, 0.12))                                         # hals
    a.ucx(bm_box(-0.08, 0.08, -0.15, 0.025, 0, 1.55))
    a.done()
    a = Asset("SM_Prop_Hakblok")
    # v2 (2026-11-20): schors rondom (MI_Schors), bovenvlak kopshout met jaarringen (MI_Kopshout, atlascel C: iets
    # vergrijsd; gen_kopshout.py), met kerven van de bijl
    seg = 20
    a.add("MI_Schors", lathe([(0.285, 0.0), (0.28, 0.25), (0.27, 0.5)], seg=seg, cap_top=False), "keep")
    top = bmesh.new()
    uvl = top.loops.layers.uv.verify()
    ring = [top.verts.new((0.27 * math.cos(2 * math.pi * k / seg), 0.27 * math.sin(2 * math.pi * k / seg), 0.5))
            for k in range(seg)]
    f = top.faces.new(ring)
    for loop in f.loops:                         # atlascel C (u 0,25, v 0,25: onderste rij van het plaatje); straal 0,27 m -> schijf 0,2 m
        loop[uvl].uv = (0.25 + loop.vert.co.x * 0.2 / 0.27, 0.25 + loop.vert.co.y * 0.2 / 0.27)
    a.add("MI_Kopshout", top, "keep")
    # bijl schuin in het blok
    t = math.radians(35)
    a.add("MI_Eiken", bm_hull([(0.05 + 0.6 * math.sin(t) * k + dx, dy, 0.5 + 0.6 * math.cos(t) * k) for k in (0, 1) for dx in (-0.018, 0.018) for dy in (-0.018, 0.018)]))
    a.add("MI_IJzer", bm_hull([(0.05 + dx, dy, 0.45 + dz) for dx, dz in ((-0.12, -0.02), (0.06, -0.02), (0.06, 0.12), (-0.05, 0.1)) for dy in (-0.01, 0.01)]))
    a.ucx(bm_box(-0.28, 0.28, -0.28, 0.28, 0, 0.5))
    a.done()


def bank():
    """Schragenbank zoals op herbergscènes van Bruegel: plank op twee schuine eindplanken met een regel ertussen."""
    a = Asset("SM_Prop_Bank")
    ln, d, h, t = 1.6, 0.30, 0.45, 0.05
    a.add("MI_Eiken", bm_box(-d / 2, d / 2, -ln / 2, ln / 2, h - t, h))
    for s in (-1, 1):
        y = s * (ln / 2 - 0.24)
        a.add("MI_Eiken", bm_hull([(dx, y + dy, h - t) for dx in (-0.13, 0.13) for dy in (-0.02, 0.02)] +
                                  [(dx, y + s * 0.07 + dy, 0.0) for dx in (-0.17, 0.17) for dy in (-0.02, 0.02)]))
    a.add("MI_Eiken", bm_box(-0.02, 0.02, -(ln / 2 - 0.27), ln / 2 - 0.27, 0.2, 0.28))
    a.ucx(bm_box(-d / 2, d / 2, -ln / 2, ln / 2, 0, h))
    a.done()


def aambeeld():
    a = Asset("SM_Prop_Aambeeld")
    a.add("MI_Eiken", lathe([(0.26, 0.0), (0.25, 0.45)], seg=14, cap_top=True), "keep")
    a.add("MI_IJzer", lathe([(0.262, 0.36), (0.262, 0.4)], seg=14, cap_bottom=False), "keep")            # band om het blok
    a.add("MI_IJzer", bm_box(-0.15, 0.15, -0.1, 0.1, 0.45, 0.5))                                         # voet
    a.add("MI_IJzer", bm_hull([(x, y, 0.5) for x in (-0.1, 0.1) for y in (-0.07, 0.07)] +
                              [(x, y, 0.62) for x in (-0.07, 0.07) for y in (-0.045, 0.045)]))            # taille
    a.add("MI_IJzer", bm_box(-0.2, 0.16, -0.065, 0.065, 0.62, 0.72))                                     # baan
    a.add("MI_IJzer", bm_hull([(0.16, y, z) for y in (-0.06, 0.06) for z in (0.65, 0.72)] +
                              [(0.42, y, z) for y in (-0.008, 0.008) for z in (0.7, 0.715)]))             # hoorn
    a.ucx(bm_box(-0.26, 0.26, -0.26, 0.26, 0, 0.45))
    a.ucx(bm_box(-0.2, 0.42, -0.1, 0.1, 0.45, 0.72))
    a.done()


def handwerk():
    """Rekwisieten voor in de hand: oorsprong = greep, steel langs +Z (kop aan de duimkant)."""
    a = Asset("SM_Prop_Bezem")                            # bezem van berkentwijgen; onderste hand 62 cm boven de bundel
    a.add("MI_Eiken", lathe([(0.016, -0.70), (0.015, 0.75)], seg=8, cap_top=True), "keep")
    a.add("MI_Eiken", lathe([(0.028, -0.58), (0.05, -0.72), (0.075, -0.9), (0.10, -1.08)], seg=10), "keep")   # twijgen
    for z in (-0.62, -0.7):
        a.add("MI_Linnen", lathe([(0.04 + (-0.58 - z) * 0.16, z - 0.012), (0.042 + (-0.58 - z) * 0.16, z + 0.012)], seg=10,
                                 cap_bottom=False), "keep")                                            # wilgentenen band
    a.ucx(bm_box(-0.03, 0.03, -0.03, 0.03, -1.08, 0.75))
    a.done()
    a = Asset("SM_Prop_Smidshamer")                       # voorhamer voor één hand: steel 32 cm, kop 11 cm
    a.add("MI_Eiken", lathe([(0.013, -0.09), (0.015, 0.22)], seg=8, cap_top=True), "keep")
    # kop langs Y, baan (slagvlak) op -Y: in de hand (UEWHeldPropComponent: Z = steel, X = -handpalm) wijst -Y naar
    # de knokkels, dus bij een slag naar beneden. Was langs X (= handpalm-as): dan sloeg de kop opzij (2026-11-13).
    a.add("MI_IJzer", bm_box(-0.02, 0.02, -0.06, 0.05, 0.17, 0.215))
    a.add("MI_IJzer", bm_hull([(x, 0.05, z) for x in (-0.02, 0.02) for z in (0.17, 0.215)] +
                              [(x, 0.075, z) for x in (-0.006, 0.006) for z in (0.185, 0.2)]))           # pen
    a.ucx(bm_box(-0.02, 0.02, -0.06, 0.075, -0.09, 0.22))
    a.done()
    # Pook en tang van de smid (2026-11-27, smid-werklus: vuur oprakelen / afkoelen). Zelfde conventie: greep op de
    # oorsprong, werkend eind langs +Z (de hand richt de steel naar voren/omlaag via de animatie).
    a = Asset("SM_Prop_Pook")                             # ijzeren pook 90 cm met een omgebogen punt en een ringgreep
    a.add("MI_IJzer", lathe([(0.009, -0.08), (0.009, 0.82)], seg=6, cap_top=True), "keep")
    a.add("MI_IJzer", bm_hull([(x, y, z) for x in (-0.009, 0.009) for y, z in ((0.0, 0.8), (0.0, 0.83), (0.07, 0.86), (0.07, 0.88))]))
    a.add("MI_IJzer", lathe([(0.03, -0.12), (0.036, -0.1), (0.03, -0.08)], seg=8), "keep")          # ring
    a.ucx(bm_box(-0.04, 0.08, -0.04, 0.04, -0.12, 0.88))
    a.done()
    a = Asset("SM_Prop_Smidstang")                        # smidstang 55 cm: twee benen, platte bek met een stuk gloeiend ijzer
    for sx in (-1, 1):
        a.add("MI_IJzer", bm_hull([(sx * 0.012 + dx, dy, z) for dx in (-0.006, 0.006) for dy in (-0.007, 0.007)
                                   for z in (-0.12, 0.3)] +
                                  [(sx * 0.004 + dx, dy, 0.43) for dx in (-0.006, 0.006) for dy in (-0.007, 0.007)]))
        a.add("MI_IJzer", bm_box(sx * 0.004 - 0.008, sx * 0.004 + 0.008, -0.012, 0.012, 0.43, 0.48))
    a.add("MI_IJzer", bm_box(-0.016, 0.016, -0.01, 0.01, 0.3, 0.32))                               # klinknagel
    a.add("MI_IJzer", bm_box(-0.008, 0.008, -0.03, 0.03, 0.47, 0.6))       # werkstuk in de bek
    a.ucx(bm_box(-0.03, 0.03, -0.03, 0.03, -0.12, 0.6))
    a.done()
    # Munitie voor de bus (2026-11-28): ijzeren kogel (~6 cm, 'valkonet' ❓) en een linnen kruitzak; oorsprong onderaan
    a = Asset("SM_Prop_Kogel")
    a.add("MI_IJzer", bm_hull([(0.03 * math.cos(u) * math.cos(v), 0.03 * math.sin(u) * math.cos(v), 0.03 + 0.03 * math.sin(v))
                               for u in [i * math.pi / 6 for i in range(12)] for v in [j * math.pi / 6 - math.pi / 2 for j in range(7)]]))
    a.ucx(bm_box(-0.03, 0.03, -0.03, 0.03, 0.0, 0.06))
    a.done(nanite=False)
    a = Asset("SM_Prop_Kruitzak")
    a.add("MI_Linnen", lathe([(0.0001, 0.0), (0.07, 0.01), (0.085, 0.08), (0.075, 0.16), (0.03, 0.2), (0.025, 0.23), (0.0001, 0.235)],
                             seg=12), "keep")
    a.add("MI_Eiken", lathe([(0.03, 0.195), (0.034, 0.205), (0.03, 0.215)], seg=10), "keep")              # touw om de hals
    a.ucx(bm_box(-0.085, 0.085, -0.085, 0.085, 0.0, 0.235))
    a.done(nanite=False)
    a = Asset("SM_Prop_Kroes")                            # aardewerken drinkkroes, de hand om de buik
    a.add("MI_Aardewerk", lathe([(0.032, -0.06), (0.042, -0.02), (0.04, 0.03), (0.034, 0.06), (0.03, 0.06), (0.036, 0.03),
                                  (0.038, -0.02), (0.028, -0.052), (0.0001, -0.052)], seg=14), "keep")
    a.ucx(bm_box(-0.042, 0.042, -0.042, 0.042, -0.06, 0.06))
    a.done()
    # Broodje (2026-11-26, roadmap "Behoeftes met echte voorwerpen"): rond roggebroodje van ~12 cm, het eten van een NPC
    # (kopen aan de broodkraam, thuis uit de kist). Oorsprong midden, zodat de hand het van onder vasthoudt.
    a = Asset("SM_Prop_Broodje")
    a.add("MI_Brood", lathe([(0.052, -0.03), (0.06, -0.018), (0.061, 0.0), (0.054, 0.018), (0.038, 0.03), (0.0001, 0.034)],
                            seg=16, cap_top=False), "keep")
    a.ucx(bm_box(-0.061, 0.061, -0.061, 0.061, -0.03, 0.034))
    a.done()
    # Handzaag (2026-11-23, roadmap "Eigen animaties maken": de timmerman zaagt, AS_KM_zagen_02). Greep dwars in de vuist =
    # langs +Z, oorsprong in de hand; het blad steekt in het verlengde van de onderarm naar voren = +Y in dit model (eerst
    # -Y zoals 'naar de knokkels' bij de smidshamer: in het spel wees het blad dan naar achteren, langs het lichaam).
    # Plat in het YZ-vlak, tanden aan de onderkant, blad 60 cm.
    a = Asset("SM_Prop_Handzaag")
    a.add("MI_Eiken", bm_box(-0.014, 0.014, -0.03, 0.02, -0.06, 0.06))                    # greep (vuist)
    a.add("MI_Eiken", bm_hull([(x, y, z) for x in (-0.014, 0.014) for y, z in
                               ((0.02, 0.06), (-0.03, 0.06), (0.04, 0.1), (0.09, 0.1), (0.09, -0.06), (0.02, -0.06))]))
    blade = [(0.09, 0.07), (0.09, -0.08), (0.69, -0.065), (0.69, -0.02)]                  # (y, z): hiel hoog, punt smal
    a.add("MI_IJzer", bm_hull([(x, y, z) for x in (-0.0008, 0.0008) for y, z in blade]))
    for y in (0.105, 0.135):                                                                # klinknagels
        a.add("MI_IJzer", bm_box(-0.004, 0.004, y - 0.004, y + 0.004, 0.02, 0.028))
    a.ucx(bm_box(-0.014, 0.014, -0.03, 0.69, -0.08, 0.1))
    a.done()


def hellebaard():
    """Hellebaard van een poortwachter (Zwitsers/Duits type rond 1500): essen steel van 2,2 m, ijzeren voet, kop met
    bijlblad, achterpunt (haak) en steekpunt, langetten langs de steel. Oorsprong = de greep (rechterhand van de wacht,
    AS_EW_Wacht_Hellebaard): de steel loopt langs +Z, de voet staat op HELLEBAARD_ONDER onder de greep. Het blad wijst
    naar +Y (Blender): in de hand naar voren."""
    a = Asset("SM_Prop_Hellebaard")
    lo, hi = -HELLEBAARD_ONDER, 2.2 - HELLEBAARD_ONDER
    k0 = hi - 0.42                                         # onderkant van de kop
    a.add("MI_Eiken", lathe([(0.016, lo + 0.06), (0.017, 0.0), (0.016, k0 + 0.2)], seg=8, cap_top=True), "keep")
    a.add("MI_IJzer", lathe([(0.019, lo), (0.021, lo + 0.07)], seg=8, cap_top=True), "keep")             # voet (dop)
    a.add("MI_IJzer", lathe([(0.021, k0 + 0.1), (0.02, k0 + 0.22)], seg=8, cap_top=True), "keep")         # huls
    for sx in (-1, 1):                                                                              # langetten
        a.add("MI_IJzer", bm_box(sx * 0.016, sx * 0.02, -0.006, 0.006, k0 - 0.25, k0 + 0.12))
    # bijlblad naar +Y (Blender) = naar voren in de hand van de wacht (gezien op de testkaart 2026-11-13: met -Y wees
    # het blad naar achteren); breed en iets hol naar de snede (drie convexe stukken)
    blade = [((0.02, 0.07), (k0 + 0.12, k0 + 0.3), (k0 + 0.1, k0 + 0.32)),
             ((0.07, 0.13), (k0 + 0.1, k0 + 0.32), (k0 + 0.06, k0 + 0.33)),
             ((0.13, 0.19), (k0 + 0.06, k0 + 0.33), (k0 + 0.02, k0 + 0.36))]
    for (y0, y1), (za0, za1), (zb0, zb1) in blade:
        a.add("MI_IJzer", bm_hull([(x, y0, z) for x in (-0.004, 0.004) for z in (za0, za1)] +
                                  [(x, y1, z) for x in (-0.003, 0.003) for z in (zb0, zb1)]))
    # achterpunt (haak), naar achteren (-Y) en iets omlaag
    a.add("MI_IJzer", bm_hull([(x, -0.02, z) for x in (-0.006, 0.006) for z in (k0 + 0.18, k0 + 0.25)] +
                              [(0.0, -0.17, k0 + 0.15)]))
    # steekpunt: vierkant, taps
    a.add("MI_IJzer", bm_hull([(x, y, k0 + 0.22) for x in (-0.012, 0.012) for y in (-0.012, 0.012)] + [(0.0, 0.0, hi)]))
    a.ucx(bm_box(-0.02, 0.02, -0.02, 0.02, lo, hi))
    a.done()


def kaars():
    a = Asset("SM_Prop_Kaars")
    a.add("MI_IJzer", lathe([(0.06, 0.0), (0.06, 0.012), (0.01, 0.02), (0.008, 0.12), (0.05, 0.13), (0.05, 0.14),
                                  (0.045, 0.14), (0.045, 0.132), (0.0001, 0.132)], seg=12), "keep")   # schaaltje dicht
    a.add("MI_Linnen", lathe([(0.012, 0.14), (0.012, 0.32)], seg=10, cap_top=True), "keep")
    a.ucx(bm_box(-0.06, 0.06, -0.06, 0.06, 0, 0.32))
    a.done()


def fakkel():
    """Vrijstaande fakkelpaal; de vlam zit op ~2,6 m (zelfde hoogte als het licht in setup_hattem_lights.py)."""
    a = Asset("SM_Prop_Fakkel")
    a.add("MI_Eiken", lathe([(0.075, 0.0), (0.07, 2.2), (0.05, 2.25)], seg=10, cap_top=True), "keep")      # paal
    a.add("MI_IJzer", lathe([(0.085, 2.0), (0.085, 2.06)], seg=12, cap_bottom=False), "keep")               # band
    # korf: vier staafjes van de band schuin omhoog naar een ring, de fakkel staat erin
    for k in range(4):
        ang = math.pi / 4 + k * math.pi / 2
        c, sn = math.cos(ang), math.sin(ang)
        a.add("MI_IJzer", bm_hull([(0.08 * c + dx, 0.08 * sn + dy, 2.04) for dx in (-0.008, 0.008) for dy in (-0.008, 0.008)] +
                                  [(0.06 * c + dx, 0.06 * sn + dy, 2.42) for dx in (-0.008, 0.008) for dy in (-0.008, 0.008)]))
    a.add("MI_IJzer", lathe([(0.07, 2.4), (0.07, 2.44)], seg=12, cap_bottom=False), "keep")                  # ring
    a.add("MI_Eiken", lathe([(0.03, 2.05), (0.035, 2.45)], seg=8), "keep")                                    # fakkelsteel
    a.add("MI_Linnen", lathe([(0.04, 2.42), (0.055, 2.47), (0.055, 2.56), (0.04, 2.6)], seg=10, cap_top=True), "keep")   # teerkop
    a.add("MI_Vlam", lathe([(0.05, 2.56), (0.07, 2.62), (0.06, 2.7), (0.035, 2.8), (0.004, 2.92)], seg=10, cap_bottom=False, cap_top=True), "keep")
    a.ucx(bm_box(-0.09, 0.09, -0.09, 0.09, 0, 2.5))
    a.done(nanite=False)


def fakkel_hand():
    """Fakkel om te dragen (roadmap "Fakkel in de hand", 2026-11-25): oorsprong = greep, steel langs +Z (zoals handwerk()).
    Opgebouwd op de hoogte van de fakkelpaal en dan 2,20 m omlaag geschoven: M_EW_Vlam leest de hoogte uit de UV (v = z
    van het draaiprofiel, 2,56-2,92 m), die blijft zo kloppen. Steel 22 cm onder en 24 cm boven de hand, teerkop met
    windsel, vlam ~36-60 cm boven de hand. Het licht (UEWTorchComponent) zit op 44 cm."""
    a = Asset("SM_Prop_Fakkel_Hand")
    drop = (0.0, 0.0, -2.20)

    def put(mat, bm):
        bmesh.ops.translate(bm, verts=list(bm.verts), vec=drop)
        a.add(mat, bm, "keep")

    put("MI_Eiken", lathe([(0.015, 1.98), (0.017, 2.20), (0.022, 2.36), (0.026, 2.44)], seg=8))           # steel, dikker naar de kop
    # teerkop: in pek gedrenkte lappen = bijna zwart en glanzend (MI_Pekel); eerste test 2026-11-25 met MI_Linnen was wit
    put("MI_Pekel", lathe([(0.027, 2.40), (0.040, 2.44), (0.045, 2.50), (0.043, 2.56), (0.034, 2.60)], seg=10, cap_top=True))
    for z in (2.43, 2.49, 2.55):                                                                          # windsel (touw, beroet)
        put("MI_Schors", lathe([(0.044, z - 0.008), (0.047, z), (0.044, z + 0.008)], seg=10, cap_bottom=False))
    # vlam: zelfde profiel (UV = hoogte voor M_EW_Vlam), daarna geschaald rond de voet: ~23 cm hoog, ~7 cm breed (eerste
    # test 2026-11-25: 36 cm hoog en 12 cm breed was een felle punt naast het hoofd; een echte fakkelvlam is ~20-25 cm)
    vlam = lathe([(0.042, 2.56), (0.058, 2.62), (0.05, 2.70), (0.03, 2.80), (0.004, 2.92)], seg=10, cap_bottom=False, cap_top=True)
    bmesh.ops.scale(vlam, vec=(0.6, 0.6, 0.65), space=__import__("mathutils").Matrix.Translation((0.0, 0.0, -2.56)),
                    verts=list(vlam.verts))
    put("MI_Vlam", vlam)
    a.ucx(bm_box(-0.03, 0.03, -0.03, 0.03, -0.22, 0.40))
    a.done(nanite=False)


def binnenhuis():
    """Inboedel voor de huizen van binnen (roadmap "Huizen toewijzen en inrichten", 2026-11-25; HUIS_INTERIEUR_1535.md).
    Oorsprong onderaan in het midden van de achterkant (tegen de muur), +X de kamer in, breedte langs Y."""
    # Schouw: verhoogde haard van baksteen, ijzeren haardplaat tegen de muur, eiken schouwbalk op twee consoles, rookvang
    # (leem, trapezium) naar het plafond, drie houtblokken met een klein vuur en een ketel aan de haal.
    def schouw(name, fire):
        a = Asset(name)
        a.add("MI_Baksteen_Klein", bm_box(0.0, 0.9, -0.75, 0.75, 0.0, 0.14))                       # haardvloer
        a.add("MI_IJzer", bm_box(0.0, 0.03, -0.55, 0.55, 0.14, 1.0))                              # haardplaat
        a.add("MI_Baksteen_Klein", bm_box(0.0, 0.12, -0.75, 0.75, 0.14, 1.75))                    # muurstuk achter het vuur
        for s in (-1, 1):                                                                          # consoles
            a.add("MI_Eiken", bm_box(0.0, 0.95, s * 0.9 - 0.08, s * 0.9 + 0.08, 1.45, 1.6))
        a.add("MI_Eiken", bm_box(0.85, 1.02, -1.0, 1.0, 1.6, 1.82))                                # schouwbalk
        a.add("MI_Leem", bm_hull([(x, y, z) for x, y, z in ((0.0, -1.0, 1.82), (0.0, 1.0, 1.82), (1.0, -1.0, 1.82),
                                                             (1.0, 1.0, 1.82), (0.0, -0.5, 2.6), (0.0, 0.5, 2.6),
                                                             (0.45, -0.5, 2.6), (0.45, 0.5, 2.6))]))   # rookvang
        for k, (y, yaw) in enumerate(((-0.12, 0.3), (0.1, -0.25), (0.0, 0.05))):                   # houtblokken
            log_ = lathe([(0.055, -0.22), (0.06, 0.22)], seg=8, cap_top=True, axis="y")
            bmesh.ops.rotate(log_, verts=list(log_.verts), cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(yaw, 3, "Z"))
            bmesh.ops.translate(log_, verts=list(log_.verts), vec=(0.42, y, 0.2 + 0.08 * (k == 2)))
            a.add("MI_Schors", log_, "keep")
        vuur = lathe([(0.11, 2.56), (0.13, 2.62), (0.1, 2.70), (0.05, 2.80), (0.004, 2.92)], seg=10, cap_bottom=False, cap_top=True)
        bmesh.ops.scale(vuur, vec=(1.0, 1.6, 0.9), space=__import__("mathutils").Matrix.Translation((0.0, 0.0, -2.56)), verts=list(vuur.verts))
        bmesh.ops.translate(vuur, verts=list(vuur.verts), vec=(0.42, 0.0, 0.25 - 2.56))             # UV blijft (M_EW_Vlam)
        if fire:
            a.add("MI_Vlam", vuur, "keep")
        else:                                                                                      # koude haard: as (mat leem; v1 MI_Pekel glom blauw als water)
            a.add("MI_Leem", lathe([(0.25, 0.14), (0.2, 0.17), (0.0001, 0.18)], seg=12, cap_bottom=False, center=(0.42, 0.0, 0.0)), "keep")
        a.add("MI_IJzer", bm_box(0.4, 0.42, -0.01, 0.01, 0.75, 1.82))                              # haal (ketting)
        a.add("MI_IJzer", lathe([(0.12, 0.55), (0.15, 0.62), (0.14, 0.72), (0.12, 0.75)], seg=12, cap_top=False,
                                center=(0.41, 0.0, 0.0)), "keep")                                 # ketel
        # bodem van de ketel (de inhoud legt AEWHearth erin: een schijf die per portie zakt, 2026-11-28; tot dan was de
        # stoofpot een vast vlak op 0,70 m)
        a.add("MI_IJzer", lathe([(0.0001, 0.56), (0.121, 0.56), (0.12, 0.55)], seg=12, cap_bottom=False,
                                center=(0.41, 0.0, 0.0)), "keep")
        a.ucx(bm_box(0.0, 1.0, -1.0, 1.0, 0.0, 0.14))
        a.ucx(bm_box(0.0, 0.15, -0.75, 0.75, 0.0, 1.8))
        a.done(nanite=False)


    schouw("SM_Prop_Schouw", True)
    # koude schouw voor huizen zonder bewoner in het spel (2026-11-26, alle huizen van binnen): geen vuur, geen vuurlicht
    schouw("SM_Prop_Schouw_Koud", False)

    # Bedstee: eiken kastbed in de wand; slaapvlak op 0,5 m, opening met een half dichtgetrokken gordijn, strozak,
    # deken en kussen. 2,0 m lang (Y), 1,3 m diep (X), 2,1 m hoog.
    a = Asset("SM_Prop_Bedstee")
    D, L, H = 1.3, 1.0, 2.1
    a.add("MI_Eiken", bm_box(0.0, 0.03, -L, L, 0.0, H))                                        # achterwand
    for s in (-1, 1):
        a.add("MI_Eiken", bm_box(0.0, D, s * L - (0.03 if s > 0 else 0.0), s * L + (0.0 if s > 0 else 0.03), 0.0, H))
    a.add("MI_Eiken", bm_box(0.0, D, -L, L, H - 0.03, H))                                      # hemel
    a.add("MI_Eiken", bm_box(0.03, D - 0.03, -L + 0.03, L - 0.03, 0.45, 0.5))                  # slaapvlak
    a.add("MI_Eiken", bm_box(D - 0.04, D, -L, L, 0.0, 0.55))                                   # voorschot onder
    a.add("MI_Eiken", bm_box(D - 0.04, D, -L, L, 1.6, H))                                      # bovenstuk
    for ya, yb in ((-L, -L + 0.15), (L - 0.15, L)):                                            # stijlen
        a.add("MI_Eiken", bm_box(D - 0.04, D, ya, yb, 0.0, H))
    a.add("MI_Stro", bm_box(0.05, D - 0.06, -L + 0.06, L - 0.06, 0.5, 0.64))                   # strozak
    a.add("MI_Linnen", bm_box(0.25, D - 0.08, -L + 0.06, L - 0.45, 0.64, 0.69))                # deken
    a.add("MI_Linnen", bm_box(0.1, 0.45, L - 0.42, L - 0.1, 0.64, 0.76))                       # kussen
    a.add("MI_Linnen", bm_box(D - 0.1, D - 0.08, -L + 0.15, -L + 0.75, 0.55, 1.6))             # gordijn (half dicht)
    a.ucx(bm_box(0.0, D, -L, L, 0.0, H))
    a.done(nanite=False)

    # Kist voor kleding en linnen: 1,0 x 0,5 m, 0,55 hoog, ijzeren banden.
    a = Asset("SM_Prop_Kist")
    a.add("MI_Eiken", bm_box(0.0, 0.5, -0.5, 0.5, 0.0, 0.48))
    a.add("MI_Eiken", bm_box(-0.01, 0.51, -0.51, 0.51, 0.48, 0.55))                            # deksel
    for y in (-0.32, 0.32):
        a.add("MI_IJzer", bm_box(-0.012, 0.512, y - 0.025, y + 0.025, 0.0, 0.552))
    a.add("MI_IJzer", bm_box(0.5, 0.515, -0.05, 0.05, 0.36, 0.5))                              # slot
    a.ucx(bm_box(0.0, 0.5, -0.5, 0.5, 0.0, 0.55))
    a.done(nanite=False)

    # Kruk: rond zitvlak (30 cm), drie schuine poten, 45 cm hoog; oorsprong in het midden onderaan.
    a = Asset("SM_Prop_Kruk")
    a.add("MI_Eiken", lathe([(0.15, 0.41), (0.15, 0.45)], seg=12, cap_top=True), "keep")
    for k in range(3):
        ang = k * 2 * math.pi / 3
        c_, s_ = math.cos(ang), math.sin(ang)
        a.add("MI_Eiken", bm_hull([(0.1 * c_ + dx, 0.1 * s_ + dy, 0.41) for dx in (-0.015, 0.015) for dy in (-0.015, 0.015)] +
                                  [(0.17 * c_ + dx, 0.17 * s_ + dy, 0.0) for dx in (-0.015, 0.015) for dy in (-0.015, 0.015)]))
    a.ucx(bm_box(-0.17, 0.17, -0.17, 0.17, 0.0, 0.45))
    a.done(nanite=False)


def lantaarn():
    """Lantaarnpaal: eiken paal met een arm (+X), daaraan een ijzeren lantaarn met hoornen ruitjes en een kaarsvlam.
    De vlam zit op ~2,56-2,68 m (M_EW_Vlam rekent de kleur uit de hoogte 2,56-2,92 m), het licht op x 0,5 m."""
    a = Asset("SM_Prop_Lantaarn")
    a.add("MI_Eiken", bm_box(-0.06, 0.06, -0.06, 0.06, 0.0, 3.05))                                   # paal
    a.add("MI_Eiken", bm_box(-0.05, 0.62, -0.04, 0.04, 2.98, 3.05))                                  # arm
    a.add("MI_Eiken", bm_hull([(0.0, dy, 2.75) for dy in (-0.03, 0.03)] + [(0.0, dy, 2.98) for dy in (-0.03, 0.03)] +
                              [(0.25, dy, 2.98) for dy in (-0.03, 0.03)]))                            # schoor
    a.add("MI_IJzer", bm_box(0.495, 0.505, -0.005, 0.005, 2.92, 2.99))                               # haak
    x0, x1, y0, y1 = 0.41, 0.59, -0.09, 0.09
    for xa, ya in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):                                         # stijlen
        a.add("MI_IJzer", bm_box(xa - 0.008, xa + 0.008, ya - 0.008, ya + 0.008, 2.45, 2.85))
    a.add("MI_IJzer", bm_box(x0 - 0.01, x1 + 0.01, y0 - 0.01, y1 + 0.01, 2.43, 2.46))                 # bodem
    a.add("MI_IJzer", bm_hull([(x, y, 2.85) for x in (x0 - 0.02, x1 + 0.02) for y in (y0 - 0.02, y1 + 0.02)] +
                              [(0.5, 0.0, 2.93)]))                                                   # dakje
    a.add("MI_Linnen", lathe([(0.018, 2.46), (0.018, 2.56)], seg=8, cap_top=True, center=(0.5, 0, 0)), "keep")   # kaars
    a.add("MI_Vlam", lathe([(0.012, 2.56), (0.018, 2.59), (0.012, 2.63), (0.002, 2.68)], seg=8, cap_bottom=False,
                           cap_top=True, center=(0.5, 0, 0)), "keep")
    a.ucx(bm_box(-0.07, 0.07, -0.07, 0.07, 0, 3.0))
    a.done(nanite=False)


def warmte():
    """Warmtebronnen buiten (2026-11-26, uit het gedachtenlogboek "koud | buiten, geen vuur"); tag EW_Warmte in
    setup_npcs.py, UEWFeelingsComponent warmt NPC's binnen 2,5 m op.
    Voetstoof: houten kistje (~27 x 22 x 18 cm) met gaatjes in het deksel, open voorkant, binnenin een aarden testje met
    gloeiende kolen; marktvrouwen zetten de voeten erop (Hollandse markttaferelen, vooral 17e eeuw ❓ voor 1535).
    Vuurkorf: smeedijzeren korf op drie poten (~85 cm), houtblokken en vlam; voor de poortwacht ❓."""
    import mathutils
    a = Asset("SM_Prop_Voetstoof")
    W, D, H, t = 0.27, 0.22, 0.18, 0.015
    a.add("MI_Eiken", bm_box(-W / 2, W / 2, -D / 2, D / 2, 0, t))                       # bodem
    a.add("MI_Eiken", bm_box(-W / 2 + t, W / 2 - t, D / 2 - t, D / 2, t, H - t))        # achterwand
    for sx in (-1, 1):                                                                  # zijwanden
        a.add("MI_Eiken", bm_box(sx * W / 2 - sx * t, sx * W / 2, -D / 2, D / 2, 0, H))
    a.add("MI_Eiken", bm_box(-W / 2 + t, W / 2 - t, -D / 2, -D / 2 + t, H - 0.05, H - t))   # bovenlat voorkant
    # deksel uit latjes met kieren (de warmte komt erdoor)
    for k in range(6):
        y0 = -D / 2 + k * D / 6 + 0.004
        a.add("MI_Eiken", bm_box(-W / 2 + t, W / 2 - t, y0, y0 + D / 6 - 0.008, H - t, H - 0.001))   # tussen de zijwanden (v1: overlap gaf zwarte randen)
    a.add("MI_Aardewerk", lathe([(0.05, t), (0.07, t + 0.02), (0.075, t + 0.07), (0.07, t + 0.08)], seg=14, cap_bottom=True), "keep")
    a.add("MI_Vlam", lathe([(0.065, t + 0.07), (0.04, t + 0.095), (0.0001, t + 0.1)], seg=10, cap_bottom=False, cap_top=False), "keep")
    a.ucx(bm_box(-W / 2, W / 2, -D / 2, D / 2, 0, H))
    a.done(nanite=False)

    a = Asset("SM_Prop_Vuurkorf")
    R, Z0, Z1 = 0.28, 0.45, 0.8                                                         # korf: straal, onder, boven
    for z in (Z0, (Z0 + Z1) / 2, Z1):                                                   # drie ijzeren banden
        r = R * (0.8 + 0.2 * (z - Z0) / (Z1 - Z0))
        a.add("MI_IJzer", lathe([(r, z - 0.012), (r + 0.01, z), (r, z + 0.012)], seg=20, cap_bottom=False), "keep")
    for k in range(10):                                                                 # staven van de korf
        ang = 2 * math.pi * k / 10
        c, sn = math.cos(ang), math.sin(ang)
        a.add("MI_IJzer", bm_hull([(R * 0.8 * c + dx, R * 0.8 * sn + dy, Z0) for dx in (-0.007, 0.007) for dy in (-0.007, 0.007)] +
                                  [(R * c + dx, R * sn + dy, Z1 + 0.04) for dx in (-0.007, 0.007) for dy in (-0.007, 0.007)]))
    a.add("MI_IJzer", lathe([(0.0001, Z0 - 0.01), (R * 0.8, Z0 - 0.01), (R * 0.8, Z0 + 0.005), (0.0001, Z0 + 0.005)], seg=20, cap_bottom=False), "keep")
    for k in range(3):                                                                  # drie poten, iets gespreid
        ang = 2 * math.pi * k / 3 + 0.3
        c, sn = math.cos(ang), math.sin(ang)
        a.add("MI_IJzer", bm_hull([(R * 0.75 * c + dx, R * 0.75 * sn + dy, Z0) for dx in (-0.012, 0.012) for dy in (-0.012, 0.012)] +
                                  [(R * 1.05 * c + dx, R * 1.05 * sn + dy, 0.0) for dx in (-0.014, 0.014) for dy in (-0.014, 0.014)]))
    rng = og.rng_for("SM_Prop_Vuurkorf")
    for k in range(5):                                                                  # houtblokken kris-kras
        ang = rng.uniform(0, math.pi)
        c, sn, z = math.cos(ang), math.sin(ang), Z0 + 0.06 + 0.05 * k
        L, r = rng.uniform(0.3, 0.4), rng.uniform(0.035, 0.05)
        a.add("MI_Schors", bm_hull([(c * u * L / 2 + -sn * v * r, sn * u * L / 2 + c * v * r, z + w * r) for u in (-1, 1)
                                    for v in (-1, 1) for w in (-1, 1)]))
    a.add("MI_Vlam", lathe([(R * 0.7, Z0 + 0.01), (R * 0.72, Z0 + 0.03)], seg=14, cap_bottom=True, cap_top=True), "keep")   # gloeiende as onderin (v1: dikke klomp verborg het hout)
    # vlam: profiel op de fakkelhoogte (M_EW_Vlam leest de hoogte uit de UV, 2,56-2,92 m), geschaald en omlaag geschoven
    vlam = lathe([(0.042, 2.56), (0.058, 2.62), (0.05, 2.70), (0.03, 2.80), (0.004, 2.92)], seg=12, cap_bottom=False, cap_top=True)
    # v1: x3,2/x1,6 gaf een vlam van 1,5 m; nu ~45 cm hoog en ~25 cm breed, voet tussen de bovenste blokken
    bmesh.ops.scale(vlam, vec=(2.2, 2.2, 1.25), space=mathutils.Matrix.Translation((0.0, 0.0, -2.56)), verts=list(vlam.verts))
    bmesh.ops.translate(vlam, verts=list(vlam.verts), vec=(0.0, 0.0, Z0 + 0.22 - 2.56))
    a.add("MI_Vlam", vlam, "keep")
    a.ucx(bm_box(-R, R, -R, R, 0, Z1))
    a.done(nanite=False)


def rope_tube(path, r, seg=8, twist=3.0, groove=0.16, cap=True):
    """Touw als buis langs een lijn van punten (m): drie strengen = straal golft 3x rond, schroef langs de lengte
    (twist = slagen per 10 cm). UV: u rond, v langs de lengte (1 per meter)."""
    import mathutils
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rings = []
    L = 0.0
    prev_n = None
    for i, p in enumerate(path):
        p = mathutils.Vector(p)
        t = (mathutils.Vector(path[min(i + 1, len(path) - 1)]) - mathutils.Vector(path[max(i - 1, 0)])).normalized()
        if i:
            L += (p - mathutils.Vector(path[i - 1])).length
        n = prev_n if prev_n is not None else (mathutils.Vector((0, 0, 1)) if abs(t.z) < 0.9 else mathutils.Vector((1, 0, 0)))
        n = (n - t * n.dot(t)).normalized()          # parallel transport: geen knik in de buis
        prev_n = n
        b = t.cross(n)
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            rr = r * (1.0 - groove * 0.5 + groove * 0.5 * math.cos(3 * a + 2 * math.pi * twist * L / 0.1))
            ring.append((bm.verts.new(p + (n * math.cos(a) + b * math.sin(a)) * rr), L))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            vs = [rings[i][k][0], rings[i][k2][0], rings[i + 1][k2][0], rings[i + 1][k][0]]
            f = bm.faces.new(vs)
            f.smooth = True
            for lp, (uu, vv) in zip(f.loops, ((k / seg, rings[i][k][1]), ((k + 1) / seg, rings[i][k][1]),
                                              ((k + 1) / seg, rings[i + 1][k][1]), (k / seg, rings[i + 1][k][1]))):
                lp[uvl].uv = (uu, vv)
    if cap:
        for ring, rev in ((rings[0], True), (rings[-1], False)):
            vs = [v for v, _ in ring]
            f = bm.faces.new(list(reversed(vs)) if rev else vs)
            for lp in f.loops:
                lp[uvl].uv = (0.5, 0.0)
    bm.normal_update()
    return bm


def touw():
    """Hennep touw voor de touwslager (order 002 HQ01 S3, REGISSEUR v0.9: "herkenbare rol touw op de kraam").
    SM_Prop_TouwRol: opgeschoten rol (~48 cm breed, 18 cm hoog), touw 2,4 cm dik, drie strengen, los eind over de
    tafelrand. SM_Prop_TouwStreng: streng om aan een haak te hangen (oorsprong = haak), ~70 cm lang, in het midden
    omwonden."""
    a = Asset("SM_Prop_TouwRol")
    r = 0.016                                          # 3,2 cm dik
    turns, per = 6, 48
    rise = 2 * r * 0.93                                # slagen liggen tegen elkaar
    for col, R0 in enumerate((0.17, 0.17 + 2 * r * 0.95)):   # twee lagen naast elkaar: een dikke bos, geen veer
        pts = []
        for i in range(turns * per + 1):
            t = i / per
            ang = 2 * math.pi * t + col * 0.7
            R = R0 + 0.004 * math.sin(3.1 * t + col)
            pts.append((R * math.cos(ang), R * math.sin(ang), r + rise * t - (0.0 if col else 0.003)))
        if col:
            end = pts[-1]                              # los eind: van de bovenste slag naar buiten en omlaag
            for j in range(1, 26):
                u = j / 25
                pts.append((end[0] + 0.34 * u, end[1] - 0.05 * u, end[2] * (1 - u) ** 1.6 + r * 0.9))
        a.add("MI_Hennep", rope_tube(pts, r, seg=12, groove=0.22), "keep")
    a.ucx(bm_box(-0.24, 0.6, -0.24, 0.24, 0, 0.22))
    a.done()

    a = Asset("SM_Prop_TouwStreng")
    loops = []
    for n, (w, dz) in enumerate(((0.07, 0.0), (0.08, 0.01), (0.065, -0.01), (0.075, 0.005), (0.06, 0.0))):
        pts = []
        for i in range(49):
            ang = 2 * math.pi * i / 48
            x = (w + 0.004 * n) * math.sin(ang) + 0.006 * n
            z = -0.35 - 0.35 * math.cos(ang) + dz
            y = 0.012 * (n - 2) + 0.01 * math.sin(2 * ang)
            pts.append((x, y, z))
        loops.append(rope_tube(pts, 0.009, seg=6, cap=False))
    for bm in loops:
        a.add("MI_Hennep", bm, "keep")
    wrap = []                                         # omwonden midden
    for i in range(5 * 24 + 1):
        ang = 2 * math.pi * i / 24
        wrap.append((0.095 * math.sin(ang) + 0.012, 0.045 * math.cos(ang), -0.33 - 0.06 * i / 120))
    a.add("MI_Hennep", rope_tube(wrap, 0.008, seg=6), "keep")
    a.ucx(bm_box(-0.1, 0.12, -0.06, 0.06, -0.72, 0.0))
    a.done()


def build():
    reset_scene()
    for nm, rgb in (("MI_Eiken", (0.3, 0.22, 0.15)), ("MI_IJzer", (0.15, 0.15, 0.16)), ("MI_Aardewerk", (0.55, 0.3, 0.18)),
                    ("MI_Linnen", (0.75, 0.7, 0.6)), ("MI_Vlam", (1.0, 0.5, 0.1)), ("MI_Eikenbalk", (0.36, 0.30, 0.23)),
                    ("MI_Schors", (0.1, 0.08, 0.05)), ("MI_Kopshout", (0.6, 0.45, 0.3)),
                    ("MI_EikenProp", (0.3, 0.22, 0.15)), ("MI_EikenbalkProp", (0.36, 0.30, 0.23)),
                    ("MI_Graan", (0.72, 0.58, 0.32)), ("MI_Baksteen_Klein", (0.45, 0.2, 0.15)), ("MI_Leem", (0.6, 0.5, 0.35)), ("MI_Glazuur", (0.62, 0.45, 0.14)), ("MI_Stro", (0.78, 0.66, 0.40)), ("MI_Pekel", (0.03, 0.03, 0.03)), ("MI_Brood", (0.66, 0.45, 0.24)), ("MI_Hennep", (0.62, 0.52, 0.36))):
        hc.MATS[nm] = material(nm, rgb)
    for fn in (ton, kuip, lambda: kuip("SM_Prop_KuipWater", water=True), kar, lambda: kar("SM_Prop_KarHooi", hooi=True),
               marktkraam, pottery_items, zak, zak_open, gereedschap, kaars, fakkel, fakkel_hand, binnenhuis, lantaarn, bank, aambeeld,
               handwerk, hellebaard, warmte, touw):
        fn()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    print(f"[EW] rekwisieten -> {OUT} ({len(bpy.data.collections)} assets)")


if __name__ == "__main__":
    build()
