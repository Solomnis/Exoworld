"""Genereert Art/Blender/Era1500/Architecture/Hattem_Dijkpoort_Bolwerk.blend: het halfronde bolwerk (barbacane) met
geschutkelder buiten de Dijkpoort (roadmap Poorten v4, "Dijkpoort vervolg (b)").

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/dijkpoort_bolwerk.py
Eerst:    python Tools/Terrain/build_hattem_bridges.py   (bridges.json -> outworks -> Voorpoort_Dijkpoort -> grid,
          en Bolwerk_Dijkpoort voor de plaatsing in Unreal)
Ontwerp:  docs/research/DIJKPOORT_BOLWERK_ONTWERP.md, variant B (D-vorm aan de oostkant -Y naast de oprit).

Wat bekend is:
- ✅ [B1] "In het eerste kwart van de 16e eeuw werd aan de buitenzijde een halfrond bolwerk met geschutkelders
  toegevoegd", "een zogenaamde barbacane".
- ⚠️ [B2] Kouwenhovens reconstructie: laag halfrond werk op de grachtrand vóór de linker (oostelijke) voorpoorttoren,
  met een blokje (huisje) erop; de weg loopt erlangs.
Keuzes ❓: alle maten, de kelder met drie geschutnissen (naar Zutphen, Bourgonjetoren ⚠️ [B6]), het open dek met
borstwering en een bus, het huisje met de keldertrap, de toegang vanaf de oprit.

Lokaal = stelsel van de voorpoort (dijkpoort_voorpoort.py): oorsprong midden Dijkpoort op maaiveld (4,579 m NAP),
+X naar buiten (noord), +Y langs de muur naar het westen, Z omhoog. Collectie SM_Poort_Dijkpoort_Bolwerk met
instance_offset (0, 0, 0): in Unreal op dezelfde plek en met dezelfde yaw als de voorpoort (outwork Bolwerk_Dijkpoort).

Opbouw (de 12 stappen van ONTWERP §5):
1. raster -> fundering (laagste maaiveld onder het bolwerk - FOUND) en tufstenen voet (max(maaiveld, water) + FOOT_H);
2. lichaam: D-vorm (keel, twee flanken, halve cirkel) met talud 1:8 onder de zandstenen rondlijst op DECK_Z;
3. kelder (D-vorm, koepel/tongewelf) en 4. drie taps toelopende geschutnissen met sleutelgatschietgaten in een
   zandstenen blok; 5. rookgaten; 6. borstwering met afgeronde bovenkant en twee kanonsgaten; 7. dek (gras, eiken
   geschutvloer, bakstenen pad, trapgat met reling); 8. huisje met leien zadeldak, deur en schoorsteen (rookgat P3);
9. trappen (toegang vanaf de oprit en keldertrap: echte treden + onzichtbare helling, <= 35 graden);
10. inrichting; 11. UCX en verwering. De opening in de keermuur zelf maakt oprit() in dijkpoort_voorpoort.py.
Materiaalslots: MI_Baksteen_Groot, MI_Tufsteen, MI_Zandsteen, MI_Leien, MI_Eiken, MI_IJzer, MI_Graszode,
MI_GlasInLood (donkere achtergrond in de rookgaten), MI_Linnen (lantaarn).
"""
import math
import random
import sys
from contextlib import contextmanager
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import church_kit_v1 as hc  # noqa: E402
import hattem_gates_1535 as hg  # noqa: E402
import dijkpoort_voorpoort as vp  # noqa: E402  (raster, trap- en sleutelgathulpjes; bouwt niets bij import)
from church_kit_v1 import (Group, Openings, bm_box, bm_hull, bm_prism, bm_to_object, cut_object, wall_frame,  # noqa: E402
                           profile_prism, saddle_roof, gable_wall)
from hattem_gates_1535 import weather_and_finish, ngon, bus  # noqa: E402
from scale_refs import reset_scene, material, box_uv  # noqa: E402
from dijkpoort_voorpoort import ground, ground_range, keyhole_profile, flight, landing  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Hattem_Dijkpoort_Bolwerk.blend"
NAME = "SM_Poort_Dijkpoort_Bolwerk"

# --- constanten uit ONTWERP §5 (m, lokaal) -------------------------------------------------------------------------------
SEED = 1521                      # eerste kwart 16e eeuw
FOUND = 0.5; FOOT_H = 0.6        # zoals de voorpoort
WATER_Z = -2.88                  # binnengracht 1,70 m NAP
# vorm
KEEL_X = 15.4                    # buitenkant keel (raakt de oostelijke voorpoorttoren 13,2 / -3,9 / r 2,2)
CX, CY, R = 17.2, -8.8, 5.4      # middelpunt halve cirkel en straal (bij de rondlijst); flanken x KEEL_X..CX op y CY±R
TALUD = 1 / 8                    # straal + 0,125 per m onder de rondlijst
SEG_OUT, SEG_IN = 24, 16
WALL_T, KEEL_T = 2.6, 1.2        # muur op keldervloer, keelmuur
# hoogtes
FLOOR_Z = -2.15; VAULT_SPRING, VAULT_CROWN = -0.65, -0.05
DECK_Z = 0.70                    # = bovenkant zandstenen rondlijst (lijst 0,25 hoog, 0,12 uitstek)
PAR_TOP, PAR_T = 2.10, 1.5       # borstwering
KEEL_PAR_TOP, KEEL_PAR_T = 1.70, 0.5
# geschutnissen (hoek vanuit C, 0 = +X, + naar +Y); P3 eigen start en as
NICHES = [dict(a=25.0), dict(a=-20.0), dict(start_a=-75.0, axis=-110.0)]
NICHE_W_IN, NICHE_W_OUT, NICHE_H, NICHE_H_OUT = 1.5, 0.7, 1.8, 1.2
PORT_R, PORT_SLIT_W, PORT_H, PORT_Z = 0.16, 0.10, 0.82, -1.51   # rond gat + sleuf (keyhole_profile)
SMOKE = 0.25; SMOKE_R = 3.6      # rookgatschachten; P3 via de oostgevel van het huisje
# kanonsgaten in de borstwering
EMBRASURES = [10.0, -45.0]; EMB_SILL = 1.45; EMB_W_IN, EMB_W_OUT = 0.8, 1.6
# toegang en trappen (<= 35 graden)
ACCESS_X = (15.9, 16.9)          # opening in de oostelijke oprit-keermuur, trap van y -2.9 naar -4.6 (+ bordes tot -4.9)
ACCESS_RISERS, CELLAR_RISERS, TREAD = 7, 15, 0.285
CELLAR_STAIR_X = (16.6, 17.5); CELLAR_STAIR_Y = (-11.6, -7.6)   # boven -> beneden
HUT = (15.9, 17.9, -12.7, -7.8); HUT_EAVE, HUT_RIDGE = 2.90, 4.20
GUN_DECK = (19.2, -8.4, 10.0)    # bus() x, y, yaw in graden

# --- afgeleide maten en bijstellingen (2026-11-16, bij het bouwen; zie de print aan het eind) ---------------------------
LIJST_Z0 = DECK_Z - 0.25         # onderkant rondlijst = begin van het talud
WALK_Z = DECK_Z + 0.05           # loopvlak: grasmat / vloer van het huisje
PAR_IN = R - PAR_T               # binnenkant borstwering (r 3,9)
R_IN = R - WALL_T                # binnenkant keldermuur (r 2,8)
KEEL_IN = KEEL_X + KEEL_T        # binnenkant keelmuur (x 16,6)
FLANK_W, FLANK_E = CY + R, CY - R            # buitenkant flanken: y -3,4 (west, aan de oprit) en -14,2 (oost)
RAMP_OUT = -2.95                 # niets van het bolwerk voorbij deze y (keermuur oprit buiten -2,85; ONTWERP: |y| >= 2,9)
NICHE_CROWN_IN = FLOOR_Z + NICHE_H           # -0,35
NICHE_CROWN_OUT = FLOOR_Z + NICHE_H_OUT      # -0,95 (de sleuf van het schietgat loopt daarboven als gleuf de nis in)
NICHE_RISE = 0.3                 # pijl van de segmentboog in de nis
# Het trapgat loopt door tot y -7,75 (ONTWERP: -8,0): langs de keelmuur is het gewelf laag, en met -8,0 stoot je bij het
# afdalen je hoofd (vrije hoogte < 1,8 m). Het huisje wordt daarom 0,35 m langer naar het westen (y -7,45).
# 2026-11-27 (feedback "kan niet dit huisje in"): de speler-capsule is 1,92 m; met -7,75 stootte hij onderaan de trap
# (y ~ -7,95) het hoofd tegen de rand van het gewelf -> trapgat tot -7,3 (0,3 m voorbij de voet van de trap) en het
# huisje 0,45 m langer (binnenkant westgevel = einde trapgat).
TRAPGAT_Y = (CELLAR_STAIR_Y[0], -7.3)
HUT_X0, HUT_X1, HUT_Y0, HUT_Y1 = HUT[0], HUT[1], HUT[2], -7.0
HUT_T = 0.3
DOOR_Y = (-12.3, -11.4)          # deur in de +X-gevel bij de trapkop (de schoorsteen van P3 zit in de oostgevel)
# De bus staat verder naar buiten dan (19,2; -8,4): anders raakt de staart van de affuit het huisje en is er geen
# doorgang tussen huisje en bus voor het pad naar de deur.
GUN = (20.2, -8.35, math.radians(GUN_DECK[2]))
PATH_X = (17.95, 18.75)          # bakstenen pad langs het huisje naar de deur
ACCESS_TOP = -2.93 - (ACCESS_RISERS - 1) * TREAD             # bovenkant trap (-4,61), bordes tot -4,9
ACCESS_LAND = -4.9


def pol(a_deg, r, cx=CX, cy=CY):
    a = math.radians(a_deg)
    return (cx + r * math.cos(a), cy + r * math.sin(a))


def tal(z):
    """Talud: hoe ver de buitenkant op hoogte z verder naar buiten staat dan bij de rondlijst."""
    return max(0.0, LIJST_Z0 - z) * TALUD


def outline(z, n_arc=SEG_OUT, clamp=True):
    """Buitenomtrek (tegen de klok in) op hoogte z: keel recht, flanken en kop met talud; aan de oprit nooit voorbij
    RAMP_OUT."""
    t = tal(z)
    pts = [(KEEL_X, FLANK_W + t), (KEEL_X, FLANK_E - t), (CX, FLANK_E - t)]
    pts += [pol(-90 + 180 * i / n_arc, R + t) for i in range(1, n_arc)]
    pts += [(CX, FLANK_W + t)]
    if clamp:
        pts = [(x, min(y, RAMP_OUT)) for x, y in pts]
    return pts


def inside_body(x, y, z):
    """Ligt (x, y) binnen de buitenomtrek op hoogte z?"""
    t = tal(z)
    if x < KEEL_X:
        return False
    if x <= CX:
        return FLANK_E - t <= y <= min(FLANK_W + t, RAMP_OUT)
    return math.hypot(x - CX, y - CY) <= R + t and y <= RAMP_OUT


def face_d(fr, t, z):
    """Afstand d (langs de normaal van frame fr) waar het punt (t, d, z) op de buitenkant ligt (bisectie)."""
    lo, hi = -3.0, 3.0
    for _ in range(30):
        m = (lo + hi) / 2
        p = fr(t, m, z)
        if inside_body(p.x, p.y, z):
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


class Xform:
    """Group-achtig: transformeert elk stuk eerst (bv. x/y verwisselen voor een nok langs Y, of optillen)."""
    def __init__(self, g, m):
        self.g, self.m = g, m

    def add(self, mat, bm, uv="box"):
        bmesh.ops.transform(bm, matrix=self.m, verts=bm.verts)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self.g.add(mat, bm, uv)


SWAP_XY = Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))


@contextmanager
def stair_base(z_bottom, width):
    """flight()/landing() uit de voorpoort zetten hun onderkant op (laagste maaiveld - FOUND) en gebruiken STAIR_W;
    hier tijdelijk een eigen onderkant (bv. de keldervloer) en breedte."""
    orig_gr, orig_w = vp.ground_range, vp.STAIR_W
    if z_bottom is not None:
        vp.ground_range = lambda *a, **k: (z_bottom + vp.FOUND, z_bottom + vp.FOUND)
    vp.STAIR_W = width
    try:
        yield
    finally:
        vp.ground_range, vp.STAIR_W = orig_gr, orig_w


def rot_pts(cx, cy, yaw, pts):
    c, s = math.cos(yaw), math.sin(yaw)
    return [(cx + c * u - s * v, cy + s * u + c * v, z) for u, v, z in pts]


# --- 1. terrein en fundering ---------------------------------------------------------------------------------------------
def foundation():
    pts = outline(-3.0)
    lo = min(ground(x, y) for x, y in pts)
    lo = min(lo, ground_range(KEEL_X, CX + R, FLANK_E, FLANK_W)[0])
    return lo - FOUND, lo


# --- 2. lichaam, voet, rondlijst -----------------------------------------------------------------------------------------
def body(walls, z_f):
    """Massief lichaam (convex: D-vorm met talud), daarna uitgehold met booleans (kelder, nissen, gaten, trapsneden)."""
    pts = [(x, y, z_f) for x, y in outline(z_f)] + [(x, y, LIJST_Z0) for x, y in outline(LIJST_Z0)] + \
          [(x, y, DECK_Z) for x, y in outline(DECK_Z)]
    walls.append((bm_hull(pts), "MI_Baksteen_Groot"))


def tuff_foot(g):
    """Tufstenen voet rondom (ook langs de keel): bovenkant max(maaiveld, water) + FOOT_H, volgt het talud."""
    segs = []
    o = outline(0.0, clamp=False)
    ring = [o[1], o[2]] + o[3:] + [o[0]]                         # oostflank, kop, westflank (keel apart)
    # keel in stukken van ~1,5 m (van west naar oost) + de rest van de ring
    k = 7
    keel = [(KEEL_X, FLANK_W + (FLANK_E - FLANK_W) * i / k) for i in range(k + 1)]
    for a, b in zip(keel, keel[1:]):
        segs.append((a, b, (-1.0, 0.0)))
    for a, b in zip(ring, ring[1:]):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if mx <= CX + 0.01:
            n = (0.0, -1.0) if my < CY else (0.0, 1.0)
        else:
            d = math.hypot(mx - CX, my - CY)
            n = ((mx - CX) / d, (my - CY) / d)
        segs.append((a, b, n))
    for a, b, n in segs:
        pts = []
        for x, y in (a, b):
            gz = ground(x + n[0] * 0.4, y + n[1] * 0.4)
            top = max(gz, WATER_Z) + FOOT_H
            bot = min(gz, WATER_Z) - 0.6
            is_keel = n == (-1.0, 0.0)
            for z, dd in ((bot, 0.08), (top, 0.08), (top + 0.12, -0.04), (bot, -0.12), (top + 0.12, -0.12)):
                off = (0.0 if is_keel else tal(z) - tal(0.0)) + dd
                py = y + n[1] * off
                if not is_keel:
                    py = min(py, RAMP_OUT)
                pts.append((x + n[0] * off, py, z))
        g.add("MI_Tufsteen", bm_hull(pts))
    return len(segs)


def rondlijst(g):
    """Zandstenen rondlijst (LIJST_Z0 .. DECK_Z, 0,12 uitstek) om de kop en de flanken, niet langs de keel."""
    def piece(p0, p1, n0, n1):
        g.add("MI_Zandsteen", bm_hull([(p[0] + n[0] * d, min(p[1] + n[1] * d, RAMP_OUT), z)
                                       for p, n in ((p0, n0), (p1, n1)) for d in (-0.08, 0.12)
                                       for z in (LIJST_Z0, DECK_Z)]))
    piece((KEEL_X, FLANK_E), (CX, FLANK_E), (0, -1), (0, -1))
    # westflank: onderbroken bij de toegangstrap (2026-11-27, feedback "hier loopt een stuk steen door over de trap": de
    # lijst liep dwars door de trapopening, die alleen uit de muur gesneden wordt)
    for xa, xb in ((KEEL_X, ACCESS_X[0] - 0.02), (ACCESS_X[1] + 0.02, CX)):
        piece((xa, FLANK_W), (xb, FLANK_W), (0, 1), (0, 1))
    for i in range(SEG_OUT):
        a0, a1 = -90 + 180 * i / SEG_OUT, -90 + 180 * (i + 1) / SEG_OUT
        n0 = (math.cos(math.radians(a0)), math.sin(math.radians(a0)))
        n1 = (math.cos(math.radians(a1)), math.sin(math.radians(a1)))
        piece(pol(a0, R), pol(a1, R), n0, n1)


# --- 3. kelder, 4. nissen, 5. rookgaten ---------------------------------------------------------------------------------
def cellar_cutter(op):
    """Kelder: D-vorm (rechte deel x KEEL_IN..CX + halve cirkel r R_IN), wanden tot de aanzet, daarboven een halve
    koepel die over het rechte deel als tongewelf (as langs X) doorloopt; pijl VAULT_CROWN - VAULT_SPRING."""
    rise = VAULT_CROWN - VAULT_SPRING
    pts = []
    for z in (FLOOR_Z, VAULT_SPRING):
        pts += [(KEEL_IN, CY - R_IN, z), (KEEL_IN, CY + R_IN, z)]
        pts += [(*pol(-90 + 180 * i / SEG_IN, R_IN), z) for i in range(SEG_IN + 1)]
    for rr in (2.45, 1.95, 1.3, 0.6):
        z = VAULT_SPRING + rise * (1 - (rr / R_IN) ** 2)
        n = max(4, int(SEG_IN * rr / R_IN))
        pts += [(KEEL_IN, CY - rr, z), (KEEL_IN, CY + rr, z)]
        pts += [(*pol(-90 + 180 * i / n, rr), z) for i in range(n + 1)]
    pts += [(KEEL_IN, CY, VAULT_CROWN), (CX, CY, VAULT_CROWN)]
    op._cutter(bm_hull(pts), "MI_Baksteen_Groot")


def niche_geom():
    """Per nis: start (binnen), as (eenheid), lengte tot 0,6 m voor de buitenkant (op de hoogte van het gat)."""
    zc = PORT_Z + PORT_R
    out = []
    for i, nd in enumerate(NICHES):
        if "a" in nd:
            ax = nd["a"]
            s = pol(ax, R_IN)
        else:
            ax = nd["axis"]
            s = pol(nd["start_a"], R_IN)
        u = (math.cos(math.radians(ax)), math.sin(math.radians(ax)))
        L = 0.0
        while inside_body(s[0] + u[0] * (L + 0.01), s[1] + u[1] * (L + 0.01), zc):
            L += 0.01
        out.append(dict(name=f"P{i + 1}", s=s, u=u, face=L, end=L - 0.6, axis=ax))
    return out


def niche_profile(w, crown):
    spring = crown - NICHE_RISE
    rc = (w * w / 4 + NICHE_RISE ** 2) / (2 * NICHE_RISE)
    prof = [(-w / 2, FLOOR_Z - 0.02), (w / 2, FLOOR_Z - 0.02)]
    for k in range(9):
        t = w / 2 - w * k / 8
        prof.append((t, crown - rc + math.sqrt(max(rc * rc - t * t, 0.0))))
    return prof


def niche_frame(n, along):
    """Frame (t, d, z) loodrecht op de nis-as, op afstand along vanaf de start; d = langs de as."""
    p = (n["s"][0] + n["u"][0] * along, n["s"][1] + n["u"][1] * along)
    return wall_frame(p, n["u"])


def niches(g, op, walls, ng):
    """Taps toelopende nissen met segmentboog; zandstenen blok met sleutelgat in het buitenvlak (ook gesneden), tufstenen
    drempel bij de ingang van de nis."""
    for n in ng:
        f0 = niche_frame(n, -0.35)
        f1 = niche_frame(n, n["end"])
        w0 = NICHE_W_IN + 0.35 * (NICHE_W_IN - NICHE_W_OUT) / (n["end"])   # iets breder waar de nis de kelder in loopt
        pts = [f0(t, 0.0, z) for t, z in niche_profile(w0, NICHE_CROWN_IN)] + \
              [f1(t, 0.0, z) for t, z in niche_profile(NICHE_W_OUT, NICHE_CROWN_OUT)]
        op._cutter(bm_hull(pts), "MI_Baksteen_Groot")
        # sleutelgat: rond gat + sleuf, binnen de laatste 0,6 m iets trechtervormig
        fp = niche_frame(n, n["face"])
        prof = keyhole_profile(0.0, PORT_Z, r=PORT_R, sw=PORT_SLIT_W, h=PORT_H)
        op._cutter(profile_prism(fp, prof, 0.4, -0.75), "MI_Zandsteen")
        op._cutter(profile_prism(fp, [(t, PORT_Z + PORT_R + (z - PORT_Z - PORT_R) * 1.35) for t, z in prof],
                                 -0.3, -0.85, scale=1.6), "MI_Zandsteen")
        # zandstenen blok 0,9 x 1,1 in het buitenvlak (volgt het talud), wordt mee doorgeboord
        # (vlakke voorkant: een scheve hull van vier punten op het gebogen vlak gaf gaten na de boolean)
        # Het blok staat haaks op het muurvlak (bij P3 loopt het gat schuin, 20 graden, door de oostflank).
        tip = fp(0.0, 0.0, 0.0)
        if tip.x > CX:
            nf = ((tip.x - CX) / math.hypot(tip.x - CX, tip.y - CY), (tip.y - CY) / math.hypot(tip.x - CX, tip.y - CY))
        else:
            nf = (0.0, -1.0 if tip.y < CY else 1.0)
        ff = wall_frame((tip.x, tip.y), nf)
        ds = [face_d(ff, t, z) for t in (-0.45, 0.45) for z in (PORT_Z - 0.16, PORT_Z + 0.94)]
        walls.append((bm_hull([ff(t, d, z) for t in (-0.45, 0.45) for z in (PORT_Z - 0.16, PORT_Z + 0.94)
                               for d in (max(ds) + 0.03, min(ds) - 0.12)]), "MI_Zandsteen"))
        # tufstenen drempel bij de ingang (de vloer van de nis = keldervloer)
        fd = niche_frame(n, 0.0)
        g.add("MI_Tufsteen", bm_hull([fd(t, d, z) for t in (-NICHE_W_IN / 2 + 0.05, NICHE_W_IN / 2 - 0.05)
                                      for d in (-0.05, 0.25) for z in (FLOOR_Z - 0.05, FLOOR_Z + 0.03)]))


def smoke(g, op, ng):
    """Rookgaten: schacht SMOKE x SMOKE van de nisboog naar boven. P1/P2: op SMOKE_R vanuit C met een bakstenen kopje en
    ijzeren rooster op het dek; P3: in de oostgevel van het huisje, als schoorsteentje boven het dak uit."""
    spots = []
    for n in ng[:2]:
        spots.append(pol(n["axis"], SMOKE_R))
    n3 = ng[2]
    along = (HUT_Y0 - 0.1 - n3["s"][1]) / n3["u"][1]                 # waar de as van P3 onder de oostgevel komt
    p3 = (n3["s"][0] + n3["u"][0] * along, n3["s"][1] + n3["u"][1] * along)
    h = SMOKE / 2
    for k, (x, y) in enumerate(spots + [p3]):
        op._cutter(bm_box(x - h, x + h, y - h, y + h, NICHE_CROWN_OUT - 0.2, DECK_Z + 0.3), "MI_Baksteen_Groot")
        if k < 2:                                                    # kopje: vier muurtjes + donkere bodem + rooster
            z0, z1, o = WALK_Z - 0.02, WALK_Z + 0.3, 0.225
            for a0, a1, b0, b1 in ((x - o, x + o, y - o, y - h), (x - o, x + o, y + h, y + o),
                                   (x - o, x - h, y - h, y + h), (x + h, x + o, y - h, y + h)):
                g.add("MI_Baksteen_Groot", bm_box(a0, a1, b0, b1, z0, z1))
            g.add("MI_GlasInLood", bm_box(x - h, x + h, y - h, y + h, z0, z0 + 0.05))
            for j in range(4):
                xx = x - h + SMOKE * (j + 0.5) / 4
                g.add("MI_IJzer", bm_box(xx - 0.012, xx + 0.012, y - o + 0.03, y + o - 0.03, z1 - 0.01, z1 + 0.02))
            g.add("MI_IJzer", bm_box(x - o + 0.03, x + o - 0.03, y - 0.012, y + 0.012, z1 + 0.02, z1 + 0.045))
    return spots, p3


# --- 6. borstwering ----------------------------------------------------------------------------------------------------
PAR_PROF = [(0.0, 1.95 - DECK_Z), (0.12, 2.04 - DECK_Z), (0.4, PAR_TOP - DECK_Z), (1.1, PAR_TOP - DECK_Z),
            (1.38, 2.04 - DECK_Z), (1.5, 1.95 - DECK_Z)]   # (afstand vanaf de binnenkant, hoogte boven het dek): rollaag


def par_piece(g, ucx_pts, fpt, ui0, ui1, uo0, uo1, top=None):
    """Stuk borstwering tussen twee 'randen' (u aan de binnenkant -> u aan de buitenkant); fpt(u, s) -> (x, y) met s de
    afstand vanaf de binnenkant (0 .. PAR_T). top = vlakke bovenkant (dorpel van een kanonsgat), anders afgerond."""
    pts = []
    for ui, uo in ((ui0, uo0), (ui1, uo1)):
        def P(s):
            return fpt(ui + (uo - ui) * s / PAR_T, s)
        pts += [(*P(0.0), DECK_Z - 0.02), (*P(PAR_T), DECK_Z - 0.02)]
        if top is None:
            pts += [(*P(s), DECK_Z + h) for s, h in PAR_PROF]
        else:
            pts += [(*P(0.0), top), (*P(PAR_T), top)]
    g.add("MI_Baksteen_Groot", bm_hull(pts))
    ucx_pts.extend(pts)


def arc_fpt(u, s):
    return pol(u, PAR_IN + s)


def parapet(g, ucx):
    di = math.degrees(EMB_W_IN / 2 / PAR_IN)
    do = math.degrees(EMB_W_OUT / 2 / R)
    edges = []                                              # (u binnen, u buiten, soort)
    for i in range(SEG_OUT + 1):
        a = -90 + 180 * i / SEG_OUT
        if all(abs(a - e) > do + 2.0 for e in EMBRASURES):
            edges.append((a, a, "n"))
    for e in EMBRASURES:
        edges += [(e - di, e - do, "l"), (e + di, e + do, "r")]
    edges.sort(key=lambda t: t[0])
    # UCX: aaneengesloten stukken van hoogstens ~30 graden, kanonsgaten vrij
    group, groups = [], []
    for (ai0, ao0, k0), (ai1, ao1, k1) in zip(edges, edges[1:]):
        if k0 == "l" and k1 == "r":                         # kanonsgat: laag stuk tot de dorpel + zandstenen dorpel
            sill = []
            par_piece(g, sill, arc_fpt, ai0, ai1, ao0, ao1, top=EMB_SILL - 0.1)
            ucx.append(bm_hull(sill))
            g.add("MI_Zandsteen", bm_hull([(*arc_fpt(ai + (ao - ai) * s / PAR_T, s), z)
                                           for ai, ao in ((ai0 - 0.5, ao0 - 0.5), (ai1 + 0.5, ao1 + 0.5))
                                           for s in (-0.04, PAR_T + 0.06) for z in (EMB_SILL - 0.1, EMB_SILL)]))
            if group:
                groups.append(group)
            group = []
            continue
        group.append((ai0, ai1, ao0, ao1))
        if ai1 - group[0][0] >= 28.0:
            groups.append(group)
            group = []
    if group:
        groups.append(group)
    for grp in groups:
        pts = []
        for ai0, ai1, ao0, ao1 in grp:
            par_piece(g, pts, arc_fpt, ai0, ai1, ao0, ao1)
        a0, a1 = grp[0][0], grp[-1][1]
        b0, b1 = grp[0][2], grp[-1][3]
        ucx.append(bm_hull([(*arc_fpt(ai + (ao - ai) * s / PAR_T, s), z) for ai, ao in ((a0, b0), (a1, b1))
                            for s in (0.0, PAR_T) for z in (DECK_Z, PAR_TOP)]))
    # flanken: oost over de hele lengte (x keel-borstwering .. CX), west alleen het stukje naast de trapsnede
    for y_out, sgn, xa in ((FLANK_E, 1, KEEL_X + KEEL_PAR_T), (FLANK_W, -1, ACCESS_X[1])):
        def fpt(u, s, y_out=y_out, sgn=sgn):
            return (u, y_out + sgn * (PAR_T - s))
        pts = []
        par_piece(g, pts, fpt, xa, CX, xa, CX)
        ucx.append(bm_hull(pts))
    # lage borstwering op de keel (kant van de poort): baksteen met een zandstenen dekplaat
    g.add("MI_Baksteen_Groot", bm_box(KEEL_X, KEEL_X + KEEL_PAR_T, FLANK_E, FLANK_W, DECK_Z - 0.02, KEEL_PAR_TOP - 0.08))
    g.add("MI_Zandsteen", bm_box(KEEL_X - 0.04, KEEL_X + KEEL_PAR_T + 0.04, FLANK_E, FLANK_W, KEEL_PAR_TOP - 0.08,
                                 KEEL_PAR_TOP))
    ucx.append(bm_box(KEEL_X, KEEL_X + KEEL_PAR_T, FLANK_E, FLANK_W, DECK_Z, KEEL_PAR_TOP))


# --- 7. dek -------------------------------------------------------------------------------------------------------------
def deck(g, rng):
    """Grasmat iets boven DECK_Z (niet onder het huisje en niet over het trapgat), eiken geschutvloer onder de bus,
    bakstenen pad van de toegang naar de deur van het huisje."""
    zg0, zg1 = DECK_Z - 0.01, WALK_Z + 0.01
    r = PAR_IN + 0.05
    dy = math.sqrt(r * r - (HUT_X1 - CX) ** 2)
    arc = [(HUT_X1, CY - dy), (HUT_X1, CY + dy)] + [p for p in (pol(-90 + 180 * i / 32, r) for i in range(33))
                                                     if p[0] > HUT_X1]
    g.add("MI_Graszode", bm_hull([(x, y, z) for x, y in arc for z in (zg0, zg1)]))
    g.add("MI_Graszode", bm_box(KEEL_X + KEEL_PAR_T - 0.02, HUT_X1, HUT_Y1, ACCESS_LAND, zg0, zg1))
    # geschutvloer: eiken planken onder de bus (binnen de borstwering gehouden)
    gx, gy, yaw = GUN
    for k in range(7):
        v0 = -0.85 + 1.7 * k / 7 + 0.006
        v1 = -0.85 + 1.7 * (k + 1) / 7 - 0.006
        g.add("MI_Eiken", bm_hull(rot_pts(gx, gy, yaw, [(u, v, z) for u in (-1.45, 0.75) for v in (v0, v1)
                                                         for z in (zg1 - 0.02, zg1 + 0.08 + rng.uniform(-0.01, 0.0))])))
    for u in (-1.2, 0.5):                                                # dwarsbalken
        g.add("MI_Eiken", bm_hull(rot_pts(gx, gy, yaw, [(uu, v, z) for uu in (u - 0.08, u + 0.08) for v in (-0.88, 0.88)
                                                         for z in (zg1 - 0.03, zg1 + 0.02)])))
    # pad: van het bordes van de toegang schuin naar de hoek van het huisje, dan langs de +X-gevel naar de deur
    zp0, zp1 = DECK_Z, WALK_Z + 0.02
    g.add("MI_Baksteen_Groot", bm_hull([(x, y, z) for x, y in ((ACCESS_X[0] + 0.05, ACCESS_LAND), (ACCESS_X[1], ACCESS_LAND),
                                                               (PATH_X[1], -6.7), (PATH_X[0], -7.45), (PATH_X[0], -6.9))
                                        for z in (zp0, zp1)]))
    g.add("MI_Baksteen_Groot", bm_box(PATH_X[0], PATH_X[1], DOOR_Y[0] - 0.1, -6.8, zp0, zp1))
    return GUN[0], GUN[1]


# --- 8. huisje ----------------------------------------------------------------------------------------------------------
def hut(g, ucx, p3):
    """Trappenhuis en droge bergplaats op het dek: bakstenen muren, zadeldak met leien (nok langs Y), open eiken deur in de
    +X-gevel bij de trapkop, luikje naar de kop, schoorsteen van rookgat P3 in de oostgevel."""
    x0, x1, y0, y1, t = HUT_X0, HUT_X1, HUT_Y0, HUT_Y1, HUT_T
    zb = DECK_Z - 0.02
    sw = Xform(g, SWAP_XY)                                    # saddle_roof/gable_wall leggen de nok langs u = x
    walls_ = [(x0, x0 + t, y0, y1, zb, HUT_EAVE),             # -X (tegen de keelborstwering)
              (x1 - t, x1, y0, DOOR_Y[0], zb, HUT_EAVE), (x1 - t, x1, DOOR_Y[1], y1, zb, HUT_EAVE),
              (x1 - t, x1, DOOR_Y[0], DOOR_Y[1], WALK_Z + 1.95, HUT_EAVE)]
    for b in walls_:
        g.add("MI_Baksteen_Groot", bm_box(*b))
        ucx.append(bm_box(*b))
    for ya, yb in ((y0, y0 + t), (y1 - t, y1)):              # topgevels (oost en west)
        g.add("MI_Baksteen_Groot", bm_box(x0, x1, ya, yb, zb, HUT_EAVE))
        gable_wall(sw, ya, yb, x0, x1, HUT_EAVE - 0.01, HUT_RIDGE - 0.08)
        ucx.append(bm_hull([(x, y, z) for y in (ya, yb) for x, z in ((x0, zb), (x1, zb), (x0, HUT_EAVE), (x1, HUT_EAVE),
                                                                    ((x0 + x1) / 2, HUT_RIDGE - 0.08))]))
    saddle_roof(sw, y0, y1, x0, x1, HUT_EAVE, HUT_RIDGE, over=0.3, gable_over=0.15)
    # dakbotsing: onderkant op de dakrand (2026-11-27, feedback "kan niet dit huisje in": met HUT_EAVE - 0,4 lag de
    # onderkant van de hull 1,75 m boven de vloer, over het hele huisje en de deur -> de capsule (1,8 m) kon er niet in)
    ucx.append(bm_hull([(x, y, z) for y in (y0 - 0.15, y1 + 0.15) for x, z in ((x0 - 0.3, HUT_EAVE - 0.1),
                                                                             (x1 + 0.3, HUT_EAVE - 0.1),
                                                                             ((x0 + x1) / 2, HUT_RIDGE + 0.1))]))
    # deur: zandstenen latei, eiken vleugel open naar buiten plat tegen de gevel (scharnier aan de westkant van de deur)
    g.add("MI_Zandsteen", bm_box(x1 - t - 0.02, x1 + 0.03, DOOR_Y[0] - 0.12, DOOR_Y[1] + 0.12, WALK_Z + 1.95, WALK_Z + 2.12))
    g.add("MI_Zandsteen", bm_box(x1 - t, x1 + 0.05, DOOR_Y[0], DOOR_Y[1], DECK_Z - 0.02, WALK_Z + 0.02))   # dorpel
    dw = DOOR_Y[1] - DOOR_Y[0]
    g.add("MI_Eiken", bm_box(x1 + 0.01, x1 + 0.07, DOOR_Y[1] + 0.02, DOOR_Y[1] + 0.02 + dw - 0.04, WALK_Z + 0.03,
                             WALK_Z + 1.9))
    for zz in (WALK_Z + 0.3, WALK_Z + 1.55):
        g.add("MI_IJzer", bm_box(x1 + 0.07, x1 + 0.085, DOOR_Y[1] + 0.02, DOOR_Y[1] + 0.6, zz, zz + 0.05))
    # luikje naar de kop (dicht, eiken) met een zandstenen dorpel
    ly = (CY - 0.5, CY + 0.15)
    g.add("MI_Eiken", bm_box(x1, x1 + 0.05, ly[0], ly[1], WALK_Z + 1.1, WALK_Z + 1.65))
    g.add("MI_Zandsteen", bm_box(x1 - 0.02, x1 + 0.1, ly[0] - 0.08, ly[1] + 0.08, WALK_Z + 1.02, WALK_Z + 1.1))
    # vloer van het huisje (baksteen) rond het trapgat
    zf0, zf1 = DECK_Z - 0.01, WALK_Z
    xi0, xi1 = x0 + t - 0.01, x1 - t + 0.01
    g.add("MI_Baksteen_Groot", bm_box(xi0, xi1, y0 + t - 0.01, TRAPGAT_Y[0], zf0, zf1))
    g.add("MI_Baksteen_Groot", bm_box(xi0, CELLAR_STAIR_X[0], TRAPGAT_Y[0], y1 - t + 0.01, zf0, zf1))
    g.add("MI_Baksteen_Groot", bm_box(CELLAR_STAIR_X[1], xi1, TRAPGAT_Y[0], y1 - t + 0.01, zf0, zf1))
    # eiken reling langs de open kant van het trapgat (westkant x 16,6; de oostkant ligt tegen de gevel)
    xr = CELLAR_STAIR_X[0] - 0.05
    for yy in (TRAPGAT_Y[0] + 0.45, (TRAPGAT_Y[0] + TRAPGAT_Y[1]) / 2, TRAPGAT_Y[1] - 0.06):
        g.add("MI_Eiken", bm_box(xr - 0.05, xr + 0.05, yy - 0.05, yy + 0.05, WALK_Z - 0.02, WALK_Z + 1.0))
    for zz in (WALK_Z + 0.5, WALK_Z + 0.95):
        g.add("MI_Eiken", bm_box(xr - 0.04, xr + 0.04, TRAPGAT_Y[0] + 0.4, TRAPGAT_Y[1] - 0.02, zz, zz + 0.07))
    ucx.append(bm_box(xr - 0.05, xr + 0.05, TRAPGAT_Y[0] + 0.4, TRAPGAT_Y[1], WALK_Z, WALK_Z + 1.0))
    # schoorsteen van P3 in de oostgevel: 0,6 m boven het dak op die plek
    sx, sy_ = p3
    roof_z = HUT_EAVE + (HUT_RIDGE - HUT_EAVE) * (1 - abs(sx - (x0 + x1) / 2) / ((x1 - x0) / 2))
    top = roof_z + 0.6
    g.add("MI_Baksteen_Groot", bm_box(sx - 0.27, sx + 0.27, sy_ - 0.27, sy_ + 0.27, DECK_Z - 0.02, top))
    g.add("MI_Zandsteen", bm_box(sx - 0.31, sx + 0.31, sy_ - 0.31, sy_ + 0.31, top, top + 0.08))
    g.add("MI_GlasInLood", bm_box(sx - 0.12, sx + 0.12, sy_ - 0.12, sy_ + 0.12, top + 0.02, top + 0.081))
    ucx.append(bm_box(sx - 0.27, sx + 0.27, sy_ - 0.27, sy_ + 0.27, DECK_Z, top))
    return top


# --- 9. trappen ---------------------------------------------------------------------------------------------------------
def access(g, op, ucx, zr):
    """Toegang vanaf de oprit: trap in een open snede door het vulstuk, de westflank en de borstwering naar het dek."""
    z0 = zr(sum(ACCESS_X) / 2) + 0.03                          # bovenkant drempel = weg
    r = (WALK_Z - z0) / ACCESS_RISERS
    op._cutter(bm_box(ACCESS_X[0], ACCESS_X[1], ACCESS_LAND - 0.01, -2.5, z0 - 0.05, PAR_TOP + 1.0), "MI_Baksteen_Groot")
    with stair_base(None, ACCESS_X[1] - ACCESS_X[0]):
        ang, z_top = flight(g, ucx, (ACCESS_X[0], -2.93), (0, -1), (1, 0), ACCESS_RISERS - 1, z0, r)
        landing(g, ucx, ACCESS_X[0], ACCESS_X[1], ACCESS_LAND, ACCESS_TOP, WALK_Z)
    return ang, z0, r


def cellar_stair(g, op, ucx):
    """Keldertrap langs de binnenkant van de keel, van het huisje (y -11,6) naar de keldervloer (y -7,6); trapgat."""
    op._cutter(bm_box(CELLAR_STAIR_X[0], CELLAR_STAIR_X[1], TRAPGAT_Y[0], TRAPGAT_Y[1], VAULT_SPRING - 0.3, DECK_Z + 0.3),
               "MI_Baksteen_Groot")
    r = (WALK_Z - FLOOR_Z) / CELLAR_RISERS
    with stair_base(FLOOR_Z - 0.05, CELLAR_STAIR_X[1] - CELLAR_STAIR_X[0]):
        ang, z_top = flight(g, ucx, (CELLAR_STAIR_X[0], CELLAR_STAIR_Y[1]), (0, -1), (1, 0), CELLAR_RISERS - 1, FLOOR_Z, r)
    return ang, r


def fillers(g, ucx, zr):
    """Vulstukken: tussen torenvoet en keel (tot DECK_Z), en tussen de keermuur van de oprit en de westflank (tot de
    bovenkant van de keermuur; bij de toren lager, zodat het bussengat van de oostelijke toren vrij blijft)."""
    lo, _ = ground_range(14.6, KEEL_X, -5.8, -3.4)
    b = (14.6, KEEL_X + 0.05, -5.8, -3.45, lo - FOUND, DECK_Z)
    g.add("MI_Baksteen_Groot", bm_box(*b))
    g.add("MI_Zandsteen", bm_box(14.56, KEEL_X + 0.05, -5.84, -3.41, DECK_Z, DECK_Z + 0.1))
    ucx.append(bm_box(*b))
    for xa, xb in ((KEEL_X, ACCESS_X[0]), (ACCESS_X[1], CX)):
        lo, _ = ground_range(xa, xb, -3.45, -2.9)
        pts = []
        for x in (xa, xb):
            top = zr(x) + 0.6 - 0.1
            if xb <= ACCESS_X[0]:
                top = min(top, -0.35)                             # vuurlijn van het bussengat (onderkant -0.15 bij x 15,3)
            pts += [(x, y, z) for y in (-2.9, -3.45) for z in (lo - FOUND, top)]
        g.add("MI_Baksteen_Groot", bm_hull(pts))
        ucx.append(bm_hull(pts))
        g.add("MI_Zandsteen", bm_hull([(x, y, (zr(x) + 0.6 if xb > ACCESS_X[0] else min(zr(x) + 0.6, -0.25)) + dz)
                                       for x in (xa, xb) for y in (-2.9, -3.45) for dz in (-0.1, 0.0)]))


# --- 10. inrichting -----------------------------------------------------------------------------------------------------
def barrel(g, x, y, z, r=0.18, h=0.5):
    rings = [(0.0, r * 0.88), (h * 0.5, r), (h, r * 0.88)]
    g.add("MI_Eiken", bm_hull([(px, py, z + dz) for dz, rr in rings for px, py in ngon(x, y, rr, 12)]))
    for dz in (0.07, h - 0.1):
        rr = r * 0.88 + (r - r * 0.88) * (dz / (h * 0.5) if dz < h * 0.5 else (h - dz) / (h * 0.5)) + 0.008
        g.add("MI_IJzer", bm_prism(ngon(x, y, rr, 12), z + dz, z + dz + 0.03))


def ball(g, x, y, z, r=0.09):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, z))
    g.add("MI_Zandsteen", bm)


def furnish(g, ucx, ng, rng):
    """Bus op het dek, steenbus op een blokaffuit in nis P1, kogelpiramide in P2, kogelbak, rek met laadstok en wisser,
    emmer, twee kruitvaten in het huisje, haak met lantaarn in de kelder."""
    gx, gy, yaw = GUN
    bus(Xform(g, Matrix.Translation((0, 0, WALK_Z + 0.08))), gx, gy, yaw)
    ucx.append(bm_hull(rot_pts(gx, gy, yaw, [(u, v, z) for u in (-1.4, 1.45) for v in (-0.5, 0.5)
                                              for z in (WALK_Z, WALK_Z + 1.15)])))
    # steenbus in P1: eiken blok met ijzeren loop, op de as van de nis, monding vlak voor het gat
    n1 = ng[0]
    fz = niche_frame(n1, 0.0)
    a0, a1 = n1["end"] - 1.5, n1["end"] - 0.25
    g.add("MI_Eiken", bm_hull([fz(t, d, z) for t in (-0.27, 0.27) for d in (a0, a1 - 0.15)
                               for z in (FLOOR_Z, PORT_Z + 0.02)]))
    g.add("MI_Eiken", bm_hull([fz(t, d, z) for t in (-0.3, 0.3) for d in (a0 + 0.05, a0 + 0.25)
                               for z in (FLOOR_Z, PORT_Z + 0.12)]))           # achterklos
    zc = PORT_Z + PORT_R + 0.02
    g.add("MI_IJzer", bm_hull([fz(rr * math.cos(q), d, zc + rr * math.sin(q))
                               for d, rr in ((a0 + 0.2, 0.19), (a1 - 0.1, 0.16), (a1, 0.18))
                               for q in (2 * math.pi * k / 10 for k in range(10))]))
    for d in (a0 + 0.5, a1 - 0.45):                                          # ijzeren banden om blok en loop
        g.add("MI_IJzer", bm_hull([fz(t, dd, z) for t in (-0.29, 0.29) for dd in (d, d + 0.05)
                                   for z in (PORT_Z - 0.05, PORT_Z + 0.04)]))
    ucx.append(bm_hull([fz(t, d, z) for t in (-0.3, 0.3) for d in (a0, a1) for z in (FLOOR_Z, zc + 0.2)]))
    # kogelpiramide in P2 (stenen kogels Ø 0,18), tegen de zijwand
    n2 = ng[1]
    f2 = niche_frame(n2, 0.0)
    r_b = 0.09
    for lvl, cnt in enumerate((3, 2, 1)):
        for i in range(cnt):
            for j in range(cnt):
                off = (3 - cnt) * r_b
                ball(g, *f2(0.15 + off + 2 * r_b * i, 0.75 + off + 2 * r_b * j,
                            FLOOR_Z + r_b + lvl * r_b * 1.414).to_tuple())
    # kogelbak op het dek naast de bus
    bx, by = gx - 1.0, gy - 1.35
    bz = WALK_Z
    for b in ((bx - 0.3, bx + 0.3, by - 0.2, by - 0.16), (bx - 0.3, bx + 0.3, by + 0.16, by + 0.2),
              (bx - 0.3, bx - 0.26, by - 0.2, by + 0.2), (bx + 0.26, bx + 0.3, by - 0.2, by + 0.2)):
        g.add("MI_Eiken", bm_box(*b, bz, bz + 0.3))
    g.add("MI_Eiken", bm_box(bx - 0.28, bx + 0.28, by - 0.18, by + 0.18, bz, bz + 0.05))
    for i, (dx, dy) in enumerate(((-0.17, -0.07), (0.0, 0.08), (0.17, -0.06), (-0.1, 0.09), (0.12, 0.1))):
        ball(g, bx + dx, by + dy, bz + 0.05 + r_b + (0.12 if i > 2 else 0.0))
    ucx.append(bm_box(bx - 0.3, bx + 0.3, by - 0.2, by + 0.2, bz, bz + 0.3))
    # emmer met water bij de bus
    ex, ey, ez = gx - 1.05, gy + 1.3, WALK_Z
    g.add("MI_Eiken", bm_hull([(x, y, ez) for x, y in ngon(ex, ey, 0.13, 10)] +
                              [(x, y, ez + 0.3) for x, y in ngon(ex, ey, 0.16, 10)]))
    for zz in (ez + 0.05, ez + 0.24):
        g.add("MI_IJzer", bm_prism(ngon(ex, ey, 0.135 + (zz - ez) * 0.1 + 0.008, 10), zz, zz + 0.025))
    g.add("MI_GlasInLood", bm_prism(ngon(ex, ey, 0.15, 10), ez + 0.24, ez + 0.25))
    # rek met laadstok en wisser tegen de borstwering (-35 graden)
    ra = -35.0
    rx, ry = pol(ra, PAR_IN - 0.12)
    tx, ty = -math.sin(math.radians(ra)), math.cos(math.radians(ra))      # langs de borstwering
    nx, ny = math.cos(math.radians(ra)), math.sin(math.radians(ra))        # naar de borstwering
    for s in (-0.45, 0.45):                                               # twee stijlen met een regel
        px, py = rx + tx * s, ry + ty * s
        g.add("MI_Eiken", bm_box(px - 0.04, px + 0.04, py - 0.04, py + 0.04, WALK_Z - 0.02, WALK_Z + 1.25))
    g.add("MI_Eiken", bm_hull([(rx + tx * s + nx * d, ry + ty * s + ny * d, z) for s in (-0.5, 0.5) for d in (-0.03, 0.03)
                               for z in (WALK_Z + 1.05, WALK_Z + 1.12)]))
    for k, s in enumerate((-0.2, 0.2)):                                   # stokken schuin tegen de regel
        foot = (rx + tx * s - nx * 0.35, ry + ty * s - ny * 0.35, WALK_Z)
        head = (rx + tx * s + nx * 0.02, ry + ty * s + ny * 0.02, WALK_Z + 2.3)
        g.add("MI_Eiken", bm_hull([(p[0] + dx, p[1] + dy, p[2]) for p in (foot, head) for dx in (-0.025, 0.025)
                                   for dy in (-0.025, 0.025)]))
        hz = WALK_Z + 2.05
        hx_ = foot[0] + (head[0] - foot[0]) * (hz - WALK_Z) / 2.3
        hy_ = foot[1] + (head[1] - foot[1]) * (hz - WALK_Z) / 2.3
        if k == 0:                                                        # laadstok: houten schijf
            g.add("MI_Eiken", bm_prism(ngon(hx_, hy_, 0.09, 10), hz, hz + 0.18))
        else:                                                             # wisser: schapenvacht om een klos
            g.add("MI_Linnen", bm_prism(ngon(hx_, hy_, 0.1, 10), hz - 0.05, hz + 0.25))
    # kruitvaten in het huisje (droog), op de strook naast het trapgat
    for yy in (-10.85, -10.4):
        barrel(g, HUT_X0 + HUT_T + 0.155, yy, WALK_Z, r=0.15, h=0.45)
    ucx.append(bm_box(HUT_X0 + HUT_T, HUT_X0 + HUT_T + 0.31, -11.0, -10.25, WALK_Z, WALK_Z + 0.45))
    # haak met lantaarn in de kelder, aan het gewelf bij het middelpunt (zelfde opbouw als in de voorpoort)
    lx, ly = CX + 0.4, CY
    hz = VAULT_CROWN - 0.02
    g.add("MI_IJzer", bm_box(lx - 0.01, lx + 0.01, ly - 0.01, ly + 0.01, hz - 0.3, hz + 0.1))
    lz = hz - 0.55
    g.add("MI_IJzer", bm_box(lx - 0.005, lx + 0.005, ly - 0.005, ly + 0.005, lz + 0.16, hz - 0.3))
    g.add("MI_IJzer", bm_hull([(lx + dx, ly + dy, lz + 0.16) for dx in (-0.09, 0.09) for dy in (-0.09, 0.09)] +
                              [(lx, ly, lz + 0.24)]))
    g.add("MI_Linnen", bm_box(lx - 0.075, lx + 0.075, ly - 0.075, ly + 0.075, lz - 0.1, lz + 0.15))
    g.add("MI_IJzer", bm_box(lx - 0.09, lx + 0.09, ly - 0.09, ly + 0.09, lz - 0.13, lz - 0.1))
    return (lx, ly, lz)


# --- 11. collision (lichaam) --------------------------------------------------------------------------------------------
def body_ucx(ucx, ng, z_f):
    """Convexe blokken: onderlaag (fundering .. keldervloer) over de hele plattegrond, kelderplafond als vlakke doos
    (gewelf zonder collision) met het trapgat open, ringmuur in sectoren tussen de nissen, per nis twee zijstukken, een
    stuk erboven en de kop met het schietgat; keel, flanken en de trapsnede van de toegang open."""
    top = WALK_Z

    def ring_pt(a, r, z):
        return (*pol(a, r), z)

    def r_face(z):
        return R + tal(z)
    # onderlaag
    ucx.append(bm_hull([(x, y, z) for z in (z_f, FLOOR_Z) for x, y in outline(z, 12)]))
    # kelderplafond (VAULT_CROWN .. dek), zonder trapgat
    cx1 = CELLAR_STAIR_X[1]
    dy = math.sqrt(R_IN ** 2 - (cx1 - CX) ** 2)
    pts = [(cx1, CY - dy), (cx1, CY + dy)] + [p for p in (pol(-90 + 180 * i / 12, R_IN) for i in range(13)) if p[0] > cx1]
    ucx.append(bm_hull([(x, y, z) for x, y in pts for z in (VAULT_CROWN, top)]))
    ucx.append(bm_box(KEEL_IN, cx1, TRAPGAT_Y[1], CY + R_IN, VAULT_CROWN, top))
    # sectoren van de ringmuur (FLOOR .. dek) buiten de nissen
    wedges = []
    for n in ng[:2]:
        da = math.degrees(NICHE_W_IN / 2 / R_IN) + 1.0
        wedges.append((n["axis"] - da, n["axis"] + da))
    s3 = ng[2]
    a3 = -59.5                                                 # P3: einde van de nismond op de binnenkant
    breaks = [(a3, wedges[1][0]), (wedges[1][1], wedges[0][0]), (wedges[0][1], 65.0), (65.0, 90.0)]
    for a0, a1 in breaks:
        n = max(2, int((a1 - a0) / 7.5) + 1)
        angs = [a0 + (a1 - a0) * i / (n - 1) for i in range(n)]
        ucx.append(bm_hull([ring_pt(a, rr, z) for a in (a0, a1) for rr, z in ((R_IN, FLOOR_Z), (R_IN, top))] +
                           [ring_pt(a, r_face(z), z) for a in angs for z in (FLOOR_Z, LIJST_Z0, top)]))
    # nissen P1, P2: zijstukken, stuk erboven, kop
    for n in ng[:2]:
        da = math.degrees(NICHE_W_IN / 2 / R_IN) + 1.0
        f = niche_frame(n, 0.0)
        e = n["end"]
        for sgn in (-1, 1):
            a_edge = n["axis"] + sgn * da
            side_in = f(sgn * NICHE_W_IN / 2, 0.0, 0.0)
            side_out = f(sgn * NICHE_W_OUT / 2, e, 0.0)
            ang_out = math.degrees(math.atan2(side_out.y - CY, side_out.x - CX))
            pts = []
            for z in (FLOOR_Z, top):
                pts += [ring_pt(a_edge, R_IN, z), (side_in.x, side_in.y, z), (side_out.x, side_out.y, z)]
            pts += [ring_pt(a, r_face(z), z) for a in (a_edge, ang_out) for z in (FLOOR_Z, LIJST_Z0, top)]
            ucx.append(bm_hull(pts))
        ucx.append(bm_hull([f(t, d, z) for d, w in ((0.0, NICHE_W_IN), (e, NICHE_W_OUT)) for t in (-w / 2, w / 2)
                            for z in ((NICHE_CROWN_IN if d == 0 else NICHE_CROWN_OUT) + 0.02, top)]))
        ucx.append(bm_hull([f(t, d, z) for t in (-NICHE_W_OUT / 2, NICHE_W_OUT / 2) for d in (e, n["face"] + tal(FLOOR_Z))
                            for z in (FLOOR_Z, top)]))
    # P3 (schuin door de oostflank): zijstuk aan de keelkant, zijstuk naar de kop, stuk erboven, kop
    f = niche_frame(s3, 0.0)
    e = s3["end"]
    li, lo_ = f(-NICHE_W_IN / 2, 0.0, 0.0), f(-NICHE_W_OUT / 2, e, 0.0)
    ri, ro = f(NICHE_W_IN / 2, 0.0, 0.0), f(NICHE_W_OUT / 2, e, 0.0)
    k = (CY - R_IN - li.y) / (lo_.y - li.y)                     # nis-zijde waar die de kelderwand (y -11,6) kruist:
    xk = li.x + (lo_.x - li.x) * k                              # niet verder, anders zit de keldertrap erin
    keel_side = [(KEEL_IN, CY - R_IN), (xk, CY - R_IN), (lo_.x, lo_.y), (KEEL_IN, FLANK_E - tal(FLOOR_Z))]
    head_side = [(ri.x, ri.y), (ro.x, ro.y), pol(a3, R_IN)] + [pol(a, r_face(0.0)) for a in (a3, -67.5, -75.0, -82.5, -90.0)]
    for side, zz in ((keel_side, None), (head_side, None)):
        pts = [(x, y, z) for x, y in side for z in (FLOOR_Z, top)]
        if side is head_side:
            pts += [ring_pt(a, r_face(z), z) for a in (a3, -75.0, -90.0) for z in (FLOOR_Z, LIJST_Z0)]
        ucx.append(bm_hull(pts))
    ucx.append(bm_hull([f(t, d, z) for d, w in ((0.0, NICHE_W_IN), (e, NICHE_W_OUT)) for t in (-w / 2, w / 2)
                        for z in ((NICHE_CROWN_IN if d == 0 else NICHE_CROWN_OUT) + 0.02, top)]))
    ucx.append(bm_hull([f(t, d, z) for t in (-NICHE_W_OUT / 2 - 0.05, NICHE_W_OUT / 2 + 0.05)
                        for d in (e, s3["face"] + 0.3) for z in (FLOOR_Z, top)]))
    # keel en westflank, met de snede van de toegang open (daar de trap-UCX)
    z_cut = -0.66
    ucx.append(bm_box(KEEL_X, KEEL_IN, FLANK_E, ACCESS_LAND, FLOOR_Z, top))
    ucx.append(bm_box(KEEL_X, ACCESS_X[0], ACCESS_LAND, FLANK_W, FLOOR_Z, top))
    ucx.append(bm_box(ACCESS_X[0], ACCESS_X[1], ACCESS_LAND, FLANK_W, FLOOR_Z, z_cut))
    ucx.append(bm_box(KEEL_IN, CX, CY + R_IN, ACCESS_LAND, FLOOR_Z, top))
    ucx.append(bm_box(ACCESS_X[1], CX, ACCESS_LAND, FLANK_W, FLOOR_Z, top))


# --- bouwen -------------------------------------------------------------------------------------------------------------
def pre_cuts(coll):
    """Extra snedes om de 1,5 m (x 15 .. 23, y -15 .. -3), zodat de vertexkleur van weather_and_finish verloopt."""
    for ob in coll.objects:
        if ob.type != "MESH" or not any(k in ob.name for k in ("Muur", "Baksteen", "Tufsteen")):
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        for co, no in ([((15.0 + 1.5 * i, 0, 0), (1, 0, 0)) for i in range(6)] +
                       [((0, -15.0 + 1.5 * j, 0), (0, 1, 0)) for j in range(9)]):
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=co, plane_no=no)
        bmesh.ops.dissolve_degenerate(bm, dist=2e-3, edges=bm.edges)     # snippers van de snedes en de booleans
        bm.to_mesh(ob.data)
        bm.free()


def build():
    reset_scene()
    for nm, rgb in (("MI_Baksteen_Groot", (0.45, 0.2, 0.15)), ("MI_Zandsteen", (0.7, 0.62, 0.45)),
                    ("MI_Leien", (0.18, 0.19, 0.22)), ("MI_GlasInLood", (0.05, 0.07, 0.06)), ("MI_Eiken", (0.3, 0.22, 0.15)),
                    ("MI_Tufsteen", (0.55, 0.52, 0.45)), ("MI_IJzer", (0.1, 0.1, 0.11)), ("MI_Linnen", (0.7, 0.62, 0.45)),
                    ("MI_Graszode", (0.25, 0.32, 0.12))):
        hc.MATS[nm] = material(nm, rgb)
    hg.RNG.seed(SEED)
    rng = random.Random(SEED)
    coll = bpy.data.collections.new(NAME)
    bpy.context.scene.collection.children.link(coll)
    coll.instance_offset = (0, 0, 0)
    g, op, walls, ucx = Group(), Openings(), [], []

    rp, _ = vp.load_ramp()
    if rp is None:
        raise SystemExit("[EW] geen Oprit_Dijkpoort in bridges.json (eerst Tools/Terrain/build_hattem_bridges.py)")

    def zr(x):
        return rp["z0"] + (rp["z1"] - rp["z0"]) * (x - rp["x0"]) / (rp["x1"] - rp["x0"])

    # 1-2
    z_f, lo = foundation()
    body(walls, z_f)
    n_foot = tuff_foot(g)
    rondlijst(g)
    # 3-5
    cellar_cutter(op)
    ng = niche_geom()
    niches(g, op, walls, ng)
    spots, p3 = smoke(g, op, ng)
    # 6-8
    parapet(g, ucx)
    deck(g, rng)
    chimney_top = hut(g, ucx, p3)
    # 9
    a_acc, z_road, r_acc = access(g, op, ucx, zr)
    a_cel, r_cel = cellar_stair(g, op, ucx)
    fillers(g, ucx, zr)
    # 10
    lantern = furnish(g, ucx, ng, rng)
    # 11
    body_ucx(ucx, ng, z_f)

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

    pre_cuts(coll)
    weather_and_finish(coll, dict(hx=19.0, hy=8.8, top=PAR_TOP), SEED)
    for i, bm in enumerate(ucx):
        ob = bm_to_object(bm, f"UCX_{NAME}_{i:02d}", None, coll)
        ob.display_type = "WIRE"
        ob.hide_render = True
    e = bpy.data.objects.new("SOCKET_Lantaarn", None)
    e.location = lantern
    e.empty_display_size = 0.3
    coll.objects.link(e)

    # controles
    xs = [v.co.x for o in coll.objects if o.type == "MESH" and not o.name.startswith("UCX_") for v in o.data.vertices]
    ys = [v.co.y for o in coll.objects if o.type == "MESH" and not o.name.startswith("UCX_") for v in o.data.vertices]
    ymax = max(ys)
    print(f"[EW] bolwerk: x {min(xs):.2f} .. {max(xs):.2f}, y {min(ys):.2f} .. {ymax:.2f} "
          f"({'OK' if ymax <= -2.9 + 1e-3 else 'TE DICHT BIJ DE OPRIT'}: niets binnen |y| < 2,9)")
    print(f"[EW] fundering {z_f:+.2f} (laagste maaiveld {lo:+.2f} - {FOUND}), keldervloer {FLOOR_Z}, gewelf "
          f"{VAULT_SPRING}/{VAULT_CROWN}, dek {DECK_Z} (loopvlak {WALK_Z}), borstwering {PAR_TOP}, huisje {HUT_EAVE}/"
          f"{HUT_RIDGE}, schoorsteen P3 tot {chimney_top:.2f}; {n_foot} stukken tufstenen voet")
    for n in ng:
        tip = (n["s"][0] + n["u"][0] * n["face"], n["s"][1] + n["u"][1] * n["face"])
        print(f"[EW] nis {n['name']}: as {n['axis']:+.0f} graden, start ({n['s'][0]:.2f}; {n['s'][1]:.2f}), schietgat "
              f"({tip[0]:.2f}; {tip[1]:.2f}) maaiveld daar {ground(*tip):+.2f}, nis {n['end']:.2f} m lang")
    print(f"[EW] rookgaten P1/P2 op {[(round(x, 2), round(y, 2)) for x, y in spots]}, P3 ({p3[0]:.2f}; {p3[1]:.2f})")
    print(f"[EW] toegang: drempel {z_road:+.2f}, {ACCESS_RISERS} optreden x {r_acc:.3f} / {TREAD}: {a_acc:.1f} graden; "
          f"keldertrap {CELLAR_RISERS} x {r_cel:.3f}: {a_cel:.1f} graden")
    print(f"[EW] SOCKET_Lantaarn op ({lantern[0]:.2f}, {lantern[1]:.2f}, {lantern[2]:.2f})")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in coll.objects
               if o.type == "MESH" and not o.name.startswith("UCX_"))
    print(f"[EW] {NAME} -> {OUT} ({tris} driehoeken, doel 12-18k; {len(ucx)} collision-blokken)")


if __name__ == "__main__":
    build()
