"""Karavaanland, gebied 1: hoogte, plekken en routes (2026-12-02, roadmap 2.1-2.2). Eén bron voor de plattegrond
(Tools/Scripts/draw_karavaan_plan.py), de hoogtekaart (Tools/Terrain/build_karavaan_heightmap.py) en het blokmodel
(Tools/Unreal/setup_karavaan_map.py). Coördinaten: meter, oorsprong linksonder (zuidwest) van het gebied, x = oost, y = noord.
Alles is ontwerp ❓ (docs/design/karavaanland/PLAN_GEBIED1.md).
"""
import math

SIZE = 500.0                                         # m, het speelgebied


# Versie 2 (2026-12-02, V8 van de gebruiker): het land loopt omhoog van zuidwest naar noordoost. Hoe hoger, hoe rijker.
# Beneden (zuidwest): ruig, duinen, droge geulen en de rovers. De route klimt door een kloof naar de karavanserai op een
# terras, daarboven akkers en dorp, bovenaan de bron, rijke huizen met tuinen en de weg naar Shekaf.
def height(x, y):
    t = (x + y) / 1000.0                                             # 0 linksonder .. 1 rechtsboven
    h = 90 * t ** 1.4                                                # algemene klim
    for lo, hi_, step in ((0.38, 0.45, 8), (0.55, 0.60, 7), (0.70, 0.74, 6)):   # terrassen
        h += step / (1 + math.exp(-(t - (lo + hi_) / 2) * 120))
    if t < 0.42:                                                     # duinen en ruwe grond beneden
        w = (0.42 - t) / 0.42
        h += w * (9.0 * math.sin(x / 23 + 1.3 * math.sin(y / 31)) ** 2 + 3.0 * math.sin(y / 13 + x / 41))
    # rotsrug langs de eerste terrasrand (v1 had geen echte wanden: de kloof was bijna niet te zien, 2026-12-02)
    h += 28 * math.exp(-((t - 0.40) / 0.035) ** 2)
    # kloof: de route snijdt door de eerste terrasrand, van (150, 140) naar (250, 230)
    u = max(0.0, min(1.0, ((x - 150) * 100 + (y - 140) * 90) / (100 ** 2 + 90 ** 2)))
    d = math.hypot(x - (150 + 100 * u), y - (140 + 90 * u))
    if 0.0 < u < 1.0 and d < 40:
        floor_ = 18 + 22 * u
        h = min(h, floor_ + max(0.0, d - 5) * 4.0)                     # steilere wanden
    # vlak terras onder de karavanserai (2026-12-02, bouwset 2.4): 46 x 46 m op SERAI_Z, 6 m zachte rand
    for (px, py), (hw, hh), pz in PADS:              # vlakke terrassen onder gebouwen, 6 m zachte rand
        dx, dy = max(0.0, abs(x - px) - hw), max(0.0, abs(y - py) - hh)
        k = min(1.0, math.hypot(dx, dy) / 6.0)
        k = k * k * (3 - 2 * k)
        h = pz + (h - pz) * k
    for (px, py), r, pz in PITS:                      # kuil voor een half verdiept reservoir (muur dekt de rand)
        if math.hypot(x - px, y - py) < r:
            h = min(h, pz)
    return h


SERAI_C = (275.0, 245.0)                             # midden van De Drie Lantaarns (40 x 40 m)
SERAI_Z = 44.0                                       # m, hoogte van het terras
BAD_C = (455.0, 415.0)                               # badhuis in het rijke deel (roadmap 2.4b), 15 x 7 m, ingang west
BAD_Z = None                                         # wordt hieronder gezet: hoogte van het land op dat punt
PADS = [(SERAI_C, (23.0, 23.0), SERAI_Z)]
PITS = []                                            # (midden, straal m, bodem m)

BAD_Z = round(height(*BAD_C), 1)                     # land zonder badterras (PADS heeft het nog niet)
PADS.append((BAD_C, (10.0, 6.0), BAD_Z))
# waterplaats (roadmap 2.5): reservoir (rond, buiten 9,2 m) en hut van de waterbeheerder op één terras
RES_C, HUT_C = (379.0, 399.0), (388.0, 405.0)
WATER_Z = round(height(386.0, 402.0), 1)
PADS.append(((384.0, 402.0), (10.0, 7.0), WATER_Z))
PITS.append((RES_C, 4.5, WATER_Z - 2.6))

# dorp (roadmap 2.4, 2026-12-02): 3 rijen van 4 huizen; onderste rij arm (type B, 1 laag), daarboven type A (2 lagen).
# Elk huis een vlak terras; voorkant (deur) de helling af. (x, y, type)
DORP = [(300.0 + col * 13 + row * 4, y0, "A" if row else "B")
        for row, y0 in enumerate((300.0, 318.0, 336.0)) for col in range(4)]


def _downhill_yaw(x, y):
    """Unreal-yaw waarbij de voorkant van een huis (Blender -Y) de helling af wijst (land zonder huisterrassen)."""
    gx = height(x + 2.0, y) - height(x - 2.0, y)
    gy = height(x, y + 2.0) - height(x, y - 2.0)
    dx, dy = -gx, gy                                  # helling af, in Unreal-richting (gebied-y omgekeerd)
    # de FBX-import spiegelt Y: Blender -Y (voorkant) wordt Unreal +Y. Lokaal +Y na yaw t = (-sin t, cos t) = (dx, dy)
    return round(math.degrees(math.atan2(-dx, dy)), 1)


DORP_Z = [round(height(_x, _y), 1) for _x, _y, _t in DORP]
DORP_YAW = [_downhill_yaw(_x, _y) for _x, _y, _t in DORP]
for (_x, _y, _t), _z in zip(DORP, DORP_Z):
    PADS.append(((_x, _y), (4.6, 4.0) if _t == "A" else (3.2, 3.0), _z))


PLACES = {
    "Roverskamp (beneden, tussen duinen en rotsen)": ("rect", (55, 60, 110, 105), (170, 60, 50)),
    "Kloof met rotsgraf in de wand": ("dot", (205, 195), (120, 70, 140)),
    "Karavanserai De Drie Lantaarns (40 x 40 m)": ("rect", (255, 225, 295, 265), (196, 160, 110)),
    "Dorp: arme huizen bij de serai, hoger midden": ("rect", (300, 300, 350, 345), (175, 150, 120)),
    "Waterplaats: bron, waterhut, reservoir": ("rect", (380, 395, 396, 408), (90, 140, 190)),
    "Rijke huizen met tuinen (bovenaan)": ("rect", (410, 430, 480, 485), (205, 185, 140)),
    "Badhuis": ("rect", (447, 411, 463, 419), (150, 120, 90)),
    "Reservoir en waterhut": ("rect", (374, 395, 391, 408), (90, 140, 190)),
}
ROUTES = [  # (naam, punten, kleur)
    # 2026-12-02 (looptest): de route liep door de serai en door het dorp; nu langs de zuidkant van de serai en oostelijk om het dorp
    ("karavaanroute", [(0, 60), (60, 120), (150, 140), (205, 185), (250, 230), (262, 218), (300, 218), (322, 262),
                       (360, 292), (380, 330), (400, 380), (420, 420), (500, 470)], (110, 80, 40)),
    ("poort van de serai", [(275, 214), (275, 232)], (110, 80, 40)),
    ("roverspad door een geul", [(110, 90), (160, 120), (190, 170)], (170, 60, 50)),
    ("watergoten en qanat", [(388, 400), (340, 340), (300, 280), (285, 262)], (90, 140, 190)),
    ("trap naar de rijke huizen", [(350, 345), (390, 400), (420, 432)], (60, 110, 60)),
]


def height_outside(x, y):
    """Buiten het gebied: hoogte aan de rand vasthouden en naar bergen laten oplopen (2026-12-02 v2: landschap van 4 km,
    bergen tot ~1000 m in de hoogtekaart zelf; een losse bergring lukte niet). In het noordoosten een lager zadel (Shekaf)."""
    cx, cy = min(max(x, 0.0), SIZE), min(max(y, 0.0), SIZE)
    out = math.hypot(x - cx, y - cy)
    a = math.atan2(y - SIZE / 2, x - SIZE / 2)
    ridge = 0.5 + 0.5 * (0.55 * math.sin(3 * a + 0.7) + 0.3 * math.sin(7 * a + 2.1) + 0.15 * math.sin(13 * a + 0.4))
    ne = math.exp(-((math.atan2(math.sin(a - math.pi / 4), math.cos(a - math.pi / 4))) / 0.35) ** 2)
    rise = (0.22 * out + 420 * (1 - math.exp(-out / 450))) * (0.65 + 0.35 * ridge) * (1 - 0.5 * ne)
    gully = 12 * math.sin(out / 37.0 + 9 * a) * min(1.0, out / 200)
    # ruiger (2026-12-02, verfijnronde): kammen en geulen op meerdere schalen, sterker naarmate het hoger wordt
    px, py = x * 0.013, y * 0.013
    crag = 0.0
    for k, amp in ((1.0, 1.0), (2.3, 0.5), (5.1, 0.25)):
        crag += amp * abs(math.sin(px * k + 1.7 * math.sin(py * k * 0.8)) * math.cos(py * k * 1.1 + 0.6))
    crag = crag / 1.75 - 0.4
    w = min(1.0, out / 300)
    return min(990.0, height(cx, cy) + rise + gully + 70 * crag * w * (0.4 + 0.6 * min(1.0, rise / 500)))
