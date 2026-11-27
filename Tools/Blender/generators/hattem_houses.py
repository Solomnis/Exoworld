"""Genereert Art/Blender/Era1500/Architecture/Hattem_Huizen.blend: één model per huis van de binnenstad van Hattem
(1535), op de maat van het perceel uit Art/Terrain/Hattem_1535/blockout.json (BAG + Tools/Terrain/build_hattem_blockout.py).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/hattem_houses.py [-- --max N] [--only 005824,006379]
          [--out pad.blend]   (--only/--out voor proefjes; zonder --out wordt het echte bestand overschreven)
          [--kit all | id,id | -]   (bouwset op deze huizen; standaard KIT_HOUSES; '-' = geen)

v2 (2026-11-07, roadmap fase 2 "Alle huizen herzien" + vorm-kant van "Gebouwen realistischer (v2)"):
- Per perceel een eigen plan (seed uit de BAG-id): aantal bouwlagen (1-3, pakhuis 3), hoogte begane grond en verdiepingen,
  dakhelling (riet 52-60 graden, pannen 46-55), gevelfamilie:
    * vakwerk met lemen vakken, vakwerk met bakstenen vakken, bakstenen onderpui met vakwerk erboven
      (BAG 'hout'; geen horizontale planken als hoofdtype meer: in Hattem baksteen en vakwerk), met uitkragende
      verdiepingen op korbelen, balkkoppen, vakwerk-topgevel (makelaar, hanenbalk, sporen) en dakoverstek met windveren;
    * bakstenen trapgevel, trapgevel met lisenen (spaarvelden) of puntgevel met natuurstenen vlechting (BAG 'trapgevel'),
      met muurankers, ontlastingsbogen, soms zandstenen speklagen en een pinakel.
- Raamtypes: kruiskozijn, kloosterkozijn, tweelicht, enkel licht; dikke eiken kozijnen (12 cm) met het glas-in-lood
  ~10 cm terug, zandstenen onderdorpels in baksteen, luiken voor de onderlichten (open tegen de gevel of dicht).
- Deurtypes: plankendeur, deur met bovenlicht, onderdeur (boven/onder), staldeur (pakhuis); natuurstenen dorpel,
  smeedijzeren hengsels met spijkerkoppen en ring; soms een stoep van 1-2 treden, kelderluik en kelderraam met tralies.
- Luifels, af en toe een uithangbord, houten bakgoten met spuwer (pannen), schoorstenen op de nok of tegen de zijmuur,
  dakschild (wolfseind) achter bij riet, achterhuis met lager dak, dakkapellen, pakhuis met hijsbalk en laadluiken.
- Vrije zij-/achtergevels (geen buurpand volgens de blockout) krijgen vensters en deuren; tegen een buur blijft de muur dicht.
- Vorm: Bevel (2 segmenten, alleen randen > 30 graden) + Weighted Normal als modifier (niet toegepast; de export past ze
  toe), licht doorgezakte en scheve nok, gevel 'op vlucht' (helt een paar cm naar voren), ongelijke dakvoet; subtiel (cm's).
- Verwering (afspraak met het materiaal M_EW_Surface): kleurattribuut 'Verwering' per hoekpunt (FLOAT_COLOR, lineair):
    R = vuil/vocht/opspattend water (1 op de grond, 0 op 0,6-1,0 m) + regenstrepen onder vensterbanken,
    G = mos/algen (onderste lagen aan de noordkant, dakvoet en noordelijk dakvlak),
    B = roet (boven schoorstenen, rond de haard van smidse/herberg),
    A = ouderdom per huis (0,2-0,9, vast per huis).
  Om de gradiënten te dragen worden muren en daken op vaste hoogtes/afstanden en langs de vensters doorgesneden.
  Waarden zijn de bedoelde 0..1; de export (ew_pipeline.py) schrijft vertexkleur als sRGB (standaard) en M_EW_Surface
  rekent dat terug met VerweringGamma = 2,2. Alle vier kanalen >= 0,985 betekent 'geen verwering' (A blijft <= 0,9).

v3 (2026-11-11, roadmap "Alle modellen v3", eerste ronde; lookdev: Tools/Blender/lookdev_houses.py):
- Balken, stijlen en regels zijn gehakte eiken balken (Part.timber): licht krom, taps, getordeerd, wisselende dikte, met de
  nerf in de lengte (materiaal MI_Eikenbalk, texture uit Tools/Textures/gen_trim_1535.py); toognagels bij de verbindingen.
- Lemen vakken zijn meestal witgekalkt (MI_Kalk). Het hele huis golft een paar cm (één vervormingsveld voor alle delen),
  het rietdek heeft zachte bulten.

Lokaal: X = lengte (straat bij +X), Y = breedte, Z = omhoog, draaipunt = midden op maaiveld. UV's op wereldmaat
(1 UV = 1 m); daken: U langs de nok, V langs de helling. Materiaalslots = Unreal-instanties uit setup_building_materials.py:
MI_Baksteen_Klein/_Groot, MI_Eiken, MI_Riet, MI_Pannen, MI_GlasInLood, MI_Leem, MI_Zandsteen, MI_IJzer.
"""
import json
import math
import random
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scale_refs import reset_scene, material, box_uv  # noqa: E402
import kit_houses_1535 as kit  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "Art/Terrain/Hattem_1535/blockout.json"
OUT = ROOT / "Art/Blender/Era1500/Architecture/Hattem_Huizen.blend"
PLAN_OUT = ROOT / "Art/Terrain/Hattem_1535/huizen_v2.json"   # bijgesneden voetprints, weggelaten panden, tuinen
DECO_JSON = ROOT / "Art/Terrain/Hattem_1535/huizen_deco.json"  # set dressing per huis (Tools/Unreal/setup_hattem_deco.py)
KIT_JSON = ROOT / "Art/Terrain/Hattem_1535/huizen_kit.json"   # bouwset: per huis de plekken van kozijnen/luiken/deuren
# Huizen met de bouwset (proef 2026-11-18, vakwerk met leem; zie docs/DECISIONS.md). '--kit all' of '--kit id,id' overschrijft.
# Huizen van binnen (roadmap "Huizen toewijzen en inrichten" stap 2, 2026-11-25; docs/research/HUIS_INTERIEUR_1535.md):
# begane grond begaanbaar (vloer, plafond, voordeur open, collision in stukken). Prototype: weduwe (arm), marktvrouw
# (middel), koopman (rijk). --interieur id6,id6 of --interieur all.
INTERIOR_HOUSES = {"009590", "006260", "006209"}
# alle bewoonde huizen (Tools/Terrain/build_hattem_bewoners.py -> bewoners.json), 2026-11-25
_BEW = ROOT / "Art/Terrain/Hattem_1535/bewoners.json"
if _BEW.exists():
    INTERIOR_HOUSES |= {hid[-6:] for hid in json.loads(_BEW.read_text(encoding="utf-8")).get("huizen", {})}
# bewoond in het spel (een NPC woont er): brandende schouw; de rest (2026-11-26: alle huizen van binnen) een koude
OCCUPIED = set(INTERIOR_HOUSES)
INTERIOR_HOUSES.add("all")
KIT_HOUSES = {"all"}                          # proef was 005835, 005886, 005829, 005939
KIT_LOG = bool(__import__("os").environ.get("EW_KIT_LOG"))   # gevraagde maten loggen (voor de catalogus in kit_houses_1535)
NWB = ROOT / "Art/Terrain/Hattem_raw/nwb.json"                # straat-hartlijnen (Tools/Terrain/build_hattem_landmask.py)
# Tuinen niet op straat (2026-11-13: de moestuin van 006290 stond midden in de straat voor de Dijkpoort en hield de
# speler en de poortwachter tegen): afstand tot de hartlijn van een straat binnen de muur, en vrij voor elke poort.
GARDEN_STREET_CLEAR = 2.8
GARDEN_GATE_CLEAR = 14.0

T_WALL = 0.33            # anderhalfsteens muur
GARDEN_CLEAR = 0.1       # m: tuin (vlechtheg/bedden) niet over andere panden (rijhuizen: zijburen op 0,15 m)
GARDEN_DOOR_CLEAR = 3.0  # m: en zo ver voor hun voordeur/zijdeur vrij
PLINTH = -1.0            # muren lopen door tot onder het maaiveld (hellingen)
OAK, REED, TILE, GLASS, LOAM, STONE = "MI_Eiken", "MI_Riet", "MI_Pannen", "MI_GlasInLood", "MI_Leem", "MI_Zandsteen"
STONE_TRIM = "MI_ZandsteenTrim"  # 4c (2026-11-19): stenen balken (dorpels, lijsten, plinten) op de trim sheet
#                                (Tools/Textures/gen_trim_steen.py; stroken en voegen uit sources.json, rol ZandsteenTrim)
TRIM_MAX = 0.75          # m: een stenen blok met een middelste maat hierboven (trede, plaat) blijft MI_Zandsteen
WATTLE = "MI_Vlechtwerk"  # vlechtheg (materiaal uit setup_hattem_market.py)
WALL_CLEAR = 1.15         # vrije afstand tot de hartlijn van de stadsmuur (halve dikte 0,75 m + speling voor muren v2)
BEAM = "MI_Eikenbalk"    # v3: balken/stijlen/regels, nerf in de lengte (Tools/Textures/gen_trim_1535.py)
KALK = "MI_Kalk"         # v3: witgekalkt leem in de vakken (gen_trim_1535.py)
HERSTEL_H = 0.42         # decals v2: de herstelvlek beslaat de bovenste 42 % van zijn cel (texture make_decals.py)
REC = 0.17               # m: zo ver ligt een kozijn terug in een bakstenen muur (v3)
BEAM_STRIP = 0.25        # m: breedte van één naadvrije plankstrook in de balktextuur (tegel 2 m, 8 stroken)
IRON = "MI_IJzer"        # smeedijzer (hengsels, ankers, armen, tralies, aambeeld); materiaal uit setup_building_materials.py
BRICKS = ("MI_Baksteen_Klein", "MI_Baksteen_Groot")
ROOF_MATS = {REED, TILE}
WALL_MATS = {*BRICKS, STONE, STONE_TRIM, LOAM, KALK}
VC_NAME = "Verwering"
# afschuining per klasse (m); 2 segmenten, alleen randen > 30 graden. 'riet' rondt de rietbundels aan de randen af.
BEVEL = {"geen": 0.0, "klein": 0.006, "mid": 0.012, "groot": 0.02, "riet": 0.07, "balk": 0.016}
BEVEL_SEGS = {"klein": 1}  # kleine latjes/planken: 1 segment (driehoeksbudget); de rest 2
DEFAULT_BEV = {"MI_Baksteen_Klein": "groot", "MI_Baksteen_Groot": "groot", OAK: "mid", STONE: "mid", STONE_TRIM: "mid",
               LOAM: "klein",
               BEAM: "balk", KALK: "klein",
               REED: "riet", TILE: "klein", GLASS: "geen", IRON: "geen", WATTLE: "geen"}
MATS = {}


def _load_trim():
    try:
        src = json.loads((ROOT / "Art/Textures/Shared/Bouw/sources.json").read_text(encoding="utf-8"))["ZandsteenTrim"]
        return [tuple(x) for x in src["strips"]]
    except (OSError, KeyError, ValueError):
        print("[EW] geen ZandsteenTrim in sources.json (Tools/Textures/gen_trim_steen.py): stenen balken zonder trim sheet")
        return None


TRIM = _load_trim()


def trim_uv(bm, lo, ext):
    """4c: UV van een stenen balk op de trim sheet. Per vlak: U langs de langste as van de balk (of de langste as in het
    vlak) in meters, met een vaste verschuiving uit de plek (geen rng); V dwars over het hele vlak in de strook die het best
    bij de breedte past (de afgesleten ribbe van de strook valt zo op de echte rand)."""
    uvl = bm.loops.layers.uv.verify()
    long_ax = max(range(3), key=lambda k: ext[k])
    u_off = ((lo[0] * 7.31 + lo[1] * 3.17 + lo[2] * 5.03) % 1.0) * 2.0
    bm.normal_update()
    for f in bm.faces:
        ax = max(range(3), key=lambda k: abs(f.normal[k]))
        inplane = [k for k in range(3) if k != ax]
        ua = long_ax if long_ax in inplane else max(inplane, key=lambda k: ext[k])
        va = inplane[0] if inplane[1] == ua else inplane[1]
        wv = max(ext[va], 1e-4)
        v0, w = min(TRIM, key=lambda s: abs(math.log(wv / s[1])))
        for loop in f.loops:
            co = loop.vert.co
            loop[uvl].uv = (co[ua] - lo[ua] + u_off, v0 + (co[va] - lo[va]) / wv * w)


def clamp(v, a=0.0, b=1.0):
    return a if v < a else b if v > b else v


def smooth(a, b, x):
    t = clamp((x - a) / (b - a)) if b != a else (1.0 if x >= b else 0.0)
    return t * t * (3 - 2 * t)


def uvbox(bm):
    bm.normal_update()
    box_uv(bm)


# --- bouwstenen ------------------------------------------------------------------------------------
class Part:
    """Verzamelt geometrie per (materiaal, afschuiningsklasse); aan het eind één object per sleutel.
    `frame` (Matrix of None) plaatst alles wat erna komt in een gevelvlak: lokaal x = naar buiten, y = langs de gevel."""
    def __init__(self, seed=0):
        self.bms = {}
        self.frame = None
        self.rng = random.Random(seed * 2654435761 % (2 ** 31) + 17)   # eigen reeks voor de vorm van balken (v3)

    def bm(self, mat, bev=None):
        key = (mat, bev or DEFAULT_BEV.get(mat, "geen"))
        if key not in self.bms:
            self.bms[key] = bmesh.new()
        return self.bms[key]

    def _merge(self, mat, src, bev=None, uv=True):
        if self.frame is not None:
            bmesh.ops.transform(src, matrix=self.frame, verts=src.verts)
            if uv:
                uvbox(src)
        me = bpy.data.meshes.new("tmp")
        src.to_mesh(me)
        src.free()
        self.bm(mat, bev).from_mesh(me)
        bpy.data.meshes.remove(me)

    def box(self, mat, x0, x1, y0, y1, z0, z1, bev=None):
        if x1 < x0:
            x0, x1 = x1, x0
        if y1 < y0:
            y0, y1 = y1, y0
        if x1 - x0 < 1e-3 or y1 - y0 < 1e-3 or z1 - z0 < 1e-3:
            return
        if mat == OAK:                                           # v3: een lange eiken balk wordt een gehakte balk
            (s0, _), (s1, _), (ln, ax) = sorted(((x1 - x0, 0), (y1 - y0, 1), (z1 - z0, 2)))
            if ln >= 0.7 and s0 >= 0.07 and s1 <= 0.42 and ln > 2.2 * s1:
                c = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
                a, b = list(c), list(c)
                a[ax], b[ax] = (x0, y0, z0)[ax], (x1, y1, z1)[ax]
                if ax == 2:                                      # staand: w langs y, d langs x
                    self.timber(a, b, y1 - y0, x1 - x0, up=(1, 0, 0), bev=bev)
                elif ax == 0:                                    # langs x: w langs y, d langs z
                    self.timber(a, b, y1 - y0, z1 - z0, bev=bev)
                else:                                            # langs y: w langs x, d langs z
                    self.timber(a, b, x1 - x0, z1 - z0, bev=bev)
                return
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @
                            Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
        if mat == STONE and TRIM and sorted((x1 - x0, y1 - y0, z1 - z0))[1] <= TRIM_MAX:
            trim_uv(bm, (x0, y0, z0), (x1 - x0, y1 - y0, z1 - z0))            # 4c: trim sheet (UV vóór het frame)
            self._merge(STONE_TRIM, bm, bev if bev else DEFAULT_BEV[STONE], uv=False)
            return
        uvbox(bm)
        self._merge(mat, bm, bev)

    def ring(self, mat, x0, x1, y0, y1, z0, z1, f, bev=None):
        """Kozijnring (één stuk i.p.v. vier balkjes): buitenmaat y0..y1 x z0..z1, hout f breed, diepte x0..x1."""
        bm = bmesh.new()
        outer = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
        inner = [(y0 + f, z0 + f), (y1 - f, z0 + f), (y1 - f, z1 - f), (y0 + f, z1 - f)]
        vo = [[bm.verts.new((x, y, z)) for y, z in outer] for x in (x0, x1)]
        vi = [[bm.verts.new((x, y, z)) for y, z in inner] for x in (x0, x1)]
        for i in range(4):
            j = (i + 1) % 4
            for k in (0, 1):
                bm.faces.new((vo[k][i], vo[k][j], vi[k][j], vi[k][i]))          # voor- en achterkant
            bm.faces.new((vo[0][i], vo[0][j], vo[1][j], vo[1][i]))              # buitenkant
            bm.faces.new((vi[0][i], vi[1][i], vi[1][j], vi[0][j]))              # dagkant
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        uvbox(bm)
        self._merge(mat, bm, bev)

    def poly_prism(self, mat, pts_yz, x0, x1, bev=None):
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
        uvbox(bm)
        self._merge(mat, bm, bev)

    def hull(self, mat, pts, bev=None):
        bm = bmesh.new()
        for q in pts:
            bm.verts.new(q)
        res = bmesh.ops.convex_hull(bm, input=bm.verts)
        loose = [v for v in res.get("geom_interior", []) if isinstance(v, bmesh.types.BMVert)]
        if loose:
            bmesh.ops.delete(bm, geom=loose, context="VERTS")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        uvbox(bm)
        self._merge(mat, bm, bev)

    def timber(self, a, b, w, d, up=None, bev=None):
        """v3: gehakte eiken balk van a naar b, doorsnede w (langs s = t x up) x d. Niet recht: licht krom (meer in het
        gevelvlak dan eruit), iets taps en getordeerd, dikte wisselt; de einden blijven op hun plek (verbindingen sluiten).
        Materiaal BEAM; UV: V langs de balk (nerf), U binnen één naadvrije strook van de balktextuur."""
        a, b = Vector(a), Vector(b)
        ln = (b - a).length
        if ln < 1e-3:
            return
        t = (b - a) / ln
        upv = Vector(up) if up else (Vector((0, 0, 1)) if abs(t.z) < 0.95 else Vector((1, 0, 0)))
        s = t.cross(upv).normalized()
        u = s.cross(t).normalized()
        rng = self.rng
        n = max(1, int(round(ln / 0.45)))
        horiz = abs(t.z) < 0.3

        def amp(axis):                                           # uit het gevelvlak (lokale x) en verticaal bij liggers: klein
            small = abs(axis.x) > 0.7 or (horiz and abs(axis.z) > 0.7)
            return rng.uniform(-1, 1) * (min(0.008, 0.003 * ln) if small else min(0.03, 0.009 * ln))
        bow_s, bow_u = amp(s), amp(u)
        ph = [rng.uniform(0, 6.28) for _ in range(4)]
        twist = rng.uniform(-1, 1) * 0.03
        k_w, k_d, taper = rng.uniform(0.96, 1.04), rng.uniform(0.97, 1.03), rng.uniform(-0.04, 0.04)
        bm = bmesh.new()
        uvl = bm.loops.layers.uv.verify()
        rings = []
        for i in range(n + 1):
            f = i / n
            env = math.sin(math.pi * f)
            cs = bow_s * env + 0.004 * math.sin(f * ln * 2.1 + ph[0]) * env
            cu = bow_u * env + 0.0025 * math.sin(f * ln * 2.7 + ph[1]) * env
            ww = w * k_w * (1 + taper * (f - 0.5)) * (1 + 0.035 * math.sin(f * ln * 1.7 + ph[2]) * env)
            dd = d * k_d * (1 + 0.03 * math.sin(f * ln * 1.9 + ph[3]) * env)
            ang = twist * (f - 0.5)
            s2 = s * math.cos(ang) + u * math.sin(ang)
            u2 = u * math.cos(ang) - s * math.sin(ang)
            c0 = a + t * (ln * f) + s * cs + u * cu
            rings.append([bm.verts.new(c0 + s2 * (i_ * ww / 2) + u2 * (j_ * dd / 2))
                          for i_, j_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        v0 = rng.uniform(0.0, 2.0)
        for k in range(4):                                       # vier zijden, elk in een eigen strook van de textuur
            width = w if k % 2 == 0 else d
            u0 = rng.randrange(8) * BEAM_STRIP + rng.uniform(0.0, max(0.0, BEAM_STRIP - width))
            for i in range(n):
                q = (rings[i][k], rings[i][(k + 1) % 4], rings[i + 1][(k + 1) % 4], rings[i + 1][k])
                face = bm.faces.new(q)
                for loop, (du, dv) in zip(face.loops, ((0, i), (1, i), (1, i + 1), (0, i + 1))):
                    loop[uvl].uv = (u0 + du * width, v0 + dv * ln / n)
        for ring in (rings[0], rings[-1]):                       # kopse kanten
            face = bm.faces.new(ring)
            for loop, (du, dv) in zip(face.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                loop[uvl].uv = (du * min(w, BEAM_STRIP), v0 + dv * d)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self._merge(BEAM, bm, bev, uv=False)

    def beam(self, mat, a, b, w, d, bev=None):
        """Balk van punt a naar punt b, doorsnede w (haaks, zo horizontaal mogelijk) x d."""
        if mat == OAK and (Vector(b) - Vector(a)).length >= 0.5:
            self.timber(a, b, w, d, bev=bev)
            return
        a, b = Vector(a), Vector(b)
        t = (b - a).normalized()
        up = Vector((0, 0, 1)) if abs(t.z) < 0.95 else Vector((1, 0, 0))
        s = t.cross(up).normalized()
        u = s.cross(t).normalized()
        pts = [q + s * (i * w / 2) + u * (j * d / 2) for q in (a, b) for i in (-1, 1) for j in (-1, 1)]
        self.hull(mat, pts, bev)

    def cyl(self, mat, a, b, r, segs=10, bev="geen"):
        """Cilinder van a naar b, bv. nokken en graten."""
        a, b = Vector(a), Vector(b)
        d = b - a
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=d.length)
        rot = d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation((a + b) / 2) @ rot)
        uvbox(bm)
        self._merge(mat, bm, bev)

    def roof_plane(self, mat, pts, thick, bev=None):
        """Dakvlak: vlakke convexe veelhoek `pts` (buitenkant, huiscoördinaten), dikte naar binnen;
        UV: U horizontaal, V langs de helling (naar beneden oplopend)."""
        P = [Vector(q) for q in pts]
        n = (P[1] - P[0]).cross(P[2] - P[0]).normalized()
        if n.z < 0:
            n = -n
        bm = bmesh.new()
        for q in P:
            bm.verts.new(q)
        for q in P:
            bm.verts.new(q - n * thick)
        bmesh.ops.convex_hull(bm, input=bm.verts)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        hdir = Vector((0, 0, 1)).cross(n)
        hdir = hdir.normalized() if hdir.length > 1e-6 else Vector((1, 0, 0))
        sdir = n.cross(hdir)
        if sdir.z > 0:
            sdir = -sdir
        uvl = bm.loops.layers.uv.verify()
        bm.normal_update()
        for f in bm.faces:
            side = abs(f.normal.dot(n)) < 0.7                    # v3: randen van het pakket niet uitgerekt (riet: bundels)
            tang = n.cross(f.normal).normalized() if side else None
            for loop in f.loops:
                co = loop.vert.co
                loop[uvl].uv = (co.dot(tang), co.dot(n)) if side else (co.dot(hdir), co.dot(sdir))
        saved, self.frame = self.frame, None
        self._merge(mat, bm, bev, uv=False)
        self.frame = saved

    def to_collection(self, coll):
        for (mat, bev), bm in self.bms.items():
            if not bm.faces:
                bm.free()
                continue
            me = bpy.data.meshes.new(f"{coll.name}_{mat}_{bev}")
            bm.to_mesh(me)
            bm.free()
            me.materials.append(MATS[mat])
            width = BEVEL.get(bev, 0.0)
            if width > 0:
                for poly in me.polygons:
                    poly.use_smooth = True
            if VC_NAME in me.color_attributes:
                me.color_attributes.active_color = me.color_attributes[VC_NAME]
                me.color_attributes.render_color_index = me.color_attributes.find(VC_NAME)
            ob = bpy.data.objects.new(me.name, me)
            coll.objects.link(ob)
            if width > 0:
                m = ob.modifiers.new("Bevel", "BEVEL")
                m.width = width
                m.segments = BEVEL_SEGS.get(bev, 2)
                m.limit_method = "ANGLE"
                m.angle_limit = math.radians(30)
                m.use_clamp_overlap = True
                m.harden_normals = False
                wn = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
                wn.keep_sharp = True
                wn.weight = 50
                wn.mode = "FACE_AREA"


# --- plan per huis ---------------------------------------------------------------------------------
class Plan:
    pass


# --- voetprints: overlap met buren en stadsmuur, vrije ruimte, tuinen ------------------------------------
# De BAG-panden zijn als rechthoeken benaderd; die overlappen soms met de buren of steken door de muurlijn.
# Per pand wordt de rechthoek aan één kant afgeknipt (de goedkoopste kant; de straatgevel het liefst niet).
# Het kleinere pand wijkt voor het grotere; muur, torens, poorten, kasteel en kerk wijken nooit.
def house_angle(h):
    return h["yaw_deg"] + (180.0 if h.get("front", 1) < 0 else 0.0)


def rect_pts(cx, cy, L, W, ang):
    a = math.radians(ang)
    co, si = math.cos(a), math.sin(a)
    return [(cx + u * co - v * si, cy + u * si + v * co) for u, v in ((-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2))]


def to_local(h, pts):
    a = math.radians(house_angle(h))
    co, si = math.cos(a), math.sin(a)
    cx, cy = h["center"]
    return [((x - cx) * co + (y - cy) * si, -(x - cx) * si + (y - cy) * co) for x, y in pts]


def from_local(h, u, v):
    a = math.radians(house_angle(h))
    co, si = math.cos(a), math.sin(a)
    cx, cy = h["center"]
    return (cx + u * co - v * si, cy + u * si + v * co)


def clip_rect(poly, x0, x1, y0, y1):
    """Sutherland-Hodgman: convexe veelhoek bijsnijden tot de rechthoek."""
    def clip(pts, inside, inter):
        out = []
        for i in range(len(pts)):
            a, b = pts[i - 1], pts[i]
            ia, ib = inside(a), inside(b)
            if ib:
                if not ia:
                    out.append(inter(a, b))
                out.append(b)
            elif ia:
                out.append(inter(a, b))
        return out

    def ix(xc):
        return lambda a, b: (xc, a[1] + (b[1] - a[1]) * (xc - a[0]) / (b[0] - a[0]))

    def iy(yc):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (yc - a[1]) / (b[1] - a[1]), yc)
    pts = list(poly)
    for inside, inter in ((lambda q: q[0] >= x0, ix(x0)), (lambda q: q[0] <= x1, ix(x1)),
                          (lambda q: q[1] >= y0, iy(y0)), (lambda q: q[1] <= y1, iy(y1))):
        if not pts:
            break
        pts = clip(pts, inside, inter)
    return pts


def poly_area(pts):
    return abs(sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts)))) / 2


def in_convex(poly, q):
    sgn = 0
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i - 1], poly[i]
        cr = (x2 - x1) * (q[1] - y1) - (y2 - y1) * (q[0] - x1)
        if abs(cr) < 1e-12:
            continue
        if sgn == 0:
            sgn = 1 if cr > 0 else -1
        elif (cr > 0) != (sgn > 0):
            return False
    return True


def static_obstacles(data):
    """Stadsmuur (hartlijn +- WALL_CLEAR), torens, poorten, kasteel en kerk als convexe veelhoeken (RD)."""
    obs = []
    ring = data["ring"]
    segs = list(zip(ring, ring[1:] + ring[:1]))
    for (x1, y1), (x2, y2) in segs:
        ln = math.hypot(x2 - x1, y2 - y1)
        if ln < 0.01:
            continue
        ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
        obs.append(("muur", rect_pts((x1 + x2) / 2, (y1 + y2) / 2, ln + 2 * WALL_CLEAR, 2 * WALL_CLEAR, ang)))
    for t in data["towers"]:
        x, y = t["pos"]
        obs.append(("toren", [(x + 3.9 * math.cos(k * math.pi / 4), y + 3.9 * math.sin(k * math.pi / 4)) for k in range(8)]))
    # vrije strook voor elke torendeur (2026-11-21, roadmap "Weergang rond lopen"): huis 005863 stond 25 cm voor de deur
    # van de Nyentoren. Deur aan toren-lokaal -Y (walls.json: midden + yaw); strook 2,4 m breed van 3,8 tot 7,4 m.
    walls_json = PLAN_OUT.parent / "walls.json"
    if walls_json.exists():
        for t in json.loads(walls_json.read_text(encoding="utf-8"))["towers"]:
            th = math.radians(t["yaw_rd"])
            dx, dy = math.sin(th), -math.cos(th)
            obs.append(("torendeur", rect_pts(t["rd"][0] + 5.6 * dx, t["rd"][1] + 5.6 * dy, 3.6, 2.4,
                                              math.degrees(math.atan2(dy, dx)))))

    def wall_ang(x, y):
        best = None
        for (x1, y1), (x2, y2) in segs:
            dx, dy = x2 - x1, y2 - y1
            t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
            d = math.hypot(x - (x1 + t * dx), y - (y1 + t * dy))
            if best is None or d < best[0]:
                best = (d, math.degrees(math.atan2(dy, dx)))
        return best[1]
    for g in data["gates"]:
        x, y = g["pos"]
        big = g["name"].startswith("Hoenwaard")
        obs.append(("poort", rect_pts(x, y, 13.0 if big else 10.0, 13.0 if big else 11.0, wall_ang(x, y))))
    c = data["castle"]
    obs.append(("kasteel", rect_pts(*c["center"], c["size"][0] + 1.0, c["size"][1] + 1.0, c["yaw_deg"])))
    ch = data.get("church", {})
    if "rect" in ch:
        cx, cy, L, W, ang = ch["rect"]
        obs.append(("kerk", rect_pts(cx, cy, L + 0.6, W + 0.6, ang)))
    return obs


def reach_map(data, polys, res=0.25, margin=0.45):
    """Loopbare ruimte binnen de muur (rooster van `res` m): niet in `polys` (+ `margin` voor de capsule) en
    verbonden met de Markt. Zelfde opzet als Tools/Terrain/check_hattem_reach.py. Geeft reachable(x, y) terug."""
    import numpy as np
    ring = data["ring"]
    xs, ys = [q[0] for q in ring], [q[1] for q in ring]
    X0, Y0 = min(xs) - 5, min(ys) - 5
    nx, ny = int((max(xs) + 5 - X0) / res), int((max(ys) + 5 - Y0) / res)
    gx, gy = np.meshgrid(X0 + (np.arange(nx) + 0.5) * res, Y0 + (np.arange(ny) + 0.5) * res)

    def pip(poly, gx, gy):
        ins = np.zeros(gx.shape, bool)
        for k in range(len(poly)):
            (xa, ya), (xb, yb) = poly[k], poly[(k + 1) % len(poly)]
            cond = (ya > gy) != (yb > gy)
            xint = (xb - xa) * (gy - ya) / ((yb - ya) if yb != ya else 1e-9) + xa
            ins ^= cond & (gx < xint)
        return ins
    free = pip(ring, gx, gy)
    for poly in polys:                                         # convex: binnen alle (verschoven) randen
        px, py = [q[0] for q in poly], [q[1] for q in poly]
        i0, i1 = max(0, int((min(py) - margin - Y0) / res) - 1), min(ny, int((max(py) + margin - Y0) / res) + 2)
        j0, j1 = max(0, int((min(px) - margin - X0) / res) - 1), min(nx, int((max(px) + margin - X0) / res) + 2)
        if i1 <= i0 or j1 <= j0:
            continue
        sx, sy = gx[i0:i1, j0:j1], gy[i0:i1, j0:j1]
        area2 = sum(poly[k - 1][0] * poly[k][1] - poly[k][0] * poly[k - 1][1] for k in range(len(poly)))
        inside = np.ones(sx.shape, bool)
        for k in range(len(poly)):
            (xa, ya), (xb, yb) = poly[k - 1], poly[k]
            ln = math.hypot(xb - xa, yb - ya) or 1e-9
            d = ((xb - xa) * (sy - ya) - (yb - ya) * (sx - xa)) / ln * (1 if area2 > 0 else -1)
            inside &= d >= -margin
        free[i0:i1, j0:j1] &= ~inside
    kr = [q["pos"] for q in data.get("props", []) if "Marktkraam" in q.get("model", "")]
    mx, my = (sum(q[0] for q in kr) / len(kr), sum(q[1] for q in kr) / len(kr) - 6) if kr else (201330, 498760)
    reach = np.zeros_like(free)
    si, sj = int((my - Y0) / res), int((mx - X0) / res)
    if not free[si, sj]:                                       # dichtstbijzijnde vrije cel als startpunt
        ii, jj = np.nonzero(free)
        k = np.argmin((ii - si) ** 2 + (jj - sj) ** 2)
        si, sj = ii[k], jj[k]
    reach[si, sj] = True
    while True:
        grow = reach.copy()
        grow[1:, :] |= reach[:-1, :]
        grow[:-1, :] |= reach[1:, :]
        grow[:, 1:] |= reach[:, :-1]
        grow[:, :-1] |= reach[:, 1:]
        grow &= free
        if (grow == reach).all():
            break
        reach = grow

    def reachable(x, y):
        i, j = int((y - Y0) / res), int((x - X0) / res)
        return 0 <= i < ny and 0 <= j < nx and bool(reach[i, j])
    return reachable


def street_segments(data):
    """Stukken (a, b) van de straat-hartlijnen binnen de stadsmuur (NWB); leeg als het bestand er niet is."""
    if not NWB.exists():
        print("[EW] waarschuwing: geen nwb.json, tuinen alleen op afstand van gebouwen")
        return []
    ring = data["ring"]

    def inside(x, y):
        c = False
        for k in range(len(ring)):
            (xa, ya), (xb, yb) = ring[k], ring[(k + 1) % len(ring)]
            if (ya > y) != (yb > y) and x < xa + (y - ya) * (xb - xa) / (yb - ya):
                c = not c
        return c
    segs = []
    for f in json.loads(NWB.read_text(encoding="utf-8"))["features"]:
        g = f["geometry"]
        for line in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
            pts = [(q[0], q[1]) for q in line]
            if sum(inside(*q) for q in pts) >= max(1, len(pts) // 2):
                segs += list(zip(pts, pts[1:]))
    return segs


def seg_dist(q, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 < 1e-9 else max(0.0, min(1.0, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / L2))
    return math.hypot(q[0] - a[0] - t * dx, q[1] - a[1] - t * dy)


def plan_footprints(data):
    """Per pand: bijgesneden rechthoek (lokaal, straat = +X), weggelaten of niet, vrije ruimte per zijde en tuinen."""
    houses = data["houses"]
    static = static_obstacles(data)
    streets = street_segments(data)
    gate_pts = [g["pos"] for g in data["gates"]]
    rank = {h["id"]: i for i, h in enumerate(sorted(houses, key=lambda h: (h["length"] * h["width"], h["id"])))}
    boxes = {h["id"]: [-h["length"] / 2, h["length"] / 2, -h["width"] / 2, h["width"] / 2] for h in houses}
    trims = {h["id"]: [] for h in houses}
    causes = {h["id"]: [] for h in houses}
    drops = set()

    def world_rect(o):
        x0, x1, y0, y1 = boxes[o["id"]]
        return [from_local(o, u, v) for u, v in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]

    def trim(h, label, poly, share=1.0):
        """Knip de rechthoek van h aan de goedkoopste kant tot buiten `poly` (share = 0,5: de helft van de overlap)."""
        box = boxes[h["id"]]
        cl = clip_rect(to_local(h, poly), *box)
        if len(cl) < 3 or poly_area(cl) < 0.02:
            return
        us, vs = [q[0] for q in cl], [q[1] for q in cl]
        x0, x1, y0, y1 = box
        d = {"r": y1 - min(vs), "l": max(vs) - y0, "f": x1 - min(us), "b": max(us) - x0}
        cost = {"r": d["r"] * (x1 - x0), "l": d["l"] * (x1 - x0), "f": 2.5 * d["f"] * (y1 - y0), "b": d["b"] * (y1 - y0)}
        k = min(cost, key=cost.get)
        dd = d[k] * share + 0.03
        if k == "r":
            box[3] -= dd
        elif k == "l":
            box[2] += dd
        elif k == "f":
            box[1] -= dd
        else:
            box[0] += dd
        trims[h["id"]].append(k)
        causes[h["id"]].append(f"{label} -> {k}")

    near = {h["id"]: [o for o in houses if o is not h and math.dist(o["center"], h["center"]) < 45] for h in houses}
    # 1) muur, torens, poorten, kasteel en kerk wijken nooit
    for h in houses:
        for _ in range(2):
            for label, poly in static:
                trim(h, label, poly)
    # 2) dubbele panden (grotendeels binnen een groter pand) vervallen
    for h in houses:
        x0, x1, y0, y1 = boxes[h["id"]]
        for o in near[h["id"]]:
            if rank[o["id"]] > rank[h["id"]] and o["id"] not in drops:
                cl = clip_rect(to_local(h, world_rect(o)), x0, x1, y0, y1)
                if len(cl) >= 3 and poly_area(cl) > 0.6 * (x1 - x0) * (y1 - y0):
                    drops.add(h["id"])
                    causes[h["id"]].append(f"huis {o['id'][-6:]} (dubbel)")
                    break
    # 3) buren delen de overlap (ieder de helft, tegen de rechthoek van de buur na stap 1)
    ref = {i: list(b) for i, b in boxes.items()}
    for h in houses:
        if h["id"] in drops:
            continue
        for o in near[h["id"]]:
            if o["id"] in drops:
                continue
            x0, x1, y0, y1 = ref[o["id"]]
            trim(h, "huis " + o["id"][-6:], [from_local(o, u, v) for u, v in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], 0.5)
    # 4) wat dan nog overlapt (schuine buren): het kleinere pand wijkt helemaal
    for h in sorted(houses, key=lambda h: rank[h["id"]]):
        if h["id"] in drops:
            continue
        for o in near[h["id"]]:
            if o["id"] not in drops and rank[o["id"]] > rank[h["id"]]:
                trim(h, "huis " + o["id"][-6:], world_rect(o))
    info = {}
    for h in houses:
        box = boxes[h["id"]]
        drop = h["id"] in drops or box[1] - box[0] < 3.5 or box[3] - box[2] < 2.4
        info[h["id"]] = {"box": [round(v, 3) for v in box], "drop": drop, "trims": "".join(sorted(set(trims[h["id"]]))),
                         "oorzaak": sorted(set(causes[h["id"]]))}
    # vrije ruimte per zijde, tegen de bijgesneden buren + muur/torens/poorten/kasteel/kerk
    rects = {h["id"]: [from_local(h, u, v) for u, v in ((info[h["id"]]["box"][0], info[h["id"]]["box"][2]),
                                                       (info[h["id"]]["box"][1], info[h["id"]]["box"][2]),
                                                       (info[h["id"]]["box"][1], info[h["id"]]["box"][3]),
                                                       (info[h["id"]]["box"][0], info[h["id"]]["box"][3]))]
             for h in houses if not info[h["id"]]["drop"]}
    # bereikbaarheid vanaf de Markt: staat de voorgevel aan een hofje dat je niet bereikt, dan wordt de
    # bereikbare achterkant de voorgevel (huis 180 graden gedraaid in het model), of komt er een zijdeur
    reachable = reach_map(data, [q for _, q in static] + list(rects.values()))
    for h in houses:
        inf = info[h["id"]]
        if inf["drop"]:
            continue
        x0, x1, y0, y1 = inf["box"]
        side_reach = {}
        for k, (u, v, du, dv) in {"f": (x1, (y0 + y1) / 2, 1, 0), "b": (x0, (y0 + y1) / 2, -1, 0),
                                  "l": ((x0 + x1) / 2, y0, 0, -1), "r": ((x0 + x1) / 2, y1, 0, 1)}.items():
            ok = False
            for t in (0.0,):                                          # midden van de gevel (zoals check_hattem_reach.py)
                uu = u + (t * (x1 - x0) if du == 0 else 0.0)
                vv = v + (t * (y1 - y0) if dv == 0 else 0.0)
                if any(reachable(*from_local(h, uu + du * d, vv + dv * d)) for d in (0.8, 1.2, 1.8, 2.5)):
                    ok = True
            side_reach[k] = ok
        inf["bereikbaar"] = "".join(k for k in "fblr" if side_reach[k]) or "-"
        inf["flip"] = (not side_reach["f"]) and side_reach["b"]
        inf["zijdeur"] = None
        if not side_reach["f"] and not side_reach["b"]:
            inf["zijdeur"] = "l" if side_reach["l"] else ("r" if side_reach["r"] else None)
    # Tuinen blijven uit de buurt van andere panden: 0,5 m rondom en 3 m voor de (echte) voordeur/zijdeur. Zonder deze
    # controle kwam de moestuin van 009387 met vlechtheg en bedden pal voor de voorgevel en stoep van 009385 (feedback
    # 8-11 "meshes in elkaar geklipt"): de vrije ruimte per zijde wordt met loodrechte stralen gemeten en mist schuine buren.
    keepout = {}
    for o in houses:
        io = info[o["id"]]
        if io["drop"]:
            continue
        x0, x1, y0, y1 = io["box"]
        x0, x1, y0, y1 = x0 - GARDEN_CLEAR, x1 + GARDEN_CLEAR, y0 - GARDEN_CLEAR, y1 + GARDEN_CLEAR
        if io["flip"]:
            x0 -= GARDEN_DOOR_CLEAR
        else:
            x1 += GARDEN_DOOR_CLEAR
        if io["zijdeur"] == "l":
            y0 -= GARDEN_DOOR_CLEAR
        elif io["zijdeur"] == "r":
            y1 += GARDEN_DOOR_CLEAR
        keepout[o["id"]] = [from_local(o, u, v) for u, v in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    for h in houses:
        inf = info[h["id"]]
        if inf["drop"]:
            continue
        x0, x1, y0, y1 = inf["box"]
        others = [q for i, q in keepout.items() if i != h["id"] and math.dist(q[0], from_local(h, 0, 0)) < 60]
        hc = from_local(h, 0, 0)
        near_segs = [sg for sg in streets if seg_dist(hc, *sg) < 40.0]
        near_gate = any(math.dist(hc, gp) < GARDEN_GATE_CLEAR + 30.0 for gp in gate_pts)

        def garden_free(ra, rb, rc, rd):
            """Ligt de tuinrechthoek (lokaal u ra..rb, v rc..rd) overal buiten de keep-out van andere panden, van de
            straten en van de ruimte voor de poorten?"""
            nu, nv = max(2, int((rb - ra) / 0.4) + 1), max(2, int((rd - rc) / 0.4) + 1)
            for i in range(nu):
                for j in range(nv):
                    q = from_local(h, ra + (rb - ra) * i / (nu - 1), rc + (rd - rc) * j / (nv - 1))
                    if any(in_convex(o, q) for o in others):
                        return False
                    if any(seg_dist(q, *sg) < GARDEN_STREET_CLEAR for sg in near_segs):
                        return False
                    if near_gate and any(math.dist(q, gp) < GARDEN_GATE_CLEAR for gp in gate_pts):
                        return False
            return True
        obs = [to_local(h, q) for _, q in static] + [to_local(h, rects[o["id"]]) for o in houses
                                                  if o is not h and o["id"] in rects and math.dist(o["center"], h["center"]) < 50]

        def blocked(q):
            return any(in_convex(o, q) for o in obs)

        def side_gap(pts, d_out):
            ds = []
            for (u, v) in pts:
                d = 9.0
                for k in range(41):
                    dd = 0.05 + 0.1 * k
                    if blocked((u + d_out[0] * dd, v + d_out[1] * dd)):
                        d = dd
                        break
                ds.append(d)
            return ds
        us = [x0 + 0.3 + (x1 - x0 - 0.6) * i / 4 for i in range(5)]
        vs = [y0 + 0.3 + (y1 - y0 - 0.6) * i / 2 for i in range(3)]
        gaps, free = {}, {}
        for k, pts, dv in (("l", [(u, y0) for u in us], (0, -1)), ("r", [(u, y1) for u in us], (0, 1)),
                           ("b", [(x0, v) for v in vs], (-1, 0)), ("f", [(x1, v) for v in vs], (1, 0))):
            ds = side_gap(pts, dv)
            gaps[k] = round(min(ds), 2)
            free[k] = sum(d >= 1.0 for d in ds) / len(ds) >= 0.6

        def enclosed(q):
            """Erf (binnenterrein) i.p.v. straat: van de 16 stralen raken er >= 14 binnen 20 m een gebouw of de muur."""
            hits = 0
            for k in range(16):
                a = 2 * math.pi * k / 16
                for dd in range(1, 21):
                    if blocked((q[0] + math.cos(a) * dd, q[1] + math.sin(a) * dd)):
                        hits += 1
                        break
            return hits >= 14
        rng = random.Random(h["seed"] * 7 + 3)
        gardens = []
        if h.get("role") is None:
            flip = inf["flip"]
            kb = "f" if flip else "b"                                  # achterkant van het (gedraaide) huis
            d = min(gaps[kb] / 2 - 0.6, rng.uniform(3.5, 7.0))          # halve vrije ruimte min 0,6 m: steeg blijft open
            xm = x1 + d / 2 if flip else x0 - d / 2
            while d >= 2.0 and not garden_free(*([x1 + 0.05, x1 + d] if flip else [x0 - d, x0 - 0.05]), y0 + 0.2, y1 - 0.2):
                d -= 0.25
            xm = x1 + d / 2 if flip else x0 - d / 2
            if d >= 2.0 and enclosed((xm, (y0 + y1) / 2)):
                r = [x1 + 0.05, x1 + d] if flip else [x0 - d, x0 - 0.05]
                gardens.append({"wand": "x0" if flip else "x1", "rect": [round(r[0], 3), round(r[1], 3), round(y0 + 0.2, 3), round(y1 - 0.2, 3)]})
            for k, sgn in (("l", -1), ("r", 1)):
                if inf["zijdeur"] == k:
                    continue
                d = min(gaps[k] / 2 - 0.6, rng.uniform(2.5, 5.0))
                xl = min(x1 - x0, 7.5) * 0.7
                xa, xb = (x1 - xl, x1 - 0.05) if flip else (x0 + 0.05, x0 + xl)
                yw = y0 if sgn < 0 else y1
                while d >= 2.0 and not garden_free(xa, xb, *sorted((yw + sgn * 0.05, yw + sgn * d))):
                    d -= 0.25
                if d >= 2.0 and xl >= 3.0 and enclosed(((xa + xb) / 2, yw + sgn * d / 2)):
                    ya, yb = sorted((yw + sgn * 0.05, yw + sgn * d))
                    gardens.append({"wand": "y1" if sgn < 0 else "y0", "rect": [round(xa, 3), round(xb, 3), round(ya, 3), round(yb, 3)]})
        inf.update(gaps=gaps, free=free, gardens=gardens)
    return info


# Hoofdroute en Markt (stap 7c, 2026-11-20): huizen met hun voorgevel aan de route Dijkpoort -> Markt -> kerk (binnen
# MAIN_DIST m van de lijn) of naar de Markt gekeerd (voorgevel in MAIN_MARKT) krijgen vaker een luifel, uithangbord,
# stoep en set dressing. Alleen drempels veranderen (zelfde aantal trekkingen): de andere huizen blijven bit-gelijk.
MAIN_ROUTE = [(201381.4, 498874.0), (201384.0, 498860.0), (201386.0, 498830.0), (201386.0, 498800.0),
              (201383.0, 498775.0), (201388.0, 498748.0)]
MAIN_DIST = 8.0
MAIN_MARKT = (201356.0, 201414.0, 498740.0, 498808.0, (201385.0, 498772.0))


def main_street(h):
    if "center" not in h or "yaw_deg" not in h:
        return False
    a = math.radians(h["yaw_deg"] + (180.0 if h.get("front", 1) < 0 else 0.0))
    fx = h["center"][0] + h["length"] / 2 * math.cos(a)
    fy = h["center"][1] + h["length"] / 2 * math.sin(a)
    for (ax, ay), (bx, by) in zip(MAIN_ROUTE[:-1], MAIN_ROUTE[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((fx - ax) * dx + (fy - ay) * dy) / (dx * dx + dy * dy)))
        if math.hypot(fx - ax - t * dx, fy - ay - t * dy) < MAIN_DIST:
            return True
    x0, x1, y0, y1, (mx, my) = MAIN_MARKT
    return x0 <= fx <= x1 and y0 <= fy <= y1 and math.cos(a) * (mx - fx) + math.sin(a) * (my - fy) > 0


def make_plan(h, expo):
    rng = random.Random(h["seed"] * 7919 + 11)
    c = Plan()
    c.id = h["id"][-6:]
    c.rng = rng
    c.L, c.W = h["length"], h["width"]
    c.hw = c.W / 2
    c.xf = c.L / 2
    c.expo = expo
    c.role = h.get("role")
    c.main = main_street(h)
    area = c.L * c.W
    if c.role is None and c.L >= 15 and c.W >= 6.0 and rng.random() < 0.4:
        c.role = "pakhuis"
    # bouwlagen
    if c.role == "pakhuis":
        storeys = 3
    elif (c.W < 4.8 and c.L < 11) or (area < 55 and rng.random() < 0.6):
        storeys = 1
    elif c.W > 7.0 and rng.random() < 0.15:
        storeys = 3
    else:
        storeys = 2
    if c.role in ("smidse", "herberg"):
        storeys = max(storeys, 2)
    c.gf = rng.uniform(2.9, 3.6) if storeys > 1 else rng.uniform(2.7, 3.1)
    if c.role in ("smidse", "herberg"):
        c.gf = max(c.gf, 3.2)
    uf = rng.uniform(2.1, 2.4) if c.role == "pakhuis" else rng.uniform(2.3, 2.75)
    knee = rng.uniform(0.0, 0.45) if storeys > 1 else rng.uniform(0.35, 0.8)
    c.floors = [(0.0, c.gf)] + [(c.gf + i * uf, c.gf + (i + 1) * uf) for i in range(storeys - 1)]
    c.E = c.floors[-1][1] + knee
    c.storeys = storeys
    c.roof = h["roof"]
    c.pitch = rng.uniform(52, 60) if c.roof == "riet" else rng.uniform(46, 55)
    c.rh = c.hw * math.tan(math.radians(c.pitch))
    # gevelfamilie
    if h["facade"] == "trapgevel" and c.role != "smidse":
        c.facade = rng.choices(["trapgevel", "trapgevel_lisenen", "puntgevel"], [0.45, 0.3, 0.25])[0]
    else:
        c.facade = rng.choices(["vakwerk_leem", "vakwerk_steen", "steen_vakwerk"], [0.4, 0.25, 0.35])[0]
        if c.role == "smidse":
            c.facade = rng.choice(["vakwerk_leem", "vakwerk_steen"])
    c.brick_front = c.facade in ("trapgevel", "trapgevel_lisenen", "puntgevel")
    c.brick = "MI_Baksteen_Groot" if rng.random() < 0.22 else "MI_Baksteen_Klein"
    c.infill = LOAM if c.facade == "vakwerk_leem" else c.brick      # (v3: meestal gekalkt, zie rng3 hieronder)
    # uitkragingen (alleen vakwerk), per verdieping cumulatief
    j1 = rng.choice([0.0, 0.18, 0.28, 0.4]) if not c.brick_front and storeys > 1 else 0.0
    c.jets = [0.0]
    for i in range(1, storeys):
        c.jets.append(c.jets[-1] + (j1 if i == 1 else rng.choice([0.0, 0.0, 0.12])))
    c.gable_jet = rng.choice([0.0, 0.12, 0.25]) if not c.brick_front else 0.0
    # vensters en deuren
    c.gs = rng.choices(["kruis", "klooster"], [0.65, 0.35])[0]
    c.us = rng.choices(["kruis", "klooster", "tweelicht"], [0.45, 0.25, 0.3])[0]
    c.shut_up = rng.random() < 0.45
    c.door_kind = rng.choices(["plank", "bovenlicht", "onderdeur"], [0.3, 0.3, 0.4])[0]
    if c.role == "pakhuis":
        c.door_kind = "staldeur"
    if c.role == "herberg":
        c.door_kind = "bovenlicht"
    c.door_side = rng.choice(["l", "r"]) if c.W < 7.5 else rng.choice(["l", "r", "m"])
    c.steps = rng.choices([0, 1, 2], [0.2, 0.45, 0.35] if c.main else [0.45, 0.35, 0.2])[0] if c.role not in ("smidse", "pakhuis") else 0
    c.cellar = c.role != "smidse" and rng.random() < 0.3
    if c.cellar:
        c.steps = max(c.steps, 2)
    c.luifel = c.role != "smidse" and rng.random() < (0.6 if c.main else 0.28)
    c.sign = c.role is None and rng.random() < (0.4 if c.main else 0.08)
    c.gutter = c.roof == "pannen" and rng.random() < 0.55
    c.hip = c.roof == "riet" and rng.random() < 0.35 and c.L > 8
    c.over_side = rng.uniform(0.5, 0.8) if c.roof == "riet" else rng.uniform(0.18, 0.35)   # v3: riet steekt verder over
    c.over_front = rng.uniform(0.25, 0.5)
    # dakoverstek opzij/achter niet verder dan de halve vrije ruimte (anders snijden de daken van buren elkaar)
    gap = expo.get("gap", {})

    def ov(k, base):
        return max(0.02, min(base, gap.get(k, 9.0) / 2 - 0.08))
    c.over_l, c.over_r = ov("l", c.over_side), ov("r", c.over_side)
    c.over_back = ov("b", 0.3 if c.roof == "riet" else 0.12)
    rng2 = random.Random(h["seed"] * 104729 + 7)                 # nieuwe keuzes (v2.1), laat de oude reeks ongemoeid
    c.rng2 = rng2
    rng3 = random.Random(h["seed"] * 15485863 + 3)               # v3-keuzes, laat de oudere reeksen ongemoeid
    c.rng3 = rng3
    c.loam = KALK if rng3.random() < 0.6 else LOAM               # lemen vakken: meestal witgekalkt
    # ronde 3: veldkeien onder de houten voorgevel; minder vensters in baksteen (meer dicht muurvlak, zie de foto's)
    c.veldkei = (not c.brick_front) and c.facade != "steen_vakwerk" and not c.cellar and rng3.random() < 0.6
    c.win_keep = rng3.uniform(0.5, 0.75)
    if c.infill == LOAM:
        c.infill = c.loam
    c.side_vakwerk = {s_: rng2.random() < 0.6 for s_ in (-1, 1)}
    c.gable_niches = rng2.random() < 0.5
    c.ridge_cap = rng.random() < 0.5            # riet: dikke of smalle nok
    # achterhuis met lager dak
    c.annex = 0.0
    if c.role not in ("pakhuis", "smidse") and c.L >= 13 and rng.random() < 0.4:
        la = rng.uniform(3.2, min(5.5, c.L * 0.35))
        e2 = rng.uniform(2.6, 3.1)
        p2 = min(45.0, math.degrees(math.atan2(c.E - 0.4 - e2, c.hw)))
        if p2 >= 28:
            c.annex, c.annex_E, c.annex_pitch = la, e2, p2
            c.hip = False
    c.xb = -c.L / 2 + c.annex                   # achtergevel van het hoofdhuis
    # dakkapellen
    c.dormers = []
    if c.role == "pakhuis" or (c.L - c.annex > 10 and storeys >= 2 and rng.random() < 0.2):
        n = 2 if c.role == "pakhuis" and c.L > 18 else 1
        for i in range(n):
            xd = c.xb + (c.xf - c.xb) * (0.35 + 0.35 * i) + rng.uniform(-0.5, 0.5)
            c.dormers.append((xd, rng.choice([-1, 1]), rng.uniform(1.3, 1.9)))
    # schoorsteen
    c.chimney = h["chimney"] or c.role in ("smidse", "herberg")
    c.chim = None
    if c.chimney and c.role != "smidse":
        cy = rng.choice([-1, 1]) * (c.hw - 0.55) if (rng.random() < 0.4 and c.W > 4) else 0.0
        cx = rng.uniform(c.xb + 2.0, c.xf - 2.5) if c.xf - c.xb > 5 else (c.xb + c.xf) / 2
        for (xd, s, wd) in c.dormers:                                     # niet door een dakkapel
            if abs(cx - xd) < wd / 2 + 1.0:
                cx = xd + (wd / 2 + 1.2) * (1 if cx < xd else -1)
        big = c.role == "herberg"
        c.chim = (cx, cy, 0.55 if big else rng.uniform(0.35, 0.45), 0.7 if big else rng.uniform(0.45, 0.55))
    # verwering en vervorming
    c.age = round(rng.uniform(0.2, 0.9), 3)
    c.dirt_h = rng.uniform(0.6, 1.0)
    c.sag = (0.012 + 0.055 * c.age) * rng.uniform(0.6, 1.2)
    c.ridge_y = rng.uniform(-0.03, 0.03)
    c.vlucht = rng.uniform(0.02, 0.06) if c.brick_front else rng.uniform(0.0, 0.025)
    c.lean_y = rng.uniform(-0.02, 0.02)
    c.eave_amp = 0.035 if c.roof == "riet" else 0.018
    c.eave_ph = [rng.uniform(0, 6.28) for _ in range(3)]
    c.warp_amp = 0.012 + 0.022 * c.age                           # v3: het hele huis iets uit het lood (m), ouder = meer
    c.warp_ph = [rng3.uniform(0, 6.28) for _ in range(8)]
    a = math.radians(h["yaw_deg"] + (180.0 if h.get("front", 1) < 0 else 0.0))
    c.north = (math.sin(a), math.cos(a))          # noorden (RD +Y) in lokale coördinaten
    c.streaks = []                                # (frame^-1, y0, y1, z_onder_dorpel, lengte)
    c.openings = []                               # v3: (frame^-1, y0, y1, z0, z1, diepte) uitsparingen in baksteen
    c.openings_vak = []                           # 2026-11-27: idem in de vulling van vakwerk (alleen huizen met binnenkant)
    c.soot = []                                   # (punt, straal, sterkte)
    c.herstel = []                                # decals v2: kandidaat-herstelplekken (zie resolve_herstel)
    c.deco = []                                   # set dressing: (asset, Matrix, schaal, botsing) in huiscoördinaten
    c.doors_g = []                                # deuren op de begane grond: (frame, y, breedte)
    c.blocked = []                                # stukken gevel waar niets mag staan: (frame, y0, y1) (kelderluik)
    c.xcuts = []
    return c


# --- gevelonderdelen (framecoördinaten: gevelvlak x = 0, buiten = +X) --------------------------------
def frame_inv(p):
    return (p.frame or Matrix.Identity(4)).inverted()


def frame_inv_of(frame):
    return (frame if frame is not None else Matrix.Identity(4)).inverted()


def regen_pick(c, k):
    """Regenstrepen v2 (2026-11-20, gebruiker: "overal hetzelfde"): per huis een verweringsgraad (beschut/schoon ..
    verweerd/vochtig) en per raam een variant (make_decals.py REGEN_KINDS: A normaal, B zwak, C eenzijdig, D algen,
    E normaal, F breed, G kalk, H zwak), lengte- en breedtefactor en een kleine verschuiving; soms geen streep.
    Uit een hash van huis-id en raamnummer: de random-reeks van het huis blijft gelijk. Geeft None of (variant, fl, fw, dy)."""
    hid = int(c.id)
    deg = random.Random(hid * 104729 + 17).random()            # verweringsgraad van het huis
    r = random.Random(hid * 7919 + k * 1009 + 3)
    if r.random() < 0.35 - 0.3 * deg:                           # schone huizen: vaker geen streep
        return None
    if deg < 0.33:
        var = r.choice("BBHHAEG")
    elif deg < 0.7:
        var = r.choice("AECGBHD")
    else:
        var = r.choice("DDFFACE")
    fl = (0.5 + 0.5 * deg) * r.uniform(0.7, 1.35)               # lengte
    fw = r.uniform(0.75, 1.15)                                  # breedte
    dy = r.uniform(-0.08, 0.08)
    return var, fl, fw, dy


def window(p, c, yc, z0, w, h, style, shutters=False, brick=False, open_p=0.4, streak=True):
    """Eiken kozijn (12 cm, 15 cm diep) met glas-in-lood ~10 cm terug; zandstenen onderdorpel en ontlastingsboog
    in baksteen; luiken voor de onderlichten (open tegen de gevel of dicht)."""
    rng = c.rng
    f, d = 0.12, 0.15
    if w < 0.35 or h < 0.4:
        return
    if KIT_LOG:
        print(f"[KITREQ] venster {style} {w:.2f} {h:.2f}")
    kit_pick = kit.pick_window(style, w, h) if c.kit_on else None             # bouwset: (onderdeel, sy, sz)
    y0, y1 = yc - w / 2, yc + w / 2
    # v3: in een bakstenen muur ligt het kozijn REC m terug in een echte uitsparing (finalize snijdt het gat en zet
    # de dagkanten); in vakwerk blijft het in het vlak van de stijlen. `rec` schuift alles wat op de gevel hangt terug.
    base = p.frame
    rec = REC if brick else 0.0
    if brick:
        p.frame = (base if base is not None else Matrix.Identity(4)) @ Matrix.Translation((-rec, 0, 0))
        # huizen met binnenkant: dwars door de hele muur (feedback 43: van binnen geen ramen, alleen een nis van ~10 cm)
        c.openings.append((frame_inv_of(base), y0, y1, z0, z0 + h,
                           T_WALL + 0.02 if getattr(c, "interior", False) else rec + 0.02))
    elif getattr(c, "interior", False):
        # vakwerk: gat in de vulling achter het kozijn (feedback 41/42 "van binnen geen ramen terwijl ze er buiten zijn")
        c.openings_vak.append((frame_inv_of(base), y0 + 0.04, y1 - 0.04, z0 + 0.04, z0 + h - 0.04, VAK_DEPTH))
    if kit_pick:
        kit_window(p, c, kit_pick, yc, z0, w, shutters, brick, rec, open_p)
    else:
        _window_geometry(p, c, yc, z0, w, h, style, shutters, rec, open_p, y0, y1, f, d)
    p.frame = base
    if brick:
        p.box(STONE, -rec - 0.03, 0.045, y0 - 0.05, y1 + 0.05, z0 - 0.09, z0 + 0.012, bev="klein")  # onderdorpel natuursteen
        p.box(c.brick, -0.01, 0.025, y0 - 0.12, y1 + 0.12, z0 + h, z0 + h + 0.2)   # ontlastingsboog (strek)
    if brick and c.kit_on and (int(c.id) * 31 + len(c.openings) * 17) % 100 < 30:
        hs = min(w + 0.45, 1.5)                       # decals v2: herstelplek boven de strek (geen rng: huizen gelijk)
        zb, zt = z0 + h + 0.21, z0 + h + 0.21 + HERSTEL_H * hs
        c.herstel.append((frame_inv(p), f"Decal_Herstel_{'ABCD'[(int(c.id) + len(c.openings)) % 4]}",
                          kit_frame(p) @ Matrix.Translation((0.015, yc, zt)), (1.0, hs, hs),
                          yc - hs / 2, yc + hs / 2, zb, zt, 0.05))
    if streak:
        c.streaks.append((frame_inv(p), y0, y1, z0 - (0.09 if brick else 0.0), rng.uniform(0.9, 1.6)))
        if c.kit_on:                                  # decals: regenstreep als mesh-decal (keuzes zonder c.rng)
            _, sy0, sy1, zs, ln = c.streaks[-1]
            pick = regen_pick(c, len(c.streaks))
            if pick:
                var, fl, fw, dy = pick
                c.kit.append((f"Decal_Regen_{var}", kit_frame(p) @ Matrix.Translation((0.015, (sy0 + sy1) / 2 + dy, zs)),
                              (1.0, (sy1 - sy0 + 0.1) * fw, ln * fl)))


KOZIJN_OVER = 0.12
VAK_DEPTH = 0.14            # m: vakwerkvulling ligt op x = -0,08..-0,03 van het gevelvlak; beide vlakken binnen deze diepte
DOOR_OPEN = 92.0           # graden


def kit_window(p, c, pick, yc, z0, w, shutters, brick, rec, open_p):
    """Bouwset: kozijn als plaatsing (c.kit: onderdeel, matrix, schaal (sy, sz)) i.p.v. geometrie; luiken voor de
    onderlichten dicht of open tegen de gevel, met dezelfde schaal. Zelfde gebruik van de random-reeks als de gewone
    versie (één trekking voor open/dicht, één per licht voor links)."""
    rng = c.rng
    name, sy, sz = pick
    F = p.frame if p.frame is not None else Matrix.Identity(4)
    # kozijn KOZIJN_OVER (m) breder en hoger dan de opening (2026-11-26, controle lichtlek + feedback 20: het huis wordt
    # vloeiend vervormd, het kozijn draait star mee -> langs de rand van de rechte opening een lichtspleet)
    _st, kw0, kh0 = kit.WINDOWS[name]
    gy, gz = (kw0 * sy + KOZIJN_OVER) / (kw0 * sy), (kh0 * sz + KOZIJN_OVER) / (kh0 * sz)
    c.kit.append((name, F @ Matrix.Translation((0.0, yc, z0 - KOZIJN_OVER / 2)), (1.0, sy * gy, sz * gz)))
    size = kit.luik_size(name)
    if not (shutters and size):
        return
    style, kw, kh = kit.WINDOWS[name]
    mull = style in ("kruis", "tweelicht") and kw > 0.7
    low = [l for l in kit.lights(style, kw, kh) if l[4]]
    is_open = rng.random() < open_p
    rx, rz = Matrix.Rotation(math.pi, 4, "X"), Matrix.Rotation(math.pi, 4, "Z")
    xo = rec + 0.035 if brick else 0.155                                         # open: tegen de gevel (vakwerk: voor de stijlen)
    if kit.luik_halves(name):                                                    # tweedelig: elke helft naar zijn eigen kant
        ly0, ly1, lz0, lz1, _ = low[0]
        rng.random()                                                             # (zelfde trekking als de gewone versie)
        zc = z0 + (lz0 + lz1) / 2 * sz
        hw_ = (size[0] - 0.004) / 2 * sy
        for side in (-1, 1):
            R = Matrix.Identity(4) if side < 0 else rx                           # hengsels aan de buitenkant
            if is_open:
                M = Matrix.Translation((xo, yc + side * (w / 2 + 0.02 + hw_ / 2), zc)) @ rz @ R
            else:
                M = Matrix.Translation((0.075, yc + side * (hw_ / 2 + 0.002 * sy), zc)) @ R
            c.kit.append((kit.luik_name(name) + "_Half", F @ M, (1.0, sy, sz)))
        return
    lw = size[0] * sy
    for i, (ly0, ly1, lz0, lz1, _) in enumerate(low):
        left = (i == 0) if mull else (rng.random() < 0.5)
        zc = z0 + (lz0 + lz1) / 2 * sz
        if is_open:
            if left:
                M = Matrix.Translation((xo, yc - w / 2 - 0.02 - lw / 2, zc)) @ rz
            else:
                M = Matrix.Translation((xo, yc + w / 2 + 0.02 + lw / 2, zc)) @ rz @ rx
        else:                                                                    # dicht, in het licht
            M = Matrix.Translation((0.075, yc + (ly0 + ly1) / 2 * sy, zc)) @ (Matrix.Identity(4) if left else rx)
        c.kit.append((kit.luik_name(name), F @ M, (1.0, sy, sz)))


def _window_geometry(p, c, yc, z0, w, h, style, shutters, rec, open_p, y0, y1, f, d):
    rng = c.rng
    p.ring(OAK, -0.02, d, y0, y1, z0, z0 + h, f)
    mull = style in ("kruis", "tweelicht") and w > 0.7
    trans = style in ("kruis", "klooster") and h > 0.9
    if mull:
        p.box(OAK, -0.02, d - 0.02, yc - 0.045, yc + 0.045, z0 + f, z0 + h - f, bev="klein")
    zt = z0 + h * 0.6 if trans else z0 + f
    if trans:
        p.box(OAK, -0.02, d - 0.02, y0 + f, y1 - f, zt - 0.045, zt + 0.045, bev="klein")
    gx0, gx1 = 0.035, 0.055
    p.box(GLASS, gx0, gx1, y0 + f, y1 - f, zt, z0 + h - f)                       # bovenlichten
    if trans:
        lights = ((y0 + f, yc - 0.045), (yc + 0.045, y1 - f)) if mull else ((y0 + f, y1 - f),)
        if shutters:
            is_open = rng.random() < open_p
            for i, (a0, a1) in enumerate(lights):
                if is_open:                                                      # tegen de gevel geklapt
                    ww = a1 - a0
                    left = (i == 0) if mull else (rng.random() < 0.5)
                    # v3: een breed luik zonder middenstijl is tweedelig (links en rechts een helft): hangt niet meer
                    # half voor de deur of het buurvenster
                    halves = [(y0 - ww / 2 - 0.02, ww / 2), (y1 + 0.02, ww / 2)] if (not mull and ww > 0.6) else                         [(y0 - ww - 0.02 if left else y1 + 0.02, ww)]
                    for b0, bw in halves:
                        p.box(OAK, rec, rec + 0.035, b0, b0 + bw, z0 + f, zt - 0.045, bev="klein")
                        for zz in (z0 + f + 0.08, zt - 0.13):                    # klampen
                            p.box(OAK, rec + 0.035, rec + 0.055, b0 + 0.03, b0 + bw - 0.03, zz, zz + 0.06, bev="klein")
                    p.box(GLASS, gx0, gx1, a0, a1, z0 + f, zt - 0.045)
                else:
                    p.box(OAK, 0.075, 0.11, a0 + 0.005, a1 - 0.005, z0 + f + 0.005, zt - 0.05, bev="klein")
                    p.box(GLASS, gx0, gx1, a0, a1, z0 + f, zt - 0.045)             # donker achter de kieren
                    p.box(IRON, 0.11, 0.12, a0 + 0.02, a0 + (a1 - a0) * 0.7, z0 + f + 0.1, z0 + f + 0.13)
        else:
            p.box(GLASS, gx0, gx1, y0 + f, y1 - f, z0 + f, zt - 0.045)


def door(p, c, yc, w, h, kind, z0=0.0, brick=False):
    """v3: in een bakstenen muur staat de deur REC m terug in een uitsparing (zoals de vensters).
    Bouwset: als er een passende deur is (hoogstens 15 % rek), wordt het een plaatsing (c.kit) met schaal."""
    base = p.frame
    if KIT_LOG:
        print(f"[KITREQ] deur {kind} {w:.2f} {h:.2f}")
    c.kit_door = kit.pick_door(kind, w, h) if c.kit_on else None
    if brick:
        p.frame = (base if base is not None else Matrix.Identity(4)) @ Matrix.Translation((-REC, 0, 0))
        c.openings.append((frame_inv_of(base), yc - w / 2 - 0.15, yc + w / 2 + 0.15, z0 - 0.07, z0 + h + 0.15,
                           T_WALL + 0.02 if getattr(c, "interior", False) and z0 < 0.6 else REC + 0.02))   # (zie window)
    elif getattr(c, "interior", False):
        # vakwerk (2026-11-27, feedback 19 "de muur loopt door terwijl de deur open staat"): ook een gat in de vulling
        c.openings_vak.append((frame_inv_of(base), yc - w / 2, yc + w / 2, z0 - 0.05, z0 + h, VAK_DEPTH))
    _door(p, c, yc, w, h, kind, z0)
    p.frame = base
    if z0 < 0.6:
        c.doors_g.append((kit_frame(p).copy(), yc, w))
    if c.kit_on and z0 < 0.6:                         # decals v2: roet boven deuren op de begane grond (geen rng)
        hh = (int(c.id) * 37 + len(c.kit) * 11) % 100
        strong = c.role in ("herberg", "smidse")
        if strong or hh < 30:
            zt = z0 + h + (0.17 if brick else 0.06)
            ln = min(1.9 if strong else 1.2, getattr(c, "gf", 3.0) - zt - 0.05)
            if ln > 0.4:
                var = ("CD" if strong else "AB")[hh % 2]
                c.herstel.append((frame_inv(p), f"Decal_Roet_{var}",
                                  kit_frame(p) @ Matrix.Translation((0.015, yc, zt + ln)), (1.0, w + 0.6, ln),
                                  yc - w / 2 - 0.25, yc + w / 2 + 0.25, zt, zt + ln, -0.01))


def _door(p, c, yc, w, h, kind, z0=0.0):
    """Deur in een dik eiken kozijn met natuurstenen dorpel; losse planken met naden, smeedijzeren hengsels."""
    rng = c.rng
    pick = getattr(c, "kit_door", None)
    # dubbele staldeur op de begane grond (pakhuis, 2026-11-27 feedback 13): kozijn en dorpel uit het huis, de twee
    # vleugels als losse bouwset-bladen (AEWDoor via setup_hattem_kit.py): links _L (scharnier -y), rechts _R (+y)
    half = kit.pick_door("stalhelft", w / 2 - 0.01, h - 0.03) if (kind == "staldeur" and z0 < 0.6 and c.kit_on) else None
    if half:
        name, sy, sz = half
        F = p.frame if p.frame is not None else Matrix.Identity(4)
        fw, fd = 0.15, 0.18
        p.box(OAK, -0.02, fd, yc - w / 2 - fw, yc - w / 2, z0, z0 + h)
        p.box(OAK, -0.02, fd, yc + w / 2, yc + w / 2 + fw, z0, z0 + h)
        p.box(OAK, -0.02, fd, yc - w / 2 - fw, yc + w / 2 + fw, z0 + h, z0 + h + fw)
        p.box(STONE, -0.05, fd + 0.08, yc - w / 2 - fw - 0.04, yc + w / 2 + fw + 0.04, z0 - 0.07, z0 + 0.03)
        for hand, y in (("L", yc - w / 4), ("R", yc + w / 4)):
            c.kit.append((f"{name}_{hand}_Blad", F @ Matrix.Translation((0.0, y, z0)), (1.0, sy, sz)))
        c.kit_door = None
        return
    if pick:
        name, sy, sz = pick
        hinge_left = rng.random() < 0.5
        F = p.frame if p.frame is not None else Matrix.Identity(4)
        M = F @ Matrix.Translation((0.0, yc, z0))
        # 2026-11-27 (gebruiker: "alle deuren normaal dicht tenzij iemand naar binnen wil"): elke deur op de begane grond
        # is kozijn (bouwset-instantie) + een los blad (_Blad) dat setup_hattem_kit.py als AEWDoor plaatst: dicht,
        # met E open, en NPC's doen hem zelf open. Het blad staat hier dicht in de opening.
        loose = z0 < 0.6
        if loose:
            c.kit.append((f"{name}_{'L' if hinge_left else 'R'}_Kozijn", M.copy(), (1.0, sy, sz)))
        c.kit.append((f"{name}_{'L' if hinge_left else 'R'}{'_Blad' if loose else ''}", M, (1.0, sy, sz)))
        c.kit_door = None
        return
    fw, fd = 0.15, 0.18
    p.box(OAK, -0.02, fd, yc - w / 2 - fw, yc - w / 2, z0, z0 + h)
    p.box(OAK, -0.02, fd, yc + w / 2, yc + w / 2 + fw, z0, z0 + h)
    p.box(OAK, -0.02, fd, yc - w / 2 - fw, yc + w / 2 + fw, z0 + h, z0 + h + fw)
    p.box(STONE, -0.05, fd + 0.08, yc - w / 2 - fw - 0.04, yc + w / 2 + fw + 0.04, z0 - 0.07, z0 + 0.03)
    hinge_left = rng.random() < 0.5

    def leaf(ya, yb, za, zb, hl=None):
        hl = hinge_left if hl is None else hl
        p.box(OAK, 0.02, 0.05, ya, yb, za, zb, bev="geen")                     # achterplank (donker in de naden)
        n = max(2, int(round((yb - ya) / 0.24)))
        pw = (yb - ya) / n
        for i in range(n):
            p.box(OAK, 0.05, 0.085, ya + i * pw + 0.006, ya + (i + 1) * pw - 0.006, za, zb, bev="klein")
        for zz in (za + 0.25, zb - 0.3):                                         # hengsels
            hy0, hy1 = (ya, ya + (yb - ya) * 0.75) if hl else (yb - (yb - ya) * 0.75, yb)
            p.box(IRON, 0.085, 0.097, hy0, hy1, zz - 0.025, zz + 0.025)
            for k in range(2):                                                   # spijkerkoppen
                yy = hy0 + (hy1 - hy0) * (0.2 + 0.5 * k)
                p.box(IRON, 0.097, 0.105, yy - 0.012, yy + 0.012, zz - 0.012, zz + 0.012)

    def handle(yh, zh):
        p.box(IRON, 0.085, 0.11, yh - 0.03, yh + 0.03, zh - 0.05, zh + 0.05)   # plaat
        p.box(IRON, 0.11, 0.125, yh - 0.008, yh + 0.008, zh - 0.12, zh - 0.02)  # ring/klink

    yh = yc + (w / 2 - 0.12) * (1 if hinge_left else -1)
    if kind == "bovenlicht":
        zt = z0 + h - 0.5
        leaf(yc - w / 2, yc + w / 2, z0 + 0.03, zt)
        p.box(OAK, -0.02, fd - 0.02, yc - w / 2, yc + w / 2, zt, zt + 0.1)
        p.box(GLASS, 0.035, 0.055, yc - w / 2, yc + w / 2, zt + 0.1, z0 + h)
        if w > 0.9:
            p.box(OAK, -0.02, fd - 0.03, yc - 0.035, yc + 0.035, zt + 0.1, z0 + h)
        handle(yh, z0 + 1.0)
    elif kind == "onderdeur":
        zm = z0 + 1.05
        leaf(yc - w / 2, yc + w / 2, z0 + 0.03, zm - 0.01)
        leaf(yc - w / 2, yc + w / 2, zm + 0.01, z0 + h)
        p.box(OAK, 0.085, 0.16, yc - w / 2, yc + w / 2, zm - 0.04, zm + 0.01, bev="klein")   # regel op de onderdeur
        handle(yh, zm - 0.18)
        handle(yh, zm + 0.25)
    elif kind == "staldeur":
        leaf(yc - w / 2, yc - 0.01, z0 + 0.03, z0 + h, hl=True)
        leaf(yc + 0.01, yc + w / 2, z0 + 0.03, z0 + h, hl=False)
        for s in (-1, 1):                                                        # Z-schoor per deurhelft
            ya, yb = sorted((yc + s * 0.06, yc + s * (w / 2 - 0.08)))
            p.beam(OAK, (0.1, ya, z0 + 0.3), (0.1, yb, z0 + h - 0.35), 0.03, 0.12)
        handle(yc - 0.1, z0 + 1.05)
    else:
        leaf(yc - w / 2, yc + w / 2, z0 + 0.03, z0 + h)
        handle(yh, z0 + 1.0)


def stoep(p, c, yc, w, steps, mat):
    """Stoep van 1-2 treden voor de deur (17 cm per trede)."""
    for i in range(steps):
        depth = 0.38 * (steps - i)
        p.box(mat, -0.05, depth, yc - w / 2 - 0.25 + 0.05 * i, yc + w / 2 + 0.25 - 0.05 * i, -0.3, 0.17 * (i + 1), bev="mid")


def cellar(p, c, yc, brick_wall):
    """Kelderluik (twee schuine luiken tegen de gevel in een bakstenen rand) + kelderraampje met tralies."""
    c.blocked.append((kit_frame(p).copy(), yc - 0.8, yc + 0.8))
    w = 1.0
    p.box(c.brick, 0.0, 0.9, yc - w / 2 - 0.12, yc + w / 2 + 0.12, -0.3, 0.08)
    for s in (-1, 1):
        ya, yb = sorted((yc, yc + s * w / 2))
        p.hull(OAK, [(x, y, z) for y in (ya + 0.01, yb - 0.01) for x, z in ((0.02, 0.62), (0.02, 0.58), (0.82, 0.12), (0.82, 0.08))],
               bev="klein")
        yy = ya + 0.08 if s > 0 else yb - 0.08
        p.beam(IRON, (0.15, yy, 0.56), (0.7, yy, 0.19), 0.03, 0.012)
        yw = yc + s * (w / 2 + 0.06)                                              # gemetselde wang onder het luik
        p.hull(c.brick, [(x, yw + d, z) for d in (-0.06, 0.06) for x, z in ((0.0, 0.08), (0.86, 0.08), (0.0, 0.6), (0.86, 0.1))])
    if brick_wall:                                                                # kelderraam ernaast
        yk = yc + (w / 2 + 0.6) * (1 if yc < 0 else -1)
        p.box(STONE, -0.02, 0.06, yk - 0.4, yk + 0.4, 0.08, 0.14)
        p.box(GLASS, 0.0, 0.02, yk - 0.33, yk + 0.33, 0.14, 0.5)
        for k in range(4):
            yy = yk - 0.27 + k * 0.18
            p.box(IRON, 0.03, 0.05, yy - 0.012, yy + 0.012, 0.14, 0.52)


def luifel(p, c, ya, yb, z):
    """Luifel boven de begane grond: planken op schoren (soms met pannen gedekt)."""
    mat = TILE if c.rng.random() < 0.4 else OAK
    if c.kit_on:                                                                # bouwset: losse planken + schoren
        if mat == TILE:
            p.hull(mat, [(x, y, zz) for y in (ya, yb) for x, zz in ((0.0, z + 0.06), (0.0, z), (0.95, z - 0.36),
                                                                      (0.95, z - 0.42))], bev="klein")
        else:
            n_pl = max(1, int(round((yb - ya) / 0.2)))
            pw = (yb - ya) / n_pl
            for i in range(n_pl):
                c.kit.append(("Luifel_Plank", kit_frame(p) @ Matrix.Translation((0.0, ya + pw * (i + 0.5), z)),
                              (1.0, pw / 0.2, 1.0)))
        p.box(OAK, 0.88, 0.97, ya, yb, z - 0.48, z - 0.38, bev="klein")
        n = max(2, int((yb - ya) / 1.8) + 1)
        for i in range(n):
            y = ya + 0.1 + (yb - ya - 0.2) * i / (n - 1)
            c.kit.append(("Luifel_Schoor", kit_frame(p) @ Matrix.Translation((0.0, y, z)), (1.0, 1.0, 1.0)))
        return
    p.hull(mat, [(x, y, zz) for y in (ya, yb) for x, zz in ((0.0, z + 0.06), (0.0, z), (0.95, z - 0.36), (0.95, z - 0.42))],
           bev="klein")
    p.box(OAK, 0.88, 0.97, ya, yb, z - 0.48, z - 0.38, bev="klein")
    n = max(2, int((yb - ya) / 1.8) + 1)
    for i in range(n):
        y = ya + 0.1 + (yb - ya - 0.2) * i / (n - 1)
        p.beam(OAK, (0.02, y, z - 0.75), (0.8, y, z - 0.38), 0.07, 0.08)
        p.box(OAK, 0.0, 0.06, y - 0.05, y + 0.05, z - 0.85, z - 0.0)


def sign(p, c, y, z):
    """Uithangbord aan een smeedijzeren arm."""
    p.box(IRON, 0.0, 1.0, y - 0.02, y + 0.02, z, z + 0.04)
    p.beam(IRON, (0.0, y, z - 0.45), (0.6, y, z), 0.02, 0.02)
    for x in (0.45, 0.9):
        p.box(IRON, x - 0.006, x + 0.006, y - 0.006, y + 0.006, z - 0.14, z)
    p.box(OAK, 0.38, 0.97, y - 0.02, y + 0.02, z - 0.62, z - 0.14, bev="klein")


def kit_frame(p):
    return p.frame if p.frame is not None else Matrix.Identity(4)


def anchors(p, c, z, ys):
    """Smeedijzeren muurankers (vertikaal 'I'-anker) op balkhoogte. Bouwset: één soort per huis (lelie, S of staaf)."""
    if c.kit_on:
        kind = ("Lelie", "S", "Staaf")[int(c.id) % 3]
        for y in ys:
            c.kit.append((f"Anker_{kind}", kit_frame(p) @ Matrix.Translation((0.0, y, z)), (1.0, 1.0, 1.0)))
        return
    for y in ys:
        p.box(IRON, 0.0, 0.035, y - 0.025, y + 0.025, z - 0.28, z + 0.28)
        p.box(IRON, 0.0, 0.04, y - 0.04, y + 0.04, z - 0.03, z + 0.03)


def axes(span0, span1, n):
    return [span0 + (span1 - span0) * (i + 0.5) / n for i in range(n)]


def ground_layout(c, ya, yb):
    """Begane grond: (deur_y, deur_w, deur_h, deur_z0, [venster_y...], venster_w)."""
    W = yb - ya
    dw = {"staldeur": 2.0, "bovenlicht": 1.05}.get(c.door_kind, 0.95)
    if c.role == "herberg":
        dw = 1.4
    dw = min(dw, W - 0.8)
    z0 = 0.17 * c.steps
    dh = min(2.35 if c.door_kind == "bovenlicht" else 2.05, c.gf - z0 - 0.45)
    if c.door_kind == "staldeur":
        dh = min(2.5, c.gf - 0.35)
    if c.door_side == "l":
        dy = ya + 0.35 + dw / 2
        rest = (dy + dw / 2 + 0.45, yb - 0.25)
    elif c.door_side == "r":
        dy = yb - 0.35 - dw / 2
        rest = (ya + 0.25, dy - dw / 2 - 0.45)
    else:
        dy = (ya + yb) / 2
        rest = None
    wins = []
    ww = 0.0
    if rest is None:
        for side in ((ya + 0.25, dy - dw / 2 - 0.45), (dy + dw / 2 + 0.45, yb - 0.25)):
            if side[1] - side[0] > 0.8:
                ww = min(1.45, side[1] - side[0] - 0.2)
                wins.append((side[0] + side[1]) / 2)
    elif rest[1] - rest[0] > 0.8:
        n = max(1, int((rest[1] - rest[0]) / 1.9))
        ww = min(1.5, (rest[1] - rest[0]) / n - 0.35)
        wins = axes(rest[0], rest[1], n)
    return dy, dw, dh, z0, wins, ww


def ground_storey_openings(p, c, ya, yb, brick):
    """Deur, stoep, kelder, vensters en luifel op een bakstenen begane grond (frame op het gevelvlak)."""
    dy, dw, dh, z0, wins, ww = ground_layout(c, ya, yb)
    if c.steps:
        stoep(p, c, dy, dw, c.steps, STONE if c.rng.random() < 0.6 else c.brick)
    door(p, c, dy, dw, dh, c.door_kind, z0, brick=brick)
    if c.cellar:
        cellar(p, c, wins[0] if wins else dy + (1.4 if dy < 0 else -1.4), brick)
    wz = max(0.85, z0 + 0.6)
    wh = min(1.9, c.gf - wz - 0.5)
    for y in wins:
        window(p, c, y, wz, ww, wh, c.gs, shutters=True, brick=brick, open_p=0.5 if c.role == "herberg" else 0.35)
    if c.luifel and wins:
        luifel(p, c, ya + 0.1, yb - 0.1, c.gf - 0.18)
    return dy, dw


# --- vakwerk ----------------------------------------------------------------------------------------
def vakwerk_wall(p, c, ya, yb, z0, z1, posts, infill, rails=()):
    """Vakwerkwand in het gevelvlak: vulling 3-8 cm terug, eiken onder- en bovenregel, stijlen, regels."""
    p.box(infill, -0.08, -0.03, ya + 0.01, yb - 0.01, z0, z1, bev="klein")
    p.box(OAK, -0.04, 0.13, ya - 0.02, yb + 0.02, z0, z0 + 0.18)
    p.box(OAK, -0.04, 0.13, ya - 0.02, yb + 0.02, z1 - 0.18, z1)
    for i, y in enumerate(posts):
        hwp = 0.11 if i in (0, len(posts) - 1) else 0.085
        p.box(OAK, -0.04, 0.12, y - hwp, y + hwp, z0 + 0.16, z1 - 0.16)          # 2 cm in de regels (kromme balken sluiten)
        for zz in (z0 + 0.1, z1 - 0.1):                                          # toognagels van de pen-gatverbinding
            for dy in ((-0.035, 0.035) if hwp > 0.1 else (0.0,)):
                r = 0.011 + 0.003 * p.rng.random()
                yy, zp = y + dy + p.rng.uniform(-0.012, 0.012), zz + p.rng.uniform(-0.02, 0.02)
                p.cyl(BEAM, (0.1, yy, zp), (0.136 + 0.012 * p.rng.random(), yy, zp), r, segs=6)
    for (a, b, z) in rails:
        p.box(OAK, -0.04, 0.11, a, b, z - 0.07, z + 0.07, bev="klein")


def fieldstones(p, c, ya, yb, top, door_y, door_hw):
    """v3: rij(en) veldkeien tegen de gemetselde voet van een vakwerkgevel (bolle zwerfkeien, elk anders)."""
    r = c.rng3
    rows = 2 if top > 0.42 else 1
    zc = 0.02
    for row in range(rows):
        hgt = min(r.uniform(0.26, 0.4), top - zc + 0.02)
        y = ya + (0.12 if row else 0.0)
        while y < yb - 0.2:
            w = min(r.uniform(0.26, 0.55), yb - y)
            h = hgt * r.uniform(0.8, 1.0)
            yc = y + w / 2
            y += w * 0.94
            if abs(yc - door_y) < door_hw + w / 2:
                continue
            rx, cx = r.uniform(0.09, 0.14), 0.085 + r.uniform(-0.01, 0.02)
            pts = []
            for i in range(18):                                                  # punten op een bobbelige ellipsoïde
                u, t = r.uniform(-1, 1), r.uniform(0, 2 * math.pi)
                q = math.sqrt(1 - u * u)
                k = r.uniform(0.84, 1.0)
                pts.append((cx + rx * k * q * math.cos(t), yc + w / 2 * k * q * math.sin(t), zc + h / 2 + h / 2 * k * u))
            p.hull(STONE, pts, bev="klein")
        zc += hgt * 0.86


def timber_front(p, c):
    """Vakwerk- of baksteen/vakwerkvoorgevel met uitkragende verdiepingen, korbelen en een vakwerk-topgevel."""
    rng = c.rng
    hw, xf = c.hw, c.xf
    bays = max(2, int(round(c.W / rng.uniform(1.05, 1.45))))
    posts = [-hw + 0.1 + (c.W - 0.2) * i / bays for i in range(bays + 1)]
    bay = (c.W - 0.2) / bays
    dy = None
    # begane grond
    if c.role == "smidse":
        p.frame = None
        smithy_ground(p, c, xf)
    elif c.facade == "steen_vakwerk":
        p.frame = Matrix.Translation((xf, 0, 0))
        p.box(c.brick, -0.04, 0.0, -hw, hw, PLINTH, c.E if c.storeys == 1 else c.gf)   # (zijmuren lopen tot -4 cm door)
        dy, dw = ground_storey_openings(p, c, -hw, hw, brick=True)
        anchors(p, c, c.gf - 0.25, [-hw + 0.35, hw - 0.35])
    else:
        p.frame = Matrix.Translation((xf, 0, 0))
        plinth = rng.uniform(0.3, 0.55)
        p.box(c.brick, -0.04, 0.1, -hw, hw, PLINTH, plinth)                    # gemetselde voet
        dy, dw, dh, z0, wins, ww = ground_layout(c, -hw + 0.1, hw - 0.1)
        if c.veldkei:
            fieldstones(p, c, -hw + 0.04, hw - 0.04, plinth, dy, dw / 2 + (0.45 if c.steps else 0.12))
        keep = [y for i, y in enumerate(posts) if abs(y - dy) > dw / 2 + 0.18 or i in (0, len(posts) - 1)]
        zr = max(0.85, z0 + 0.6) - 0.07
        rails = [(a, b, zr) for a, b in zip(keep[:-1], keep[1:]) if not a < dy < b]
        vakwerk_wall(p, c, -hw, hw, plinth, c.E if c.storeys == 1 else c.gf, keep, c.infill, rails)   # 1 laag: tot de goot
        if c.steps:
            stoep(p, c, dy, dw, c.steps, STONE)
        door(p, c, dy, dw, dh, c.door_kind, z0)
        if c.cellar:
            cellar(p, c, wins[0] if wins else dy + (1.4 if dy < 0 else -1.4), False)
        wh = min(1.8, c.gf - zr - 0.55)
        for a, b in zip(keep[:-1], keep[1:]):
            if a < dy < b or b - a < 0.75:
                continue
            window(p, c, (a + b) / 2, zr + 0.07, min(1.45, b - a - 0.26), wh, c.gs, shutters=True)
        if c.luifel:
            luifel(p, c, -hw + 0.1, hw - 0.1, c.gf - 0.18)
    if c.role == "herberg":
        p.frame = None
        inn_extras(p, c, xf + 0.14, c.W, c.gf - 0.75, dy if dy is not None else 0.0)
    if c.sign and dy is not None:
        p.frame = Matrix.Translation((xf, 0, 0))
        sign(p, c, dy + (0.9 if dy < 0 else -0.9), c.gf + 0.55)
    # verdiepingen
    for k in range(1, c.storeys):
        z0, z1 = c.floors[k]
        if k == c.storeys - 1:
            z1 = c.E
        jx = c.jets[k]
        dj = jx - c.jets[k - 1]
        if dj > 0.05:                                                           # uitkraging: balkkoppen + korbelen
            p.frame = Matrix.Translation((xf + c.jets[k - 1], 0, 0))
            if c.kit_on:                                                        # bouwset: karnis-korbelen, afgeronde koppen
                for y in posts:
                    c.kit.append(("Korbeel", kit_frame(p) @ Matrix.Translation((0.0, y, z0)),
                                  ((dj + 0.02) / kit.KOR_D, 1.0, 1.0)))
                for i in range(bays * 2 + 1):
                    y = -hw + 0.1 + (c.W - 0.2) * i / (bays * 2)
                    c.kit.append(("Balkkop", kit_frame(p) @ Matrix.Translation((0.0, y, z0 - 0.02)),
                                  ((dj + 0.2) / kit.BK_L, 1.0, 1.0)))
            else:
                for y in posts:
                    p.hull(OAK, [(x, y + s * 0.08, z) for s in (-1, 1) for x, z in ((0.0, z0 - 0.75), (0.1, z0 - 0.75),
                                                                                   (0.0, z0), (dj + 0.02, z0),
                                                                                   (dj + 0.02, z0 - 0.18))])
                for i in range(bays * 2 + 1):
                    y = -hw + 0.1 + (c.W - 0.2) * i / (bays * 2)
                    p.box(OAK, -0.1, dj + 0.1, y - 0.07, y + 0.07, z0 - 0.02, z0 + 0.16, bev="klein")
            p.box(OAK, -0.05, dj + 0.06, -hw - 0.02, hw + 0.02, z0 + 0.16, z0 + 0.3)
            p.box(OAK, -0.08, dj - 0.03, -hw + 0.01, hw - 0.01, z0, z0 + 0.16, bev="klein")   # dicht achter de balkkoppen
        if jx > 0.01:                                                           # zijkant van de uitkraging dicht (hele diepte)
            p.frame = Matrix.Translation((xf, 0, 0))
            for s in (-1, 1):
                p.box(OAK, -0.04, jx, s * hw - 0.05 if s > 0 else s * hw, s * hw if s > 0 else s * hw + 0.05, z0 - 0.02, z1)
        p.frame = Matrix.Translation((xf + jx, 0, 0))
        zr = z0 + 0.3 + 0.62
        rails = [(a, b, zr) for a, b in zip(posts[:-1], posts[1:])]
        vakwerk_wall(p, c, -hw, hw, z0 + (0.16 if dj > 0.05 else 0.0), z1, posts, c.infill, rails)
        pattern = rng.choice(["alle", "om", "alle"]) if bays > 2 else "alle"
        for i, (a, b) in enumerate(zip(posts[:-1], posts[1:])):
            mid = (a + b) / 2
            if c.role == "pakhuis" and abs(mid) < bay * 0.6:
                door(p, c, mid, min(1.2, b - a - 0.25), min(1.7, z1 - zr - 0.35), "staldeur", zr + 0.07)
                continue
            if pattern == "om" and i % 2 == 1:
                if rng.random() < 0.6:                                          # schoor in een dicht vak
                    p.beam(OAK, (0.04, a + 0.08, zr + 0.07), (0.04, b - 0.08, z1 - 0.2), 0.13, 0.15)
                continue
            window(p, c, mid, zr + 0.07, min(1.3, b - a - 0.28), min(1.45, z1 - zr - 0.45), c.us, shutters=c.shut_up)
    # topgevel van vakwerk
    jx = c.jets[-1] + c.gable_jet
    if c.gable_jet > 0.05:
        p.frame = Matrix.Translation((xf + c.jets[-1], 0, 0))
        p.box(OAK, -0.05, c.gable_jet + 0.06, -hw - 0.02, hw + 0.02, c.E - 0.02, c.E + 0.2)
        for y in posts:
            p.box(OAK, -0.08, c.gable_jet + 0.08, y - 0.07, y + 0.07, c.E - 0.2, c.E - 0.02)
    p.frame = Matrix.Translation((xf + jx, 0, 0))
    E, top = c.E, c.E + c.rh
    p.poly_prism(c.infill, [(-hw, E), (hw, E), (0.0, top)], -0.08, -0.03, bev="klein")
    p.box(OAK, -0.04, 0.13, -hw - 0.02, hw + 0.02, E, E + 0.2)
    for s in (-1, 1):                                                           # sporen langs de gevelrand
        p.beam(OAK, (0.04, s * (hw - 0.06), E + 0.15), (0.04, 0.0, top - 0.12), 0.18, 0.16)
    p.box(OAK, -0.04, 0.12, -0.09, 0.09, E + 0.2, top - 0.2)                    # makelaar
    zc = E + c.rh * 0.42
    hwc = hw * (1 - 0.42) - 0.05
    p.box(OAK, -0.04, 0.105, -hwc, hwc, zc - 0.08, zc + 0.08)                    # hanenbalk
    if c.rh > 3.0 and (c.W <= 6.5 or c.role == "pakhuis"):                 # schoren (niet door de zijvensters)
        for s in (-1, 1):
            p.beam(OAK, (0.04, s * hw * 0.55, E + 0.2), (0.04, s * 0.12, zc - 0.08), 0.12, 0.14)
    if c.role == "pakhuis":
        door(p, c, 0.0, 1.0, min(1.5, zc - E - 0.55), "staldeur", E + 0.3)
        hoist(p, c, top)
    else:
        if c.W > 6.5:
            for s in (-1, 1):
                window(p, c, s * (hw * 0.36 + 0.1), E + 0.35, 0.75, min(1.0, zc - E - 0.6), c.us, shutters=c.shut_up)
        window(p, c, 0.0 if c.W <= 6.5 else 0.0, zc + 0.15, min(0.8, hwc), min(0.9, c.rh * 0.3), "enkel")
    p.frame = None
    return xf + jx


def hoist(p, c, top):
    """Hijsbalk onder de nok met schoor, haak en een klein afdak (frame op de topgevel)."""
    z = top - 1.0
    p.box(OAK, -0.3, 1.0, -0.1, 0.1, z - 0.12, z + 0.12)
    p.beam(OAK, (0.02, 0, z - 0.85), (0.6, 0, z - 0.1), 0.12, 0.12)
    p.box(IRON, 0.88, 0.9, -0.01, 0.01, z - 0.45, z - 0.12)
    p.box(IRON, 0.86, 0.92, -0.03, 0.03, z - 0.5, z - 0.45)
    for s in (-1, 1):
        p.hull(OAK, [(x, s * yy, zz) for x in (0.0, 1.1) for yy, zz in ((0.0, z + 0.55), (0.35, z + 0.2), (0.0, z + 0.5), (0.35, z + 0.16))],
               bev="klein")


# --- baksteen ---------------------------------------------------------------------------------------
def brick_front(p, c):
    """Bakstenen trapgevel / trapgevel met lisenen / puntgevel met natuurstenen vlechting."""
    rng = c.rng
    hw, xf, E, rh = c.hw, c.xf, c.E, c.rh
    top = E + rh
    p.frame = Matrix.Translation((xf, 0, 0))
    p.box(c.brick, -T_WALL, 0.0, -hw, hw, PLINTH, E)
    p.box(STONE if rng.random() < 0.5 else c.brick, -0.02, 0.05, -hw, hw, -0.3, 0.3, bev="mid")   # trasraam/plint
    speklagen = rng.random() < 0.3
    if c.facade == "puntgevel":
        p.poly_prism(c.brick, [(-hw, E - 0.01), (hw, E - 0.01), (0.0, top + 0.25)], -T_WALL, 0.0)
        for s in (-1, 1):                                                      # vlechting met zandstenen afdekking
            p.beam(STONE, (-T_WALL / 2, s * (hw + 0.04), E + 0.05), (-T_WALL / 2, 0.0, top + 0.3), T_WALL + 0.1, 0.16)
            ya, yb = sorted((s * hw, s * (hw - 0.45)))
            p.box(STONE, -T_WALL - 0.04, 0.08, ya, yb, E - 0.25, E + 0.12)      # aanzetstuk
        p.box(STONE, -T_WALL - 0.04, 0.06, -0.22, 0.22, top + 0.2, top + 0.65)   # topstuk
        p.hull(STONE, [(x, y, top + 0.65) for x in (-T_WALL - 0.04, 0.06) for y in (-0.22, 0.22)] + [(-T_WALL / 2, 0, top + 1.0)])
    else:
        steps = max(3, min(7, int(rh / rng.uniform(0.9, 1.3))))
        # treden zonder overlappende (coplanaire) vlakken: romp per trede + opstandjes opzij + zandstenen afdekking
        for i in range(steps):
            z0, zn = E + rh * i / steps, E + rh * (i + 1) / steps
            half, half_n = hw * (1 - i / steps), hw * (1 - (i + 1) / steps)
            if i == steps - 1:
                p.box(c.brick, -T_WALL, 0.0, -half, half, z0, zn + 0.26)
                p.box(STONE, -T_WALL - 0.04, 0.05, -half - 0.03, half + 0.03, zn + 0.26, zn + 0.35)
                continue
            p.box(c.brick, -T_WALL, 0.0, -half, half, z0, zn)
            for s in (-1, 1):
                ya, yb = sorted((s * half_n, s * half))
                p.box(c.brick, -T_WALL, 0.0, ya, yb, zn, zn + 0.26)
                ya, yb = sorted((s * (half + 0.03), s * (half_n - 0.04)))
                p.box(STONE, -T_WALL - 0.04, 0.05, ya, yb, zn + 0.26, zn + 0.35)  # zandstenen afdekking per trede
        if rng.random() < 0.4:                                                 # pinakel op de top
            zt = E + rh + 0.35
            hh = hw / steps
            p.hull(STONE, [(x, y, zt) for x in (-T_WALL, 0.0) for y in (-hh * 0.5, hh * 0.5)] + [(-T_WALL / 2, 0.0, zt + 0.8)])
    n_ax = max(1, int(round(c.W / rng.uniform(1.7, 2.3))))
    n_win = max(1, min(n_ax, int(round(c.W / 2.7))))                           # ronde 3: minder vensterassen dan lisenen
    if c.facade == "trapgevel_lisenen":                                       # lisenen (spaarvelden) tot in de top
        z_l0 = c.gf if rng.random() < 0.6 else 0.3
        for i in range(n_ax + 1):
            y = -hw + 0.2 + (c.W - 0.4) * i / n_ax
            zmax = E + rh * (1 - abs(y) / hw) - 0.45
            if zmax - z_l0 < 1.0:
                continue
            p.box(c.brick, 0.0, 0.055, y - 0.16, y + 0.16, z_l0, zmax)
        for k in range(1, c.storeys):
            p.box(c.brick, 0.0, 0.045, -hw + 0.2, hw - 0.2, c.floors[k][0] - 0.25, c.floors[k][0] - 0.05)
    if speklagen:
        for z in [c.floors[k][0] for k in range(1, c.storeys)] + [E]:
            p.box(STONE, 0.0, 0.03, -hw, hw, z - 0.07, z + 0.07, bev="klein")
    # begane grond
    dy, dw = ground_storey_openings(p, c, -hw, hw, brick=True)
    if c.role == "herberg":
        p.frame = None
        inn_extras(p, c, xf, c.W, c.gf + 0.2, dy)
        p.frame = Matrix.Translation((xf, 0, 0))
    if c.sign:
        sign(p, c, dy + (0.9 if dy < 0 else -0.9), c.gf + 0.55)
    # verdiepingen
    axs = axes(-hw, hw, n_win)
    ww = min(1.15, c.W / n_win - 0.9)
    for k in range(1, c.storeys):
        z0, z1 = c.floors[k]
        if k == c.storeys - 1:
            z1 = c.E
        anchors(p, c, z0 - 0.15, [-hw + 0.3, hw - 0.3] + ([0.0] if c.W > 6 else []))
        for y in axs:
            if c.role == "pakhuis" and abs(y) < c.W / n_win * 0.6:
                door(p, c, y, 1.1, min(1.7, z1 - z0 - 0.9), "staldeur", z0 + 0.7, brick=True)
                continue
            window(p, c, y, z0 + 0.8, ww, min(1.35, z1 - z0 - 1.2), c.us, shutters=c.shut_up, brick=True)
    anchors(p, c, E - 0.2, [-hw + 0.3, hw - 0.3])
    # topgevel: zandstenen band op de goothoogte, spaarnissen, vensters in 2-3 rijen, ankers
    p.box(STONE, 0.0, 0.04, -hw, hw, E - 0.06, E + 0.08, bev="klein")
    n_open0 = len(c.openings)
    if c.role == "pakhuis":
        door(p, c, 0.0, 1.0, 1.5, "staldeur", E + 0.4, brick=True)
        hoist(p, c, top)
    else:
        z1r = E + 0.45
        h1 = min(1.15, rh * 0.3)
        half1 = hw * (1 - (z1r + h1 + 0.3 - E) / rh)                           # halve breedte van de top op die hoogte
        if half1 >= 0.6:
            n1 = max(1, min(2, int((2 * half1 - 0.4) / 2.2)))
            for y in axes(-half1 + 0.2, half1 - 0.2, n1):
                window(p, c, y, z1r, 0.75, h1, c.us, shutters=c.shut_up, brick=True)
            anchors(p, c, z1r + h1 + 0.25, [-half1 + 0.15, half1 - 0.15] if half1 > 0.8 else [])
        else:
            window(p, c, 0.0, E + 0.3, 0.6, min(0.8, rh * 0.3), "enkel", brick=True)
        if rh > 3.2:
            z2r = E + rh * 0.5
            h2 = min(0.95, rh * 0.2)
            half2 = hw * (1 - (z2r + h2 + 0.25 - E) / rh)
            n2 = 2 if half2 > 1.3 else 1
            for y in axes(-half2 + 0.15, half2 - 0.15, n2):
                window(p, c, y, z2r, 0.65, h2, "tweelicht" if n2 == 2 else "enkel", brick=True)
        if rh > 5.0:
            window(p, c, 0.0, E + rh * 0.76, 0.5, min(0.7, rh * 0.12), "enkel", brick=True, streak=False)
    if c.gable_niches and c.facade != "trapgevel_lisenen":                    # spaarvelden: lisenen alleen in de top
        n_n = max(2, int(round(c.W / 1.6)))                                   # (v3: onderbroken bij de vensters)
        for i in range(1, n_n):
            y = -hw + c.W * i / n_n
            zmax = E + rh * (1 - abs(y) / hw) - 0.5
            if zmax - E <= 1.0:
                continue
            blocks = sorted((oz0 - 0.15, oz1 + 0.25) for (_, oy0, oy1, oz0, oz1, _) in c.openings[n_open0:]
                            if oy0 - 0.2 < y + 0.13 and oy1 + 0.2 > y - 0.13)
            za = E + 0.08
            for (b0, b1) in blocks + [(zmax, zmax)]:
                if min(b0, zmax) - za > 0.4:
                    p.box(c.brick, 0.0, 0.05, y - 0.13, y + 0.13, za, min(b0, zmax))
                za = max(za, b1)
    p.frame = None
    return xf


# --- zijkant, achterkant, achterhuis ------------------------------------------------------------------
def side_frame(c, s):
    """Frame op de zijmuur (s = -1: -Y, +1: +Y); lokale y = -s * x (huis)."""
    return Matrix.Translation((0, s * c.hw, 0)) @ Matrix.Rotation(math.radians(90 * s), 4, "Z")


def side_openings(p, c, s, x0, x1):
    """Vrije zijmuur: vensters op elke laag, soms een zijdeur, ankers op balkhoogte; bij vakwerkhuizen vaak vakwerk
    boven de begane grond (de bakstenen zijmuur stopt dan op de verdiepingsvloer, zie house_one)."""
    rng, rng2 = c.rng, c.rng2
    L = x1 - x0
    n = max(1, int((L - 1.0) / 2.6))
    if L < 2.5:
        return
    p.frame = side_frame(c, s)
    xs = axes(x0 + 0.6, x1 - 0.6, n)
    chim_x = c.chim[0] if c.chim and c.chim[1] * s > 0.1 else None
    vak = c.side_vak_on.get(s, False)
    for i, x in enumerate(xs):
        if chim_x is not None and abs(x - chim_x) < 1.2:
            continue
        u = -s * x
        room = min(x - x0, x1 - x) - 0.6                                         # ruimte voor een opengeklapt luik
        op = 0.35 if room > 0.75 else 0.0
        for k in range(c.storeys):
            z0, z1 = c.floors[k]
            if k == c.storeys - 1:
                z1 = c.E
            if k == 0:
                if i == 0 and (c.expo.get("zijdeur") == ("l" if s < 0 else "r") or (L > 9 and rng.random() < 0.4)):
                    door(p, c, u, 0.9, min(2.0, c.gf - 0.4), rng.choice(["plank", "onderdeur"]), brick=True)
                    continue
                if len(xs) > 1 and c.rng3.random() > c.win_keep + 0.2:           # ronde 3: ook dichte muurvakken
                    continue
                window(p, c, u, 0.95, 1.0, min(1.45, c.gf - 1.4), c.gs, shutters=True, brick=True, open_p=op)
            elif vak:
                continue                                                         # vensters komen in het vakwerk
            elif rng2.random() < c.win_keep:
                window(p, c, u, z0 + 0.75, 0.95, min(1.3, z1 - z0 - 1.15), c.us, shutters=c.shut_up, brick=True, open_p=op)
    if not vak:
        # 2026-11-25 (gebouwen v2, controle): een anker aan elke balk, niet alleen aan de uiteinden: rijen muurankers in
        # de zijgevel zijn typisch voor Hattem/Zwolle (balkafstand 1,1-1,6 m per huis, uit een hash: geen rng-verschuiving).
        # Niet over een venster/deur (uitsparing in dezelfde gevel, marge 0,12 m).
        step = 1.1 + 0.5 * random.Random(int(c.id) * 613 + 5).random()
        n_a = max(1, int(round((x1 - x0 - 0.7) / step)))
        fr_i = frame_inv_of(p.frame)
        for k in range(1, c.storeys):
            za = c.floors[k][0] - 0.15
            ys = [-s * (x0 + 0.35 + (x1 - x0 - 0.7) * i / n_a) for i in range(n_a + 1)]
            ys = [y for y in ys if not any(_same_frame(fr_i, Mo) and oy0 - 0.12 < y + 0.05 and oy1 + 0.12 > y - 0.05
                                           and oz0 - 0.12 < za + 0.3 and oz1 + 0.12 > za - 0.3
                                           for (Mo, oy0, oy1, oz0, oz1, _) in c.openings)]
            anchors(p, c, za, ys)
    else:                                                                        # vakwerk op de verdiepingen
        u0, u1 = sorted((-s * x0, -s * x1))
        nb = max(2, int(round((u1 - u0) / 1.3)))
        posts = [u0 + (u1 - u0) * i / nb for i in range(nb + 1)]
        for k in range(1, c.storeys):
            z0, z1 = c.floors[k]
            if k == c.storeys - 1:
                z1 = c.E
            zr = z0 + 0.9
            vakwerk_wall(p, c, u0, u1, z0, z1, posts, c.infill, [(a, b, zr) for a, b in zip(posts[:-1], posts[1:])])
            for j, (a, b) in enumerate(zip(posts[:-1], posts[1:])):
                if j % 2 == (k % 2) and b - a > 0.8:
                    window(p, c, (a + b) / 2, zr + 0.07, min(1.1, b - a - 0.3), min(1.3, z1 - zr - 0.45), c.us, shutters=c.shut_up)
                elif rng2.random() < 0.5:
                    p.beam(OAK, (0.04, a + 0.08, zr + 0.07), (0.04, b - 0.08, z1 - 0.2), 0.13, 0.15)
    p.frame = None


def back_openings(p, c, xb, E):
    """Achtergevel (vlak bij x = xb, naar -X): achterdeur en vensters."""
    rng = c.rng
    hw = c.hw
    p.frame = Matrix.Translation((xb, 0, 0)) @ Matrix.Rotation(math.pi, 4, "Z")
    hgf = E if E < 4 else c.gf
    dy = rng.uniform(-hw + 0.9, hw - 0.9) if c.W > 2.2 else 0.0
    door(p, c, dy, 0.9, min(2.0, hgf - 0.4), rng.choice(["plank", "onderdeur", "onderdeur"]), brick=True)
    for y in [y for y in axes(-hw, hw, max(1, int(c.W / 2.2))) if abs(y - dy) > 1.1]:
        window(p, c, y, 0.95, 0.95, min(1.4, hgf - 1.5), c.gs, shutters=True, brick=True)
    if E > 4:
        for k in range(1, c.storeys):
            z0, z1 = c.floors[k]
            for y in axes(-hw, hw, max(1, int(c.W / 2.6))):
                if rng.random() < c.win_keep - 0.1:
                    window(p, c, y, z0 + 0.75, 0.9, min(1.25, z1 - z0 - 1.15), c.us, brick=True)
    p.frame = None


def annex(p, c):
    """Achterhuis: lager, eigen zadeldak (pannen of riet), achterdeur en venster."""
    hw = c.hw
    x0, x1 = -c.L / 2, c.xb
    E2 = c.annex_E
    rh2 = hw * math.tan(math.radians(c.annex_pitch))
    for s in (-1, 1):
        p.box(c.brick, x0, x1, s * hw - (T_WALL if s > 0 else 0), s * hw + (0 if s > 0 else T_WALL), PLINTH, E2)
    p.box(c.brick, x0, x0 + T_WALL, -hw + T_WALL, hw - T_WALL, PLINTH, E2)
    p.poly_prism(c.brick, [(-hw, E2 - 0.01), (hw, E2 - 0.01), (0.0, E2 + rh2)], x0, x0 + T_WALL)
    kind = c.roof if c.rng.random() < 0.5 else "pannen"
    base = 0.35 if kind == "riet" else 0.2
    roof_planes(p, c, x0 - min(0.3 if kind == "riet" else 0.12, c.over_back), x1 + 0.2, E2, rh2, kind,
                (min(base, c.over_l), min(base, c.over_r)), hip=False)
    if c.expo["b"]:
        back_openings(p, c, x0, E2)
    for s, k in ((-1, "l"), (1, "r")):
        if c.expo[k] and x1 - x0 > 3.0:
            p.frame = side_frame(c, s)
            window(p, c, -s * (x0 + x1) / 2, 0.95, 0.9, min(1.3, E2 - 1.4), c.gs, shutters=True, brick=True)
            p.frame = None


# --- dak ---------------------------------------------------------------------------------------------
def roof_planes(p, c, x0, x1, E, rh, kind, over, hip):
    """Zadeldak; `over` = overstek opzij, één getal of (links, rechts). Geeft (gy, gz) per zijde terug."""
    hw = c.hw
    mat = REED if kind == "riet" else TILE
    thick = 0.4 if kind == "riet" else 0.07
    slope = math.atan2(rh, hw)
    ov = over if isinstance(over, tuple) else (over, over)
    gys = {-1: hw + ov[0] * math.cos(slope), 1: hw + ov[1] * math.cos(slope)}
    gzs = {-1: E - ov[0] * math.sin(slope), 1: E - ov[1] * math.sin(slope)}
    top = E + rh + thick * 0.5
    xr = x0
    if hip:                                                                     # schild (wolfseind) achter
        xr = x0 + max(gys.values()) * 0.95
        p.roof_plane(mat, [(x0, -gys[-1], gzs[-1]), (x0, gys[1], gzs[1]), (xr, 0.0, top)], thick)
        if kind == "riet":
            for s in (-1, 1):
                p.cyl(REED, (x0 + 0.2, s * (gys[s] - 0.2), gzs[s] + 0.12), (xr + 0.1, 0.0, top - 0.08), 0.2, segs=8)
    for s in (-1, 1):
        gy, gz = gys[s], gzs[s]
        pts = [(x0, s * gy, gz), (x1, s * gy, gz), (x1, 0.0, top), (xr, 0.0, top)] if hip else \
              [(x0, s * gy, gz), (x1, s * gy, gz), (x1, 0.0, top), (x0, 0.0, top)]
        p.roof_plane(mat, pts, thick)
        if kind == "riet":                                                      # v3 ronde 3: bolle, dikke dakvoet
            cs, sn = math.cos(slope), math.sin(slope)
            cy, cz = gy - 0.1 * cs - 0.2 * sn, gz + 0.1 * sn - 0.2 * cs
            p.cyl(REED, (x0 + 0.03, s * cy, cz), (x1 - 0.03, s * cy, cz), 0.245, segs=10)
    if kind == "riet":
        r = 0.34 if c.ridge_cap else 0.26
        p.cyl(REED, (xr - 0.05, 0.0, top - r * 0.55), (x1 + 0.02, 0.0, top - r * 0.55), r, segs=12)
    else:
        p.cyl(TILE, (x0, 0.0, top - 0.02), (x1, 0.0, top - 0.02), 0.13, segs=10)
    return gys, gzs, top, thick


def verge(p, x, gys, gzs, top, thick, h=0.28):
    """Windveren langs de gevelrand van een overstekend dak."""
    for s in (-1, 1):
        gy, gz = gys[s], gzs[s]
        a = Vector((x, s * gy, gz - 0.02))
        b = Vector((x, 0.0, top - thick - 0.02))
        dz = Vector((0, 0, -h))
        p.hull(OAK, [q + Vector((dx, 0, 0)) for q in (a, b, a + dz, b + dz) for dx in (0.0, 0.05)])


def roof_main(p, c, x_front, timber):
    hw = c.hw
    kind = c.roof
    x0 = c.xb - (c.over_back if c.annex == 0 else (0.3 if kind == "riet" else 0.12))
    x1 = x_front + c.over_front if timber else c.xf - T_WALL + 0.02
    c.rx0, c.rx1 = x0, x1
    gys, gzs, top, thick = roof_planes(p, c, x0, x1, c.E, c.rh, kind, (c.over_l, c.over_r), c.hip)
    if timber:
        verge(p, x1 - 0.05, gys, gzs, top, thick)
    if not c.hip and kind == "riet" and c.annex == 0 and c.over_back > 0.15:
        verge(p, x0 + 0.02, gys, gzs, top, thick, 0.25)
    if c.gutter:                                                                # houten bakgoot met spuwer
        for s in (-1, 1):
            if (c.over_l if s < 0 else c.over_r) < 0.15:                        # geen ruimte (buurpand)
                continue
            gy, gz = gys[s], gzs[s]
            yo, yi = s * (gy + 0.04), s * (gy - 0.14)
            zb = gz - 0.2
            p.box(OAK, x0 + 0.05, x1 - 0.05, yi, yo, zb, zb + 0.03)
            p.box(OAK, x0 + 0.05, x1 - 0.05, yo - s * 0.03, yo, zb, zb + 0.16)
            p.box(OAK, x0 + 0.05, x1 - 0.05, yi, yi + s * 0.03, zb, zb + 0.1)
            for k in range(max(2, int((x1 - x0) / 1.5))):
                xx = x0 + 0.4 + k * 1.5
                if xx < x1 - 0.2:
                    p.box(IRON, xx - 0.015, xx + 0.015, yi, yo + s * 0.01, zb - 0.01, zb + 0.17)
            xe = x1 - 0.05 if c.rng.random() < 0.6 else x0 + 0.05                   # spuwer aan één eind
            d = 1 if xe > 0 else -1
            p.box(OAK, xe, xe + d * 0.5, yi + s * 0.02, yo - s * 0.04, zb - 0.04, zb + 0.08)
    for (xd, s, wd) in c.dormers:
        dormer(p, c, xd, s, wd)
    if c.chim:
        cx, cy, sx, sy = c.chim
        roof_z = c.E + c.rh * (1 - abs(cy) / hw)
        topc = max(roof_z + 1.1, c.E + c.rh + (0.7 if abs(cy) < 0.1 else 0.0))
        chimney(p, c, cx, cy, sx, sy, c.E - 1.0, topc)


def chimney(p, c, cx, cy, sx, sy, z0, topc):
    p.box(c.brick, cx - sx, cx + sx, cy - sy, cy + sy, z0, topc - 0.32)
    if c.kit_on:                                                                # bouwset: kop met rollagen en afdekplaat
        hood = c.rng.random() < 0.35
        nm = "Schoorsteenkop_" + c.brick.split("_")[-1] + ("_Kap" if hood else "_Plaat")
        c.kit.append((nm, kit_frame(p) @ Matrix.Translation((cx, cy, topc - 0.32)), (sx / kit.SCH, sy / kit.SCH, 1.0)))
        c.soot.append((Vector((cx, cy, topc + 0.1)), 1.5 + (0.6 if c.role in ("herberg", "smidse") else 0.0), 1.0))
        c.xcuts += [cx - sx - 0.5, cx + sx + 0.5]
        return
    p.box(c.brick, cx - sx - 0.06, cx + sx + 0.06, cy - sy - 0.06, cy + sy + 0.06, topc - 0.32, topc - 0.18)
    p.box(c.brick, cx - sx - 0.03, cx + sx + 0.03, cy - sy - 0.03, cy + sy + 0.03, topc - 0.18, topc)
    if c.rng.random() < 0.35:                                                   # kapje tegen inregenen
        for dx in (-1, 1):
            xm = cx + dx * (sx - 0.06)
            p.box(c.brick, xm - 0.06, xm + 0.06, cy - sy + 0.02, cy + sy - 0.02, topc, topc + 0.3)
        p.box(STONE, cx - sx - 0.05, cx + sx + 0.05, cy - sy - 0.05, cy + sy + 0.05, topc + 0.3, topc + 0.38)
    c.soot.append((Vector((cx, cy, topc + 0.1)), 1.5 + (0.6 if c.role in ("herberg", "smidse") else 0.0), 1.0))
    c.xcuts += [cx - sx - 0.5, cx + sx + 0.5]


def dormer(p, c, xd, s, wd):
    """Dakkapel (hijsluik/venster) op het dakvlak aan kant s, tegen de dakvoet."""
    hw, E = c.hw, c.E
    hd = 1.5 if c.role == "pakhuis" else 1.25
    yf = s * (hw - 0.05)
    depth = (hd + 0.6) * hw / c.rh + 0.3
    yb = s * (hw - 0.05 - depth)
    p.box(OAK, xd - wd / 2, xd + wd / 2, yf, yb, E - 0.3, E + hd)
    p.frame = Matrix.Translation((xd, yf, 0)) @ Matrix.Rotation(math.radians(90 * s), 4, "Z")
    if c.role == "pakhuis":
        door(p, c, 0.0, min(1.0, wd - 0.35), hd - 0.35, "staldeur", E + 0.05)
    else:
        window(p, c, 0.0, E + 0.15, wd - 0.45, hd - 0.4, "tweelicht", streak=False)
    p.frame = None
    mat = REED if c.roof == "riet" else TILE
    thick = 0.25 if c.roof == "riet" else 0.06
    rr = (wd / 2 + 0.2) * math.tan(math.radians(48))
    ye = yf + s * (0.25 if c.roof == "riet" else 0.12)
    for side in (-1, 1):
        xa = xd + side * (wd / 2 + 0.2)
        p.roof_plane(mat, [(xa, ye, E + hd - 0.1), (xa, yb, E + hd - 0.1), (xd, yb, E + hd + rr), (xd, ye, E + hd + rr)], thick)
    p.hull(OAK, [(xd + side * wd / 2, yf + s * dy, E + hd) for side in (-1, 1) for dy in (0.0, 0.04)] +
           [(xd, yf + s * dy, E + hd + rr - 0.12) for dy in (0.0, 0.04)])       # driehoek boven het kozijn
    c.xcuts += [xd - wd / 2 - 0.3, xd + wd / 2 + 0.3]


# --- rollen: smidse en herberg ---------------------------------------------------------------------
def smithy_ground(p, c, xf):
    """Smidse: open werkplaats op de begane grond (4,5 m diep) met haard, kap, plafond, luiken als luifel en toonbank,
    en een hoefstal (travalje) op straat om paarden te beslaan."""
    W, gf = c.W, c.gf
    hw = W / 2
    depth = 4.5
    xb = xf - depth
    p.box(c.brick, xb, xb + 0.25, -hw, hw, PLINTH, gf)                          # achterwand werkplaats
    p.box(LOAM, xb, xf, -hw, hw, -0.3, 0.03)                                   # aangestampte vloer
    for i in range(int(depth / 0.6)):                                          # balken + plafond
        x = xb + 0.3 + i * 0.6
        p.box(OAK, x - 0.08, x + 0.08, -hw, hw, gf - 0.45, gf - 0.25)
    p.box(OAK, xb, xf, -hw, hw, gf - 0.25, gf - 0.2)
    p.box(c.brick, xb + 0.25, xb + 1.45, -0.8, 0.8, 0.0, 0.8)                   # haard
    p.box(LOAM, xb + 0.35, xb + 1.25, -0.55, 0.55, 0.8, 0.86)                  # vuurbed (as)
    p.hull(c.brick, [(xb + 0.25, s * 1.0, 1.9) for s in (-1, 1)] + [(xb + 1.65, s * 1.0, 1.9) for s in (-1, 1)] +
           [(xb + 0.25, s * 0.4, gf - 0.45) for s in (-1, 1)] + [(xb + 0.7, s * 0.4, gf - 0.45) for s in (-1, 1)])
    p.box(c.brick, xb + 1.45, xb + 1.75, -1.05, 1.05, 1.75, 1.9)                # rand van de kap
    p.box(OAK, xb + 2.2, xb + 2.6, -0.2, 0.2, 0.0, 0.55)                         # aambeeldblok
    p.box(IRON, xb + 2.1, xb + 2.7, -0.13, 0.13, 0.55, 0.75)                    # aambeeld
    p.box(OAK, xb + 0.4, xb + 1.0, 1.0, 1.6, 0.0, 0.5)                           # blusbak
    p.box(c.brick, xf - T_WALL, xf, -hw, hw, PLINTH, 0.04)
    post = 0.22
    for y in (-hw + post / 2, hw - post / 2):
        p.box(OAK, xf - 0.04, xf + 0.14, y - post / 2, y + post / 2, 0.0, gf)
    p.box(OAK, xf - 0.04, xf + 0.18, -hw, hw, gf - 0.3, gf)
    zt = gf - 0.3
    p.hull(OAK, [(x, y, z) for y in (-hw + 0.25, hw - 0.25) for x, z in ((xf + 0.15, zt), (xf + 0.15, zt + 0.05),
                                                                        (xf + 1.15, zt - 0.45), (xf + 1.15, zt - 0.4))])
    for y in (-hw + 0.4, hw - 0.4):                                            # schoren onder de luifel
        p.beam(OAK, (xf + 0.16, y, 1.6), (xf + 1.1, y, zt - 0.42), 0.06, 0.07)
    p.box(OAK, xf + 0.14, xf + 0.8, 0.15, hw - 0.25, 0.85, 0.9)                  # toonbank
    p.box(OAK, xf + 0.7, xf + 0.76, 0.2, 0.26, 0.0, 0.85)
    p.box(OAK, xf + 0.7, xf + 0.76, hw - 0.36, hw - 0.3, 0.0, 0.85)
    x0, x1, y0, y1 = xf + 1.6, xf + 4.0, hw - 0.7, hw + 0.3                      # hoefstal (travalje) op straat
    for x in (x0, x1):
        for y in (y0, y1):
            p.box(OAK, x - 0.08, x + 0.08, y - 0.08, y + 0.08, 0.0, 2.1)
    for y in (y0, y1):
        for z in (0.95, 1.95):
            p.box(OAK, x0 - 0.1, x1 + 0.1, y - 0.06, y + 0.06, z, z + 0.12)
    for x in (x0, x1):
        p.box(OAK, x - 0.06, x + 0.06, y0 - 0.1, y1 + 0.1, 1.95, 2.07)
    # botsing (2026-11-27, feedback 36: de speler liep door de hoefstal): de twee lange zijden met regels als wand
    c.extra_coll = getattr(c, "extra_coll", []) + [(x0 - 0.1, x1 + 0.1, y - 0.1, y + 0.1, 0.0, 2.1) for y in (y0, y1)]
    c.chim_smithy = (xb + 0.5, 0.0, 0.5, 0.65, gf - 0.45)                       # brede schoorsteen boven de haard
    c.soot += [(Vector((xb + 0.8, 0.0, 1.6)), 2.4, 1.0), (Vector((xf, 0.0, gf - 0.2)), 1.7, 0.65)]


def inn_extras(p, c, xf, W, z_beam, door_y):
    """Herberg: uithangbord aan een eiken arm met schoor, een krans (hier wordt geschonken) en een bank."""
    hw = W / 2
    y0 = hw - 0.45
    p.box(OAK, xf, xf + 1.7, y0 - 0.05, y0 + 0.05, z_beam, z_beam + 0.1)
    p.beam(OAK, (xf + 0.03, y0, z_beam - 0.9), (xf + 1.12, y0, z_beam + 0.02), 0.08, 0.07)
    for x in (xf + 0.75, xf + 1.45):
        p.box(IRON, x - 0.01, x + 0.01, y0 - 0.01, y0 + 0.01, z_beam - 0.18, z_beam)
    p.box(OAK, xf + 0.65, xf + 1.55, y0 - 0.025, y0 + 0.025, z_beam - 0.85, z_beam - 0.18, bev="klein")
    p.box(OAK, xf + 0.62, xf + 1.58, y0 - 0.035, y0 + 0.035, z_beam - 0.88, z_beam - 0.83)
    cx, cz, r = xf + 1.62, z_beam - 0.45, 0.28                                  # krans
    for k in range(10):
        a0, a1 = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10
        p.hull(REED, [(cx + r * math.cos(a) + dx, y0 + dy, cz + r * math.sin(a))
                      for a in (a0, a1) for dx in (-0.06, 0.06) for dy in (-0.06, 0.06)] +
               [(cx + r * math.cos(a), y0, cz + r * math.sin(a) + dz) for a in (a0, a1) for dz in (-0.06, 0.06)], bev="geen")
    p.box(REED, cx - 0.02, cx + 0.02, y0 - 0.02, y0 + 0.02, cz + r, z_beam, bev="geen")
    b0, b1 = door_y + 0.9, hw - 0.3                                             # bank tegen de gevel
    if b1 - b0 > 1.0:
        p.box(OAK, xf + 0.18, xf + 0.55, b0, b1, 0.42, 0.48)
        for y in (b0 + 0.15, b1 - 0.15):
            p.box(OAK, xf + 0.25, xf + 0.48, y - 0.04, y + 0.04, 0.0, 0.42)


# --- huis --------------------------------------------------------------------------------------------
def house(h, fp):
    """Eén BAG-pand op zijn bijgesneden rechthoek `fp['box']` (lokaal; het draaipunt blijft het BAG-midden).
    Een breed perceel (> 9,5 m, geen rol) wordt 2-3 smallere panden naast elkaar (dubbele kap): een gevel van
    10-20 m breed onder één zadeldak bestond in 1535 niet; elk deel krijgt een eigen plan."""
    x0, x1, y0, y1 = fp["box"]
    gaps, free = dict(fp["gaps"]), dict(fp["free"])
    flip = fp.get("flip", False)
    zijdeur = fp.get("zijdeur")
    if flip:                                    # bouwen in het gedraaide stelsel, daarna 180 graden terugdraaien
        x0, x1, y0, y1 = -x1, -x0, -y1, -y0
        gaps = {"l": gaps["r"], "r": gaps["l"], "b": gaps["f"], "f": gaps["b"]}
        free = {"l": free["r"], "r": free["l"], "b": free["f"], "f": free["b"]}
        zijdeur = {"l": "r", "r": "l"}.get(zijdeur)
    L, W = x1 - x0, y1 - y0
    dx, dy = (x0 + x1) / 2, (y0 + y1) / 2
    n = 1 if W <= 9.5 or h.get("role") else int(math.ceil(W / 8.5))
    merged, plans = Part(), []
    for i in range(n):
        hh = dict(h, length=L, width=W / n, seed=h["seed"] if n == 1 else h["seed"] * 31 + i)
        if flip:
            hh["front"] = -h.get("front", 1)                # voor de noordrichting (mos)
        e = {"l": (free["l"] or zijdeur == "l") and i == 0, "r": (free["r"] or zijdeur == "r") and i == n - 1, "b": free["b"],
             "gap": {"l": gaps["l"] if i == 0 else 0.0, "r": gaps["r"] if i == n - 1 else 0.0, "b": gaps["b"]},
             "zijdeur": zijdeur if (zijdeur == "l" and i == 0) or (zijdeur == "r" and i == n - 1) else None}
        off = -W / 2 + W / n * (i + 0.5)
        p, c = house_one(hh, e)
        for key, bm in p.bms.items():
            bmesh.ops.translate(bm, verts=bm.verts, vec=(dx, dy + off, 0.0))
            me = bpy.data.meshes.new("tmp")
            bm.to_mesh(me)
            bm.free()
            merged.bm(*key).from_mesh(me)
            bpy.data.meshes.remove(me)
        plans.append((c, (dx, dy + off)))
        c.kit = [(nm, Matrix.Translation((dx, dy + off, 0.0)) @ M, sc) for nm, M, sc in c.kit]
        c.deco = [(nm, Matrix.Translation((dx, dy + off, 0.0)) @ M, sc, cl) for nm, M, sc, cl in c.deco]
    if flip:
        for bm in merged.bms.values():
            bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi, 3, "Z"))
            bm.normal_update()
        for c, _ in plans:
            c.flip = True
            c.kit = [(nm, Matrix.Rotation(math.pi, 4, "Z") @ M, sc) for nm, M, sc in c.kit]
            c.deco = [(nm, Matrix.Rotation(math.pi, 4, "Z") @ M, sc, cl) for nm, M, sc, cl in c.deco]
    for g in fp.get("gardens", []):
        garden(merged, plans[0][0], g)
    return merged, plans


def garden(p, c, g):
    """Erf met vlechtheg (eiken staken + gevlochten wilgentenen) en moestuinbedden; rechthoek in huiscoördinaten
    (BAG-midden). Wordt na de verwering van het huis toegevoegd: eigen eenvoudige verwering."""
    rng = random.Random(int(c.id) * 13 + 5)
    x0, x1, y0, y1 = g["rect"]
    q = Part()
    h_f = rng.uniform(0.9, 1.25)
    # zijden van de heg: niet langs de gevel zelf ('wand')
    edges = {"x0": ((x0, y0), (x0, y1)), "x1": ((x1, y0), (x1, y1)), "y0": ((x0, y0), (x1, y0)), "y1": ((x0, y1), (x1, y1))}
    runs = [e for k, e in edges.items() if k != g["wand"]]
    gate_run = rng.randrange(len(runs))
    fences = []
    for ri, ((ax, ay), (bx, by)) in enumerate(runs):
        ln = math.hypot(bx - ax, by - ay)
        if ln < 0.4:
            continue
        dxu, dyu = (bx - ax) / ln, (by - ay) / ln
        pieces = [(0.0, ln)]
        if ri == gate_run and ln > 2.4:                                          # hekje/opening van 1 m
            t = rng.uniform(0.6, ln - 1.6)
            pieces = [(0.0, t), (t + 1.0, ln)]
            gx, gy = ax + dxu * (t + 0.5), ay + dyu * (t + 0.5)
            q.frame = Matrix.Translation((gx, gy, 0)) @ Matrix.Rotation(math.atan2(dyu, dxu), 4, "Z")
            p_open = rng.random() < 0.5
            if p_open:                                                           # opengezet hekje
                q.frame = q.frame @ Matrix.Translation((-0.5, 0, 0)) @ Matrix.Rotation(math.radians(70), 4, "Z") @ \
                    Matrix.Translation((0.5, 0, 0))
            for zz in (0.25, h_f - 0.15):
                q.box(OAK, -0.48, 0.48, -0.025, 0.025, zz - 0.04, zz + 0.04, bev="klein")
            for k in range(7):
                xx = -0.45 + 0.15 * k
                q.box(OAK, xx - 0.03, xx + 0.03, -0.035, 0.035, 0.08, h_f - 0.05, bev="klein")
            q.frame = None
        for a, b in pieces:
            if b - a < 0.2:
                continue
            pa, pb = (ax + dxu * a, ay + dyu * a), (ax + dxu * b, ay + dyu * b)
            q.frame = Matrix.Translation((pa[0], pa[1], 0)) @ Matrix.Rotation(math.atan2(dyu, dxu), 4, "Z")
            seg = b - a
            q.box(WATTLE, 0.0, seg, -0.035, 0.035, 0.05, h_f - 0.08)               # gevlochten wand
            n_st = max(2, int(seg / 0.5) + 1)
            for k in range(n_st):
                xx = seg * k / (n_st - 1)
                q.box(OAK, xx - 0.03, xx + 0.03, -0.05, 0.05, -0.6, h_f + rng.uniform(-0.05, 0.08), bev="klein")
            q.box(WATTLE, 0.0, seg, -0.05, 0.05, h_f - 0.12, h_f - 0.02)            # dikke bovenrand
            q.frame = None
            fences.append((pa, pb))
    # moestuin: bedden van ~1 m met paadjes, verhoogd met aarde (leem), langs de lange kant van het erf
    long_x = (x1 - x0) >= (y1 - y0)
    span0, span1 = (y0, y1) if long_x else (x0, x1)
    nb = max(1, int((span1 - span0 - 0.4) / 1.5))
    for k in range(nb):
        a = span0 + 0.35 + k * 1.5
        b = min(a + 1.0, span1 - 0.3)
        if b - a < 0.5:
            continue
        if long_x:
            q.box(LOAM, x0 + 0.4, x1 - 0.4, a, b, -0.2, 0.12 + rng.uniform(0, 0.04), bev="klein")
        else:
            q.box(LOAM, a, b, y0 + 0.4, y1 - 0.4, -0.2, 0.12 + rng.uniform(0, 0.04), bev="klein")
    # eenvoudige verwering: vuil onderaan, wat mos, geen roet, ouderdom van het huis
    for (mat, bev), bm in q.bms.items():
        lay = bm.loops.layers.float_color.new(VC_NAME)
        for f in bm.faces:
            for loop in f.loops:
                z = loop.vert.co.z
                loop[lay] = (clamp(1.0 - smooth(-0.05, 0.6, z)), 0.15 * (1.0 - smooth(0.0, 0.5, z)), 0.0, c.age)
        me = bpy.data.meshes.new("tmp")
        bm.to_mesh(me)
        bm.free()
        p.bm(mat, bev).from_mesh(me)
        bpy.data.meshes.remove(me)
    c.fences = getattr(c, "fences", []) + fences


def house_one(h, expo):
    c = make_plan(h, expo)
    c.kit_on = h["id"][-6:] in KIT_HOUSES or "all" in KIT_HOUSES
    c.kit = []                                       # bouwset: (onderdeel, Matrix) in huiscoördinaten
    c.id6 = h["id"][-6:]
    c.interior = c.role is None and (h["id"][-6:] in INTERIOR_HOUSES or "all" in INTERIOR_HOUSES)
    p = Part(h["seed"])
    hw, E = c.hw, c.E
    x_side_end = c.xf - (T_WALL if c.brick_front else 0.04)
    c.side_vak_on = {s: (c.expo["l" if s < 0 else "r"] and not c.brick_front and c.storeys > 1 and c.side_vakwerk[s]
                         and c.role is None) for s in (-1, 1)}
    for s in (-1, 1):                                                           # zijmuren
        top_s = c.gf if c.side_vak_on[s] else E
        p.box(c.brick, c.xb, x_side_end, s * hw - (T_WALL if s > 0 else 0), s * hw + (0 if s > 0 else T_WALL), PLINTH, top_s)
    p.box(c.brick, c.xb, c.xb + T_WALL, -hw + T_WALL, hw - T_WALL, PLINTH, E)  # achtermuur (tussen de zijmuren)
    if not c.hip:
        if c.annex == 0 and c.expo["b"] and c.rng.random() < 0.3:                 # vakwerk achtergevel-top
            p.frame = Matrix.Translation((c.xb, 0, 0)) @ Matrix.Rotation(math.pi, 4, "Z")
            p.poly_prism(c.loam, [(-hw, E), (hw, E), (0.0, E + c.rh)], -0.08, 0.0, bev="klein")
            p.box(OAK, -0.02, 0.12, -hw, hw, E, E + 0.2)
            p.box(OAK, -0.02, 0.1, -0.08, 0.08, E + 0.2, E + c.rh - 0.2)
            for s in (-1, 1):
                p.beam(OAK, (0.04, s * (hw - 0.06), E + 0.15), (0.04, 0.0, E + c.rh - 0.12), 0.16, 0.14)
            p.frame = None
        else:
            p.poly_prism(c.brick, [(-hw, E - 0.01), (hw, E - 0.01), (0.0, E + c.rh)], c.xb, c.xb + T_WALL)
    xfront = brick_front(p, c) if c.brick_front else timber_front(p, c)
    if c.interior:
        interior_shell(p, c)
    roof_main(p, c, xfront, not c.brick_front)
    if c.role == "smidse" and c.chimney:
        cx, cy, sx, sy, z0 = c.chim_smithy
        chimney(p, c, cx, cy, sx, sy, z0, c.E + c.rh + 0.9)
    for s, k in ((-1, "l"), (1, "r")):                                          # vrije gevels
        if c.expo[k]:
            side_openings(p, c, s, c.xb, c.xf - 0.3)
    if c.annex:
        annex(p, c)
    elif c.expo["b"] and not c.hip:
        back_openings(p, c, c.xb, E)
    elif c.expo["b"]:
        back_openings(p, c, c.xb, min(E, c.gf + 0.5))
    resolve_herstel(c)
    dress(c)
    if c.interior:
        interior_dress(c)
    elif c.role == "herberg":
        tavern_dress(c)
    finalize(p, c)
    return p, c


DECO_PROP = "/Game/Exoworld/Era1500/Props/"
DECO_KIT = "/Game/Exoworld/Era1500/Architecture/"
DECO_VEG = "/Game/Exoworld/Shared/Vegetation/"


def dress(c):
    """Set dressing voor de voorgevel (roadmap 6, 2026-11-19): modder voor elke deur op de begane grond, en in de vrije
    stukken langs de gevel (niet voor deur/stoep of kelderluik) een regenton, een houtstapel (met hakblok), een bank en
    onkruid langs de voet. Keuzes uit een hash van het huis-id (geen rng: de huizen zelf blijven bit-gelijk). Hoogte en
    botsing regelt Tools/Unreal/setup_hattem_deco.py (lijntest naar de grond)."""
    if not c.kit_on or c.role == "smidse":
        return
    F0 = Matrix.Translation((c.xf, 0.0, 0.0))
    hid = int(c.id)

    def hsh(k):                       # eigen reeks per keuze (een lineaire hash koppelde opeenvolgende keuzes)
        return random.Random(hid * 7919 + k * 104729).random()

    def put(asset, x, y, yaw=0.0, sc=(1.0, 1.0, 1.0), collide=True):
        c.deco.append((asset, F0 @ Matrix.Translation((x, y, 0.0)) @ Matrix.Rotation(yaw, 4, "Z"), sc, collide))

    free = [(-c.hw + 0.2, c.hw - 0.2)]

    def cut(a, b):
        nonlocal free
        out = []
        for lo, hi in free:
            if b <= lo or a >= hi:
                out.append((lo, hi))
                continue
            if a > lo:
                out.append((lo, a))
            if b < hi:
                out.append((b, hi))
        free = [(lo, hi) for lo, hi in out if hi - lo > 0.05]

    def take(length, k):
        """Een stuk van 'length' m aan het eind van een vrij stuk (afwisselend links/rechts); geeft het midden of None."""
        fits = [(lo, hi) for lo, hi in free if hi - lo >= length]
        if not fits:
            return None
        lo, hi = fits[int(hsh(k) * len(fits)) % len(fits)]
        y = lo + length / 2 if hsh(k + 1) < 0.5 else hi - length / 2
        cut(y - length / 2, y + length / 2)
        return y

    for i, (F, yc, w) in enumerate(c.doors_g):
        if not _same_frame(F, F0):
            continue
        cut(yc - w / 2 - 0.5, yc + w / 2 + 0.5)
        sx = 1.0 + 0.4 * hsh(10 + i)
        put(f"{DECO_KIT}SM_Kit_Decal_Modder_{'ABCD'[int(hsh(20 + i) * 4)]}", 0.35 + 0.38 * c.steps + sx / 2 - 0.3, yc,
            math.pi * (hsh(30 + i) < 0.5), (sx, w + 0.7 + 0.4 * hsh(40 + i), 1.0), collide=False)
    for F, a, b in c.blocked:
        if _same_frame(F, F0):
            cut(a, b)
    weed_free = list(free)                    # onkruid groeit ook rond ton/bank/hout, alleen niet voor deur en kelderluik
    edges = [yy for F, yc, w in c.doors_g if _same_frame(F, F0) for yy in (yc - w / 2 - 0.42, yc + w / 2 + 0.42)]
    if c.role == "herberg":
        # stap 7b (2026-11-20): de herberg krijgt een eigen voorkant. Vanaf de hoek die het verst van de deur ligt:
        # twee tonnen, een bank tegen de gevel met een tafel (op zithoogte) en een tweede bank, een drinkbak met een
        # paal met ring. Alleen waar de gevel vrij is (niet voor deur/stoep/kelderluik); de lantaarnpaal bij de deur
        # zet setup_hattem_lights.py.
        dys = [yc for F, yc, w in c.doors_g if _same_frame(F, F0)]
        far = -1.0 if (dys and dys[0] > 0) else 1.0

        def span(u0, u1):
            ya, yb = sorted((far * (c.hw - u0), far * (c.hw - u1)))
            for lo, hi in free:
                if lo <= ya and yb <= hi:
                    cut(ya, yb)
                    return True
            return False

        def yu(u):
            return far * (c.hw - u)
        if span(0.2, 1.6):
            put(f"{DECO_PROP}SM_Prop_Ton", 0.42, yu(0.6), hsh(50) * 6.283)
            put(f"{DECO_PROP}SM_Prop_Ton", 0.45, yu(1.25), hsh(51) * 6.283)
        if span(1.8, 4.0):
            # de twee banken (zitplaatsen voor drinkende NPC's, AEWSeat) zet setup_npcs.py aan deze tafel
            # zonder botsing: een zittende NPC (capsule) werd anders door de tafel omhoog geduwd (proef 2026-11-20)
            put(f"{DECO_PROP}SM_Markt_Schragentafel", 0.98, yu(2.9), math.pi / 2, (1.0, 1.0, 0.88), collide=False)
        if span(4.2, 6.0):
            put(f"{DECO_KIT}SM_Kit_Drinkbak", 0.45, yu(5.1))
            put(f"{DECO_KIT}SM_Kit_Paal_Ring", 1.45, yu(5.1), math.pi * (far < 0))
    busy = 1.0 + 0.7 * c.main                 # hoofdroute/Markt: vaker ton, hout en bank (stap 7c)
    if hsh(2) < 0.35 * busy:                                                    # regenton
        y = take(0.8, 3)
        if y is not None:
            put(f"{DECO_PROP}SM_Prop_Ton", 0.45, y, hsh(4) * 6.283)
    if hsh(5) < 0.25 * busy:                                                    # houtstapel (+ hakblok)
        big = hsh(6) < 0.5
        y = take(1.45 if big else 1.05, 7)
        if y is not None:
            put(f"{DECO_KIT}SM_Kit_Brandhout_{'A' if big else 'B'}", 0.14, y)
            if hsh(8) < 0.5:
                y2 = take(0.6, 9)
                if y2 is not None:
                    put(f"{DECO_PROP}SM_Prop_Hakblok", 0.55, y2, hsh(11) * 6.283)
    if c.role not in ("herberg", "pakhuis") and hsh(12) < 0.3 * busy:           # bank tegen de gevel
        y = take(1.8, 13)
        if y is not None:
            put(f"{DECO_PROP}SM_Prop_Bank", 0.32, y)
    k = 100                                   # onkruid langs de voet: plukjes van 2-3 (de meshes zijn maar ~14 cm hoog)

    def clump(y):
        nonlocal k
        for j in range(2 + int(hsh(k) * 2)):
            k += 9
            t = hsh(k + 1)
            if t < 0.6:
                asset = f"{DECO_VEG}SM_Veg_GrassMedium01_{1 + int(hsh(k + 2) * 16):02d}"
            elif t < 0.85:
                asset = f"{DECO_VEG}SM_Veg_Dandelion01_{1 + int(hsh(k + 2) * 5):02d}"
            else:
                asset = f"{DECO_VEG}SM_Veg_Celandine01_{1 + int(hsh(k + 2) * 5):02d}"
            sc = 1.2 + 0.8 * hsh(k + 4)
            put(asset, 0.1 + 0.14 * hsh(k + 5), y + (hsh(k + 3) - 0.5) * 0.25, hsh(k + 6) * 6.283, (sc, sc, sc),
                collide=False)
    for lo, hi in weed_free:
        y = lo + 0.05 + 0.3 * hsh(k)
        while y < hi - 0.05:
            k += 31
            if hsh(k) < 0.6:
                clump(y)
            y += 0.3 + 0.5 * hsh(k + 7)
    for y in edges:                           # naast de stoep/deur
        k += 31
        if -c.hw + 0.2 < y < c.hw - 0.2 and hsh(k) < 0.7:
            clump(y)


def _same_frame(a, b):
    return max(abs(a[i][j] - b[i][j]) for i in range(4) for j in range(4)) < 1e-3


def resolve_herstel(c):
    """Decals v2 (herstelplekken, roet): alleen waar ze geen opening (venster, deur) in dezelfde gevel raken (marge m) en
    onder de goot blijven (een vlakje voor een uitsparing of buiten een topgevel zou zweven)."""
    for (Mi, name, M, sc, y0, y1, zb, zt, m) in c.herstel:
        if zt > c.E - 0.15:
            continue
        if any(_same_frame(Mi, Mo) and oy0 < y1 + m and oy1 > y0 - m and oz0 < zt + m and oz1 > zb - m
               for (Mo, oy0, oy1, oz0, oz1, _) in c.openings):
            continue
        c.kit.append((name, M, sc))


# --- afwerking: sneden, verwering, vervorming -----------------------------------------------------
def cut(bm, planes, face_filter=None):
    for co, no in planes:
        faces = [f for f in bm.faces if face_filter is None or face_filter(f)]
        if not faces:
            continue
        edges = list({e for f in faces for e in f.edges})
        verts = list({v for f in faces for v in f.verts})
        bmesh.ops.bisect_plane(bm, geom=verts + edges + faces, dist=1e-4, plane_co=co, plane_no=no)


def cut_openings(bm, openings):
    """Snijdt per venster een rechthoekig gat in het buitenvlak van de muur (framecoördinaten: vlak x = 0, buiten = +X)
    en zet vier dagkanten van `depth` diep. Het kozijn (window()) sluit het gat achterin af."""
    uvl = bm.loops.layers.uv.verify()
    for (M, y0, y1, z0, z1, depth) in openings:
        Mi = M.inverted()
        R = Mi.to_3x3()
        M3 = M.to_3x3()

        def plane(f):                                                           # vlak evenwijdig aan de gevel, binnen de diepte
            return abs((M3 @ f.normal).x) > 0.9 and -depth + 0.01 < (M @ f.calc_center_median()).x < 0.03

        def front(f, pad):
            q = M @ f.calc_center_median()
            return plane(f) and y0 - pad < q.y < y1 + pad and z0 - pad < q.z < z1 + pad
        bm.normal_update()
        planes = [(Mi @ Vector((0, yy, 0)), R @ Vector((0, 1, 0))) for yy in (y0, y1)]
        planes += [(Mi @ Vector((0, 0, zz)), R @ Vector((0, 0, 1))) for zz in (z0, z1)]
        for co, no in planes:                                                   # alleen vlakken in het gevelvlak snijden
            faces = [f for f in bm.faces if plane(f)]
            if not faces:
                break
            geom = list({v for f in faces for v in f.verts}) + list({e for f in faces for e in f.edges}) + faces
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=co, plane_no=no)
            bm.normal_update()
        inside = [f for f in bm.faces if front(f, -0.002)]
        if not inside:
            continue
        bmesh.ops.delete(bm, geom=inside, context="FACES")
        ring = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
        mid = Mi @ Vector((-depth / 2, (y0 + y1) / 2, (z0 + z1) / 2))
        for i in range(4):                                                      # dagkanten (normaal naar het gat toe)
            (ya, za), (yb, zb) = ring[i], ring[(i + 1) % 4]
            quad = [Mi @ Vector(q) for q in ((0.0, ya, za), (-depth, ya, za), (-depth, yb, zb), (0.0, yb, zb))]
            face = bm.faces.new([bm.verts.new(q) for q in quad])
            face.normal_update()
            if face.normal.dot(mid - face.calc_center_median()) < 0:           # naar het gat toe
                face.normal_flip()
            n = face.normal
            ax = max(range(3), key=lambda k: abs(n[k]))
            u_i, v_i = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[ax]
            for loop in face.loops:
                loop[uvl].uv = (loop.vert.co[u_i], loop.vert.co[v_i])
    bm.normal_update()


def weather(c, co, n, mat):
    x, y, z = co
    # R: vuil, vocht, opspattend water + regenstrepen onder vensterbanken
    r = 1.0 - smooth(-0.05, c.dirt_h, z)
    if mat in ROOF_MATS:
        r *= 0.3
    for (M, y0, y1, zs, ln) in c.streaks:
        q = M @ co
        if q.z > zs + 0.02 or q.z < zs - ln - 0.01 or q.x < -0.12 or q.x > 0.3 or q.y < y0 - 0.13 or q.y > y1 + 0.13:
            continue
        nq = M.to_3x3() @ n
        if nq.x < 0.5:
            continue
        sy = 1.0 if y0 - 0.005 <= q.y <= y1 + 0.005 else 0.0
        r = max(r, 0.45 * sy * clamp(1.0 - (zs - q.z) / ln) ** 1.5)
    # G: mos/algen
    nh = math.hypot(n.x, n.y)
    northness = (n.x * c.north[0] + n.y * c.north[1]) / nh if nh > 1e-4 else 0.0
    if mat in ROOF_MATS:
        foot = 1.0 - clamp((z - (c.E - 0.6)) / (c.rh + 0.6))
        g = clamp(northness) * (0.35 + 0.65 * foot) * (0.6 + 0.4 * c.age) + 0.18 * foot
        if mat == TILE:
            g *= 0.8
    elif mat in WALL_MATS:
        g = clamp(northness) ** 0.8 * (1.0 - smooth(0.0, 0.9 + 0.5 * c.age, z)) * 0.9
        g += 0.12 * (1.0 - smooth(-0.2, 0.35, z))
    elif mat in (OAK, BEAM):
        g = 0.3 * clamp(northness) * (1.0 - smooth(0.0, 1.0, z))
    else:
        g = 0.0
    # B: roet
    b = 0.0
    for (pos, rad, k) in c.soot:
        d = (co - pos).length
        if d < rad:
            b = max(b, k * (1.0 - smooth(0.0, rad, d)))
    return (clamp(r), clamp(g), clamp(b), c.age)


def finalize(p, c):
    E, rh = c.E, c.rh
    x0r, x1r = getattr(c, "rx0", -c.L / 2), getattr(c, "rx1", c.L / 2)
    nx = max(2, int(math.ceil((x1r - x0r) / 1.1)))
    xcuts = [x0r + (x1r - x0r) * i / nx for i in range(1, nx)] + c.xcuts
    zcuts = [0.0, 0.3, 0.65, 1.0, 1.5]
    for (mat, bev), bm in p.bms.items():                                        # v3: vensteruitsparingen in baksteen
        if mat in BRICKS and c.openings:
            cut_openings(bm, c.openings)
        if c.openings_vak and (mat in BRICKS or mat in (LOAM, KALK)):            # vulling van vakwerk (zie door/window)
            cut_openings(bm, c.openings_vak)
    for (mat, bev), bm in p.bms.items():
        if not (mat in BRICKS or mat in (LOAM, KALK) or mat in ROOF_MATS or mat == OAK):
            continue
        if mat == OAK:                                                          # hout: alleen grote vlakken, weinig sneden
            cut(bm, [((0, 0, z), (0, 0, 1)) for z in (0.3, 0.8)], lambda f: f.calc_area() > 0.15 and f.calc_center_median().z < 1.2)
            cut(bm, [((x, 0, 0), (1, 0, 0)) for x in xcuts[::2]],
                lambda f: f.calc_area() > 0.6 and max(v.co.z for v in f.verts) > E - 0.8)
            continue
        planes = [((0, 0, z), (0, 0, 1)) for z in zcuts]
        if mat in ROOF_MATS:
            planes += [((0, 0, E + rh * k / 4), (0, 0, 1)) for k in (1, 2, 3)] + [((0, 0, E), (0, 0, 1))]
        cut(bm, planes, lambda f: f.calc_area() > 0.04)
        cut(bm, [((x, 0, 0), (1, 0, 0)) for x in xcuts],
            lambda f: f.calc_area() > 0.08 and max(v.co.z for v in f.verts) > E - 0.8)
        if mat in BRICKS or mat in (LOAM, KALK):                                           # regenstrepen: sneden langs de vensters
            for (M, y0, y1, zs, ln) in c.streaks:
                Mi = M.inverted()
                R = Mi.to_3x3()

                def near(f, M=M, y0=y0, y1=y1, zs=zs, ln=ln):
                    q = M @ f.calc_center_median()
                    nq = M.to_3x3() @ f.normal
                    return nq.x > 0.5 and -0.15 < q.x < 0.3 and y0 - 1.5 < q.y < y1 + 1.5 and zs - ln - 1.0 < q.z < zs + 0.6
                pl = [(Mi @ Vector((0, yy, 0)), R @ Vector((0, 1, 0))) for yy in (y0 - 0.12, y0, y1, y1 + 0.12)]
                pl += [(Mi @ Vector((0, 0, zz)), R @ Vector((0, 0, 1))) for zz in (zs, zs - ln)]
                bm.normal_update()
                cut(bm, pl, near)
    # verwering per hoekpunt (vóór de vervorming, op de echte maten)
    for (mat, bev), bm in p.bms.items():
        bm.normal_update()
        lay = bm.loops.layers.float_color.new(VC_NAME)
        for f in bm.faces:
            n = f.normal.copy()
            for loop in f.loops:
                loop[lay] = weather(c, loop.vert.co, n, mat)
    # vervorming: doorgezakte/scheve nok, gevel op vlucht, scheef huis, ongelijke dakvoet
    span = max(x1r - x0r, 1.0)

    def warp(co, mat=OAK):
        roofish = mat in ROOF_MATS
        x, y, z = co
        t = clamp((x - x0r) / span)
        up = smooth(E - 0.8, E, z)
        hr = clamp((z - E) / rh)
        s = math.sin(math.pi * t)
        dz = -c.sag * s * up * (0.35 + 0.65 * hr)
        dy = c.ridge_y * s * hr * up + c.lean_y * max(z, 0.0) / (E + rh)
        dx = c.vlucht * smooth(c.xf - 1.2, c.xf - 0.1, x) * clamp(z / E)
        if roofish and z < E + 0.4:
            k = 1.0 - smooth(E - 0.9, E + 0.4, z)
            ph = c.eave_ph
            dz += c.eave_amp * k * (math.sin(x * 1.7 + ph[0]) * 0.6 + math.sin(x * 4.3 + ph[1]) * 0.3 +
                                    math.sin(y * 2.9 + ph[2]) * 0.3)
        # v3: niets is recht. Eén vloeiend vervormingsveld voor alle onderdelen samen (muren, kozijnen en balken
        # golven mee, er ontstaan geen kieren); de voet blijft staan (aansluiting op de grond en de buren).
        a, ph = c.warp_amp, c.warp_ph
        k = smooth(-0.2, 1.4, z)
        dx += a * k * (0.6 * math.sin(y * 1.3 + z * 0.7 + ph[0]) + 0.4 * math.sin(z * 1.9 + ph[1]))
        dy += a * k * (0.6 * math.sin(x * 1.1 + z * 0.8 + ph[2]) + 0.4 * math.sin(z * 2.3 + ph[3]))
        dz += a * 0.5 * k * (0.5 * math.sin(x * 0.9 + ph[4]) + 0.5 * math.sin(y * 1.7 + ph[5]))
        if mat == REED:                                                      # rietdek: zachte bulten en kuilen
            dz += 0.04 * math.sin(x * 2.1 + ph[6]) * math.sin(z * 1.6 + y * 0.9 + ph[7])
        return Vector((x + dx, y + dy, z + dz))

    for (mat, bev), bm in p.bms.items():
        for v in bm.verts:
            v.co = warp(v.co, mat)
        bm.normal_update()
    # bouwset: elke plaatsing volgt het vervormingsveld (positie + draaiing uit twee korte assen)
    moved = []
    for name, M, sc in c.kit:
        R = M.to_3x3()
        # kozijnen en deuren: ankerpunt in het midden van de hoogte i.p.v. de voet (2026-11-26, controle lichtlek: met
        # het anker onderaan week de bovenkant van een 2 m hoog kozijn af van de vervormde muur -> spleet bovenaan)
        lift = R @ Vector((0.0, 0.0, 1.0 * sc[2])) if name.startswith(("Kozijn_", "Deur_")) else Vector((0.0, 0.0, 0.0))
        o = M.translation.copy() + lift
        do = warp(o)
        ex = warp(o + R @ Vector((0.3, 0.0, 0.0))) - do
        ez = warp(o + R @ Vector((0.0, 0.0, 0.3))) - do
        X = ex.normalized()
        Z = (ez - X * ez.dot(X)).normalized()
        Y = Z.cross(X)
        Mn = Matrix((X, Y, Z)).transposed().to_4x4()
        Mn.translation = do - Mn.to_3x3() @ (R.transposed() @ lift)
        moved.append((name, Mn, sc))
    c.kit = moved


def interior_shell(p, c):
    """Begane grond van binnen (prototype 2026-11-25): vloer naar stand (leem / plavuizen / planken) en een balkplafond
    op de verdiepingshoogte. Muren zijn al dikke blokken (T_WALL); de inrichting komt uit een apart script."""
    hw, T = c.hw, T_WALL
    x0, x1 = c.xb + T, c.xf - 0.25
    rich = c.brick_front and c.W * c.L >= 110
    if rich:
        p.box(STONE, x0, x1, -hw + T, hw - T, -0.3, 0.04)                       # plavuizen (zandsteen) ❓
    elif c.brick_front:
        p.box(OAK, x0, x1, -hw + T, hw - T, -0.3, 0.05)                         # planken vloer
    else:
        p.box(LOAM, x0, x1, -hw + T, hw - T, -0.3, 0.03)                        # aangestampte leem
    gf = c.gf
    # plankenzoldering tot in de voorgevel (2026-11-26, controle lichtlek: met x1 = 25 cm voor de gevel bleef een sleuf
    # waardoor je de verdieping in en door de ramen boven naar buiten keek, lek op 2,0-2,6 m bij elke voorgevel)
    p.box(OAK, x0, c.xf - 0.02, -hw + T, hw - T, gf - 0.25, gf - 0.2)
    n = max(2, int((x1 - x0) / 0.7))
    for i in range(n):                                                          # moerbalken/kinderbinten
        x = x0 + 0.35 + i * (x1 - x0 - 0.7) / max(n - 1, 1)
        p.box(OAK, x - 0.09, x + 0.09, -hw + T, hw - T, gf - 0.47, gf - 0.25)


def interior_dress(c):
    """Inboedel van de begane grond (2026-11-25; HUIS_INTERIEUR_1535.md): bedstee tegen de achtermuur, schouw midden tegen
    de linker zijmuur (met haardvuur: setup_hattem_deco.py), kist, kruk; middel/rijk ook tafel met twee banken en een kan;
    rijk een tweede kist en een ton. De strook voor de voordeur (laatste 1,6 m) blijft vrij. Botsing-vlag 2 = binnen: op de
    vloer van het huis zetten in plaats van een lijntest naar het landschap."""
    hw, T = c.hw, T_WALL
    x0, x1 = c.xb + T, c.xf - 1.6
    if hw * 2 - 2 * T < 2.4:
        return
    if x1 - x0 < 2.0:
        # klein huis (2026-11-27, feedback 41 "dit huis is leeg": 006398 is 3,6 m diep en kreeg niets): kist, kruk en een
        # bank tegen de achtermuur, 0,9 m vrij voor de deur
        x1 = c.xf - 0.9
        if x1 - x0 < 1.0:
            return
        yl_, yr_ = -hw + T, hw - T

        def put_s(asset, x, y, yaw=0.0):
            c.deco.append((f"{DECO_PROP}{asset}", Matrix.Translation((x, y, 0.0)) @ Matrix.Rotation(yaw, 4, "Z"), (1.0, 1.0, 1.0), 2))
        for g0, g1 in _front_door_gaps(c):
            c.deco.append(("EW_NavLink", Matrix.Translation((c.xf, (g0 + g1) / 2, 0.0)), (1.0, 1.0, 1.0), 3))
        put_s("SM_Prop_Kist", x0 + 0.05, yl_ + 0.6)
        if c.id6 in OCCUPIED and x1 - x0 >= 2.2:                              # bewoond: bedstee tegen de rechter zijmuur
            put_s("SM_Prop_Bedstee", x0 + 1.15, yr_, -math.pi / 2)
        else:
            put_s("SM_Prop_Bank", x0 + 0.35, yr_ - 1.0, math.pi / 2)
        put_s("SM_Prop_Kruk", (x0 + x1) / 2, yl_ + 1.4, 0.4)
        return
    rich = c.brick_front and c.W * c.L >= 110
    poor = not c.brick_front and c.W * c.L < 75
    xm = (x0 + x1) / 2
    yl, yr = -hw + T, hw - T

    def put(asset, x, y, yaw=0.0, z=0.0, sc=(1.0, 1.0, 1.0)):
        c.deco.append((f"{DECO_PROP}{asset}", Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, "Z"), sc, 2))

    # navigatie door elke voordeur (2026-11-25): de navmesh sloot de deuropening van schuin staande huizen (cellen 19 cm,
    # straal 35 cm); een NavLinkProxy (setup_hattem_deco.py) verbindt 1 m buiten met 1,3 m binnen
    for g0, g1 in _front_door_gaps(c):
        c.deco.append(("EW_NavLink", Matrix.Translation((c.xf, (g0 + g1) / 2, 0.0)), (1.0, 1.0, 1.0), 3))
    # achterdeuren (2026-11-27, feedback 13: een kist stond pal achter de achterdeur): y-stroken langs de achtermuur die
    # vrij moeten blijven; kist en bedstee schuiven naar een vrije plek of vervallen
    back = []
    for F, yc, w in c.doors_g:
        q = F @ Vector((0.0, yc, 0.0))
        if q.x < c.xb + 0.8:          # alleen deuren in de achtermuur (v1: < midden telde ook zijdeuren -> 75 bedsteden weg)
            back.append((q.y - w / 2 - 0.55, q.y + w / 2 + 0.55))

    def free_y(cands, half):
        for y in cands:
            if yl - 0.01 <= y - half and y + half <= yr + 0.01 and not any(a < y + half and y - half < b for a, b in back):
                return y
        return None
    yb_ = free_y([yr - 1.05, yl + 1.05], 1.05)
    if yb_ is not None:
        put("SM_Prop_Bedstee", x0, yb_)                                         # achterin, opening de kamer in
    elif c.id6 in OCCUPIED and x1 - x0 >= 2.2:
        # bewoond huis: de bewoner slaapt hier (EWSeat-ligplek) -> tegen de rechter zijmuur, opening naar -y (de kamer in)
        put("SM_Prop_Bedstee", x0 + 1.15, yr, -math.pi / 2)        # (midden van de 2,1 m brede bedstee)
    schouw = "SM_Prop_Schouw" if c.id6 in OCCUPIED else "SM_Prop_Schouw_Koud"   # leeg huis: geen vuur (en geen licht)
    put(schouw, xm, yl, math.pi / 2)                                            # tegen de linker zijmuur, +X = +y
    yk = free_y([yl + 0.7, yl + 1.6, yr - 0.7], 0.55)
    if yk is not None and (yb_ is None or abs(yk - yb_) > 1.65):
        put("SM_Prop_Kist", x0, yk)                                             # achterin
    put("SM_Prop_Kruk", xm + 0.2, yl + 1.25, 0.4)
    if not poor and x1 - x0 > 3.0:
        ty = 0.35 * (yr - yl) / 2
        put("SM_Markt_Schragentafel", xm + 0.6, ty, 0.0, 0.0, (0.8, 1.0, 1.0))
        for side in (-1, 1):
            put("SM_Prop_Bank", xm + 0.6, ty + side * 0.65, math.pi / 2)
        put("SM_Prop_Kan", xm + 0.4, ty + 0.1, 0.0, 0.76)
    if rich and free_y([yl + 1.8], 0.55) is not None and (yb_ is None or abs(yl + 1.8 - yb_) > 1.65):
        put("SM_Prop_Kist", x0, yl + 1.8)
        put("SM_Prop_Ton", x1 - 0.4, yr - 0.4)


def tavern_dress(c):
    """Gelagkamer van de herberg (2026-11-26: van binnen was hij kaal): brandende schouw tegen de linker zijmuur, twee
    schragentafels met banken en kannen/kroezen, drie tonnen achterin rechts. Strook voor de deur blijft vrij."""
    hw, T = c.hw, T_WALL
    x0, x1 = c.xb + T, c.xf - 1.6
    if x1 - x0 < 3.0:
        return
    yl, yr = -hw + T, hw - T

    def put(asset, x, y, yaw=0.0, z=0.0, sc=(1.0, 1.0, 1.0)):
        c.deco.append((f"{DECO_PROP}{asset}", Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, "Z"), sc, 2))

    xm = (x0 + x1) / 2
    put("SM_Prop_Schouw", xm, yl, math.pi / 2)                                  # haard: vuurlicht via setup_hattem_deco
    for k, tx in enumerate((x0 + 1.2, xm + 0.9)):                               # twee tafels met banken
        if tx > x1 - 0.6:
            continue
        ty = 0.25 * (yr - yl) / 2
        put("SM_Markt_Schragentafel", tx, ty, 0.0, 0.0, (0.9, 1.0, 1.0))
        for side in (-1, 1):
            put("SM_Prop_Bank", tx, ty + side * 0.65, math.pi / 2)
        put("SM_Prop_Kan", tx - 0.2, ty + 0.1, 0.0, 0.76)
        put("SM_Prop_Kroes", tx + 0.25, ty - 0.12, 0.0, 0.76)
    for k in range(3):                                                         # tonnen achterin rechts
        put("SM_Prop_Ton", x0 + 0.4 + k * 0.65, yr - 0.4, k * 1.7)


def _front_door_gaps(c):
    """Voordeuren (begane grond, in de voorgevel): lijst (y0, y1) in huiscoördinaten."""
    gaps = []
    for frame, yc, w in getattr(c, "doors_g", []):
        t = frame.to_translation()
        if t.x > c.xf - 0.6 and abs(frame.to_3x3().col[0].y) < 0.3:            # frame op de voorgevel, +x naar buiten
            y = (frame @ Vector((0.0, yc, 0.0))).y
            # tot de buitenkant van het kozijn (DOOR_FW 15 cm): de navmesh (straal ~35 cm, cellen ~19 cm) sloot een gat van
            # 1,0 m (huis 009590: binnen een los navmesh-eiland, "geen pad naar" het huis, test 2026-11-25)
            gaps.append((y - w / 2 - 0.15, y + w / 2 + 0.15))
    return sorted(gaps)


def collision(coll, c, off=(0.0, 0.0), start=0):
    """Collision: romp en dak (en het achterhuis) als convexe vormen, plus de vlechtheggen; `off` = verschuiving (x, y).
    Huizen met interieur (c.interior): de romp in stukken (achtermuur, zijmuren, voorgevel met een gat bij elke voordeur,
    vloer, en een blok voor plafond + verdiepingen), zodat speler en navmesh naar binnen kunnen."""
    hw, E = c.hw, c.E
    if getattr(c, "interior", False):
        T, gf, DH = 0.3, c.gf, 2.05
        box = lambda x0, x1, y0, y1, z0, z1: [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        romp = [box(c.xb, c.xb + T, -hw, hw, 0.0, E),                          # achtermuur
                box(c.xb, c.xf, -hw, -hw + T, 0.0, E), box(c.xb, c.xf, hw - T, hw, 0.0, E),   # zijmuren
                box(c.xb, c.xf, -hw, hw, gf - 0.3, E),                          # plafond + verdiepingen
                box(c.xb, c.xf, -hw, hw, -0.3, 0.04)]                           # vloer
        ya = -hw
        for g0, g1 in _front_door_gaps(c) + [(hw, hw)]:
            if g0 - ya > 0.05:
                romp.append(box(c.xf - T, c.xf, ya, g0, 0.0, gf))
            if g1 > g0:
                romp.append(box(c.xf - T, c.xf, g0, g1, DH, gf))                # boven de deur
            ya = g1
        shapes = romp + [[(x, y, z) for x in (c.xb, c.xf) for y, z in ((-hw, E), (hw, E), (0.0, E + c.rh))]]
    else:
        shapes = [[(x, y, z) for x in (c.xb, c.xf) for y in (-hw, hw) for z in (0.0, E)],
                  [(x, y, z) for x in (c.xb, c.xf) for y, z in ((-hw, E), (hw, E), (0.0, E + c.rh))]]
    if c.annex:
        E2 = c.annex_E
        rh2 = hw * math.tan(math.radians(c.annex_pitch))
        shapes.append([(x, y, z) for x in (-c.L / 2, c.xb) for y in (-hw, hw) for z in (0.0, E2)])
        shapes.append([(x, y, z) for x in (-c.L / 2, c.xb) for y, z in ((-hw, E2), (hw, E2), (0.0, E2 + rh2))])
    for bx0, bx1, by0, by1, bz0, bz1 in getattr(c, "extra_coll", []):          # losse dingen (hoefstal, ...)
        shapes.append([(x, y, z) for x in (bx0, bx1) for y in (by0, by1) for z in (bz0, bz1)])
    sg = -1.0 if getattr(c, "flip", False) else 1.0
    shapes = [[(sg * (q[0] + off[0]), sg * (q[1] + off[1]), q[2]) for q in pts] for pts in shapes]
    for (ax, ay), (bx, by) in getattr(c, "fences", []):                           # heggen staan al in huiscoördinaten
        ln = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / ln * 0.06, (bx - ax) / ln * 0.06
        shapes.append([(x + sx * nx, y + sx * ny, z) for x, y in ((ax, ay), (bx, by)) for sx in (-1, 1) for z in (-0.3, 1.2)])
    for i, pts in enumerate(shapes):
        bm = bmesh.new()
        for q in pts:
            bm.verts.new(q)
        bmesh.ops.convex_hull(bm, input=bm.verts)
        me = bpy.data.meshes.new(f"UCX_{coll.name}_{start + i:02d}")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(me.name, me)
        ob.display_type = "WIRE"
        ob.hide_render = True
        coll.objects.link(ob)
    return len(shapes)


def build(max_n=None, only=None, out=OUT):
    t0 = time.time()
    reset_scene()
    for name, rgb in (("MI_Baksteen_Klein", (0.45, 0.2, 0.15)), ("MI_Baksteen_Groot", (0.42, 0.19, 0.14)),
                      ("MI_Eiken", (0.3, 0.22, 0.15)), ("MI_Riet", (0.45, 0.4, 0.3)), ("MI_Pannen", (0.6, 0.25, 0.12)),
                      ("MI_GlasInLood", (0.05, 0.07, 0.06)), ("MI_Leem", (0.6, 0.5, 0.35)),
                      ("MI_Zandsteen", (0.62, 0.55, 0.42)), ("MI_IJzer", (0.1, 0.1, 0.11)),
                      (STONE_TRIM, (0.62, 0.55, 0.42)),
                      ("MI_Vlechtwerk", (0.35, 0.28, 0.18)), ("MI_Eikenbalk", (0.28, 0.21, 0.15)),
                      ("MI_Kalk", (0.8, 0.77, 0.68))):
        MATS[name] = material(name, rgb)
    data = json.loads(DATA.read_text(encoding="utf-8"))
    all_houses = data["houses"]
    fps = plan_footprints(data)
    if out == OUT:                                                                 # alleen bij de echte run vastleggen
        PLAN_OUT.write_text(json.dumps({"bron": "Tools/Blender/generators/hattem_houses.py (plan_footprints)",
                                        "weggelaten": sorted(i[-6:] for i, f in fps.items() if f["drop"]),
                                        "panden": {i[-6:]: f for i, f in fps.items()}}, indent=1), encoding="utf-8")
    houses = all_houses[:max_n] if max_n else all_houses
    if only:
        houses = [h for h in all_houses if h["id"][-6:] in only]
    dropped = [h["id"][-6:] for h in houses if fps[h["id"]]["drop"]]
    houses = [h for h in houses if not fps[h["id"]]["drop"]]
    print(f"[EW] voetprints: {sum(1 for f in fps.values() if f['trims'])} bijgesneden, weggelaten: {dropped}, "
          f"tuinen: {sum(len(f.get('gardens', [])) for f in fps.values())}")
    stats = {}
    kit_data = json.loads(KIT_JSON.read_text(encoding="utf-8")) if KIT_JSON.exists() else {}
    kit_data.pop("_uitleg", None)
    deco_data = json.loads(DECO_JSON.read_text(encoding="utf-8")) if DECO_JSON.exists() else {}
    deco_data.pop("_uitleg", None)
    for h in houses:
        coll = bpy.data.collections.new(f"SM_Huis_{h['id'][-6:]}")
        bpy.context.scene.collection.children.link(coll)
        coll.instance_offset = (0, 0, 0)
        p, plans = house(h, fps[h["id"]])
        p.to_collection(coll)
        n_ucx = 0
        for c, off in plans:
            n_ucx += collision(coll, c, off, n_ucx)
            stats[c.facade] = stats.get(c.facade, 0) + 1
        pieces = [{"m": f"SM_Kit_{nm}", "t": [round(v, 4) for v in M.translation],
                   "x": [round(v, 5) for v in M.col[0][:3]], "z": [round(v, 5) for v in M.col[2][:3]],
                   "s": [round(v, 4) for v in sc]}
                  for c, _ in plans for nm, M, sc in c.kit]
        if pieces:
            kit_data[coll.name] = pieces
        else:
            kit_data.pop(coll.name, None)
        deco = [{"m": nm, "t": [round(v, 4) for v in M.translation], "x": [round(v, 5) for v in M.col[0][:3]],
                 "z": [round(v, 5) for v in M.col[2][:3]], "s": [round(v, 4) for v in sc], "c": int(cl)}
                for c, _ in plans for nm, M, sc, cl in c.deco]
        if deco:
            deco_data[coll.name] = deco
        else:
            deco_data.pop(coll.name, None)
        coll["ew_plan"] = " + ".join(f"{c.facade}|{c.roof}|{c.storeys} lagen|{c.role or '-'}|deur={c.door_kind}|"
                                     f"vrij={''.join(k for k in 'lrb' if c.expo[k])}|ouderdom={c.age}" for c, _ in plans)
    KIT_JSON.write_text(json.dumps({"_uitleg": "hattem_houses.py: per huis de bouwset-onderdelen (kit_houses_1535.py); "
                                    "t = plek (m, huiscoördinaten Blender: X straat, Y, Z), x/z = assen van het onderdeel, "
                                    "s = schaal langs de eigen x, y en z (rek naar de echte maat)",
                                    **dict(sorted(kit_data.items()))}, indent=0), encoding="utf-8")
    print(f"[EW] bouwset: {sum(len(v) for v in kit_data.values())} onderdelen op {len(kit_data)} huizen -> {KIT_JSON}")
    DECO_JSON.write_text(json.dumps({"_uitleg": "hattem_houses.py dress(): set dressing per huis; m = Unreal-pad, t/x/z "
                                     "zoals huizen_kit.json, s = schaal, c = botsing; hoogte via lijntest in "
                                     "Tools/Unreal/setup_hattem_deco.py", **dict(sorted(deco_data.items()))}, indent=0),
                         encoding="utf-8")
    print(f"[EW] set dressing: {sum(len(v) for v in deco_data.values())} stuks bij {len(deco_data)} huizen -> {DECO_JSON}")
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print(f"[EW] {len(houses)} huizen -> {out} in {time.time() - t0:.0f} s; gevels: {stats}")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--kit" in argv:
        KIT_HOUSES.clear()
        KIT_HOUSES.update(argv[argv.index("--kit") + 1].split(","))
    build(int(argv[argv.index("--max") + 1]) if "--max" in argv else None,
          set(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else None,
          Path(argv[argv.index("--out") + 1]) if "--out" in argv else OUT)
