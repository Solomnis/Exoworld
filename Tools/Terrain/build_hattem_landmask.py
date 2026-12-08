"""
Maskerkaart voor het landschapsmateriaal van Hattem (1535): waar welke bodem ligt.

Kanalen (0..255): R = modder, G = zand, B = bosgrond, A = pad (vastgetrapte grond). Gras = wat overblijft.
Regels (uit het referentieboek §5):
- modder: langs water (IJssel, oude arm, stadsgracht) en vlekken in de lage, natte uiterwaard;
- zand: de hoge Veluwerand (stuifzand/heide, 1535 veel kaler dan nu);
- bosgrond: verspreide bosjes op de hogere grond (in 1535 minder bos dan nu);
- pad: straten binnen de muur (niet onder huizen) en oude routes uit het Nationaal Wegenbestand
  (alleen wegen met een oude naam/loop, zie OLD_ROADS), plus de doorgangen van de poorten.
Uitvoer: Art/Terrain/Hattem_1535/landmask_4096.png (RGBA, lineair) + landmask_preview.png

Tweede masker (biodiversiteit, 2026-11-07): Art/Terrain/Hattem_1535/landmask2_4096.png (RGBA, lineair)
  R = heide   (struikhei op de droge Veluweflank, NAP > ~5 m; in 1535 grote heidevelden ten zuiden/westen van Hattem;
               de stuifzandplekken van kanaal G blijven open zand ertussen)
  G = akker   (de enk: omgeploegde/ingezaaide akkers op de droge zandrug bij de boerderijen (Het Dorp) en op de
               Veluweflank bij Duister/Steeg; in november ingezaaide winterrogge = donkere grond met sprieten)
  B = ploegrichting (hoek van de akkerstrook 0..180 graden -> 1/255..1, voor de voren in het materiaal; 0 = geen enk,
      zodat de scatter ook de braakliggende stroken als enk herkent)
  A = akkerrand (strook van ~2-3 m tussen de akkerstroken en langs de rand van de enk: korenbloem, klaproos, steentjes)
Heide en akker liggen alleen op wat in het eerste masker gras is (rest), dus ze verdringen gras, geen modder/pad/bos.

Gevelstrook (2026-11-07, visuele review: "groene rand langs de voet van elke gevel"): rond elke gebouwvoetprint (huizen,
boerderijen, kasteel, kerk, torens, stadsmuur) ligt een vuile strook vastgetrapte grond (kanaal A = pad) van 30-50 cm
breed (rafelig, ruis) die in ~45 cm uitloopt; gras (Weide: pas vanaf 60% zuivere grasbodem) begint daardoor op ~0,6-0,8 m
van de muur. De strook wordt op de volle maskerresolutie (4096 px, ~0,5-0,6 m per texel) berekend, niet op het 1 m-raster.
Binnen de muur zijn de huizen niet meer uit het padmasker geknipt: de oude uitsparing + erosie liet ~1 m gras rond elk huis.
Heide/akker/akkerrand (masker 2) wijken op dezelfde strook.

Gebruik:  python build_hattem_landmask.py   (na build_hattem_heightmap.py en build_hattem_blockout.py)
"""
import json, math, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

REPO = Path(__file__).resolve().parents[2]
T = REPO / "Art/Terrain/Hattem_1535"
RAW = REPO / "Art/Terrain/Hattem_raw"
NWB = RAW / "nwb.json"
NWB_URL = ("https://service.pdok.nl/rws/nwbwegen/wfs/v1_0?service=WFS&version=2.0.0&request=GetFeature"
           "&typeName=wegvakken&bbox=200000,497699,202541,499732,urn:ogc:def:crs:EPSG::28992"
           "&outputFormat=application/json&srsName=EPSG:28992&count=5000")
SIZE = 4096
DIJKPOORT_RD = (201381.4, 498874.0)
DIJKPOORT_CUT = 100.0          # m: binnen deze afstand de NWB-Geldersedijk weglaten (begin K1 ligt op ~100 m)
# veldeinde van Brug_Dijkpoort (bridges.json, ~201381,498915) + aanloop -> begin Gelderse Dijk (DIKES_1535 K1, 201360,498975)
DIJKPOORT_LINK = [(201382.0, 498930.0), (201372.0, 498952.0), (201360.0, 498975.0), (201330.0, 499010.0)]
# HQ01 (2026-12-08): pad van het veldeinde van de Dijkpoortbrug langs de westkant van de oude arm naar de veerstoep aan de
# IJssel (studio/orders/002_HQ01.md, T-3). Getekend op het watermasker, ~25 m van de arm, kruist geen water. Fantasy.
VEERPAD_HQ01 = [(201382, 498930), (201450, 498990), (201485, 499080), (201520, 499140), (201590, 499155), (201650, 499125), (201680, 499155), (201710, 499220), (201740, 499260), (201750, 499325)]

# Wegen met een oude loop of een naam die in de bronnen voorkomt (Hoenwaard, Hoopjes, Veen, Gaedsbergh, veer...)
OLD_ROADS = {"Geldersedijk": 4.0, "Dorpsweg": 4.0, "Hoenwaardseweg": 3.5, "Hessenweg": 4.0, "Molecaten": 3.0,
             "Koeweg": 3.0, "Eijerdijk": 3.0, "Kerkhofdijk": 3.0, "Hoopjesweg": 3.0, "Gaedsberghweg": 3.0,
             "Apeldoornseweg": 4.0, "Kleine Veerweg": 3.0, "Kleine Veerpad": 2.5, "Schellerdijk": 3.5,
             "Veldweg": 3.0, "Kleine Veen": 2.5, "Grote Veen": 2.5, "Hollewand": 3.0, "Hilsdijk": 3.0, "Veerpad": 2.5}


def smooth_noise(shape, sigma, seed):
    rng = np.random.default_rng(seed)
    n = ndimage.gaussian_filter(rng.standard_normal(shape), sigma)
    return (n - n.min()) / (n.max() - n.min() + 1e-9)


def ramp(x, a, b):
    return np.clip((x - a) / (b - a), 0, 1)


# Kernen waar een enk bij hoort (RD x, y, straal m): de boerderijen van Het Dorp (blockout) en de gehuchten op de
# Veluweflank uit docs/research/GEHUCHTEN_1535.md (Duister #8, Steeg #9). De enk ligt op droog zand vlak bij de erven.
ENK_CORES = [(200390, 498290, 300.0), (200720, 498500, 200.0)]
ENK_FARM_RADIUS = 280.0
AKKER_BRAAK = 0.2           # deel van de akkerstroken dat braak/stoppel ligt (blijft gras)


def enk_en_heide(h, water, forest, sand, path, town, farms, X0, Y1, rng_seed=1535, cores_from=None):
    """Heide (R), akker (G), ploegrichting (B, 0..1 = 0..180 graden) en akkerrand (A) op het hoogteraster (1 m)."""
    H, W = h.shape
    rng = np.random.default_rng(rng_seed)
    yy, xx = np.mgrid[0:H, 0:W]
    rx, ry = X0 + xx, Y1 - yy                                   # RD per pixel
    wdist = ndimage.distance_transform_edt(~water)
    free = (~water) & (wdist > 12) & (~town) & (forest < 0.3)

    # --- enk: droog zand (NAP 3,6-8 m) binnen bereik van een erf/gehucht, met een rafelige rand
    prox = np.zeros((H, W))
    warp = 0.7 + 0.6 * smooth_noise((H, W), 45, 13)              # geen cirkels: straal per richting anders
    cores = [(x, y, ENK_FARM_RADIUS) for x, y, _ in (farms if cores_from is None else cores_from)] + ENK_CORES
    erf = np.zeros((H, W), bool)
    for cx, cy, r in cores:
        d = np.hypot(rx - cx, ry - cy)
        prox = np.maximum(prox, ramp(r * warp - d, 0, 90))
    for cx, cy, yaw in farms:                                    # erf (huis + ~15 m rondom) hoort niet bij de akker
        ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        du, dv = (rx - cx) * ca + (ry - cy) * sa, -(rx - cx) * sa + (ry - cy) * ca
        erf |= (np.abs(du) < 30) & (np.abs(dv) < 24)
    pot = ramp(h, 3.6, 4.3) * (1 - ramp(h, 7.5, 9.0)) * prox * (0.75 + 0.5 * smooth_noise((H, W), 20, 11))
    enk = ndimage.binary_opening((pot > 0.6) & free & ~erf & (path < 0.5), iterations=3)
    lab, n = ndimage.label(enk)
    sizes = ndimage.sum(enk, lab, range(1, n + 1))
    keep = 1 + np.flatnonzero(sizes >= 15000)                  # alleen enken van >= 1,5 ha
    enk = np.isin(lab, keep)
    lab, n = ndimage.label(enk)

    # --- akkerstroken: lange smalle percelen (18-40 m breed, 90-260 m lang) die de helling af lopen
    parcel = np.zeros((H, W), np.int64)
    angle = np.zeros((H, W))
    gy, gx = np.gradient(ndimage.gaussian_filter(h, 25))
    state = {}
    for k in range(1, n + 1):
        m = lab == k
        # richting van de helling (bergaf, RD-assen: gx = oost, -gy = noord); valt die weg, dan noord-zuid
        sx, sy = float(gx[m].mean()), float(-gy[m].mean())
        a = math.atan2(sy, sx) if math.hypot(sx, sy) > 1e-3 else math.pi / 2
        a += rng.uniform(-0.25, 0.25)
        ca, sa = math.cos(a), math.sin(a)
        v = rx[m] * ca + ry[m] * sa                             # langs de strook
        u = -rx[m] * sa + ry[m] * ca                            # dwars
        u0 = u.min()
        edges = np.cumsum(rng.uniform(18, 40, size=int((u.max() - u0) / 18) + 2)) + u0 - rng.uniform(0, 18)
        strip = np.searchsorted(edges, u)
        lens = rng.uniform(90, 260, size=strip.max() + 1)
        offs = rng.uniform(0, 260, size=strip.max() + 1)
        seg = np.floor((v - v.min() + offs[strip]) / lens[strip]).astype(np.int64)
        ids = k * 1_000_000 + strip * 1000 + seg
        parcel[m] = ids
        angle[m] = (a % math.pi) / math.pi
        for pid in np.unique(ids):
            state[int(pid)] = rng.random() >= AKKER_BRAAK       # True = geploegd/ingezaaid
    # perceelgrenzen (4-buren) en de rand van de enk
    edge = np.zeros((H, W), bool)
    edge[:, 1:] |= parcel[:, 1:] != parcel[:, :-1]
    edge[:, :-1] |= parcel[:, 1:] != parcel[:, :-1]
    edge[1:, :] |= parcel[1:, :] != parcel[:-1, :]
    edge[:-1, :] |= parcel[1:, :] != parcel[:-1, :]
    edge &= enk
    dedge = ndimage.distance_transform_edt(~edge)
    dout = ndimage.distance_transform_edt(enk)                  # afstand tot de rand van de enk (binnen)
    sown = np.zeros((H, W), bool)
    if state:
        ids = np.array(sorted(state)); ok = np.array([state[i] for i in ids])
        sown = enk & ok[np.clip(np.searchsorted(ids, parcel), 0, len(ids) - 1)]
    rand = np.maximum(ramp(3.0 - dedge, 0, 2.0), ramp(4.5 - dout, 0, 3.0)) * enk
    # zachte, rafelige randen (opname 2026-11-07: strak afgesneden stroken): 1,8 m vervagen + fijne ruis op de overgang
    soft = ndimage.gaussian_filter((sown * (1 - rand)).astype("f8"), 1.8)
    jit = smooth_noise((H, W), 2.5, 14) - 0.5
    akker = np.clip(soft + jit * 1.6 * soft * (1 - soft) * 4, 0, 1) * (1 - path)
    rand = rand * (1 - path)

    # --- heide: de droge Veluweflank buiten de enk, met wat begraasde grasplekken; stuifzand (G) blijft open
    # alleen aan de Veluwekant (west/zuidwest): niet op de dijken en de oude weg-/dijklichamen in het oosten en noorden
    veluwe = ramp(201000 - rx, 0, 250) * ramp(498950 - ry, 0, 150)
    heath = ramp(h, 4.0, 5.4) * veluwe * ramp(smooth_noise((H, W), 18, 12), 0.12, 0.38)
    heath *= (1 - ndimage.gaussian_filter((enk | erf).astype("f8"), 6) * 1.2).clip(0, 1)
    heath *= free * (1 - forest) * (1 - path) * (1 - sand * 0.85)
    heath[town] = 0
    stats = {"enk_ha": round(float(enk.sum()) / 1e4, 1), "enken": int(n), "stroken": len(state),
             "braak": int(sum(1 for s in state.values() if not s))}
    return heath, akker, np.where(enk, (1 + angle * 254) / 255, 0.0), rand, stats


GEVEL_STROOK_M = (0.30, 0.50)    # volle vuile strook langs de gevel (min..max, met ruis)
GEVEL_UITLOOP_M = 0.45           # daarna in zoveel meter terug naar de bodem eromheen
TOREN_DIAM_M = 7.0               # blokmodeltorens (setup_hattem_blockout.py: SM_Blockout_Tower 7 x 7 m)
WALLS_V2_TOWER_R = 4.3           # ronde toren v2 op maaiveld (hattem_walls.py: straal 4,0 + tufstenen talud)


def rect_poly(cx, cy, L, Wd, ang_deg):
    a = math.radians(ang_deg); c, s = math.cos(a), math.sin(a)
    return [(cx + u * c - v * s, cy + u * s + v * c) for u, v in
            ((-L / 2, -Wd / 2), (L / 2, -Wd / 2), (L / 2, Wd / 2), (-L / 2, Wd / 2))]


def gevelstrook(blk, X0, Y1, W, H, size):
    """Vuile strook rond gebouwvoetprints op het uitvoerraster (size x size). Geeft (strook 0..1, voetprint bool).
    1 = onder het gebouw en tot 30-50 cm ervan af, daarna in GEVEL_UITLOOP_M naar 0."""
    try:
        from build_hattem_blockout import FARM_SIZES, LANDMARK_SIZES
    except Exception:                                           # noqa: BLE001 (los te draaien zonder dat script)
        FARM_SIZES = {"A": (20.0, 10.0), "B": (18.0, 9.0), "C": (24.0, 11.0)}
        LANDMARK_SIZES = {}
    sx, sy = W / size, H / size                                 # m per pixel (x oost, y zuid)

    def p(x, y):
        return ((x - X0) / sx, (Y1 - y) / sy)

    img = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(img)
    for hs in blk["houses"]:
        d.polygon([p(*q) for q in rect_poly(*hs["center"], hs["length"], hs["width"], hs["yaw_deg"])], fill=255)
    for f in blk.get("farms", []):
        if "Boerderij" in f["model"]:                           # watermolen staat aan de beek (modder), niet nodig
            L, Wd = FARM_SIZES[f["model"].split("_")[-1]]
            d.polygon([p(*q) for q in rect_poly(*f["pos"], L, Wd, f["yaw_deg"])], fill=255)
        elif f["model"] in LANDMARK_SIZES:                      # schaapskooi (2026-11-25): geen heide binnen de kooi
            d.polygon([p(*q) for q in rect_poly(*f["pos"], *LANDMARK_SIZES[f["model"]], f["yaw_deg"])], fill=255)
    c = blk.get("castle")
    if c:
        d.polygon([p(*q) for q in rect_poly(*c["center"], *c["size"], c["yaw_deg"])], fill=255)
    if blk.get("church"):
        d.polygon([p(*q) for q in blk["church"]["footprint"]], fill=255)
    walls_v2 = T / "walls.json"                                 # muur + torens v2 (build_hattem_walls.py, 2026-11-07)
    if walls_v2.exists():
        wv = json.loads(walls_v2.read_text(encoding="utf-8"))
        # muur: binnenkant pijlers -0,75 m .. talud op maaiveld +1,9 m (buiten = links van de looprichting)
        rg = blk["ring"]
        for (x1, y1), (x2, y2) in zip(rg, rg[1:] + rg[:1]):
            L = math.hypot(x2 - x1, y2 - y1)
            nx, ny = -(y2 - y1) / L, (x2 - x1) / L
            d.polygon([p(x1 + nx * o, y1 + ny * o) for o in (-0.75, 1.9)] +
                      [p(x2 + nx * o, y2 + ny * o) for o in (1.9, -0.75)], fill=255)
        r = WALLS_V2_TOWER_R
        for t in wv["towers"]:
            tx, ty = p(*t["rd"])
            d.ellipse([tx - r / sx, ty - r / sy, tx + r / sx, ty + r / sy], fill=255)
    else:
        r = TOREN_DIAM_M / 2
        for t in blk.get("towers", []):
            tx, ty = p(*t["pos"])
            d.ellipse([tx - r / sx, ty - r / sy, tx + r / sx, ty + r / sy], fill=255)
        ring = [p(*q) for q in blk["ring"]]
        wall_px = max(1, int(round(blk["wall"]["thickness"] / ((sx + sy) / 2))))
        d.line(ring + ring[:1], fill=255, width=wall_px, joint="curve")
    foot = np.asarray(img) > 0
    dist = ndimage.distance_transform_edt(~foot, sampling=(sy, sx))      # meter tot de dichtstbijzijnde gevel
    w0 = GEVEL_STROOK_M[0] + (GEVEL_STROOK_M[1] - GEVEL_STROOK_M[0]) * smooth_noise((size, size), 6, 21)
    strook = np.clip(1.0 - (dist - w0) / GEVEL_UITLOOP_M, 0, 1)
    return strook, foot


def main():
    meta = json.loads((T / "heightmap.json").read_text(encoding="utf-8"))
    W, H = meta["width_px"], meta["height_px"]
    X0, Y1 = meta["rd_top_left"]
    q = np.fromfile(T / f"heightmap_{W}x{H}.r16", dtype="<u2").reshape(H, W).astype("f8")
    h = (q - 32768) / 128.0 * meta["zscale_cm"] / 100.0
    water = np.load(T / "water_mask.npy")
    blk = json.loads((T / "blockout.json").read_text(encoding="utf-8"))

    def px(x, y):
        return (x - X0, Y1 - y)

    # --- modder: oevers + natte uiterwaard
    dist = ndimage.distance_transform_edt(~water)
    mud = ramp(14.0 - dist, 0, 10) * (~water)
    # natte plekken alleen in de uiterwaard: laag en binnen ~300 m van de IJssel (de grote watervlakken)
    labels, n = ndimage.label(water)
    sizes = ndimage.sum(water, labels, range(1, n + 1))
    river = np.isin(labels, 1 + np.flatnonzero(sizes > 30000))
    near_river = ramp(300.0 - ndimage.distance_transform_edt(~river), 0, 100)
    low = ramp(3.2 - h, 0, 0.8) * near_river
    mud = np.maximum(mud, low * ramp(smooth_noise((H, W), 14, 1), 0.5, 0.75) * 0.7)
    # stadsgracht-water binnen de stad (modern vijvertje) telt niet als oever

    # --- zand en bos op de hoge grond
    high = ramp(h, 7.0, 11.0)
    sand = high * ramp(smooth_noise((H, W), 25, 2), 0.35, 0.7)
    forest = ramp(h, 6.0, 9.0) * ramp(smooth_noise((H, W), 30, 3), 0.55, 0.7)
    sand *= (1 - forest)

    # --- paden: stad (binnen de muur, buiten de huizen) + oude wegen
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    d.polygon([px(*p) for p in blk["ring"]], fill=255)
    # huizen niet meer uitknippen (2026-11-07): de uitsparing + erosie gaf ~1 m gras rond elk huis; onder een huis
    # groeit nu ook geen (onzichtbaar) gras meer. De gevelstrook hieronder regelt de rand op hoge resolutie.
    town = np.asarray(img, dtype="f8") / 255.0
    town = ndimage.binary_erosion(town > 0.5, iterations=1)    # niet tot tegen de muur

    if not NWB.exists():
        urllib.request.urlretrieve(NWB_URL, NWB)
    roads = Image.new("L", (W, H), 0)
    rd = ImageDraw.Draw(roads)
    used = set()
    for f in json.load(open(NWB, encoding="utf-8"))["features"]:
        name = f["properties"].get("sttNaam")
        if name not in OLD_ROADS:
            continue
        used.add(name)
        g = f["geometry"]
        for line in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
            if name == "Geldersedijk":
                # 2026-11-27 (feedback 1 "er loopt een weg door het water"): de NWB-lijn kruist bij de Dijkpoort de gracht
                # 30-50 m naast de brug (moderne aansluiting). Daar weglaten; DIJKPOORT_LINK verbindt brug en dijk.
                line = [q for q in line if math.dist(q[:2], DIJKPOORT_RD) > DIJKPOORT_CUT]
                if len(line) < 2:
                    continue
            rd.line([px(p[0], p[1]) for p in line], fill=255, width=int(round(OLD_ROADS[name])))
    rd.line([px(x, y) for x, y in DIJKPOORT_LINK], fill=255, width=4)
    # HQ01: 4 m aangestampte grond (2,5 m was te smal voor de grass maps, ~1 m per landschapspunt: riet en onkruid bleven
    # op het pad staan, docs/orders/002/v09_pad_gras_*.jpg); de karrensporen zelf komen uit landmask3/landlat
    rd.line([px(x, y) for x, y in VEERPAD_HQ01], fill=255, width=4)
    # oude wegen niet het water in (een beek doorwaden mag: het spoor stopt aan beide oevers)
    _wm = np.load(T / "water_mask.npy")
    _wm = np.asarray(Image.fromarray((ndimage.binary_dilation(_wm, iterations=2) * 255).astype(np.uint8)).resize((W, H)))
    roads = Image.fromarray(np.where(_wm > 127, 0, np.asarray(roads)).astype(np.uint8))
    rd = ImageDraw.Draw(roads)
    # Doorgang en aanloop van elke poort (2026-11-14, roadmap "pad van de brug naar de poort"): eerst een ronde vlek van
    # 18 m (donkere cirkels voor de poorten). Nu een strook van 4 m: 10 m binnen de poort, door de poort, naar het
    # stadseinde (A) van elke brug die in het verlengde ligt, en vanaf het andere einde (B) nog 15 m het veld in.
    bjson = json.loads((T / "bridges.json").read_text(encoding="utf-8")) if (T / "bridges.json").exists() else {}
    bridges = bjson.get("bridges", [])
    # Waterpoort (2026-11-15): het pad loopt over de watertrap (bridges.json, outwork met "stair") tot op de steiger
    stair = next((o for o in bjson.get("outworks", []) if "stair" in o), None)
    ends = []
    for b in bridges:
        if b["kind"] == "sluis":
            continue
        a = math.radians(b["yaw_rd"])
        ux, uy = math.cos(a), math.sin(a)                       # lokaal +X = van de stad af (A = -X)
        cx, cy = b["rd"]
        L = b["length"] / 2
        ends.append(((cx - ux * L, cy - uy * L), (cx + ux * L, cy + uy * L), (ux, uy)))
    for g in blk["gates"]:
        x, y = g["pos"]
        if "yaw_deg" in g:
            oa = math.radians(g["yaw_deg"])
            ox, oy = math.cos(oa), math.sin(oa)
        else:
            ox, oy = 0.0, 0.0
        line = [(x - ox * 10, y - oy * 10), (x, y)]
        cur, used_b = (x, y), set()
        while True:
            best = None
            for k, (A, B, u) in enumerate(ends):
                dx, dy = A[0] - cur[0], A[1] - cur[1]
                dist = math.hypot(dx, dy)
                if k in used_b or dist > 45 or (dx * ox + dy * oy) < 0.3 * dist:
                    continue
                if best is None or dist < best[0]:
                    best = (dist, k)
            if best is None:
                break
            A, B, u = ends[best[1]]
            used_b.add(best[1])
            line += [A, B]
            cur, (ox, oy) = B, u
        if used_b:
            line.append((cur[0] + ox * 15, cur[1] + oy * 15))
        else:
            # geen brug (Waterpoort, Slotpoort): pad tot aan het water (Streng / kasteelgracht), anders hield het na
            # 15 m midden in het gras op
            # eerst 6 m rechtdoor uit de poort, dan naar het dichtstbijzijnde water (vóór de poort, binnen 60 m)
            sx, sy = cur[0] + ox * 6, cur[1] + oy * 6
            if stair and g["name"] == "Waterpoort":
                sa = math.radians(stair["yaw_rd"])
                foot = len(stair["stair"]["tops"]) * stair["stair"]["run"] + 1.5
                cx_, cy_ = stair["rd"]
                top_ = (cx_ - math.cos(sa) * 1.0, cy_ - math.sin(sa) * 1.0)
                line += [(sx, sy), top_]
                rd.line([px(*p) for p in line], fill=255, width=4, joint="curve")
                # over de trap zelf breder (treden + wangen, 2,7 m): anders groeide er riet door de treden
                rd.line([px(*top_), px(cx_ + math.cos(sa) * foot, cy_ + math.sin(sa) * foot)], fill=255, width=8)
                print(f"  pad Waterpoort: over de watertrap naar de steiger")
                continue
            c0, r0 = int(round(sx - X0)), int(round(Y1 - sy))
            win = water[max(0, r0 - 60):r0 + 61, max(0, c0 - 60):c0 + 61]
            rr_, cc_ = np.nonzero(win)
            best = None
            for r_, c_ in zip(rr_ + max(0, r0 - 60), cc_ + max(0, c0 - 60)):
                wx, wy = c_ + X0, Y1 - r_
                if (wx - x) * ox + (wy - y) * oy <= 0:              # niet achter de poort (stadskant)
                    continue
                dist = math.hypot(wx - sx, wy - sy)
                if best is None or dist < best[0]:
                    best = (dist, wx, wy)
            line.append((sx, sy))
            if best:
                line.append((best[1], best[2]))
            print(f"  pad {g['name']}: geen brug, {best[0] if best else 0:.0f} m van de poort naar het water")
        rd.line([px(*p) for p in line], fill=255, width=4, joint="curve")
    road = np.asarray(roads, dtype="f8") / 255.0
    road = ndimage.gaussian_filter(road, 1.2)                  # zachte rand: karrensporen lopen uit in gras
    path = np.clip(np.maximum(road * 1.3, town.astype("f8")), 0, 1)

    # in de stad: modder in de straten waar het laag/nat is; elders paden boven alles
    mud = mud * (1 - path * 0.6)
    sand *= (1 - path); forest *= (1 - path)
    # oprit Dijkpoort (2026-11-16): bestraat dek (SM_Poort_Dijkpoort_Oprit) ligt 3 cm boven het landschap; de modder
    # langs de gracht gaf er riet dat door de keien groeide -> onder de voorpoortdoorgang en de oprit volledig pad
    dg = next(x for x in blk["gates"] if x["name"] == "Dijkpoort")
    da = math.radians(dg["yaw_deg"])
    corners = [(lx_, ly_) for lx_, ly_ in ((10.5, -3.4), (23.6, -3.4), (23.6, 3.4), (10.5, 3.4))]
    op_img = Image.new("L", (W, H), 0)
    ImageDraw.Draw(op_img).polygon([px(dg["pos"][0] + math.cos(da) * a_ - math.sin(da) * b_,
                                       dg["pos"][1] + math.sin(da) * a_ + math.cos(da) * b_) for a_, b_ in corners],
                                   fill=1)
    op = np.asarray(op_img, bool)
    path = np.where(op, 1.0, path)
    mud = np.where(op, 0.0, mud); sand = np.where(op, 0.0, sand); forest = np.where(op, 0.0, forest)

    # kerkhof (stap 7d, 2026-11-20): gras binnen de kerkhofvorm, alleen de looppaden (hek -> kerkdeur) blijven pad
    kh = blk.get("kerkhof")
    if kh:
        kimg = Image.new("L", (W, H), 0)
        ImageDraw.Draw(kimg).polygon([px(*q) for q in kh["poly"]], fill=255)
        kgrass = ndimage.gaussian_filter(np.asarray(kimg, dtype="f8") / 255.0, 0.7)
        pimg = Image.new("L", (W, H), 0)
        for a_, b_ in kh["paths"]:
            ImageDraw.Draw(pimg).line([px(*a_), px(*b_)], fill=255, width=max(1, int(round(kh["path_w"]))))
        kpath = np.asarray(pimg, dtype="f8") / 255.0
        path = path * (1 - kgrass) + kpath * kgrass
        mud = mud * (1 - kgrass); sand = sand * (1 - kgrass); forest = forest * (1 - kgrass)

    # open ruimtes (roadmap "Open ruimtes invullen", 2026-11-20): binnen de muur was alles wat geen huis is 'pad' (kaal
    # zand). Werf = vertrapte grond met modder, varkenshof = modder, boomgaard/wal/moestuin = gras (de moestuin krijgt in
    # masker 2 het akkerkanaal), met looppaden (open_paths).
    os_masks = {}
    for osp in blk.get("open_spaces", []):
        oimg = Image.new("L", (W, H), 0)
        ImageDraw.Draw(oimg).polygon([px(*q) for q in osp["poly"]], fill=255)
        om = ndimage.gaussian_filter(np.asarray(oimg, dtype="f8") / 255.0, 0.8)
        os_masks.setdefault(osp["type"], []).append((om, osp))
        rough = smooth_noise((H, W), 2.5, 77)
        if osp["type"] == "werf":
            # eerst 0,35-0,75 modder: in het spel las dat als gras met vlekken -> vooral vertrapte grond, modder in vlekken
            mud = mud * (1 - om) + om * (0.05 + 0.45 * np.clip((rough - 0.45) * 2.5, 0, 1))
            path = path * (1 - om) + om * (0.95 - 0.35 * np.clip((rough - 0.45) * 2.5, 0, 1))
        elif osp["type"] == "varkenshof":
            mud = mud * (1 - om) + om * 0.95
            path = path * (1 - om)
        else:
            mud = mud * (1 - om); path = path * (1 - om)
        sand = sand * (1 - om); forest = forest * (1 - om)
        if osp.get("lanes"):        # schietbanen: kort, vertrapt gras (half pad -> geen hoge Weide-grassoort)
            limg = Image.new("L", (W, H), 0)
            for a_, b_ in osp["lanes"]:
                ImageDraw.Draw(limg).line([px(*a_), px(*b_)], fill=255, width=3)
            lane = ndimage.gaussian_filter(np.asarray(limg, dtype="f8") / 255.0, 0.8)
            path = np.maximum(path, lane * (0.40 + 0.15 * rough))
    # achtererven (erfregel, Tools/Terrain/build_hattem_erven.py -> erven.json): vertrapt gras i.p.v. kaal zand
    ev = T / "erven.json"
    if ev.exists():
        eimg = Image.new("L", (W, H), 0)
        for e in json.loads(ev.read_text(encoding="utf-8"))["erven"]:
            ImageDraw.Draw(eimg).polygon([px(*q) for q in e["poly"]], fill=255)
        em = ndimage.gaussian_filter(np.asarray(eimg, dtype="f8") / 255.0, 1.0)
        rough_e = smooth_noise((H, W), 1.8, 78)
        path = path * (1 - em) + em * path * (0.15 + 0.35 * rough_e)
        mud = mud * (1 - em * 0.5)
    if blk.get("open_paths"):
        pimg = Image.new("L", (W, H), 0)
        for line in blk["open_paths"]["lines"]:
            ImageDraw.Draw(pimg).line([px(*q) for q in line], fill=255, width=max(1, int(round(blk["open_paths"]["w"]))),
                                      joint="curve")
        opath = ndimage.gaussian_filter(np.asarray(pimg, dtype="f8") / 255.0, 0.6)
        path = np.maximum(path, opath * 0.9)
        mud = mud * (1 - opath * 0.5)
    # erfpaden van de gehuchten (Tools/Terrain/build_hattem_gehuchten.py, 2026-11-23): smal karrenspoor naar de weg
    if blk.get("erf_paths"):
        pimg = Image.new("L", (W, H), 0)
        for line in blk["erf_paths"]["lines"]:
            ImageDraw.Draw(pimg).line([px(*q) for q in line], fill=255, width=max(1, int(round(blk["erf_paths"]["w"]))),
                                      joint="curve")
        epath = ndimage.gaussian_filter(np.asarray(pimg, dtype="f8") / 255.0, 0.7)
        epath *= 0.55 + 0.35 * smooth_noise((H, W), 2.0, 79)      # rafelig: gras op de middenstrook
        path = np.maximum(path, epath)
        mud = mud * (1 - epath * 0.4)

    # schaapskooi (verfijnronde 6, 2026-11-25): vertrapte grond voor de inrijdeur (lokaal -X) en een karrenspoor naar het
    # dichtstbijzijnde pad; anders liep de heide tot tegen de deur
    try:
        from build_hattem_blockout import LANDMARK_SIZES as _LS
    except Exception:                                           # noqa: BLE001
        _LS = {}
    for f in blk.get("farms", []):
        if f["model"] != "SM_Schaapskooi" or f["model"] not in _LS:
            continue
        L_, _w = _LS[f["model"]]
        a = math.radians(f["yaw_deg"])
        dx_, dy_ = f["pos"][0] - math.cos(a) * (L_ / 2 + 3.0), f["pos"][1] - math.sin(a) * (L_ / 2 + 3.0)
        cimg = Image.new("L", (W, H), 0)
        c0, r0 = px(dx_, dy_)
        ImageDraw.Draw(cimg).ellipse([c0 - 7, r0 - 6, c0 + 7, r0 + 6], fill=255)
        far = path < 0.6
        _, (ri, ci) = ndimage.distance_transform_edt(far, return_indices=True)
        tr, tc = int(ri[int(r0), int(c0)]), int(ci[int(r0), int(c0)])
        ImageDraw.Draw(cimg).line([(c0, r0), (tc, tr)], fill=200, width=2)
        trap = ndimage.gaussian_filter(np.asarray(cimg, dtype="f8") / 255.0, 1.5) * (0.6 + 0.4 * smooth_noise((H, W), 3.0, 83))
        path = np.maximum(path, trap * 0.8)
        mud = np.maximum(mud * (1 - trap * 0.5), trap * 0.35)
        print(f"  schaapskooi: vertrapte grond voor de deur, spoor van {math.hypot(tc - c0, tr - r0):.0f} px naar het pad")

    # water: rivierbodem = modder, anders telt het als gras (leeg masker) en groeit er gras in de IJssel (2026-11-04)
    mud = np.where(water, 1.0, mud)
    sand = np.where(water, 0.0, sand); forest = np.where(water, 0.0, forest); path = np.where(water, 0.0, path)

    rgba = np.stack([mud, sand, forest, path], -1)
    total = rgba.sum(-1, keepdims=True)
    rgba = rgba / np.maximum(total, 1.0)
    # per kanaal schalen: PIL vermenigvuldigt bij het schalen van RGBA de kleur met alfa (pad), waardoor modder/zand/bos
    # buiten de paden wegvielen (fout gevonden 2026-11-02)
    big = [np.asarray(Image.fromarray(rgba[..., i].astype("f4"), "F").resize((SIZE, SIZE), Image.BILINEAR), dtype="f8")
           for i in range(4)]
    # gevelstrook op de volle resolutie: pad (A) omhoog, modder/zand/bos naar verhouding omlaag; niet op het water
    strook, _foot = gevelstrook(blk, X0, Y1, W, H, SIZE)
    water_big = np.asarray(Image.fromarray(water.astype("u1") * 255, "L").resize((SIZE, SIZE), Image.NEAREST)) > 0
    strook[water_big] = 0.0
    a_new = np.maximum(big[3], strook)
    rest = big[0] + big[1] + big[2]
    k = np.where(rest > 1e-6, np.minimum(1.0, (1.0 - a_new) / np.maximum(rest, 1e-6)), 1.0)
    big = [big[0] * k, big[1] * k, big[2] * k, a_new]
    chans = [Image.fromarray((np.clip(c, 0, 1) * 255).round().astype("u1"), "L") for c in big]
    out = Image.merge("RGBA", chans)
    out.save(T / f"landmask_{SIZE}.png")

    # --- tweede masker: heide, akker (enk), ploegrichting, akkerrand; alleen op de grasrest van het eerste masker
    grass_rest = np.clip(1 - rgba.sum(-1), 0, 1)
    farms = [(*f["pos"], f["yaw_deg"]) for f in blk.get("farms", []) if "Boerderij" in f["model"]]
    # gehucht-erven (2026-11-23) krijgen geen eigen enk (anders wordt alle droge grond akker); wel een erf zonder akker
    enk_cores = [(*f["pos"], f["yaw_deg"]) for f in blk.get("farms", []) if "Boerderij" in f["model"] and "gehucht" not in f]
    ring_img = Image.new("L", (W, H), 0)                      # hele stad binnen de muur (ook onder de huizen)
    ImageDraw.Draw(ring_img).polygon([px(*p) for p in blk["ring"]], fill=255)
    town_ring = ndimage.binary_dilation(np.asarray(ring_img) > 0, iterations=30)   # + gracht/wal
    heath, akker, angle, rand, est = enk_en_heide(h, water, rgba[..., 2], rgba[..., 1], rgba[..., 3],
                                                  town_ring, farms, X0, Y1, cores_from=enk_cores)
    heath = heath * grass_rest
    akker = akker * grass_rest
    rand = rand * grass_rest
    # moestuin (open ruimte 'hof'): akkerkanaal met de bedrichting
    for om, osp in os_masks.get("hof", []):
        akker = akker * (1 - om) + om * 0.9
        heath = heath * (1 - om); rand = rand * (1 - om)
        angle = np.where(om > 0.3, max(1 / 255, (osp.get("bed_yaw_deg", 0.0) % 180.0) / 180.0), angle)
    m2 = [heath, akker, angle, rand]
    chans2 = [Image.fromarray((np.clip(c, 0, 1) * 255).round().astype("u1"), "L").resize(
        (SIZE, SIZE), Image.NEAREST if i == 2 else Image.BILINEAR) for i, c in enumerate(m2)]   # hoek niet mengen
    for i in (0, 1, 3):                                       # heide/akker/akkerrand wijken voor de gevelstrook
        chans2[i] = Image.fromarray((np.asarray(chans2[i], dtype="f8") * (1.0 - strook)).round().astype("u1"), "L")
    Image.merge("RGBA", chans2).save(T / f"landmask2_{SIZE}.png")

    # voorbeeld: gras groen, modder bruin, zand geel, bos donkergroen, pad grijsbruin; heide paarsbruin, akker donker
    # met voren (overdreven breed), akkerrand okergeel
    cols = np.array([[0.32, 0.22, 0.12], [0.85, 0.75, 0.45], [0.12, 0.25, 0.1], [0.55, 0.47, 0.38]])
    grass = np.array([0.35, 0.55, 0.2])
    prev = grass * (1 - rgba.sum(-1, keepdims=True)) + (rgba[..., :, None] * cols).sum(-2)
    yy, xx = np.mgrid[0:H, 0:W]
    a = angle * math.pi
    furrow = 0.8 + 0.2 * np.sin((xx * np.cos(a) - yy * np.sin(a)) * 2 * math.pi / 6.0)
    for w_, col in ((heath, [0.33, 0.20, 0.24]), (akker, None), (rand, [0.80, 0.68, 0.30])):
        c = (np.array([0.30, 0.20, 0.12])[None, None] * furrow[..., None]) if col is None else np.array(col)
        prev = prev * (1 - w_[..., None]) + c * w_[..., None]
    prev[water] = [0.15, 0.25, 0.45]
    Image.fromarray((np.clip(prev, 0, 1) * 255).astype("u1")).save(T / "landmask_preview.png")
    cover = {k: round(float(v.mean()) * 100, 1) for k, v in zip(("modder", "zand", "bos", "pad"), rgba.transpose(2, 0, 1))}
    cover.update({k: round(float(v.mean()) * 100, 1) for k, v in (("heide", heath), ("akker", akker), ("akkerrand", rand))})
    print(f"Masker klaar ({SIZE}px), dekking %: {cover}; wegen: {sorted(used)}")
    print(f"Enk: {est}")
    print(f"Gevelstrook: {float((strook > 0.4).mean()) * 100:.2f}% van het masker grasvrij door gevels/muur")


if __name__ == "__main__":
    main()
