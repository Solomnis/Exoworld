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
RUG_GOLF = True   # lichtstudie v11 (zie height)
KLOOF_HELLING = 2.5 if RUG_GOLF else 4.0             # m per m kloofwand (was 4)
GRAF_AF = 5.0 + 6.0 / KLOOF_HELLING - 1.2            # gevel rotsgraf vanaf de kloofas: zelfde inham als bij 5,3 m / helling 4


def height(x, y):
    t = (x + y) / 1000.0                                             # 0 linksonder .. 1 rechtsboven
    h = 90 * t ** 1.4                                                # algemene klim
    for lo, hi_, step in ((0.38, 0.45, 8), (0.55, 0.60, 7), (0.70, 0.74, 6)):   # terrassen
        h += step / (1 + math.exp(-(t - (lo + hi_) / 2) * 120))
    if t < 0.42:                                                     # duinen en ruwe grond beneden
        w = (0.42 - t) / 0.42
        h += w * (9.0 * math.sin(x / 23 + 1.3 * math.sin(y / 31)) ** 2 + 3.0 * math.sin(y / 13 + x / 41))
    # rotsrug langs de eerste terrasrand (v1 had geen echte wanden: de kloof was bijna niet te zien, 2026-12-02)
    # lichtstudie v11 (oordeel v10 L8): de rug liep kaarsrecht langs x+y=400; van de verre camera (cam 12) een rechte
    # horizonlijn voor de bergvoet. Nu golft de kam in ligging (±7 m) en hoogte, met zadels en kopjes.
    # Bij het rotsgraf (208, 198) blijft alles zoals het was (de gevel is op de oude wand gepast): g 0 -> 1 binnen 60 m.
    g = min(1.0, math.hypot(x - 208.0, y - 198.0) / 60.0) if RUG_GOLF else 0.0
    sv = (x - y) / 1000.0
    t0 = 0.40 + g * (0.010 * math.sin(sv * 23 + 0.6) + 0.006 * math.sin(sv * 61 + 2.2))
    amp = 28 * (1.0 + g * (0.30 * math.sin(sv * 17 + 1.1) + 0.18 * math.sin(sv * 47 + 0.3)))
    h += amp * math.exp(-((t - t0) / 0.035) ** 2)
    if RUG_GOLF:   # rug achter het rotsgraf dikker (to-do 2026-12-03: achterkant stak door de dunne wand)
        h += 9.0 * math.exp(-((x - 216.0) ** 2 + (y - 189.0) ** 2) / 11.0 ** 2)
    # kloof: de route snijdt door de eerste terrasrand, van (150, 140) naar (250, 230)
    u = max(0.0, min(1.0, ((x - 150) * 100 + (y - 140) * 90) / (100 ** 2 + 90 ** 2)))
    d = math.hypot(x - (150 + 100 * u), y - (140 + 90 * u))
    if 0.0 < u < 1.0 and d < 40:
        floor_ = 18 + 22 * u
        if RUG_GOLF:   # lichtstudie v11: zachte min en helling 2,5 (bij 4 gaf het 1-m-raster een zaagtand op de rand, cam 16)
            e_ = max(0.0, d - 5)
            # v13 (oordeel v12: V-snee met messcherpe kanten in de rug, cam 12): de wand wordt boven 10 m flauwer (1,1),
            # een uitlopende kloofmond. Het graf (vloer + 6 m) zit in het steile deel en blijft gelijk.
            w_ = floor_ + (e_ * KLOOF_HELLING if e_ < 4.0 else 4.0 * KLOOF_HELLING + (e_ - 4.0) * 1.1)
            kk = 9.0   # v11c: knik rugtop/kloofwand ruim afronden (bij 3 bleef de zaagtand op cam 16)
            hh_ = max(0.0, min(1.0, 0.5 + 0.5 * (w_ - h) / kk))
            h = w_ + (h - w_) * hh_ - kk * hh_ * (1 - hh_)
        else:
            h = min(h, floor_ + max(0.0, d - 5) * 4.0)                     # steilere wanden
    if "village_terraces" in globals():             # dorp v2 (wordt verderop in dit bestand gemaakt)
        h = village_terraces(x, y, h)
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

# dorp v2 (2026-12-02, onderzoek docs/research/karavaanland/DORPSVORM.md): getrapte helling. Vier terrassen langs de
# hoogtelijnen, elk 2,65 m (een verdieping) hoger; ze buigen licht mee. Huizen met de rug tegen de terrasrand, zodat het dak
# van een huis even hoog is als het terras (hof en straat) erboven. Groepjes van 2-4 huizen, steegjes met een trap ertussen.
DORP_C = (322.0, 318.0)                               # midden van het dorp
DORP_N = (math.sqrt(0.5), math.sqrt(0.5))             # helling op (gebied); het land klimt met (x + y)
DORP_U = (math.sqrt(0.5), -math.sqrt(0.5))            # langs de hoogtelijn
TER_D, TER_H, TER_N, TER_S0, TER_HALF = 11.0, 2.65, 4, -22.0, 32.0
_TER_Z0 = None


def _dorp_st(x, y):
    dx, dy = x - DORP_C[0], y - DORP_C[1]
    s = dx * DORP_N[0] + dy * DORP_N[1]
    t = dx * DORP_U[0] + dy * DORP_U[1]
    return s + 2.0 * math.sin(t / 9.0), t             # rijen buigen licht (geen rechte lijnen)


def village_terraces(x, y, h):
    """Getrapte terrassen in het dorp, met 6 m overgang naar het gewone land."""
    if _TER_Z0 is None:
        return h
    sc, t = _dorp_st(x, y)
    k = max(0, min(TER_N - 1, int(math.floor((sc - TER_S0) / TER_D))))
    z = _TER_Z0 + TER_H * k
    ds = max(0.0, TER_S0 - sc, sc - (TER_S0 + TER_N * TER_D))
    dt = max(0.0, abs(t) - TER_HALF)
    w = min(1.0, math.hypot(ds, dt) / 6.0)
    w = w * w * (3 - 2 * w)
    return z + (h - z) * w


_TER_Z0 = round(height(*DORP_C) - TER_H * (TER_N / 2 - 0.5), 2)


def dorp_point(s, t):
    """Gebiedspunt bij (s, t) in het dorpsraster (zonder kromming)."""
    return (DORP_C[0] + DORP_N[0] * s + DORP_U[0] * t, DORP_C[1] + DORP_N[1] * s + DORP_U[1] * t)


def local_to_area(cx, cy, yaw, lx, ly):
    """Blender-coördinaat (lx, ly) van een bouwstuk met Unreal-yaw -> gebiedspunt. FBX spiegelt Y (Unreal = -ly)."""
    th = math.radians(yaw)
    ux, uy = lx * math.cos(th) - (-ly) * math.sin(th), lx * math.sin(th) + (-ly) * math.cos(th)
    return cx + ux / 1.0, cy - uy


# voorkant (Blender -Y) de helling af: Unreal-richting helling af = (-nx, ny); lokaal +Y in Unreal na yaw t =
# (-sin t, cos t) moet dat zijn
_YAW0 = math.degrees(math.atan2(DORP_N[0], DORP_N[1]))
_MAAT = {"A": (3.0, 3.9, 5.0), "B": (2.5, 2.5, 4.5)}     # Blender: x links, x rechts (incl. trap), diepte


def _plan_dorp():
    import random
    rnd = random.Random(1535)
    huizen, trappen, muren = [], [], []
    e = (math.cos(math.radians(_YAW0)), -math.sin(math.radians(_YAW0)))    # lokaal +X als gebiedsrichting
    sign = 1.0 if e[0] * DORP_U[0] + e[1] * DORP_U[1] > 0 else -1.0
    for k in range(TER_N):
        bank = TER_S0 + (k + 1) * TER_D                # rand naar het volgende terras (achter de huizen)
        z = _TER_Z0 + TER_H * k
        cur = -TER_HALF + 1.5 + rnd.uniform(0.0, 3.0)
        while True:
            n_groep = rnd.randint(2, 4)
            placed = 0
            for j in range(n_groep):
                typ = "B" if k == 0 or (k == 1 and rnd.random() < 0.5) else "A"
                xl, xr, d = _MAAT[typ]
                lo, hi = (xl, xr) if sign > 0 else (xr, xl)
                tc = cur + lo
                if tc + hi > TER_HALF - 1.0:
                    break
                yaw = _YAW0 + rnd.uniform(-4.0, 4.0)
                s_back = bank - 2.0 * math.sin(tc / 9.0)  # rand volgt de kromming
                sc = s_back - d / 2 - 0.9 - rnd.uniform(0.0, 0.4)   # rand in de hoogtekaart is ~1 m schuin
                x, y = dorp_point(sc, tc)
                huizen.append((round(x, 2), round(y, 2), typ, round(z, 2), round(yaw, 1), k))
                cur = tc + hi + (0.25 if typ == "B" else 0.3) + rnd.uniform(0.0, 0.4)
                placed += 1
            if placed == 0 or cur > TER_HALF - 5.0:
                break
            if k < TER_N - 1:                         # steegje met trap naar het volgende terras
                ta = cur + 1.3
                if ta < TER_HALF - 1.5:
                    x, y = dorp_point(bank - 0.8 - 2.0 * math.sin(ta / 9.0), ta)   # voor de keermuur
                    trappen.append((round(x, 2), round(y, 2), round(z, 2), round(_YAW0, 1)))
            cur += 2.6 + rnd.uniform(0.0, 1.2)
        if k < TER_N - 1:                             # keermuur langs de rand naar het volgende terras
            t = -TER_HALF + 2.0
            while t < TER_HALF - 1.0:
                x, y = dorp_point(bank - 2.0 * math.sin(t / 9.0), t)
                muren.append((round(x, 2), round(y, 2), round(z, 2), round(_YAW0 + math.degrees(math.atan(2.0 / 9.0 * math.cos(t / 9.0))) * (-sign), 1)))
                t += 4.0
    return huizen, trappen, muren


DORP_HUIZEN, DORP_TRAPPEN, DORP_MUREN = _plan_dorp()

# roverskamp (roadmap 2.10, roverskamp.py): vlakke kuil tussen de duinen, vuur in het midden, tenten met de open kant
# naar het vuur. Uitkijkposten blijven voorlopig blokken.
KAMP_C = (80.0, 80.0)
KAMP_Z = round(height(*KAMP_C), 1)
PADS.append((KAMP_C, (13.0, 13.0), KAMP_Z))


def _naar(x, y, tx, ty):
    """Unreal-yaw waarbij Blender -Y (voorkant) van (x, y) naar (tx, ty) wijst (FBX spiegelt Y)."""
    dxu, dyu = tx - x, -(ty - y)
    return round(math.degrees(math.atan2(-dxu, dyu)), 1)


KAMP = []                                             # (mesh, x, y, yaw)
for _a, _r in ((90, 8.0), (155, 8.5), (215, 8.0), (280, 8.5), (340, 8.0)):   # 5 tenten (GV05, H 2.4; ROVERS.md)
    _x = KAMP_C[0] + _r * math.cos(math.radians(_a))
    _y = KAMP_C[1] + _r * math.sin(math.radians(_a))
    KAMP.append(("SM_Tent_Zwart", round(_x, 2), round(_y, 2), _naar(_x, _y, *KAMP_C)))
KAMP += [("SM_Kampvuur", KAMP_C[0], KAMP_C[1], 0.0),
         ("SM_Paardenpaal", KAMP_C[0] + 9.0, KAMP_C[1] + 6.0, 30.0),
         ("SM_Zakken", KAMP_C[0] - 4.5, KAMP_C[1] + 10.5, 15.0),
         ("SM_Zakken", KAMP_C[0] + 10.5, KAMP_C[1] - 4.0, 200.0)]

# rotsgraf in de kloof (2.10, kloof.py): ~6 m boven de bodem in de wand, gevel naar het midden van de kloof
def _rotsgraf():
    x, y = 208.0, 198.0
    u = ((x - 150) * 100 + (y - 140) * 90) / (100 ** 2 + 90 ** 2)
    cx, cy = 150 + 100 * u, 140 + 90 * u
    d = math.hypot(x - cx, y - cy)
    nx, ny = (x - cx) / d, (y - cy) / d
    # 5,3 m (was 6,5): achterkant stak aan de andere kant uit de dunne kloofwand (2026-12-03). Een andere plek langs
    # de kloof zoeken (u 0,725) mislukte: daar zat de gevel in de rots en stond de achterkant vrij. Bovenkant steekt nog
    # wat uit aan de achterkant: later de wand achter het graf in de hoogtekaart dikker maken.
    gx, gy = cx + nx * GRAF_AF, cy + ny * GRAF_AF   # v11b: GRAF_AF (was 5,3) volgt de kloofhelling
    return round(gx, 2), round(gy, 2), round(18 + 22 * u + 6.0, 2), _naar(gx, gy, cx, cy)


ROTSGRAF = _rotsgraf()

# rijke huizen bovenaan (roadmap 2.4, rijkhuis.py, 16 x 16 m erf): eigen vlak terras, voorkant de helling af
RIJK = [(425.0, 445.0), (452.0, 465.0), (474.0, 442.0)]
RIJK_Z = [round(height(_x, _y), 1) for _x, _y in RIJK]
RIJK_YAW = [round(_YAW0 + d, 1) for d in (-3.0, 2.0, 5.0)]
for (_x, _y), _z in zip(RIJK, RIJK_Z):
    PADS.append(((_x, _y), (9.5, 9.5), _z))
# oud formaat (x, y, type) + z + yaw voor scripts die het al gebruiken
DORP = [(x, y, t) for x, y, t, z, yaw, k in DORP_HUIZEN]
DORP_Z = [z for x, y, t, z, yaw, k in DORP_HUIZEN]
DORP_YAW = [yaw for x, y, t, z, yaw, k in DORP_HUIZEN]


PLACES = {
    "Roverskamp (beneden, tussen duinen en rotsen)": ("rect", (55, 60, 110, 105), (170, 60, 50)),
    "Kloof met rotsgraf in de wand": ("dot", (205, 195), (120, 70, 140)),
    "Karavanserai De Drie Lantaarns (40 x 40 m)": ("rect", (255, 225, 295, 265), (196, 160, 110)),
    "Dorp: arme huizen bij de serai, hoger midden": ("rect", (288, 288, 358, 352), (175, 150, 120)),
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


BERGVOET = True
VOORHEUVELS = True   # lichtstudie v08 (False = zonder voorheuvels)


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
    # 2026-12-03: de sinus-kammen (crag) gaven een visgraatpatroon (bergen leken regelmatige bulten); weg. De ruwheid komt
    # nu uit build_karavaan_heightmap.add_ridges (ruis op meerdere schalen). crag blijft berekend voor oude vergelijkingen.
    if not BERGVOET:
        return min(990.0, height(cx, cy) + rise + gully * 0.3)
    # bergvoet (lichtstudie v05, oordeel v04 L8: "liniaalrechte bergvoet"): buiten het vierkant eerst een puinwaaier van
    # 60-170 m (breedte wisselt met de richting, dus een bochtige voetlijn) met ~6 % helling en lage ribbels, daarna begint
    # de berg geleidelijk (hol profiel) i.p.v. meteen onder ~50 graden. Binnen het speelgebied verandert niets.
    # v2 (oordeel v05: voetlijn nog recht, "duinribbels" en een gestreepte wand): de breedte van de waaier wisselt nu ook
    # op kleine schaal (golflengte ~150 m aan de voet), dus uitlopers en baaien die de lijn breken; geen sinusgolven meer
    # evenwijdig aan de rand (de ribbels van de waaier en de oude geul-sinus gaven die strepen), de ruwheid komt uit
    # build_karavaan_heightmap.add_ridges.
    s1 = (0.5 + 0.3 * math.sin(2.3 * a + 1.1) * math.sin(5.1 * a + 0.3) + 0.28 * math.sin(13 * a + 0.7)
          + 0.22 * math.sin(31 * a + 2.0) + 0.12 * math.sin(57 * a + 0.9))
    # v3 (oordeel v06: vlakte stopt met een liniaalrechte lijn = de vlakke strook buiten de rand verdwijnt als één egale
    # band in de stofwaas): geen vlakke strook meer; uitlopers (s1 laag) beginnen vlak aan de rand, baaien (s1 hoog) tot
    # ~200 m, en de waaier zelf loopt al op (12 %)
    fan = 5.0 + 110.0 * min(1.0, max(0.0, s1)) ** 1.5   # v07c: baaien tot ~115 m (200 m gaf in de hoek een vlakke band)
    o2 = max(0.0, out - fan)
    apron = 0.12 * min(out, fan)
    rise2 = (0.22 * o2 + 420 * (1 - math.exp(-o2 / 450))) * (0.65 + 0.35 * ridge) * (1 - 0.5 * ne)
    rise2 *= 1.0 - math.exp(-(o2 / 110.0) ** 2)
    # v4 (oordeel v07: rechte lijn tussen 650 en 900 m blijft, de vlakke grond wordt schuin gezien): lage golvende voorheuvels
    # (10-35 m) op 40-160 m buiten de rand die die strook verbergen; tweedimensionale ruis (~300 m), geen ribbels langs de rand
    n2 = 0.5 + 0.5 * math.sin(x * 0.021 + 1.3 * math.sin(y * 0.017)) * math.cos(y * 0.019 - 0.4 + 0.8 * math.sin(x * 0.011))
    voor = (10.0 + 25.0 * n2) * math.exp(-((out - 100.0) / 65.0) ** 2) * min(1.0, out / 40.0) if VOORHEUVELS else 0.0
    return min(990.0, height(cx, cy) + apron + rise2 + voor)
