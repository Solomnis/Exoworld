"""Genereert Art/Blender/Era1500/Architecture/Hattem_Muren.blend: de stadsmuur en de muurtorens van Hattem (1535), v2.

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/hattem_walls.py [-- --out pad.blend]
Eerst:    python Tools/Terrain/build_hattem_walls.py  (walls.json: welke hoekstukken nodig zijn + de plaatsing)

Bronnen en keuzes (zie ook docs/research/REFERENTIEBOEK_1500.md §2.1):
- Hattem is ommuurd sinds uiterlijk 1395 (stadsrekeningen). De Voorloopige lijst (1915) noemt "overblijfselen der oude
  ommuring (XV, verhoogd XVI d)" tussen de Hoenwaardsche poort en het kasteel: een 15e-eeuwse bakstenen muur die in de
  16e eeuw is verhoogd. Details van de bovenbouw zijn niet overgeleverd (❓).
- Keuze (❓, naar vergelijkbare Gelderse/Overijsselse Hanzesteden: Elburg, Zwolle, Kampen, Amersfoort): baksteen (groot
  formaat, rode rivierklei) op een voet van **tufsteen** (zoals de romaanse kerktoren van Hattem), aan de grachtzijde een
  **talud** met een zandstenen waterlijst; aan de stadszijde **muurbogen** (spaarbogen tussen steunpijlers) die de
  **weergang** dragen; een **open weergang achter een borstwering met kantelen** (geen overdekte weergang: die is voor
  Hattem nergens genoemd, en de "verhoging XVI" past bij een opgetrokken borstwering). Schietsleuven in de kantelen.
- Torens (stadsrekeningen: Molentoren, Knoekertstoren, Verkentoren enz.; vorm onbekend ❓): **ronde, halfuitspringende
  torens** van baksteen op een tufstenen voet, met een rondboog-consolefries onder een **kegeldak van leien** met een
  lichte klokvormige voet (de Dijkpoort heeft ook leien). De torens zijn **hol**: deur aan de stadskant, weergangdeuren
  links en rechts, houten balklagen op 5,2 / 8,6 / 11,4 m met een trapgat (+ leuning) voor een latere trap, schietsleuven
  en kleine vensters. Interieur volgt later (roadmap "betreedbare gebouwen").

Lokaal (zelfde als Tools/Terrain/build_hattem_walls.py): X = langs de muur (looprichting ring), +Y = naar buiten (gracht),
Z = omhoog; draaipunt = muurlijn op maaiveld (kruinlijn). Binnenkant pijlers op Y = -0,75 (= binnenkant oud blokmodel).
Assets:
  SM_Muur_Recht_10 / _5 / _2  rechte stukken van 10 / 5 / 2,5 m (patroon: pijler + muurboog per 5 m, kanteel per 2,5 m)
  SM_Muur_Hoek_R<g> / _L<g>   hoekstuk 2,5 m, in het midden geknikt (verstek), R = rechtsaf (met de klok mee)
  SM_Muur_Eind_L / _R         2,5 m met een eindpijler aan de -X- (L) of +X-kant (R), tegen een poort
  SM_Toren_Rond               ronde toren (straal 4,0 m, hol, binnenstraal 2,9 m), draaipunt = midden, 1,0 m buiten de lijn
  SM_Toren_Trap (+ _Helling)  houten trap langs de binnenmuur naar de weergang (2026-11-21), zelfde draaipunt als de toren
v3 (roadmap "Alle modellen v3", 2026-11-12): niets meer kaarsrecht of identiek. Rechte stukken in varianten
(SM_Muur_Recht_10 / _10_B / _10_C, SM_Muur_Recht_5 / _5_B; setup_hattem_walls.py kiest per plek), kantelen van ongelijke
hoogte en hier en daar een afgebrokkelde, ruwe tufsteenblokken in de voet, regenstrepen onder de schietgaten, en een
vloeiende vervorming (buik, zakking) die aan de kopse kanten nul is, zodat de stukken blijven aansluiten. Torens in drie
varianten (SM_Toren_Rond / _B / _C: andere dakhoogte), niet meer zuiver rond, het dak iets uit het lood.
Afwerking zoals hattem_houses.py: Bevel (2 segm., randen > 30 graden) + Weighted Normal als modifier; vertexkleur
'Verwering' (R vuil/vocht onderaan, G mos/algen, B roet, A ouderdom 0,2-0,9) voor M_EW_Surface (GebruikVerwering);
UCX-collision (convex); UV's op wereldmaat (1 UV = 1 m). Materiaalslots (setup_building_materials.py):
MI_Baksteen_Groot, MI_Tufsteen, MI_Zandsteen, MI_Leien, MI_Eiken, MI_IJzer.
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
WALLS_JSON = ROOT / "Art/Terrain/Hattem_1535/walls.json"
OUT = ROOT / "Art/Blender/Era1500/Architecture/Hattem_Muren.blend"

BRICK, TUF, STONE, SLATE, OAK, IRON = ("MI_Baksteen_Groot", "MI_Tufsteen", "MI_Zandsteen", "MI_Leien", "MI_Eiken",
                                       "MI_IJzer")
MAT_RGB = {BRICK: (0.42, 0.19, 0.14), TUF: (0.55, 0.52, 0.45), STONE: (0.62, 0.55, 0.42), SLATE: (0.18, 0.19, 0.22),
           OAK: (0.3, 0.22, 0.15), IRON: (0.1, 0.1, 0.11)}
BEVEL = {BRICK: 0.02, TUF: 0.025, STONE: 0.012, OAK: 0.008, SLATE: 0.0, IRON: 0.0}
VC_NAME = "Verwering"
MATS = {}

# --- maten muur (m) ------------------------------------------------------------------------------------
UNIT = 2.5                 # kanteelritme; pijlers om de 5 m
Z_FOOT = -4.5              # fundering loopt door tot ver onder het maaiveld (hellingen, kasteelgracht)
Z_WALK = 5.2               # weergang
Z_PARAPET = 6.4            # borstwering, daarboven de kantelen
Z_MERLON = 7.4
Y_IN = -0.75               # binnenkant pijlers (= binnenkant blokmodel)
Y_ARCH = -0.70             # muurbogen (spaarbogen) tussen de pijlers
Y_BODY_IN, Y_BODY_OUT = 0.45, 1.65     # muurlichaam (1,2 m)
Y_PARA_IN = 1.2            # borstwering 0,45 m dik
TALUD = [(0.3, Z_FOOT), (2.35, Z_FOOT), (1.85, 1.1), (1.6, 1.1), (1.6, 0.65), (0.45, 0.65), (0.3, 0.5)]   # (y, z) tufsteen
PIER_W = 1.0
CROWN = 4.6                # kruin van de muurbogen
AGE_WALL, AGE_TOWER = 0.78, 0.7

# --- maten toren -------------------------------------------------------------------------------------
T_R_OUT, T_R_IN = 4.0, 2.9
T_R_FOOT = 4.45            # tufstenen talud onderaan
T_OFFSET = 1.0             # midden buiten de muurlijn (zelfde als build_hattem_walls.py)
T_TOP = 11.4               # bovenkant metselwerk = zoldervloer
T_FLOORS = (Z_WALK, 8.6, T_TOP)
T_SEGS = 48
HOLE = (-1.3, 1.3, 0.95, 1.95)          # trapgat (x0, x1, y0, y1) in de balklagen 8,6 / 11,4, aan de veldzijde
# torentrap (2026-11-21, roadmap "Trap naar de weergang"): houten trap langs de binnenmuur van de begane grond naar de
# balklaag op Z_WALK, met de klok mee omhoog. Hoeken in graden vanaf +X tegen de klok in (deur = -90, weergang = -10,8
# en 190,8). Trede k loopt van ST_START - k*ST_DA tot ST_START - (k+1)*ST_DA en ligt op (k+1)*ST_RISE; de laatste
# optrede stapt op de vloer bij ST_END. Hart van de trap ~33 graden, binnenrand 39, buitenrand 28 (capsule <= 44,8).
ST_R0, ST_R1 = 1.85, 2.80               # binnen- en buitenrand van de treden (binnenmuur 2,9, golft 4 cm)
ST_N = 27                               # optreden
ST_RISE = Z_WALK / ST_N                 # 19,3 cm
ST_DA = 7.6                             # graden per trede (aantrede op het hart 30 cm)
ST_END = -135.0                         # rand van de vloer waar je bovenkomt (zuidwest, naast de deur)
ST_START = ST_END + (ST_N - 1) * ST_DA  # 62,6: eerste trede (noordoost)
ST_HOLE = (ST_END, ST_START - 13 * ST_DA, 1.78)   # trapgat in de balklaag op Z_WALK: (hoek0, hoek1, binnenstraal);
#                                                   vanaf trede 13 is er >= 2 m hoofdruimte onder de balklaag
ST_POSTS = (20.0, -25.0, -65.0)         # stijlen onder de binnenboom (niet voor de deur)
ST_HOLE_Y = -1.25                       # trapgat alleen ten zuiden van deze lijn: het looppad tussen de weergangdeuren
#                                         (y = -0,75) blijft vrij van de leuning (capsule 0,42 + paal); de treden daar
#                                         liggen <= 2,9 m hoog, dus de hoofdruimte blijft >= 1,92 m (2026-11-21)


def clamp(v, a=0.0, b=1.0):
    return a if v < a else b if v > b else v


def smooth(a, b, x):
    t = clamp((x - a) / (b - a)) if b != a else (1.0 if x >= b else 0.0)
    return t * t * (3 - 2 * t)


# --- bouwstenen --------------------------------------------------------------------------------------
class Part:
    """Geometrie per materiaal; aan het eind één object per materiaal (met Bevel + Weighted Normal)."""
    def __init__(self):
        self.bms = {}
        self.ucx = []          # lijsten met punten (convexe omhullenden)

    def bm(self, mat):
        if mat not in self.bms:
            self.bms[mat] = bmesh.new()
        return self.bms[mat]

    def add(self, mat, src, uv=True, recalc=True):
        # recalc=False voor open stukken met al goede normalen (bv. uit een boolean): op losse open stroken (dagkanten)
        # gokt recalc_face_normals de richting en keerde ze om -> in Unreal onzichtbaar (BugIt kerk 2026-11-19)
        if recalc:
            bmesh.ops.recalc_face_normals(src, faces=src.faces)
        src.normal_update()
        if uv:
            box_uv(src)
        me = bpy.data.meshes.new("tmp")
        src.to_mesh(me)
        src.free()
        self.bm(mat).from_mesh(me)
        bpy.data.meshes.remove(me)

    def box(self, mat, x0, x1, y0, y1, z0, z1):
        if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
            return
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @
                            Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
        self.add(mat, bm)

    def hull(self, mat, pts):
        bm = bmesh.new()
        for q in pts:
            bm.verts.new(q)
        res = bmesh.ops.convex_hull(bm, input=bm.verts)
        loose = [v for v in res.get("geom_interior", []) if isinstance(v, bmesh.types.BMVert)]
        if loose:
            bmesh.ops.delete(bm, geom=loose, context="VERTS")
        self.add(mat, bm)

    def prism_yz(self, mat, pts_yz, x0, x1):
        """Veelhoek in het YZ-vlak (mag hol zijn), uitgerekt van x0 tot x1."""
        bm = bmesh.new()
        a = [bm.verts.new((x0, y, z)) for y, z in pts_yz]
        b = [bm.verts.new((x1, y, z)) for y, z in pts_yz]
        bm.faces.new(list(reversed(a)))
        bm.faces.new(b)
        n = len(pts_yz)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
        self.add(mat, bm)

    def prism_xz(self, mat, pts_xz, y0, y1):
        """Veelhoek in het XZ-vlak (mag hol zijn), uitgerekt van y0 tot y1."""
        bm = bmesh.new()
        a = [bm.verts.new((x, y0, z)) for x, z in pts_xz]
        b = [bm.verts.new((x, y1, z)) for x, z in pts_xz]
        bm.faces.new(a)
        bm.faces.new(list(reversed(b)))
        n = len(pts_xz)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], b[i], b[j], a[j]))
        self.add(mat, bm)

    def beam(self, mat, a, b, w, d):
        a, b = Vector(a), Vector(b)
        t = (b - a).normalized()
        up = Vector((0, 0, 1)) if abs(t.z) < 0.95 else Vector((1, 0, 0))
        s = t.cross(up).normalized()
        u = s.cross(t).normalized()
        self.hull(mat, [q + s * (i * w / 2) + u * (j * d / 2) for q in (a, b) for i in (-1, 1) for j in (-1, 1)])

    def collide_box(self, x0, x1, y0, y1, z0, z1):
        self.ucx.append([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])


def finish(part, coll, weather, cuts_z=(), deform=None, offset=Vector(), open_ends=(), cuts_x=(), mid_cut=True):
    """Sneden voor de verwering, vertexkleur, eventuele vervorming (knik), objecten + modifiers + UCX.
    open_ends: x-waarden waar kopvlakken (normaal +-X, helemaal op die x) weg mogen: daar sluit het volgende stuk aan,
    zonder kopvlak geen afschuining en dus geen zichtbare naad tussen twee muurstukken."""
    for mat, bm in part.bms.items():
        if open_ends:
            bm.normal_update()
            dead = [f for f in bm.faces if abs(f.normal.x) > 0.99 and
                    any(all(abs(v.co.x - xe) < 1e-4 for v in f.verts) for xe in open_ends)]
            if dead:
                bmesh.ops.delete(bm, geom=dead, context="FACES_ONLY")
        for z in cuts_z:
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=(0, 0, z), plane_no=(0, 0, 1))
        for x in cuts_x:
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=(x, 0, 0), plane_no=(1, 0, 0))
        if deform is not None and mid_cut:
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=(0, 0, 0), plane_no=(1, 0, 0))
        bm.normal_update()
        lay = bm.loops.layers.float_color.new(VC_NAME)
        for f in bm.faces:
            n = f.normal.copy()
            for loop in f.loops:
                loop[lay] = weather(loop.vert.co, n, mat)
        if deform is not None:
            for v in bm.verts:
                v.co = deform(v.co)
        bm.normal_update()
        me = bpy.data.meshes.new(f"{coll.name}_{mat}")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(MATS[mat])
        for poly in me.polygons:
            poly.use_smooth = True
        me.color_attributes.active_color = me.color_attributes[VC_NAME]
        me.color_attributes.render_color_index = me.color_attributes.find(VC_NAME)
        ob = bpy.data.objects.new(me.name, me)
        ob.location = offset
        coll.objects.link(ob)
        width = BEVEL.get(mat, 0.0)
        if width > 0:
            m = ob.modifiers.new("Bevel", "BEVEL")
            m.width = width
            m.segments = 2
            m.limit_method = "ANGLE"
            m.angle_limit = math.radians(30)
            m.use_clamp_overlap = True
            m.harden_normals = False
        else:
            # zonder afschuining: scherpe randen markeren (> 35 graden), de rest glad (rond dak)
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
    for i, pts in enumerate(part.ucx):
        bm = bmesh.new()
        for q in pts:
            bm.verts.new(deform(Vector(q)) if deform is not None else q)
        bmesh.ops.convex_hull(bm, input=bm.verts)
        me = bpy.data.meshes.new(f"UCX_{coll.name}_{i:02d}")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(me.name, me)
        ob.location = offset
        ob.display_type = "WIRE"
        ob.hide_render = True
        coll.objects.link(ob)


def new_asset(name, offset):
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    coll.instance_offset = offset
    return coll


# --- muur --------------------------------------------------------------------------------------------
def arch_z(x, xc, span):
    """Onderkant van een segmentboog (kruin CROWN) met middelpunt xc en overspanning span."""
    rise = min(1.0, 0.25 * span)
    rc = (span * span / 4 + rise * rise) / (2 * rise)
    dx = min(abs(x - xc), span / 2)
    return CROWN - rc + math.sqrt(max(rc * rc - dx * dx, 0.0))


def wall_body(p, L, piers, period, end_pier=None, rng=None):
    """Recht muurstuk van -L/2 tot L/2. piers = x van de steunpijlers; period = afstand tussen pijlers (boogritme)."""
    x0, x1 = -L / 2, L / 2
    # tufstenen voet met talud en zandstenen waterlijst (grachtzijde)
    p.prism_yz(TUF, TALUD, x0, x1)
    p.prism_yz(STONE, [(1.88, 1.06), (1.88, 1.15), (1.62, 1.36), (1.62, 1.06)], x0, x1)
    # muurlichaam: buitenste deel loopt door tot de bovenkant van de borstwering (geen naad op 5,2 m)
    p.box(BRICK, x0, x1, Y_BODY_IN, Y_PARA_IN + 0.01, 0.65, Z_WALK)
    p.box(BRICK, x0, x1, Y_PARA_IN, Y_BODY_OUT, 0.65, Z_PARAPET)
    # afdekking, kantelen met schietsleuf en zandstenen dekplaat
    p.hull(STONE, [(x, y, z) for x in (x0, x1) for y, z in ((Y_PARA_IN - 0.04, Z_PARAPET - 0.02), (Y_PARA_IN - 0.04, Z_PARAPET + 0.08),
                                                             (Y_BODY_OUT + 0.06, Z_PARAPET - 0.02), (Y_BODY_OUT + 0.06, Z_PARAPET + 0.03))])
    n_m = int(round(L / UNIT))
    mw = 1.5
    for k in range(n_m):
        xc = x0 + UNIT / 2 + k * UNIT
        zm = Z_MERLON + (rng.uniform(-0.09, 0.05) if rng else 0.0)                # v3: ongelijke hoogte
        broken = rng.choice((-1, 1)) if rng and rng.random() < 0.18 else 0      # v3: afgebrokkelde helft
        for side, (a, b) in ((-1, (xc - mw / 2, xc - 0.06)), (1, (xc + 0.06, xc + mw / 2))):
            if side == broken:
                zb = zm - rng.uniform(0.35, 0.65)
                p.hull(BRICK, [(x, y, Z_PARAPET) for x in (a, b) for y in (Y_PARA_IN, Y_BODY_OUT)] +
                       [(x, y, zb + rng.uniform(-0.13, 0.13)) for x in (a, (a + b) / 2, b) for y in (Y_PARA_IN, Y_BODY_OUT)])
            else:
                p.box(BRICK, a, b, Y_PARA_IN, Y_BODY_OUT, Z_PARAPET, zm)
        p.box(BRICK, xc - 0.07, xc + 0.07, Y_PARA_IN, Y_BODY_OUT, Z_PARAPET, Z_PARAPET + 0.25)
        ca, cb = xc - mw / 2 - 0.03, xc + mw / 2 + 0.03
        if broken:
            ca, cb = (xc + 0.03, cb) if broken < 0 else (ca, xc - 0.03)
        else:
            p.box(BRICK, xc - 0.07, xc + 0.07, Y_PARA_IN, Y_BODY_OUT, zm - 0.28, zm)
        tilt = rng.uniform(-0.025, 0.025) if rng else 0.0                         # dekplaat ligt niet meer waterpas
        p.hull(STONE, [(x, y, z + (tilt if x == cb else -tilt)) for x in (ca, cb)
                       for y, z in ((Y_PARA_IN - 0.04, zm), (Y_PARA_IN - 0.04, zm + 0.14),
                                    (Y_BODY_OUT + 0.05, zm), (Y_BODY_OUT + 0.05, zm + 0.08))])
        p.collide_box(xc - mw / 2, xc + mw / 2, Y_PARA_IN, Y_BODY_OUT, Z_PARAPET, Z_MERLON + 0.1)
    if rng:                                                                       # v3: ruwe, uitstekende tufblokken in het talud
        (ya, za), (yb, zb) = TALUD[1], TALUD[2]
        for _ in range(int(L / 1.1)):
            w, h, d = rng.uniform(0.35, 0.75), rng.uniform(0.2, 0.34), rng.uniform(0.03, 0.07)
            xc, zc = rng.uniform(x0 + 0.5, x1 - 0.5), rng.uniform(-0.9, 0.9)
            pts = []
            for sx in (-1, 1):
                for sz in (-1, 1):
                    z = zc + sz * h / 2
                    yf = ya + (yb - ya) * (z - za) / (zb - za)
                    pts.append((xc + sx * w / 2, yf - 0.06, z))
                    pts.append((xc + sx * (w / 2 - rng.uniform(0.02, 0.06)), yf + d * rng.uniform(0.7, 1.0),
                                z - sz * rng.uniform(0.02, 0.05)))
            p.hull(TUF, pts)
    # muurbogen: één prisma met een golvende onderkant (segmentbogen tussen de pijlers)
    xs = sorted({x0, x1, *[c + s * PIER_W / 2 for c in piers for s in (-1, 1)]} |
                {x0 + (x1 - x0) * i / 40 for i in range(41)})
    xs = [x for x in xs if x0 - 1e-6 <= x <= x1 + 1e-6]

    def bottom(x):
        for c in piers:
            if abs(x - c) < PIER_W / 2 - 1e-6:
                return arch_z(c + PIER_W / 2, c + period / 2, period - PIER_W)      # boven de pijler: aanzet
        # boog tussen de twee pijlers (in het oneindige patroon) rond x
        base = piers[0] if piers else 0.0
        k = math.floor((x - base) / period)
        xc = base + (k + 0.5) * period
        return arch_z(x, xc, period - PIER_W)
    outline = [(x, bottom(x)) for x in xs] + [(x1, Z_WALK), (x0, Z_WALK)]
    p.prism_xz(BRICK, outline, Y_ARCH, Y_BODY_IN + 0.01)
    spring = min(z for _, z in outline[:-2])
    # pijlers (steunberen onder de weergang) op een tufstenen voet
    for c in piers:
        a, b = max(c - PIER_W / 2, x0), min(c + PIER_W / 2, x1)
        z_top = bottom(c) + 0.01
        p.box(BRICK, a, b, Y_IN, Y_BODY_IN, 0.5, z_top)
        p.hull(TUF, [(x, y, z) for x in (max(a - 0.08, x0), min(b + 0.08, x1)) for y, z in
                     ((Y_IN - 0.12, Z_FOOT), (Y_IN - 0.12, 0.38), (Y_IN, 0.55), (Y_BODY_IN, Z_FOOT), (Y_BODY_IN, 0.55))])
        p.collide_box(a, b, Y_IN, Y_BODY_IN, Z_FOOT, z_top)
    # spuwers: zandstenen goten die het regenwater van de weergang naar buiten afvoeren (boven elke pijler)
    for c in piers:
        if x0 + 0.2 < c < x1 - 0.2:
            p.hull(STONE, [(x, y, z) for x in (c - 0.11, c + 0.11) for y, z in
                           ((Y_BODY_OUT - 0.1, Z_WALK - 0.28), (Y_BODY_OUT - 0.1, Z_WALK - 0.02),
                            (Y_BODY_OUT + 0.42, Z_WALK - 0.2), (Y_BODY_OUT + 0.42, Z_WALK - 0.08))])
    # eindpijler tegen een poort (stevige hoek met tufstenen hoekblokken)
    if end_pier:
        e0, e1 = (x1 - 0.9, x1) if end_pier > 0 else (x0, x0 + 0.9)
        p.box(BRICK, e0, e1, Y_IN - 0.15, Y_BODY_OUT + 0.15, 0.5, Z_MERLON + 0.3)
        p.hull(TUF, [(x, y, z) for x in (e0 - 0.05, e1 + 0.05) for y in (Y_IN - 0.25, 2.0) for z in (Z_FOOT, 0.6)])
        for z in (1.6, 3.2, 4.8):
            p.box(TUF, e0 - 0.02, e1 + 0.02, Y_IN - 0.17, Y_BODY_OUT + 0.17, z, z + 0.32)
        p.hull(STONE, [(x, y, z) for x in (e0 - 0.05, e1 + 0.05) for y in (Y_IN - 0.2, Y_BODY_OUT + 0.2)
                       for z in (Z_MERLON + 0.3, Z_MERLON + 0.42)])
        p.collide_box(e0, e1, Y_IN - 0.15, Y_BODY_OUT + 0.15, Z_FOOT, Z_MERLON + 0.42)
    # collision: voet + lichaam, boogstrook (weergang), borstwering
    p.ucx.append([(x, y, z) for x in (x0, x1) for y, z in TALUD] + [(x, y, z) for x in (x0, x1) for y in (Y_BODY_IN, Y_BODY_OUT)
                                                                    for z in (Z_WALK,)])
    p.collide_box(x0, x1, Y_ARCH, Y_BODY_IN, spring, Z_WALK)
    p.collide_box(x0, x1, Y_PARA_IN, Y_BODY_OUT, Z_WALK, Z_PARAPET + 0.08)


def wall_weather(age, L=None, rng=None):
    ph = [rng.uniform(0, 6.28) for _ in range(4)] if rng else None

    def fn(co, n, mat):
        x, y, z = co
        # R: opspattend vuil/vocht onderaan, natte voet aan de grachtzijde, betreden weergang
        r = 1.0 - smooth(-0.3, 1.3, z)
        if n.y > 0.5 and z < 1.3:
            r = max(r, 0.55)
        if n.z > 0.7 and abs(z - Z_WALK) < 0.05:
            r = max(r, 0.35)
        # G: mos/algen op de tufsteen, de voet, horizontale vlakken boven (dekplaten, weergang) en boogonderkanten
        g = 0.12 * (1.0 - smooth(-0.2, 2.5, z))
        if mat == TUF:
            g += 0.45 * (1.0 - smooth(-0.5, 1.4, z))
        if n.z > 0.6 and z > Z_PARAPET - 0.1:
            g = max(g, 0.5)
        elif n.z > 0.6 and z > 1.0:
            g = max(g, 0.3)
        if n.z < -0.6:
            g = max(g, 0.18)
        if n.y > 0.5 and z > Z_PARAPET:
            g = max(g, 0.15)
        if ph and L:                                                             # v3
            if n.y > 0.5 and 1.2 < z < Z_PARAPET + 0.05:                         # regenstrepen onder de schietgaten
                m = (x + L / 2) % UNIT
                if min(m, UNIT - m) < 0.52:
                    k = clamp(1.0 - (Z_PARAPET - z) / 3.8)
                    g = max(g, 0.42 * k)
                    r = max(r, 0.3 * k)
            if abs(n.y) > 0.5:                                                   # vlekkerig: niet elk stuk muur even oud/vuil
                nz = 0.5 + 0.5 * math.sin(x * 1.1 + ph[0]) * math.sin(z * 0.7 + ph[1])
                g += 0.14 * nz
                r += 0.12 * (0.5 + 0.5 * math.sin(x * 0.6 + z * 0.9 + ph[2]))
        return (clamp(r), clamp(g), 0.0, age)
    return fn


WALL_CUTS_Z = (-0.3, 0.3, 0.9, 1.6, 2.6, 3.8)


def organic(L, rng):
    """v3: vloeiende vervorming van een recht stuk (buik naar buiten/binnen, gezakte borstwering); aan de kopse kanten
    nul (waarde en helling), zodat de stukken naadloos blijven aansluiten. De voet blijft staan."""
    ph = [rng.uniform(0, 6.28) for _ in range(4)]
    amp = rng.uniform(0.03, 0.055)
    sag = rng.uniform(0.02, 0.045)

    def f(co):
        x, y, z = co
        w = math.sin(math.pi * (x + L / 2) / L) ** 2
        k = smooth(0.3, 2.8, z)
        dy = amp * w * k * (0.6 * math.sin(x * 0.9 + z * 0.45 + ph[0]) + 0.4 * math.sin(z * 1.2 + ph[1]))
        dz = sag * w * smooth(Z_WALK - 0.6, Z_PARAPET, z) * math.sin(x * 1.3 + ph[2])
        return Vector((x, y + dy, z + dz))
    return f


def build_wall(name, L, offset, end_pier=0, seed=None):
    coll = new_asset(name, offset)
    p = Part()
    rng = random.Random(seed) if seed is not None else None
    if abs(L - UNIT) < 1e-6:
        piers, period = [0.0], UNIT
    else:
        piers = [-L / 2 + 2.5 + 5.0 * k for k in range(int(L / 5.0))]
        period = 5.0
    wall_body(p, L, piers, period, end_pier, rng)
    ends = [x for x, side in ((-L / 2, -1), (L / 2, 1)) if side != end_pier]
    cuts_x = []
    if rng:
        for k in range(int(round(L / UNIT)) + 1):                                # randen van de schietgaten + kanteelmidden
            g = -L / 2 + k * UNIT
            cuts_x += [x for x in (g - 0.5, g + 0.5, g + UNIT / 2) if -L / 2 + 0.05 < x < L / 2 - 0.05]
    finish(p, coll, wall_weather(AGE_WALL, L, rng), WALL_CUTS_Z + ((4.6, 5.7) if rng else ()), offset=offset,
           open_ends=ends, cuts_x=cuts_x, deform=organic(L, rng) if rng and L > UNIT + 0.1 else None, mid_cut=False)
    return coll


def bend_fn(turn_deg, half=UNIT / 2):
    """Knik (verstek) in x = 0: de +X-helft draait +turn/2, de -X-helft -turn/2 (tegen de klok in positief).
    De afschuiving (verstek) is in x = 0 volledig en loopt lineair af naar 0 op x = +-half, zodat de kopvlakken
    haaks op hun eigen richting staan en naadloos op de rechte stukken aansluiten."""
    a = math.radians(turn_deg) / 2
    ca, sa, ta = math.cos(a), math.sin(a), math.tan(a)

    def f(co):
        x, y, z = co
        w = max(0.0, 1.0 - abs(x) / half)
        if x >= 0:
            dx, dy, nx, ny, sh = ca, sa, -sa, ca, ta * w
        else:
            dx, dy, nx, ny, sh = ca, -sa, sa, ca, -ta * w
        return Vector((x * dx + y * nx + y * sh * dx, x * dy + y * ny + y * sh * dy, z))
    return f


def build_corner(name, turn_deg, offset):
    coll = new_asset(name, offset)
    p = Part()
    wall_body(p, UNIT, [0.0], UNIT)
    # collision: elke doos in twee helften (x < 0 en x > 0), anders is de geknikte vorm niet convex
    split = []
    for pts in p.ucx:
        xs = [q[0] for q in pts]
        if min(xs) < -1e-6 and max(xs) > 1e-6:
            for side in (-1, 1):
                split.append([(min(q[0], 0.0) if side < 0 else max(q[0], 0.0), q[1], q[2]) for q in pts])
        else:
            split.append(pts)
    p.ucx = split
    finish(p, coll, wall_weather(AGE_WALL), WALL_CUTS_Z, deform=bend_fn(turn_deg), offset=offset,
           open_ends=(-UNIT / 2, UNIT / 2))
    return coll


# --- toren -------------------------------------------------------------------------------------------
class Opening:
    def __init__(self, ang_deg, width, z0, z1, parallel=False, cheeks=False):
        self.ang, self.w, self.z0, self.z1, self.parallel, self.cheeks = math.radians(ang_deg), width, z0, z1, parallel, cheeks
        half = width / 2 / T_R_OUT
        segs = []
        for i in range(T_SEGS):
            c = (i + 0.5) * 2 * math.pi / T_SEGS
            d = (c - self.ang + math.pi) % (2 * math.pi) - math.pi
            if abs(d) <= half:
                segs.append(i)
        if not segs:
            i = int(math.floor((self.ang % (2 * math.pi)) / (2 * math.pi) * T_SEGS)) % T_SEGS
            segs = [i]
        self.segs = set(segs)
        if not parallel:                    # vensters/sleuven precies op het midden van hun segmenten
            mid = (min(segs) + max(segs) + 1) / 2 if max(segs) - min(segs) < T_SEGS / 2 else segs[0] + 0.5
            self.ang = mid * 2 * math.pi / T_SEGS
        # randen (hoekpunt-indices) van de opening
        self.edges = {min(segs) % T_SEGS, (max(segs) + 1) % T_SEGS} if max(segs) - min(segs) < T_SEGS / 2 else set()


def annulus(p, z_levels, r_in, r_out, openings, mat_fn):
    """Holle cilinderwand uit cellen (hoeksegment x hoogteband); cellen in een opening blijven leeg.
    r_in/r_out: straal als functie van z. Gedeelde hoekpunten per materiaal; dagkanten waar een buurcel leeg is."""
    n, zl = T_SEGS, z_levels
    nz = len(zl) - 1

    def empty(i, j):
        i %= n
        zc = (zl[j] + zl[j + 1]) / 2
        return any(i in o.segs and o.z0 <= zc <= o.z1 for o in openings)

    caches, bms = {}, {}

    def vert(mat, i, j, k):
        key = (mat, i % n, j, k)
        if key not in caches:
            th = 2 * math.pi * (i % n) / n
            z = zl[j]
            r = r_out(z) if k else r_in(z)
            x, y = r * math.cos(th), r * math.sin(th)
            for o in openings:                     # dagkanten evenwijdig (deur), niet radiaal
                if o.parallel and (i % n) in o.edges and o.z0 - 1e-6 <= z <= o.z1 + 1e-6:
                    ax, ay = math.cos(o.ang), math.sin(o.ang)
                    along = x * ax + y * ay
                    lat = -x * ay + y * ax
                    lat = math.copysign(o.w / 2, lat)
                    x, y = along * ax - lat * ay, along * ay + lat * ax
            if mat not in bms:
                bms[mat] = bmesh.new()
            caches[key] = bms[mat].verts.new((x, y, z))
        return caches[key]

    def face(mat, vs):
        try:
            bms[mat].faces.new(vs)
        except ValueError:
            pass
    for j in range(nz):
        zc = (zl[j] + zl[j + 1]) / 2
        mat = mat_fn(zc)
        for i in range(n):
            if empty(i, j):
                continue
            v = lambda a, b, c: vert(mat, a, b, c)  # noqa: E731
            face(mat, [v(i, j, 1), v(i + 1, j, 1), v(i + 1, j + 1, 1), v(i, j + 1, 1)])       # buiten
            face(mat, [v(i, j + 1, 0), v(i + 1, j + 1, 0), v(i + 1, j, 0), v(i, j, 0)])       # binnen
            if j == 0 or empty(i, j - 1):
                face(mat, [v(i, j, 0), v(i + 1, j, 0), v(i + 1, j, 1), v(i, j, 1)])           # onderkant
            if j == nz - 1 or empty(i, j + 1):
                face(mat, [v(i, j + 1, 1), v(i + 1, j + 1, 1), v(i + 1, j + 1, 0), v(i, j + 1, 0)])
            if empty(i - 1, j):
                face(mat, [v(i, j, 0), v(i, j, 1), v(i, j + 1, 1), v(i, j + 1, 0)])
            if empty(i + 1, j):
                face(mat, [v(i + 1, j + 1, 0), v(i + 1, j + 1, 1), v(i + 1, j, 1), v(i + 1, j, 0)])
    for mat, bm in bms.items():
        bm.normal_update()
        cyl_uv(bm)
        me = bpy.data.meshes.new("tmp")
        bm.to_mesh(me)
        bm.free()
        p.bm(mat).from_mesh(me)
        bpy.data.meshes.remove(me)


def cyl_uv(bm, slant=None):
    """UV op wereldmaat voor ronde vormen: wand U = booglengte, V = z; boven/onder vlak; dagkanten U = straal.
    slant: functie (r, z) -> lengte langs het dakvlak (voor het kegeldak, V)."""
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        c = f.calc_center_median()
        n = f.normal
        thc = math.atan2(c.y, c.x)
        radial = Vector((math.cos(thc), math.sin(thc), 0.0))
        for loop in f.loops:
            co = loop.vert.co
            th = math.atan2(co.y, co.x)
            while th - thc > math.pi:
                th -= 2 * math.pi
            while th - thc < -math.pi:
                th += 2 * math.pi
            r = math.hypot(co.x, co.y)
            if slant is not None:
                loop[uv].uv = (th * max(r, 0.3), slant(r, co.z))
            elif abs(n.z) > 0.7:
                loop[uv].uv = (co.x, co.y)
            elif abs(n.dot(radial)) > 0.6:
                loop[uv].uv = (th * r, co.z)
            else:
                loop[uv].uv = (r, co.z)


def revolve(p, mat, profile, segs=T_SEGS, slant=None):
    """Gesloten profiel [(r, z), ...] rond de Z-as; punten met r = 0 worden één hoekpunt."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r < 1e-6:
            v = bm.verts.new((0, 0, z))
            rings.append([v] * segs)
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z))
                          for i in range(segs)])
    m = len(profile)
    for a in range(m):
        b = (a + 1) % m
        for i in range(segs):
            j = (i + 1) % segs
            vs = [rings[a][i], rings[a][j], rings[b][j], rings[b][i]]
            uniq = []
            for v in vs:
                if v not in uniq:
                    uniq.append(v)
            if len(uniq) >= 3:
                try:
                    bm.faces.new(uniq)
                except ValueError:
                    pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    cyl_uv(bm, slant)
    p.add(mat, bm, uv=False)


def plank_floor(p, z, hole, r=T_R_IN + 0.03):
    """Houten balklaag: planken langs X (0,28 m), twee moerbalken eronder; trapgat 'hole' (x0, x1, y0, y1)."""
    w, gap = 0.28, 0.02
    y = -r + 0.05
    while y < r - 0.05:
        y1 = min(y + w, r - 0.02)
        if y1 - y < 0.08:                  # geen snippertje van een plank tegen de muur
            break
        half = math.sqrt(max(r * r - max(abs(y), abs(y1)) ** 2, 0.0))
        if half > 0.15:
            segs = [(-half, half)]
            if hole and y1 > hole[2] and y < hole[3]:
                segs = [(-half, hole[0]), (hole[1], half)]
            for a, b in segs:
                if b - a > 0.1:
                    p.box(OAK, a, b, y, y1, z - 0.06, z)
        y = y1 + gap
    for yb in (-1.7, -0.25):
        half = math.sqrt(r * r - yb * yb) + 0.25
        p.box(OAK, -half, half, yb - 0.12, yb + 0.12, z - 0.34, z - 0.06)
    if hole:                                            # raveelbalken langs het gat
        x0, x1, y0, y1 = hole
        half = math.sqrt(r * r - y0 * y0)
        p.box(OAK, -half, half, y0 - 0.2, y0, z - 0.3, z - 0.06)
        # leuning rond het gat (tijdelijk, tot er een trap is)
        for (xa, ya), (xb, yb) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            p.beam(OAK, (xa, ya, z + 1.0), (xb, yb, z + 1.0), 0.09, 0.07)
            p.beam(OAK, (xa, ya, z + 0.5), (xb, yb, z + 0.5), 0.06, 0.05)
        for xa, ya in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)):
            p.box(OAK, xa - 0.05, xa + 0.05, ya - 0.05, ya + 0.05, z, z + 1.05)
    # collision: vloer in vier convexe stukken rond het gat
    def disc(cond):
        pts = []
        for i in range(32):
            th = 2 * math.pi * i / 32
            q = (r * math.cos(th), r * math.sin(th))
            if cond(*q):
                pts.append(q)
        return pts
    if hole:
        x0, x1, y0, y1 = hole
        groups = [disc(lambda x, y: y <= y0) + [(math.sqrt(r * r - y0 * y0), y0), (-math.sqrt(r * r - y0 * y0), y0)],
                  disc(lambda x, y: y >= y1) + [(math.sqrt(max(r * r - y1 * y1, 0)), y1), (-math.sqrt(max(r * r - y1 * y1, 0)), y1)],
                  [(-math.sqrt(r * r - y0 * y0), y0), (x0, y0), (x0, y1), (-math.sqrt(max(r * r - y1 * y1, 0)), y1)],
                  [(math.sqrt(r * r - y0 * y0), y0), (x1, y0), (x1, y1), (math.sqrt(max(r * r - y1 * y1, 0)), y1)]]
    else:
        groups = [disc(lambda x, y: True)]
    for g in groups:
        if len(g) >= 3:
            p.ucx.append([(x, y, zz) for x, y in g for zz in (z - 0.34, z)])


def st_nose(a):
    """Hoogte van de lijn door de trapneuzen bij hoek a (graden): RISE op de eerste neus, Z_WALK bij ST_END."""
    return ST_RISE * (1.0 + (ST_START - a) / ST_DA)


def polar(r, a, z):
    t = math.radians(a)
    return (r * math.cos(t), r * math.sin(t), z)


def in_stair_hole(x, y):
    a = math.degrees(math.atan2(y, x))
    return math.hypot(x, y) >= ST_HOLE[2] and ST_HOLE[0] <= a <= ST_HOLE[1] and y <= ST_HOLE_Y


def plank_floor_stair(p, z, r=T_R_IN + 0.03):
    """Balklaag op Z_WALK met het gebogen trapgat van de torentrap: planken langs X die bij het gat ophouden (stap
    2 cm), moerbalken buiten het gat, een gebogen raveelbalk langs de binnenrand en een leuning langs het gat (open
    aan de kant waar je bovenkomt)."""
    w, gap, step = 0.28, 0.02, 0.02
    y = -r + 0.05
    while y < r - 0.05:
        y1 = min(y + w, r - 0.02)
        if y1 - y < 0.08:
            break
        half = math.sqrt(max(r * r - max(abs(y), abs(y1)) ** 2, 0.0))
        if half > 0.15:
            n = int(2 * half / step)
            free = [not any(in_stair_hole(-half + (i + 0.5) * step, yy) for yy in (y, (y + y1) / 2, y1))
                    for i in range(n)]
            i = 0
            while i < n:
                if not free[i]:
                    i += 1
                    continue
                j = i
                while j + 1 < n and free[j + 1]:
                    j += 1
                a, b = -half + i * step, -half + (j + 1) * step
                if b - a > 0.1:
                    p.box(OAK, a, b, y, y1, z - 0.06, z)
                i = j + 1
        y = y1 + gap
    for yb in (-0.25, 1.45):                                          # moerbalken (buiten het gat)
        half = math.sqrt(r * r - yb * yb) + 0.25
        p.box(OAK, -half, half, yb - 0.12, yb + 0.12, z - 0.34, z - 0.06)
    a0, a1, rh = ST_HOLE
    yc = ST_HOLE_Y
    a_cut = math.degrees(math.asin(yc / rh))                         # binnenrand raakt de lijn y = yc (~ -44,6)
    x_wall = math.sqrt(r * r - yc * yc)
    k = 10
    for i in range(k):                                                # gebogen raveelbalk langs de binnenrand
        aa, ab = a0 + (a_cut - a0) * i / k, a0 + (a_cut - a0) * (i + 1) / k
        p.hull(OAK, [polar(rr, a, zz) for a in (aa, ab) for rr in (rh - 0.13, rh) for zz in (z - 0.3, z - 0.06)])
    da = -math.degrees(0.12 / 2.3)                                    # raveelbalk langs de rechte rand bij a0
    p.hull(OAK, [polar(rr, aa, zz) for aa in (a0, a0 + da) for rr in (rh - 0.13, r + 0.2) for zz in (z - 0.3, z - 0.06)])
    x_cut = rh * math.cos(math.radians(a_cut))                        # raveelbalk langs y = yc (oostkant van het gat)
    p.box(OAK, x_cut - 0.1, x_wall + 0.2, yc, yc + 0.13, z - 0.3, z - 0.06)
    # leuning: langs de binnenrand en langs y = yc tot de muur; open bij a0 (daar kom je boven)
    rl = rh - 0.03
    a_rl = math.degrees(math.asin((yc + 0.02) / rl))
    n_seg = 5
    rail = [polar(rl, a0 + (a_rl - a0) * i / n_seg, 0.0) for i in range(n_seg + 1)]
    xr0 = rail[-1][0]
    rail += [((xr0 + x_wall) / 2, yc + 0.02, 0.0), (math.sqrt((T_R_IN - 0.05) ** 2 - yc * yc), yc + 0.02, 0.0)]
    for (xa, ya, _), (xb, yb, _) in zip(rail, rail[1:]):
        p.beam(OAK, (xa, ya, z + 1.0), (xb, yb, z + 1.0), 0.09, 0.07)
        p.beam(OAK, (xa, ya, z + 0.5), (xb, yb, z + 0.5), 0.06, 0.05)
        p.ucx.append([(xx + dx, yy + dy, zz) for xx, yy in ((xa, ya), (xb, yb)) for dx in (-0.05, 0.05)
                      for dy in (-0.05, 0.05) for zz in (z, z + 1.05)])
    for xa, ya, _ in rail:
        p.box(OAK, xa - 0.06, xa + 0.06, ya - 0.06, ya + 0.06, z, z + 1.08)
    # collision: binnenschijf + ringstukken buiten het gat (elk <= 30 graden, convex) + het stukje tussen boog en y = yc
    p.ucx.append([(rh * math.cos(2 * math.pi * i / 32), rh * math.sin(2 * math.pi * i / 32), zz)
                  for i in range(32) for zz in (z - 0.34, z)])
    sweep = 360.0 - (a1 - a0)
    m = math.ceil(sweep / 30.0)
    for i in range(m):
        aa, ab = a1 + sweep * i / m, a1 + sweep * (i + 1) / m
        pts = [polar(rh, a, zz) for a in (aa, ab) for zz in (z - 0.34, z)]
        pts += [polar(r, aa + (ab - aa) * t / 4, zz) for t in range(5) for zz in (z - 0.34, z)]
        p.ucx.append(pts)
    r_a1 = yc / math.sin(math.radians(a1))                            # straal waar de rand a1 de lijn y = yc snijdt
    wedge = [polar(rh, a_cut + (a1 - a_cut) * t / 3, 0.0) for t in range(4)] + [polar(r_a1, a1, 0.0)]
    p.ucx.append([(x, y, zz) for x, y, _ in wedge for zz in (z - 0.34, z)])


def build_tower_stair(name, offset, seed=7):
    """SM_Toren_Trap: treden, bomen, leuning en stijlen van de torentrap (eiken). Zelfde draaipunt als SM_Toren_Rond.
    De UCX per trede is voor de voet-IK (Visibility); setup_hattem_walls.py laat Pawn erdoor en zet SM_Toren_Trap_Helling
    (onzichtbaar, InvisibleWall) eronder, zodat de capsule over een gladde helling glijdt (CLAUDE.md: trappen)."""
    coll = new_asset(name, offset)
    p = Part()
    rng = random.Random(seed)
    nose_da = math.degrees(0.03 / ((ST_R0 + ST_R1) / 2))             # neus steekt 3 cm uit
    for k in range(ST_N - 1):
        a0, a1 = ST_START - k * ST_DA + nose_da, ST_START - (k + 1) * ST_DA
        zt = (k + 1) * ST_RISE + rng.uniform(-0.01, 0.0)
        p.hull(OAK, [polar(rr, a, zz) for a in (a0, a1) for rr in (ST_R0 + 0.06, ST_R1 - 0.06)
                     for zz in (zt - 0.055, zt)])
        p.ucx.append([polar(rr, a, zz) for a in (a0, a1) for rr in (ST_R0, ST_R1) for zz in (zt - 0.06, zt)])
    # bomen (wangen): binnen en tegen de muur, 32 cm hoog onder de neuslijn, per halve trede een stuk
    steps = 2 * ST_N
    for r0, r1 in ((ST_R0 - 0.02, ST_R0 + 0.06), (ST_R1 - 0.06, ST_R1 + 0.02)):
        for i in range(steps):
            aa = ST_START + ST_DA - (ST_N * ST_DA) * i / steps
            ab = ST_START + ST_DA - (ST_N * ST_DA) * (i + 1) / steps
            pts = []
            for a in (aa, ab):
                zn = st_nose(a)
                for rr in (r0, r1):
                    pts += [polar(rr, a, max(zn - 0.32, 0.0)), polar(rr, a, max(zn + 0.03, 0.03))]
            p.hull(OAK, pts)
    # leuning aan de binnenkant: staanders om de 3 treden, handregel 0,92 boven de neuslijn
    rr = ST_R0 + 0.02
    a_rail0 = ST_START - 2 * ST_DA
    n_r = 2 * (ST_N - 3)
    prev = None
    for i in range(n_r + 1):
        a = a_rail0 + (ST_END - a_rail0) * i / n_r
        cur = polar(rr, a, st_nose(a) + 0.92)
        if prev:
            p.beam(OAK, prev, cur, 0.07, 0.06)
        prev = cur
    for k in range(2, ST_N, 3):
        a = max(ST_START - k * ST_DA - ST_DA / 2, ST_END)
        x, y, _ = polar(rr, a, 0.0)
        p.box(OAK, x - 0.04, x + 0.04, y - 0.04, y + 0.04, st_nose(a) - 0.3, st_nose(a) + 0.95)
    # stijlen onder de binnenboom
    for a in ST_POSTS:
        x, y, _ = polar(ST_R0 + 0.02, a, 0.0)
        p.box(OAK, x - 0.07, x + 0.07, y - 0.07, y + 0.07, 0.0, st_nose(a) - 0.3)
    finish(p, coll, lambda co, n, mat: (0.3, 0.12 if co[2] < 1.0 else 0.04, 0.0, AGE_TOWER), offset=offset)
    return coll


def build_tower_stair_ramp(name, offset):
    """SM_Toren_Trap_Helling: onzichtbare helling door de neuzen, een wand langs de binnenrand (niet van de trap
    vallen) en de stijlen. Alleen collision; de render-mesh is een klein blokje (de pipeline wil een mesh)."""
    coll = new_asset(name, offset)
    p = Part()
    a_ground = ST_START + ST_DA
    m = ST_N
    for i in range(m):
        aa = a_ground - (a_ground - ST_END) * i / m
        ab = a_ground - (a_ground - ST_END) * (i + 1) / m
        p.ucx.append([polar(rr, a, zz) for a in (aa, ab) for rr in (ST_R0, ST_R1)
                      for zz in (st_nose(a) - 0.35, st_nose(a))])
    for k in range(3, ST_N - 1, 2):                                   # wand langs de binnenrand
        aa, ab = ST_START - k * ST_DA, max(ST_START - (k + 2) * ST_DA, ST_END)
        p.ucx.append([polar(rr, a, zz) for a in (aa, ab) for rr in (ST_R0 - 0.06, ST_R0)
                      for zz in (st_nose(a) - 0.3, st_nose(a) + 1.0)])
    for a in ST_POSTS:
        x, y, _ = polar(ST_R0 + 0.02, a, 0.0)
        p.collide_box(x - 0.08, x + 0.08, y - 0.08, y + 0.08, 0.0, st_nose(a) - 0.3)
    x, y, _ = polar((ST_R0 + ST_R1) / 2, ST_START, 0.0)
    p.box(OAK, x - 0.05, x + 0.05, y - 0.05, y + 0.05, 0.0, 0.02)
    finish(p, coll, lambda co, n, mat: (0.0, 0.0, 0.0, 0.5), offset=offset)
    return coll


def tower_weather(co, n, mat, ops=(), ph=None):
    x, y, z = co
    r = 1.0 - smooth(-0.3, 1.4, z)
    if mat == OAK:
        r = 0.25
    g = 0.1 * (1.0 - smooth(0.0, 3.0, z))
    if mat == TUF:
        g += 0.45 * (1.0 - smooth(-0.5, 1.2, z))
    if mat == SLATE:
        foot = 1.0 - smooth(T_TOP, T_TOP + 3.5, z)
        g = 0.12 + 0.35 * foot * (0.5 + 0.5 * clamp(y / 4.0 + 0.5))
    elif n.z > 0.6 and z > 1.0 and mat != OAK:
        g = max(g, 0.35)
    if mat in (BRICK, TUF) and math.hypot(x, y) > T_R_OUT - 0.05 and y > 0:
        g = max(g, 0.12 * (1.0 - smooth(T_TOP - 2.0, T_TOP, z)))
    rad = math.hypot(x, y)
    if ph and mat in (BRICK, TUF) and rad > T_R_OUT - 0.05 and abs(n.z) < 0.5:           # v3
        th = math.atan2(y, x)
        for o in ops:                                                             # regenstrepen onder sleuven/vensters
            if o.parallel or not (o.z0 - 2.2 < z <= o.z0 + 0.01):
                continue
            d = abs((th - o.ang + math.pi) % (2 * math.pi) - math.pi)
            if d < o.w / 2 / T_R_OUT + 0.09:
                k = clamp(1.0 - (o.z0 - z) / 2.2)
                g = max(g, 0.45 * k)
                r = max(r, 0.3 * k)
        g += 0.14 * (0.5 + 0.5 * math.sin(th * 3 + ph[0]) * math.sin(z * 0.6 + ph[1]))    # vlekkerig
        g += 0.2 * clamp(math.sin(th + ph[2])) * (1.0 - smooth(1.0, 7.0, z))               # natte kant
        r += 0.1 * (0.5 + 0.5 * math.sin(th * 2 + z * 0.8 + ph[3]))
    return (clamp(r), clamp(g), 0.0, AGE_TOWER)


def tower_deform(rng, apex_h):
    """v3: de toren is niet zuiver rond (2-3 cm), het dak staat iets uit het lood en de dakvoet golft licht."""
    ph = [rng.uniform(0, 6.28) for _ in range(4)]
    amp = rng.uniform(0.025, 0.04)
    la, lr = rng.uniform(0, 6.28), rng.uniform(0.08, 0.2)
    lean = (lr * math.cos(la), lr * math.sin(la))

    def f(co):
        x, y, z = co
        rad = math.hypot(x, y)
        th = math.atan2(y, x)
        if z > T_TOP - 0.3:
            t = clamp((z - T_TOP) / apex_h, 0.0, 1.3)
            dz = 0.035 * math.sin(3 * th + ph[2]) * (1.0 - clamp(t * 3)) * clamp((rad - 3.4) / 0.8)
            return Vector((x + lean[0] * t * t, y + lean[1] * t * t, z + dz))
        if rad < 1.0:
            return Vector(co)
        dr = amp * smooth(0.3, 3.0, z) * clamp((rad - 1.0) / 1.9) * \
            (0.6 * math.sin(2 * th + ph[0] + z * 0.25) + 0.4 * math.sin(3 * th + ph[1] - z * 0.15))
        return Vector((x + dr * x / rad, y + dr * y / rad, z))
    return f


def build_tower(name, offset, seed=1, apex_h=8.0):
    coll = new_asset(name, offset)
    p = Part()
    rng = random.Random(seed)
    # openingen; hoek tegen de klok in vanaf +X (langs de muur), +Y = veldzijde, -Y = stad
    walk_y = (Y_ARCH + Y_PARA_IN) / 2 - T_OFFSET          # midden weergang t.o.v. het torenmidden
    a_walk = math.degrees(math.asin(walk_y / T_R_OUT))
    ops = [Opening(-90, 1.1, 0.0, 2.3, parallel=True),                                  # deur aan de stadskant
           Opening(a_walk, 1.3, Z_WALK, Z_WALK + 2.1, parallel=True),                   # weergang (oost/rechts)
           Opening(180 - a_walk, 1.3, Z_WALK, Z_WALK + 2.1, parallel=True),             # weergang (west/links)
           Opening(-55, 0.6, 9.3, 10.4), Opening(-125, 0.6, 9.3, 10.4)]                 # vensters stadszijde
    for ang in (45, 90, 135):                                                           # schietsleuven veldzijde
        ops.append(Opening(ang, 0.4, 1.8, 3.0, cheeks=True))
        ops.append(Opening(ang, 0.4, 9.3, 10.4, cheeks=True))
    for ang in (65, 115):
        ops.append(Opening(ang, 0.4, 6.0, 7.2, cheeks=True))
    zl = sorted({Z_FOOT, 0.0, 0.4, 1.0, 2.0, 3.5, T_TOP, *T_FLOORS, *[o.z0 for o in ops], *[o.z1 for o in ops],
                 *[round(o.z0 - dz, 2) for o in ops if o.cheeks for dz in (0.7, 1.5)], 4.4, 7.9})

    def r_out(z):
        return T_R_FOOT + (T_R_OUT - T_R_FOOT) * clamp((z - Z_FOOT) / (1.0 - Z_FOOT)) if z < 1.0 else T_R_OUT
    annulus(p, zl, lambda z: T_R_IN, r_out, ops, lambda zc: TUF if zc < 1.0 else BRICK)
    for _ in range(26):                                                           # v3: ruwe tufblokken in de voet
        th, zc = rng.uniform(0, 2 * math.pi), rng.uniform(-0.9, 0.85)
        wa, h, d = rng.uniform(0.045, 0.09), rng.uniform(0.2, 0.34), rng.uniform(0.03, 0.07)
        pts = []
        for sa in (-1, 1):
            for sz in (-1, 1):
                z = zc + sz * h / 2
                for rr, a in ((r_out(z) - 0.06, th + sa * wa), (r_out(z) + d * rng.uniform(0.7, 1.0), th + sa * wa * 0.9)):
                    pts.append((rr * math.cos(a), rr * math.sin(a), z))
        p.hull(TUF, pts)
    # schietsleuven: wangen aan de buitenkant laten een sleuf van 12 cm over
    for o in ops:
        if not o.cheeks:
            continue
        ax, ay = math.cos(o.ang), math.sin(o.ang)
        for s in (-1, 1):
            pts = []
            for along in (T_R_OUT - 0.45, T_R_OUT - 0.02):
                for lat in (s * 0.06, s * 0.32):
                    for z in (o.z0 - 0.02, o.z1 + 0.02):
                        pts.append((along * ax - lat * ay, along * ay + lat * ax, z))
            p.hull(BRICK, pts)
    # zandstenen latei + dorpel bij de deur, dorpels onder de weergangdeuren
    for o in ops[:3]:
        ax, ay = math.cos(o.ang), math.sin(o.ang)
        for z0, z1, d0, d1 in ((o.z1, o.z1 + 0.28, T_R_OUT - 0.25, T_R_OUT + 0.03), (o.z0 - 0.02, o.z0 + 0.06, T_R_IN - 0.05, T_R_OUT + 0.08)):
            pts = [(al * ax - la * ay, al * ay + la * ax, z) for al in (d0, d1) for la in (-o.w / 2 - 0.15, o.w / 2 + 0.15) for z in (z0, z1)]
            p.hull(STONE, pts)
    # deur: eiken plankdeur, open tegen de binnenwand gedraaid
    ax, ay = 0.0, -1.0
    p.hull(OAK, [(x, y, z) for x, y in ((0.55, -T_R_IN + 0.02), (0.6, -T_R_IN + 0.02), (0.55, -T_R_IN + 1.05), (0.6, -T_R_IN + 1.05))
                 for z in (0.02, 2.2)])
    # vloeren
    p.hull(BRICK, [(T_R_IN * math.cos(t), T_R_IN * math.sin(t), z) for t in [2 * math.pi * i / 24 for i in range(24)]
                   for z in (-0.3, 0.0)])                                                # klinkervloer
    for z in T_FLOORS:
        if z == Z_WALK:
            plank_floor_stair(p, z)                    # 2026-11-21: gebogen trapgat voor de torentrap
        else:
            plank_floor(p, z, HOLE)
    p.ucx.append([(T_R_IN * math.cos(2 * math.pi * k / 16), T_R_IN * math.sin(2 * math.pi * k / 16), z)
                  for k in range(16) for z in (-0.4, 0.0)])                             # begane grond
    # consolefries + band onder de dakvoet
    annulus(p, [T_TOP - 0.25, T_TOP], lambda z: T_R_OUT - 0.05, lambda z: T_R_OUT + 0.25, [], lambda zc: BRICK)
    for k in range(24):
        th = 2 * math.pi * (k + 0.5) / 24
        ax, ay = math.cos(th), math.sin(th)
        pts = []
        for al, z in ((T_R_OUT - 0.05, T_TOP - 0.75), (T_R_OUT - 0.05, T_TOP - 0.25), (T_R_OUT + 0.06, T_TOP - 0.6),
                      (T_R_OUT + 0.22, T_TOP - 0.25)):
            for la in (-0.13, 0.13):
                pts.append((al * ax - la * ay, al * ay + la * ax, z))
        p.hull(BRICK, pts)
    # kegeldak van leien met klokvormige voet, binnenkant zichtbaar vanaf de zolder
    apex = T_TOP + apex_h
    slope = (apex - (T_TOP + 0.42)) / 4.2                  # rechte kegel boven de klokvormige voet
    outer = [(4.72, T_TOP - 0.2), (4.48, T_TOP + 0.05), (4.2, T_TOP + 0.42)] + \
            [(r, T_TOP + 0.42 + (4.2 - r) * slope) for r in (3.6, 3.0, 2.3, 1.5, 0.8, 0.2)] + [(0.0, apex)]
    # profiel: apex -> ... -> voet buiten -> onderkant overstek -> binnen omhoog -> binnenapex
    prof = [(0.0, apex)] + list(reversed(outer[:-1])) + [(4.64, T_TOP - 0.28), (3.85, T_TOP - 0.28), (3.85, T_TOP + 0.2),
                                                         (0.0, apex - 0.45)]
    revolve(p, SLATE, prof, slant=lambda r, z: (apex - z) * 1.1)
    # lood/ijzer: makelaar met bol en windvaan
    p.box(IRON, -0.04, 0.04, -0.04, 0.04, apex - 0.4, apex + 1.4)
    bmb = bmesh.new()
    bmesh.ops.create_uvsphere(bmb, u_segments=12, v_segments=8, radius=0.13)
    bmesh.ops.translate(bmb, verts=bmb.verts, vec=Vector((0, 0, apex + 0.35)))
    p.add(IRON, bmb)
    p.hull(IRON, [(x, 0.0 + dy, z) for x in (0.06, 0.62) for dy in (-0.01, 0.01) for z in (apex + 0.9, apex + 1.25)])

    # collision: wand in segmentgroepen tussen de openingen, vloeren (in plank_floor), dak
    blocked = []
    for i in range(T_SEGS):
        free = [(Z_FOOT, T_TOP)]
        for o in ops:
            if i in o.segs and not o.cheeks:
                nf = []
                for a, b in free:
                    if o.z1 <= a or o.z0 >= b:
                        nf.append((a, b))
                        continue
                    if o.z0 > a:
                        nf.append((a, o.z0))
                    if o.z1 < b:
                        nf.append((o.z1, b))
                free = nf
        blocked.append(tuple(free))
    i = 0
    while i < T_SEGS:
        j = i
        while j + 1 < T_SEGS and blocked[j + 1] == blocked[i] and j + 1 - i < 4:
            j += 1
        for a, b in blocked[i]:
            pts = []
            for k in (i, j + 1):
                th = 2 * math.pi * k / T_SEGS
                for rr, z in ((T_R_IN, a), (T_R_IN, b), (r_out(a), a), (T_R_OUT, b)):
                    pts.append((rr * math.cos(th), rr * math.sin(th), z))
            thm = 2 * math.pi * (i + j + 1) / 2 / T_SEGS
            pts += [(T_R_OUT * math.cos(thm), T_R_OUT * math.sin(thm), z) for z in (a, b)]
            p.ucx.append(pts)
        i = j + 1
    p.ucx.append([(r * math.cos(2 * math.pi * k / 16), r * math.sin(2 * math.pi * k / 16), z) for k in range(16)
                  for r, z in ((4.72, T_TOP - 0.28), (4.2, T_TOP + 0.42))] + [(0, 0, apex)])
    wph = [rng.uniform(0, 6.28) for _ in range(4)]
    finish(p, coll, lambda co, n, mat: tower_weather(co, n, mat, ops, wph), (-0.3, 0.3, 1.0, 2.5), offset=offset,
           deform=tower_deform(rng, apex_h), mid_cut=False)
    # sockets voor later (betreedbaar maken)
    for nm, loc in (("SOCKET_Deur", (0.0, -T_R_OUT - 0.5, 0.0)),
                    ("SOCKET_Trap_1", polar((ST_R0 + ST_R1) / 2, ST_START + ST_DA, 0.0)),
                    ("SOCKET_Trap_2", polar((ST_R0 + ST_R1) / 2, ST_END - 4.0, Z_WALK)),
                    ("SOCKET_Trap_3", (0.0, (HOLE[2] + HOLE[3]) / 2, 8.6))):
        e = bpy.data.objects.new(nm, None)
        e.location = Vector(loc) + offset
        e.empty_display_size = 0.3
        coll.objects.link(e)
    return coll


# --- alles -------------------------------------------------------------------------------------------
def build(out=OUT, only=None):
    reset_scene()
    for name, rgb in MAT_RGB.items():
        MATS[name] = material(name, rgb)
    corners = []
    if WALLS_JSON.exists():
        corners = json.loads(WALLS_JSON.read_text(encoding="utf-8")).get("corner_assets", [])
    else:
        print(f"[EW] let op: {WALLS_JSON} ontbreekt; draai eerst Tools/Terrain/build_hattem_walls.py (nu geen hoekstukken)")
    jobs = [("SM_Muur_Recht_10", lambda o: build_wall("SM_Muur_Recht_10", 10.0, o, seed=11)),
            ("SM_Muur_Recht_5", lambda o: build_wall("SM_Muur_Recht_5", 5.0, o, seed=21)),
            ("SM_Muur_Recht_2", lambda o: build_wall("SM_Muur_Recht_2", 2.5, o, seed=31)),
            ("SM_Muur_Eind_L", lambda o: build_wall("SM_Muur_Eind_L", 2.5, o, end_pier=-1, seed=41)),
            ("SM_Muur_Eind_R", lambda o: build_wall("SM_Muur_Eind_R", 2.5, o, end_pier=1, seed=51)),
            ("SM_Toren_Rond", lambda o: build_tower("SM_Toren_Rond", o, seed=1, apex_h=8.0))]
    variants = [("SM_Muur_Recht_10_B", lambda o: build_wall("SM_Muur_Recht_10_B", 10.0, o, seed=12)),   # v3 (achteraan:
                ("SM_Muur_Recht_10_C", lambda o: build_wall("SM_Muur_Recht_10_C", 10.0, o, seed=13)),   # plek van de
                ("SM_Muur_Recht_5_B", lambda o: build_wall("SM_Muur_Recht_5_B", 5.0, o, seed=22)),      # oude blijft)
                ("SM_Toren_Rond_B", lambda o: build_tower("SM_Toren_Rond_B", o, seed=2, apex_h=6.4)),
                ("SM_Toren_Rond_C", lambda o: build_tower("SM_Toren_Rond_C", o, seed=3, apex_h=9.6)),
                ("SM_Toren_Trap", lambda o: build_tower_stair("SM_Toren_Trap", o)),                    # 2026-11-21
                ("SM_Toren_Trap_Helling", lambda o: build_tower_stair_ramp("SM_Toren_Trap_Helling", o))]
    for c in corners:
        deg = int(c[-2:]) * (1 if c[-3] == "L" else -1)
        jobs.append((c, lambda o, c=c, deg=deg: build_corner(c, deg, o)))
    jobs += variants
    stats = []
    for k, (name, fn) in enumerate(jobs):
        if only and name not in only:
            continue
        coll = fn(Vector((k * 16.0, 0.0, 0.0)))
        dg = bpy.context.evaluated_depsgraph_get()
        tris = 0
        for ob in coll.objects:
            if ob.type == "MESH" and not ob.name.startswith("UCX_"):
                me = ob.evaluated_get(dg).to_mesh()
                tris += sum(len(pp.vertices) - 2 for pp in me.polygons)
                ob.evaluated_get(dg).to_mesh_clear()
        n_ucx = sum(1 for ob in coll.objects if ob.name.startswith("UCX_"))
        stats.append(f"{name}: {tris} driehoeken, {n_ucx} UCX")
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print("[EW] " + "\n[EW] ".join(stats))
    print(f"[EW] muren + torens -> {out}")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build(Path(argv[argv.index("--out") + 1]) if "--out" in argv else OUT,
          set(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else None)
