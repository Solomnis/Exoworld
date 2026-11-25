"""
Blokmodel van de ommuurde binnenstad van Hattem (1535) als JSON voor Tools/Unreal/setup_hattem_blockout.py.

Bronnen:
- BAG-panden (PDOK WFS `bag:pand`, met bouwjaar): de huidige percelen volgen grotendeels de middeleeuwse
  verkaveling, dus elk pand binnen de muur wordt een blok met een zadeldak (nok haaks op de straat);
- muurring, poorten, torens en kasteel: ingetekend op de luchtfoto + AHN (de huidige gracht volgt de oude
  loop), namen en ligging uit de stadsrekeningen 1460–1487 (referentieboek §2.1). Posities zijn schattingen.

Gebruik:  python build_hattem_blockout.py [--download]
Uitvoer:  Art/Terrain/Hattem_1535/blockout.json (RD-coördinaten, meters)
"""
import json, math, sys, urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RAW = REPO / "Art/Terrain/Hattem_raw"
OUT = REPO / "Art/Terrain/Hattem_1535/blockout.json"
BAG = RAW / "bag_panden.json"
BAG_URL = ("https://service.pdok.nl/lv/bag/wfs/v2_0?service=WFS&version=2.0.0&request=GetFeature&typeName=bag:pand"
           "&bbox=201000,498500,201650,499020,urn:ogc:def:crs:EPSG::28992&outputFormat=application/json"
           "&srsName=EPSG:28992&count=2000")

# Binnenkant van de gracht = stadsmuur (RD, met de klok mee vanaf de westpunt). Ingetekend; ±5 m.
RING = [(201167, 498802), (201180, 498850), (201220, 498877), (201270, 498882), (201320, 498882),
        (201360, 498881), (201377.6, 498874.0), (201385.2, 498874.4), (201430, 498866),   # door de Dijkpoort (BAG) (201475, 498832), (201510, 498797),
        (201524, 498765), (201525, 498730), (201517, 498700), (201492, 498665), (201465, 498632),
        (201435, 498612), (201400, 498605), (201360, 498617), (201320, 498642), (201275, 498675),
        (201230, 498705), (201190, 498740), (201171, 498775)]

# Poorten: naam, RD-punt op de muur (stadsrekeningen; plek = waar de straat de stad uit gaat)
GATES = [("Dijkpoort", (201381.4, 498874.0), "noord, naar de IJsseldijk; staat er nog (binnenpoort, BAG-pand 6333)"),
         ("Hoenwaardsche poort", (201524, 498768), "oost, naar de Hoenwaard; naar het voorbeeld van de Sassenpoort"),
         ("Waterpoort", (201519, 498705), "oost, trap naar de Streng"),
         ("Nieuwstadpoort", (201392, 498606), "zuid, naar de Nieuwe Stad"),
         ("Slotpoort", (201300, 498656), "zuidwest, tussen kasteel en stad"),
         ("Dorppoort", (201168, 498800), "west, naar het oude dorp en de Veluwe")]

# Poorten met een eigen model (Tools/Blender/generators/hattem_<naam>.py): model, richting van de doorgang naar buiten
# (RD-hoek), halve breedte waarover de muur wordt weggeknipt (binnen het poortgebouw, zodat de muur erop aansluit)
# door_x / slot_x: plek van de deuren (stadszijde) en de valheksleuf (veldzijde) langs lokaal X, voor setup_hattem_gates.py
# (zelfde getallen als de generators). De vijf andere poorten: hattem_gates_1535.py (poorten v3, 2026-11-14); yaw =
# loodrecht op het dichtstbijzijnde muursegment, naar buiten; half_width = halve gevelbreedte - 0,6 m.
GATE_MODELS = {
    "Dijkpoort": {"model": "SM_Poort_Dijkpoort", "yaw_deg": 93.1, "half_width": 3.0, "door_x": -3.3, "slot_x": 2.6},
    "Hoenwaardsche poort": {"model": "SM_Poort_Hoenwaard", "yaw_deg": 42.9, "half_width": 4.0, "door_x": -4.9, "slot_x": 4.2},
    "Waterpoort": {"model": "SM_Poort_Waterpoort", "yaw_deg": 345.1, "half_width": 2.7, "door_x": -2.4, "slot_x": 1.7,
                   "portcullis": False, "pw": 2.0},   # geen valhek: te laag (stak boven de borstwering uit); 2026-11-15 smalle doorgang (deuren SpitsSmal)
    "Nieuwstadpoort": {"model": "SM_Poort_Nieuwstad", "yaw_deg": 253.3, "half_width": 4.4, "door_x": -3.4, "slot_x": 2.7},   # v4: 10 m breed
    "Slotpoort": {"model": "SM_Poort_Slotpoort", "yaw_deg": 233.7, "half_width": 2.8, "door_x": -2.8, "slot_x": 2.1, "portcullis": False},
    "Dorppoort": {"model": "SM_Poort_Dorppoort", "yaw_deg": 188.4, "half_width": 3.2, "door_x": -3.4, "slot_x": 2.7},
}
# BAG-panden die geen huis worden: 6333 = de Dijkpoort zelf; 6364 = 17e-eeuws pandje tegen de poort, op de muurlijn
SKIP_PANDEN = {"0244100000006333", "0244100000006364"}
# Panden met een bijzondere functie (kernpanden, roadmap fase 2): herberg en smidse vlak binnen de Dijkpoort, aan de
# straat die de stad in loopt. 6383 = breed pand (14 x 8,7 m); 6379 = pand met bouwjaar 1525.
SPECIAL_PANDEN = {"0244100000006383": "herberg", "0244100000006379": "smidse"}

# Boerderijen (los hoes, Tools/Blender/generators/hattem_farm.py) op de zandrug ten westen van de stad (oude dorpsweg,
# enk): vlakke plekken (< 0,7 m verschil over 16 x 26 m) uit de AHN-hoogtekaart, >70 m uit elkaar. yaw = RD-richting van
# lokaal +X (woonkant); de deeldeuren (-X) wijzen de andere kant op.
FARMS = [("A", (200845, 498790), 95.0), ("C", (200925, 498785), 84.0), ("B", (201015, 498795), 262.0),
         ("A", (200780, 498820), 276.0)]

# Losse bouwwerken buiten de stad: watermolen bij Molecaten (Tools/Blender/generators/hattem_watermill.py), aan de voet
# van de Veluwerand in het beekdal (straat Molecaten ~200183, 497791 via PDOK); goot komt van -X (west, de helling)
# 2026-11-04 (ew-designer, WATER_1535_VOORSTEL.md): de oude plek (200205, 497785) lag midden op de straat Molecaten, ~130 m
# van de beek. Nu aan de Molecatense beek (stroomt hier naar het NO, ~51 graden): lokaal +X = stroomrichting, het rad (+Y)
# hangt boven de beek; het huis staat 4 m rechts van de beeklijn (200368, 497815). ❓
LANDMARKS = [("SM_Watermolen_Molecaten", (200371, 497812), 51.0),
             # schaapskooi op de heide (2026-11-25, referentieboek §5: heide + schaapskooi op de Veluweflank); plek gezocht op
             # heide > 0,75, < 1 m hoogteverschil over 25 m, 18-90 m van een zandpad, > 150 m van een erf, ~55 m van de beek
             ("SM_Schaapskooi", (200442, 497947), 20.0)]
LANDMARK_SIZES = {"SM_Schaapskooi": (22.0, 9.0)}       # (L, W) voor maskers en verspreiding (hattem_farm.py)

# Rekwisieten (Tools/Blender/generators/props_1535.py) t.o.v. een gebouw: (model, lokaal x, lokaal y, lokale draaiing,
# hoogte boven maaiveld). Lokaal = het assenstelsel van het model (huizen: +X = straatkant; boerderij: -X = deeldeuren).
FARM_SIZES = {"A": (20.0, 10.0), "B": (18.0, 9.0), "C": (24.0, 11.0),       # zelfde als VARIANTS in hattem_farm.py
              "D": (13.0, 7.5), "E": (10.5, 6.8)}                          # keuterijen (gehuchten, 2026-11-23)
def _farm_props(L, W):
    hw = W / 2
    # rekwisieten v2 c (2026-11-25): kar met hooi, één open zak met graan, kuip met water
    return [("SM_Prop_KarHooi", -L / 2 - 4.5, -hw - 1.8, 25), ("SM_Prop_Hooivork", -L / 2 - 0.3, hw - 0.9, 90),
            ("SM_Prop_Schop", -L / 2 - 0.3, hw - 1.2, 90), ("SM_Prop_Zak", -L / 2 - 0.8, -2.4, 10),
            ("SM_Prop_ZakOpen", -L / 2 - 0.8, -2.95, -15), ("SM_Prop_Ton", L / 2 - 3.4, hw + 0.6, 0),
            ("SM_Prop_KuipWater", L / 2 - 4.3, hw + 0.7, 0), ("SM_Prop_Hakblok", L / 2 + 2.2, -hw + 1.2, 40)]
HOUSE_PROPS = {
    # 2026-11-20 (stap 7b): tonnen bij de herbergdeur weg (de voorkant komt nu uit dress() in hattem_houses.py); de kar
    # van de smidse stond aan de herbergkant (-Y) pal voor de herbergdeur -> naar de andere kant (+Y)
    "herberg": lambda L, W: [("SM_Prop_Kan", L / 2 + 0.45, W / 2 - 2.2, 0, 0.48), ("SM_Prop_Kom", L / 2 + 0.45, W / 2 - 2.6, 0, 0.48)],
    "smidse": lambda L, W: [("SM_Prop_KuipWater", L / 2 - 1.6, -0.6, 0), ("SM_Prop_Ton", L / 2 + 0.5, -W / 2 + 0.45, 0),
                            ("SM_Prop_Kar", L / 2 + 4.0, W / 2 + 1.5, 160)],
}
MILL_PROPS = [("SM_Prop_Zak", 0.2, -3.25 - 0.55, 0), ("SM_Prop_Zak", 0.8, -3.25 - 0.5, 25), ("SM_Prop_ZakOpen", 0.5, -3.25 - 1.1, -10),
              ("SM_Prop_Kar", -6.0, -3.25 - 3.0, 20)]
# Marktkramen op de Markt (west van de kerk; vrije ruimte bepaald op de BAG-percelen): open kant naar het zuiden (-Y)
MARKET = [((201368.6, 498757.0), 0.0), ((201371.9, 498757.2), 0.0), ((201375.2, 498757.4), 0.0)]
STALL_GOODS = [("SM_Prop_Kruik", -0.8, 0.0, 0, 0.9), ("SM_Prop_Kruik", -0.5, 0.15, 40, 0.9), ("SM_Prop_Kan", -0.15, -0.1, 0, 0.9),
               ("SM_Prop_Kom", 0.25, 0.1, 0, 0.9), ("SM_Prop_Kom", 0.6, -0.15, 0, 0.9), ("SM_Prop_Grape", 0.95, 0.1, 0, 0.9)]


# Kerkhof rond de Sint-Andreaskerk (stap 7d, 2026-11-20). Begraven werd rond de kerk (opgravingen: noord- en zuidkant,
# Sidestone 9789088908330); de meeste graven buiten hadden een houten teken, stenen zerken lagen vooral in de kerk.
# Een stenen kerkhofmuur komt in vergelijkbare stadjes pas rond 1600 voor ⚠️ -> in 1535 een vlechthek met twee
# hekpoorten. Vorm: tussen kerk en huizen (>= 2,2 m van elk huis, nagerekend), sluit aan op de westgevel van het schip;
# de noordkant laat de Markt vrij (zuid-rij kramen op ~2 m). Binnen de vorm: gras in plaats van keien/aarde
# (build_hattem_landmask.py, build_hattem_groundmask3.py), graven en hek: Tools/Unreal/setup_hattem_kerkhof.py.
KERKHOF = {
    "poly": [[201393.8, 498744.2], [201393.8, 498749.0], [201428.0, 498749.0], [201441.5, 498745.8], [201446.0, 498740.0],
             [201447.5, 498734.0], [201447.5, 498716.0], [201444.0, 498711.0], [201401.0, 498711.0], [201400.0, 498718.5],
             [201392.2, 498721.0], [201392.2, 498724.4]],
    "gates": [{"pos": [201410.5, 498749.0], "w": 2.0}, {"pos": [201405.0, 498711.0], "w": 2.0}],
    "paths": [[[201410.5, 498749.5], [201410.5, 498745.0]], [[201405.0, 498710.5], [201404.4, 498721.0]]],
    "path_w": 1.4,
}

# Open ruimtes in de zuidoosthoek (roadmap "Open ruimtes invullen", 2026-11-20; ontwerp docs/research/OPEN_RUIMTES_1535.md):
# stadswerf achter de Waterpoort, boomgaard en moestuin (stadshof, verpacht), varkenshof en de aarden wal bij de
# Verkentoren. Grenzen: >= 1,5 m van de huizen, niets op de walgang (6 m langs de binnenkant van de muur), behalve de wal
# zelf (gras + pad omhoog naar de toren). Grond: Tools/Terrain/build_hattem_landmask.py (werf/varkenshof modder, boomgaard/
# wal gras, hof = moestuinbedden via het akkerkanaal), props: Tools/Unreal/setup_hattem_erven.py.
OPEN_SPACES = [
    {"name": "Werf_Waterpoort", "type": "werf",
     "poly": [[201477, 498687], [201498, 498683], [201504, 498693], [201508, 498702], [201502, 498708], [201491, 498708],
              [201477, 498701]]},
    {"name": "Boomgaard", "type": "boomgaard",
     # vrij van bomen (x, y, straal): putwip, bijenschans, kippenren, bank (setup_hattem_erven.py LAYOUT)
     "keep_free": [[201467.9, 498659.2, 3.6], [201471.6, 498655.4, 2.4], [201480.6, 498681.0, 3.0], [201477.6, 498673.8, 1.3]],
     "poly": [[201466, 498650], [201470, 498649], [201489, 498668], [201497, 498679], [201477, 498685], [201476, 498667],
              [201467, 498664]]},
    {"name": "Moestuin", "type": "hof", "bed_yaw_deg": 95.0,
     "poly": [[201450, 498650], [201464, 498650], [201465, 498664], [201449, 498662]]},
    {"name": "Varkenshof", "type": "varkenshof",
     "poly": [[201437, 498629], [201450, 498631], [201450, 498639.5], [201437, 498639]]},
    # §3 schuttersdoelen tussen binnen- en buitengracht, ten zuiden van de Dorpsweg bij de Dorppoort ("Tusschen deze
    # grachten lagen de doelen der schutters" [21]): twee evenwijdige banen van 75 m (oude schutters: kruisboog, jonge
    # schutters: handboog/haakbus), schietlijn bij de Dorpsweg, doelheuvels naar het zuidzuidoosten. Kort gras.
    {"name": "Doelen_Dorppoort", "type": "doelen",
     "lanes": [[[201093.96, 498785.03], [201126.83, 498717.62]], [[201102.04, 498788.97], [201134.92, 498721.56]]],
     "poly": [[201082, 498794], [201110, 498797], [201118, 498783], [201136, 498735], [201143, 498712], [201128, 498706],
              [201112, 498722], [201090, 498765], [201080, 498780]]},
    {"name": "Wal_Verkentoren", "type": "wal",
     "poly": [[201450, 498629], [201460, 498634], [201472, 498647], [201466, 498650], [201451, 498648], [201451, 498641]]},
]
OPEN_PATHS = {"w": 1.8, "lines": [
    [[201515, 498704], [201500, 498701], [201488, 498697], [201474, 498695]],          # Waterpoort -> werf -> straat
    [[201477, 498686], [201472, 498668], [201467, 498655], [201462, 498642], [201465, 498635]],  # boomgaard -> wal -> toren
    [[201097, 498799], [201096, 498791], [201090, 498786]],                                     # Dorpsweg -> keet
]}


def _rel(cx, cy, ang_deg, items):
    a = math.radians(ang_deg); c, s = math.cos(a), math.sin(a)
    out = []
    for it in items:
        model, x, y, yaw = it[:4]
        z = it[4] if len(it) > 4 else 0.0
        out.append({"model": model, "pos": (round(cx + x * c - y * s, 3), round(cy + x * s + y * c, 3)),
                    "yaw_deg": round(ang_deg + yaw, 2), "z": z})
    return out


def build_props(houses):
    props = []
    for h in houses:
        if h.get("role") in HOUSE_PROPS:
            ang = h["yaw_deg"] + (180.0 if h["front"] < 0 else 0.0)
            props += _rel(*h["center"], ang, HOUSE_PROPS[h["role"]](h["length"], h["width"]))
    for v, (x, y), a in FARMS:
        props += _rel(x, y, a, _farm_props(*FARM_SIZES[v]))
    for m, (x, y), a in LANDMARKS:
        if "Watermolen" in m:
            props += _rel(x, y, a, MILL_PROPS)
    for (x, y), a in MARKET:
        props += _rel(x, y, a, [("SM_Prop_Marktkraam", 0.0, 0.0, 0)] + STALL_GOODS)
    return props


# Torens in de muur (namen uit de rekeningen; plekken geschat, behalve waar de bron een richting geeft)
TOWERS = [("Molentoren", (201178, 498840), "bij de perdemolen, ten noorden van de Dorppoort"),
          ("Cleyne toirnken", (201250, 498881), ""), ("Knoekertstoren", (201330, 498882), ""),
          ("Vryentoren", (201455, 498848), ""), ("Strengtoren", (201525, 498745), "aan de Streng"),
          ("Bourgondische toren", (201505, 498683), ""), ("Verkentoren", (201465, 498632), "zuidoosthoek"),
          ("Bolwerkstoren", (201430, 498610), ""), ("Lenartstoren", (201345, 498627), ""),
          ("Nyentoren", (201200, 498730), "")]

# Kasteel (Huis des hertogs, "Dikke Tinne", 1404): zuidwesthoek, binnen de muur, eigen gracht
CASTLE = {"name": "Huis des hertogs (Sint-Lucia, Dikke Tinne)", "center": (201258, 498708), "size": (34, 30),
          "keep": (16, 16, 22.0), "yaw_deg": 35.0}

HOUSE_EAVE = 6.0          # m: twee bouwlagen
ROOF_PITCH = 50.0         # graden
MIN_AREA, MAX_AREA = 15.0, 500.0


def point_in_poly(x, y, poly):
    inside = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


def hull(points):
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts
    cross = lambda o, a, b: (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def min_area_rect(points):
    """Kleinste omsluitende rechthoek: (cx, cy, lengte, breedte, hoek van de lange zijde in graden)."""
    h = hull(points)
    best = None
    for (x1, y1), (x2, y2) in zip(h, h[1:] + h[:1]):
        a = math.atan2(y2 - y1, x2 - x1)
        c, s = math.cos(a), math.sin(a)
        us = [x * c + y * s for x, y in h]; vs = [-x * s + y * c for x, y in h]
        area = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or area < best[0]:
            best = (area, a, min(us), max(us), min(vs), max(vs))
    _, a, u0, u1, v0, v1 = best
    c, s = math.cos(a), math.sin(a)
    uc, vc = (u0 + u1) / 2, (v0 + v1) / 2
    cx, cy = uc * c - vc * s, uc * s + vc * c
    L, W = u1 - u0, v1 - v0
    ang = math.degrees(a)
    if W > L:
        L, W, ang = W, L, ang + 90
    return cx, cy, L, W, ang


def polygon_area(poly):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]))) / 2


def _inside_rect(px, py, h, margin=0.0):
    (cx, cy), L, W = h["center"], h["length"], h["width"]
    a = math.radians(h["yaw_deg"]); c, s = math.cos(a), math.sin(a)
    u, v = (px - cx) * c + (py - cy) * s, -(px - cx) * s + (py - cy) * c
    return abs(u) <= L / 2 + margin and abs(v) <= W / 2 + margin


def assign_house_types(houses):
    """Straatkant (front: +1 = in de richting van yaw_deg, -1 = andersom), geveltype en dak, vast per pand-id.
    Straatkant = de topgevel waar 3 m ervoor geen ander huis staat. Geveltype: houten voorgevel (gewoon in 1535),
    bakstenen trapgevel voor brede/oude panden. Dak: meest riet, soms holle pannen (rijker, of trapgevel)."""
    for h in houses:
        (cx, cy), L = h["center"], h["length"]
        a = math.radians(h["yaw_deg"]); c, s = math.cos(a), math.sin(a)
        free = {}
        for sign in (1, -1):
            px, py = cx + sign * (L / 2 + 3.0) * c, cy + sign * (L / 2 + 3.0) * s
            free[sign] = point_in_poly(px, py, RING) and not any(
                o is not h and _inside_rect(px, py, o) for o in houses)
        h["front"] = 1 if free[1] or not free[-1] else -1
        r = (int(h["id"][-6:]) * 2654435761 % 1000) / 1000.0         # vaste "willekeur" per pand
        h["facade"] = "trapgevel" if h["width"] >= 7.0 and (h["bouwjaar"] < 1700 or r < 0.2) else "hout"
        h["roof"] = "pannen" if r < (0.55 if h["facade"] == "trapgevel" else 0.25) else "riet"
        h["chimney"] = r > 0.3
        h["seed"] = int(h["id"][-6:])
        role = SPECIAL_PANDEN.get(h["id"])
        if role:
            h["role"] = role
            h["chimney"] = True
            if role == "smidse":                       # open werkplaats aan de straat: houten voorgevel
                h["facade"] = "hout"
                h["roof"] = "pannen"                   # geen riet boven een smidsvuur


WET_MARGIN_M = 4       # zoveel meter rond het water telt ook als nat: oever + talud (1:2..1:3 bij ~1,5 m diepte)
MIN_GROUND_M = 2.0     # grachtpeil 1,7 m + 0,3 m: lager onder de voetprint = in de kuil van de gracht


def in_water(h):
    """Voetprint (deels) in het water (+ marge) of in een grachtkuil? Feedback 8-11-2026: de kasteelgracht loopt door
    BAG-percelen van na 1535 (in 1535 lag daar de gracht om het Huis des hertogs). Leest de hoogtekaart en het
    watermasker van build_hattem_heightmap.py; draai dit script dus daarna."""
    import numpy as np
    global _TERR
    if "_TERR" not in globals():
        d = REPO / "Art/Terrain/Hattem_1535"
        meta = json.loads((d / "heightmap.json").read_text(encoding="utf-8"))
        w, hh = meta["width_px"], meta["height_px"]
        z = (np.fromfile(d / f"heightmap_{w}x{hh}.r16", dtype="<u2").reshape(hh, w).astype("f8") - 32768) / 128 \
            * meta["zscale_cm"] / 100
        _TERR = (meta["rd_top_left"], z, np.load(d / "water_mask.npy"))
    (x0, y1), z, wm = _TERR
    (cx, cy), L, W = h["center"], h["length"], h["width"]
    a = math.radians(h["yaw_deg"]); c, s = math.cos(a), math.sin(a)
    for i in range(9):
        for j in range(7):
            u, v = -L / 2 + L * i / 8, -W / 2 + W * j / 6
            col, row = int(cx + u * c - v * s - x0), int(y1 - (cy + u * s + v * c))
            if z[row, col] < MIN_GROUND_M or wm[row - WET_MARGIN_M:row + WET_MARGIN_M + 1,
                                                  col - WET_MARGIN_M:col + WET_MARGIN_M + 1].any():
                return True
    return False


def main():
    if "--download" in sys.argv or not BAG.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(BAG_URL, BAG)
    features = json.load(open(BAG, encoding="utf-8"))["features"]
    cx0, cy0 = CASTLE["center"]; cr = max(CASTLE["size"]) * 0.75
    houses, church, skipped = [], None, 0
    for f in features:
        g = f["geometry"]
        rings = [g["coordinates"][0]] if g["type"] == "Polygon" else [p[0] for p in g["coordinates"]]
        year = int(f["properties"].get("bouwjaar") or 2000)
        for ring in rings:
            pts = [(p[0], p[1]) for p in ring[:-1]]
            area = polygon_area(pts)
            mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            if not point_in_poly(mx, my, RING):
                continue
            if year < 1300 and area > 500:
                church = {"footprint": pts, "rect": min_area_rect(pts), "bouwjaar": year,
                          "id": f["properties"]["identificatie"]}
                continue
            if f["properties"]["identificatie"] in SKIP_PANDEN:
                skipped += 1
                continue
            if area < MIN_AREA or area > MAX_AREA or math.hypot(mx - cx0, my - cy0) < cr:
                skipped += 1
                continue
            cx, cy, L, W, ang = min_area_rect(pts)
            # zeer diepe smalle percelen: niet hoger dan een gewoon huis; brede panden iets lager dak
            houses.append({"center": (round(cx, 2), round(cy, 2)), "length": round(L, 2), "width": round(W, 2),
                           "yaw_deg": round(ang, 2), "eave": HOUSE_EAVE if W < 9 else HOUSE_EAVE - 0.5,
                           "pitch": ROOF_PITCH, "bouwjaar": year, "area": round(area, 1),
                           "id": f["properties"]["identificatie"]})
    if church:
        # huizen die de kerk overlappen weglaten (tegen de kerk aangebouwd, na 1535; o.a. twee van 1621)
        ccx, ccy, cL, cW, cang = church["rect"]
        k = {"center": (ccx, ccy), "length": cL - 1.0, "width": cW - 1.0, "yaw_deg": cang}
        def overlaps(h):
            (x, y), l, w = h["center"], h["length"], h["width"]
            b = math.radians(h["yaw_deg"]); cb, sb = math.cos(b), math.sin(b)
            pts = [(x + u * cb - v * sb, y + u * sb + v * cb) for u in (-l / 2, 0, l / 2) for v in (-w / 2, 0, w / 2)]
            return sum(_inside_rect(px, py, k) for px, py in pts) >= 2
        before = len(houses)
        houses = [h for h in houses if not overlaps(h)]
        print(f"{before - len(houses)} huizen in de kerk weggelaten")
    assign_house_types(houses)
    # na de typetoewijzing, zodat de overige huizen hun type/rol houden
    wet = [h for h in houses if in_water(h)]
    houses = [h for h in houses if h not in wet]
    print(f"{len(wet)} huizen in water/op een grachttalud weggelaten: {', '.join(h['id'][-6:] for h in wet)}")
    data = {"source": "BAG (PDOK) + stadsrekeningen Hattem 1460-1487; zie docs/research/REFERENTIEBOEK_1500.md",
            "ring": RING, "wall": {"height": 7.0, "thickness": 1.5},
            "gates": [{"name": n, "pos": p, "note": t, **GATE_MODELS.get(n, {})} for n, p, t in GATES],
            "towers": [{"name": n, "pos": p, "note": t} for n, p, t in TOWERS],
            "castle": CASTLE, "church": church, "houses": houses,
            "farms": [{"model": f"SM_Boerderij_{v}", "pos": p, "yaw_deg": a} for v, p, a in FARMS]
                     + [{"model": m, "pos": p, "yaw_deg": a} for m, p, a in LANDMARKS],
            "props": build_props(houses), "kerkhof": KERKHOF,
            "open_spaces": OPEN_SPACES, "open_paths": OPEN_PATHS}
    # gehuchten buiten de muur (Tools/Terrain/build_hattem_gehuchten.py, 2026-11-23): erven, erfstukken en erfpaden
    geh = OUT.parent / "gehuchten.json"
    if geh.exists():
        g = json.loads(geh.read_text(encoding="utf-8"))
        data["farms"] += g["farms"]; data["props"] += g["props"]; data["erf_paths"] = g["erf_paths"]
    OUT.write_text(json.dumps(data, indent=1), encoding="utf-8")
    old = sum(1 for h in houses if h["bouwjaar"] < 1700)
    print(f"{len(houses)} huizen ({old} van voor 1700), kerk {'gevonden' if church else 'NIET gevonden'}, "
          f"{skipped} overgeslagen (te klein/groot of in het kasteel) -> {OUT}")


if __name__ == "__main__":
    main()
