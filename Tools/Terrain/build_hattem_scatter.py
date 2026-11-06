"""
Begroeiing en kleine objecten voor Hattem (1535): waar welke boom, struik, kei en brandnetel staat.

Regels (referentieboek §5: open boerenland, weinig bos, heide/stuifzand op de Veluwerand, hagen en houtwallen
rond akkers en erven, natte uiterwaard langs de IJssel):
- hagen:          meidoorn/hazelaar-hagen langs de oude wegen buiten de muur (OLD_ROADS uit het NWB, aan één of
                  beide kanten, met gaten) en rond elk boerenerf (opening naar de weg), met een eik om de 30-60 m;
- bos:            bosjes waar het bodemmasker bosgrond geeft (alleen op de hoge grond), Poisson-schijf 8-14 m,
                  eik/beuk/berk (berk aan zandige randen en in de bosrand);
- bosrand_onder:  ondergroei in het bos (varens, struiken, dood hout, stobben, wortels) en een struikrand van ~10 m;
- solitair:       losse eiken/beuken in de weilanden en op akkerhoeken;
- keien:          zwerfkeien in groepjes op heide/zand op de hoge grond;
- erf:            brandnetels en takkenbossen rond de boerderijen en de molen en achter de huizen in de stad;
- stad_bomen:     hooguit ~10 bomen binnen de muur (kerkhof, achtererven).
Uitsluitingen: water (+4 m), paden (masker A > 0,3) en oude wegen (+3 m), gebouwen (+2 m), muur (6 m),
binnen de muur alleen erf en stad_bomen.

Invoer:  Art/Terrain/Hattem_1535/{heightmap.json, heightmap_*.r16, water_mask.npy, landmask_4096.png, blockout.json},
         Art/Terrain/Hattem_raw/nwb.json
Uitvoer: Art/Terrain/Hattem_1535/scatter.json (Unreal-cm: X oost, Y zuid, oorsprong RD 201330, 498760; Z = maaiveld)
         Art/Terrain/Hattem_1535/scatter_preview.png
Gebruik: python build_hattem_scatter.py   (na build_hattem_landmask.py; vaste seed, dus herhaalbaar)
"""
import json, math
from collections import Counter
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from build_hattem_landmask import OLD_ROADS, smooth_noise, ramp
from build_hattem_blockout import FARM_SIZES

REPO = Path(__file__).resolve().parents[2]
T = REPO / "Art/Terrain/Hattem_1535"
NWB = REPO / "Art/Terrain/Hattem_raw/nwb.json"
ORIGIN_RD = (201330.0, 498760.0)
SEED = 1535

TREES = {"Eik_A", "Eik_B", "Eik_C", "Beuk_A", "Beuk_B", "Berk_A", "Berk_B"}
SHRUBS = {"Hazelaar_A", "Hazelaar_B", "Meidoorn_A", "Meidoorn_B"}
WIND_DIST = 60.0          # m: bomen/struiken dichterbij pad, erf, huis of muur bewegen in de wind
WATER_MARGIN = 4.0        # m van het water
ROAD_MARGIN = 3.0         # m naast de rand van een oude weg
BUILD_MARGIN = 2.0        # m rond gebouwen
WALL_MARGIN = 6.0         # m van de muur
MILL_RADIUS = 9.0         # m: watermolen (geen maat in blockout.json)

rng = np.random.default_rng(SEED)


# --- invoer ---------------------------------------------------------------------------------------------------------
meta = json.loads((T / "heightmap.json").read_text(encoding="utf-8"))
W, H = meta["width_px"], meta["height_px"]
X0, Y1 = meta["rd_top_left"]
_q = np.fromfile(T / f"heightmap_{W}x{H}.r16", dtype="<u2").reshape(H, W).astype("f8")
HM = (_q - 32768) / 128.0 * meta["zscale_cm"] / 100.0          # meter NAP
WATER = np.load(T / "water_mask.npy")
BLK = json.loads((T / "blockout.json").read_text(encoding="utf-8"))


def px(x, y):
    """RD (m) -> pixel (kolom, rij) van de hoogtekaart; pixelmidden op hele RD-meters, net als ground()."""
    return (x - X0, Y1 - y)


def sample(grid, x, y):
    """Dichtstbijzijnde pixel; buiten de kaart -> None."""
    c, r = int(round(x - X0)), int(round(Y1 - y))
    if 0 <= c < W and 0 <= r < H:
        return grid[r, c]
    return None


def height(x, y):
    """Maaiveld in meter (bilineair)."""
    fx = min(max(x - X0, 0.0), W - 1.001); fy = min(max(Y1 - y, 0.0), H - 1.001)
    c, r = int(fx), int(fy); u, v = fx - c, fy - r
    return float(HM[r, c] * (1 - u) * (1 - v) + HM[r, c + 1] * u * (1 - v)
                 + HM[r + 1, c] * (1 - u) * v + HM[r + 1, c + 1] * u * v)


def bodemkanalen():
    """Masker (R modder, G zand, B bosgrond, A pad) op 1 m. Elk kanaal apart verkleind (een RGBA-resize van PIL
    vermenigvuldigt met alfa). Als R/G/B in de PNG overal onder A=0 leeg zijn (die fout zat in landmask_4096.png),
    worden ze hier opnieuw berekend met dezelfde regels als build_hattem_landmask.py."""
    im = Image.open(T / "landmask_4096.png")
    ch = [np.asarray(c.resize((W, H), Image.BILINEAR), dtype="f8") / 255.0 for c in im.split()]
    mud, sand, forest, path = ch
    # opnieuw berekenen (zelfde formules en seeds)
    f2 = ramp(HM, 6.0, 9.0) * ramp(smooth_noise((H, W), 30, 3), 0.55, 0.7)
    s2 = ramp(HM, 7.0, 11.0) * ramp(smooth_noise((H, W), 25, 2), 0.35, 0.7) * (1 - f2)
    dist = ndimage.distance_transform_edt(~WATER)
    m2 = ramp(14.0 - dist, 0, 10) * (~WATER)
    f2 *= (1 - path); s2 *= (1 - path); m2 *= (1 - path * 0.6)
    tot = np.maximum(m2 + s2 + f2 + path, 1.0)
    if (forest > 0.3).sum() < 0.25 * ((f2 / tot) > 0.3).sum():
        print("LET OP: landmask_4096.png heeft geen modder/zand/bos buiten de paden (RGBA-resize vermenigvuldigt "
              "met alfa); R/G/B hier opnieuw berekend. Herstel build_hattem_landmask.py (kanalen apart verkleinen).")
        mud, sand, forest = m2 / tot, s2 / tot, f2 / tot
    return mud, sand, forest, path


def rect_poly(cx, cy, L, Wd, ang_deg, margin=0.0):
    a = math.radians(ang_deg); c, s = math.cos(a), math.sin(a)
    L2, W2 = L / 2 + margin, Wd / 2 + margin
    return [(cx + u * c - v * s, cy + u * s + v * c) for u, v in ((-L2, -W2), (L2, -W2), (L2, W2), (-L2, W2))]


def farm_list():
    """Boerderijen (+ watermolen) met hun afmetingen: (x, y, yaw, L, W, is_boerderij)."""
    out = []
    for f in BLK["farms"]:
        (x, y), a = f["pos"], f["yaw_deg"]
        if "Boerderij" in f["model"]:
            L, Wd = FARM_SIZES[f["model"].split("_")[-1]]
            out.append((x, y, a, L, Wd, True))
        else:
            out.append((x, y, a, 2 * MILL_RADIUS, 2 * MILL_RADIUS, False))
    return out


FARMS = farm_list()


def build_masks(path):
    """Rasters (1 m) voor de uitsluitingen en de windzone."""
    # gebouwen (+2 m)
    img = Image.new("L", (W, H), 0); d = ImageDraw.Draw(img)
    for h in BLK["houses"]:
        d.polygon([px(*p) for p in rect_poly(*h["center"], h["length"], h["width"], h["yaw_deg"], BUILD_MARGIN)], fill=255)
    for x, y, a, L, Wd, _ in FARMS:
        d.polygon([px(*p) for p in rect_poly(x, y, L, Wd, a, BUILD_MARGIN)], fill=255)
    c = BLK["castle"]
    d.polygon([px(*p) for p in rect_poly(*c["center"], *c["size"], c["yaw_deg"], BUILD_MARGIN)], fill=255)
    for g in BLK["gates"]:
        gx, gy = px(*g["pos"]); d.ellipse([gx - 9, gy - 9, gx + 9, gy + 9], fill=255)
    for t in BLK["towers"]:
        tx, ty = px(*t["pos"]); d.ellipse([tx - 6, ty - 6, tx + 6, ty + 6], fill=255)
    for p in BLK["props"]:
        qx, qy = px(*p["pos"]); d.ellipse([qx - 2, qy - 2, qx + 2, qy + 2], fill=255)
    church = Image.new("L", (W, H), 0)
    if BLK.get("church"):
        ImageDraw.Draw(church).polygon([px(*p) for p in BLK["church"]["footprint"]], fill=255)
    church = ndimage.binary_dilation(np.asarray(church) > 0, iterations=int(BUILD_MARGIN))
    buildings = (np.asarray(img) > 0) | church

    # muur: afstand tot de ringlijn; binnen de muur
    ring = [px(*p) for p in BLK["ring"]]
    wl = Image.new("L", (W, H), 0); ImageDraw.Draw(wl).line(ring + ring[:1], fill=255, width=1)
    wall_line = np.asarray(wl) > 0
    wall_dist = ndimage.distance_transform_edt(~wall_line)
    ti = Image.new("L", (W, H), 0); ImageDraw.Draw(ti).polygon(ring, fill=255)
    town = np.asarray(ti) > 0
    near_wall = wall_dist <= WALL_MARGIN + BLK["wall"]["thickness"] / 2

    # oude wegen uit het NWB: hartlijn per breedte, afstand <= breedte/2 + 3 m is verboden
    roads_block = np.zeros((H, W), bool)
    lines = []
    feats = json.load(open(NWB, encoding="utf-8"))["features"] if NWB.exists() else []
    if not feats:
        print("LET OP: nwb.json ontbreekt; geen hagen langs wegen")
    by_w = {}
    roundabouts = []   # middelpunten van moderne rotondes (NWB fow 4): daar geen hagen
    for f in feats:
        name = f["properties"].get("sttNaam")
        if name not in OLD_ROADS:
            continue
        g = f["geometry"]
        modern = f["properties"].get("fow") == "4" or f["properties"].get("bstCode") != "RB"   # rotonde, fietspad e.d.
        for line in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
            pts = [(p[0], p[1]) for p in line]
            if f["properties"].get("fow") == "4":
                roundabouts.append((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)))
            if not modern:
                lines.append((name, OLD_ROADS[name], pts))      # alleen de rijbaan krijgt hagen
            by_w.setdefault(OLD_ROADS[name], []).append(pts)
    for wdt, ls in by_w.items():
        im = Image.new("L", (W, H), 0); dd = ImageDraw.Draw(im)
        for pts in ls:
            dd.line([px(*p) for p in pts], fill=255, width=1)
        roads_block |= ndimage.distance_transform_edt(~(np.asarray(im) > 0)) <= wdt / 2 + ROAD_MARGIN

    water_ok = ndimage.distance_transform_edt(~WATER) >= WATER_MARGIN
    on_path = path > 0.3
    # algemeen verboden (voor alles); binnen de stad gelden de paden niet (de hele stad is "pad" in het masker)
    blocked = ~water_ok | buildings | near_wall | ((on_path | roads_block) & ~town)
    # windzone: binnen 60 m van pad, boerderij/molen, huis of muur
    src = on_path | wall_line | buildings
    wind = ndimage.distance_transform_edt(~src) <= WIND_DIST
    return dict(blocked=blocked, town=town, wind=wind, buildings=buildings, wall_dist=wall_dist,
                roads_block=roads_block, lines=lines, roundabouts=roundabouts, ring=BLK["ring"])


# --- hulpjes ---------------------------------------------------------------------------------------------------------
class Spacing:
    """Ruimtelijke hash om minimale afstanden te bewaken."""
    def __init__(self, cell=4.0):
        self.cell, self.g = cell, {}

    def ok(self, x, y, r):
        cx, cy = int(x // self.cell), int(y // self.cell); n = int(math.ceil(r / self.cell))
        for i in range(cx - n, cx + n + 1):
            for j in range(cy - n, cy + n + 1):
                for (qx, qy) in self.g.get((i, j), ()):
                    if (qx - x) ** 2 + (qy - y) ** 2 < r * r:
                        return False
        return True

    def add(self, x, y):
        self.g.setdefault((int(x // self.cell), int(y // self.cell)), []).append((x, y))


def inside_map(x, y, m=2.0):
    return X0 + m <= x <= X0 + W - 1 - m and Y1 - (H - 1) + m <= y <= Y1 - m


def pick(table):
    keys, w = zip(*table)
    w = np.asarray(w, float)
    return keys[rng.choice(len(keys), p=w / w.sum())]


def oak():
    return pick([("Eik_A", 1), ("Eik_B", 1), ("Eik_C", 1)])


def hedge_shrub():
    return pick([("Meidoorn_A", 0.3), ("Meidoorn_B", 0.3), ("Hazelaar_A", 0.2), ("Hazelaar_B", 0.2)])


SCALE = {"Eik": (0.85, 1.25), "Beuk": (0.85, 1.2), "Berk": (0.8, 1.15), "Hazelaar": (0.7, 1.25),
         "Meidoorn": (0.7, 1.25), "rock_moss_set_01": (0.6, 1.6), "stone_01": (0.6, 1.6)}


def item(mesh, x, y, masks, scale=None):
    tree = mesh in TREES; shrub = mesh in SHRUBS
    if scale is None:
        lo, hi = SCALE.get(mesh.split("_")[0], SCALE.get(mesh, (0.75, 1.25)))
        scale = rng.uniform(lo, hi)
    if tree or shrub:
        sink = rng.uniform(5, 10)
    elif mesh in ("rock_moss_set_01", "stone_01"):
        sink = rng.uniform(5, 15) * scale            # keien liggen half in de grond
    else:
        sink = 2.0
    wind = bool((tree or shrub) and sample(masks["wind"], x, y))
    return {"m": mesh, "x": round((x - ORIGIN_RD[0]) * 100.0, 1), "y": round((ORIGIN_RD[1] - y) * 100.0, 1),
            "z": round(height(x, y) * 100.0 - sink, 1), "yaw": round(float(rng.uniform(0, 360)), 1),
            "s": round(float(scale), 3), "wind": wind, "_rd": (x, y)}


def free(x, y, masks, town_ok=False):
    if not inside_map(x, y):
        return False
    if sample(masks["blocked"], x, y):
        return False
    if not town_ok and sample(masks["town"], x, y):
        return False
    return True


# --- 1. hagen --------------------------------------------------------------------------------------------------------
def walk(pts, step_fn):
    """Loopt langs een polylijn; geeft (x, y, tx, ty, s) met stapgrootte uit step_fn()."""
    seg = [(a, b, math.dist(a, b)) for a, b in zip(pts, pts[1:]) if math.dist(a, b) > 1e-6]
    total = sum(l for _, _, l in seg)
    s, i, acc = 0.0, 0, 0.0
    while s < total and seg:
        while i < len(seg) - 1 and s > acc + seg[i][2]:
            acc += seg[i][2]; i += 1
        (ax, ay), (bx, by), l = seg[i]
        t = min(max((s - acc) / l, 0.0), 1.0)
        yield ax + (bx - ax) * t, ay + (by - ay) * t, (bx - ax) / l, (by - ay) / l, s
        s += step_fn()


def hedge_line(pts, offset_fn, masks, sp, out, gap_p=0.035, oak_every=(30, 60), side=1):
    """Plant een haag langs pts op afstand offset_fn() links (side=1) of rechts (side=-1)."""
    next_oak = rng.uniform(5, oak_every[1]); gap_until = -1.0
    for x, y, tx, ty, s in walk(pts, lambda: rng.uniform(1.2, 1.8)):
        if s < gap_until:
            continue
        if rng.random() < gap_p:
            gap_until = s + rng.uniform(3, 8); continue
        nx, ny = -ty * side, tx * side
        off = offset_fn()
        along = rng.uniform(-0.3, 0.3)
        hx, hy = x + nx * off + tx * along, y + ny * off + ty * along
        if not free(hx, hy, masks):
            continue
        if s >= next_oak:
            if sp.ok(hx, hy, 6.0):
                out.append(item(oak(), hx, hy, masks)); sp.add(hx, hy)
                next_oak = s + rng.uniform(*oak_every)
            continue
        if not sp.ok(hx, hy, 0.9):
            continue
        out.append(item(hedge_shrub(), hx, hy, masks)); sp.add(hx, hy)


ROUNDABOUT_CLEAR = 60.0   # m rond een moderne rotonde geen hagen langs de weg


def build_hagen(masks, forest):
    out, sp = [], Spacing(3.0)
    # erven: rechthoek ~12-15 m rond de boerderij, opening naar de dichtstbijzijnde weg
    path_pts = np.argwhere(masks["roads_block"] & ~masks["town"])
    for x, y, a, L, Wd, is_farm in FARMS:
        if not is_farm:
            continue
        mx, my = rng.uniform(11, 15), rng.uniform(11, 15)
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        hl, hw = L / 2 + mx, Wd / 2 + my
        # richting naar de dichtstbijzijnde oude weg (lokaal u, v)
        c0, r0 = px(x, y)
        k = np.argmin((path_pts[:, 0] - r0) ** 2 + (path_pts[:, 1] - c0) ** 2)
        rx, ry = X0 + path_pts[k, 1], Y1 - path_pts[k, 0]
        dirx, diry = rx - x, ry - y; n = math.hypot(dirx, diry) or 1.0
        du, dv = (dirx * ca + diry * sa) / n, (-dirx * sa + diry * ca) / n
        # de boerderij staat vaak vlak aan de weg: het erf ligt dan vooral achter het huis (weg van de weg)
        sh = 8.0
        su, sv = (-math.copysign(sh, du), 0.0) if abs(du) * hw > abs(dv) * hl else (0.0, -math.copysign(sh, dv))
        yx, yy = x + su * ca - sv * sa, y + su * sa + sv * ca
        corners = [(yx + u * ca - v * sa, yy + u * sa + v * ca) for u, v in ((-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw))]
        # snijpunt van de straal (vanaf het erfmidden) naar de weg met de rechthoek
        tt = min(hl / abs(du) if abs(du) > 1e-6 else 1e9, hw / abs(dv) if abs(dv) > 1e-6 else 1e9)
        ox, oy = yx + (du * ca - dv * sa) * tt, yy + (du * sa + dv * ca) * tt
        open_w = rng.uniform(6, 9)
        ring = corners + corners[:1]
        # hoekeiken
        for cx_, cy_ in corners:
            if rng.random() < 0.5 and free(cx_, cy_, masks) and math.dist((cx_, cy_), (ox, oy)) > open_w:
                out.append(item(oak(), cx_, cy_, masks)); sp.add(cx_, cy_)
        before = len(out)
        hedge_line(ring, lambda: rng.uniform(-0.25, 0.25), masks, sp, out, gap_p=0.02, oak_every=(35, 60))
        out[before:] = [it for it in out[before:] if math.dist(it["_rd"], (ox, oy)) > open_w / 2]
    n_erf = len(out)
    # wegen: per stuk van 40-140 m en per kant: haag of niet; minder in de lage, natte uiterwaard
    for name, wdt, pts in masks["lines"]:
        segs, cur, acc = [], [pts[0]], 0.0
        target = rng.uniform(40, 140)
        for a, b in zip(pts, pts[1:]):
            l = math.dist(a, b)
            # lange stukken opdelen
            nsub = max(1, int(l // 10))
            for k in range(1, nsub + 1):
                p = (a[0] + (b[0] - a[0]) * k / nsub, a[1] + (b[1] - a[1]) * k / nsub)
                acc += l / nsub; cur.append(p)
                if acc >= target:
                    segs.append(cur); cur, acc = [p], 0.0; target = rng.uniform(40, 140)
        if len(cur) > 1:
            segs.append(cur)
        for seg in segs:
            mid = seg[len(seg) // 2]
            if any(math.dist(mid, c) < ROUNDABOUT_CLEAR for c in masks["roundabouts"]):
                continue
            h = height(*mid)
            p = 0.40 * (0.25 if h < 2.0 else 1.0)
            if sample(forest, *mid) is not None and sample(forest, *mid) > 0.3:
                p = 0.0
            base = wdt / 2 + ROAD_MARGIN + 0.35 + rng.uniform(0, 0.8)
            for side in (1, -1):
                if rng.random() < p:
                    hedge_line(seg, lambda: base + rng.uniform(-0.2, 0.2), masks, sp, out, side=side)
    for it in out:
        if it["m"] in SHRUBS:
            it["s"] = round(float(rng.uniform(0.8, 1.3)), 3)
    return out, n_erf


# --- 2. bos en bosrand ------------------------------------------------------------------------------------------------
def poisson(cands, rmin, rmax, sp=None):
    """Dart throwing: kandidaten (x, y) in willekeurige volgorde, elk met eigen straal."""
    sp = sp or Spacing(rmax)
    out = []
    for i in rng.permutation(len(cands)):
        x, y = cands[i]
        r = rng.uniform(rmin, rmax)
        if sp.ok(x, y, r):
            sp.add(x, y); out.append((x, y))
    return out, sp


def candidates(mask, density, weight=None):
    """Willekeurige punten binnen mask (1 m-raster); density = punten per m2."""
    rr, cc = np.nonzero(mask)
    if len(rr) == 0:
        return []
    w = None if weight is None else weight[rr, cc] / weight[rr, cc].sum()
    n = int(len(rr) * density)
    idx = rng.choice(len(rr), size=n, p=w)
    xs = X0 + cc[idx] + rng.uniform(-0.5, 0.5, n); ys = Y1 - rr[idx] + rng.uniform(-0.5, 0.5, n)
    return list(zip(xs, ys))


def build_bos(masks, forest, sand):
    bos, onder = [], []
    fmask = (forest > 0.45) & ~masks["town"]
    fmask = ndimage.binary_opening(fmask, iterations=2)
    inside_d = ndimage.distance_transform_edt(fmask)            # afstand tot de bosrand (binnen)
    outside_d = ndimage.distance_transform_edt(~fmask)          # afstand tot het bos (buiten)
    pts, sp = poisson([p for p in candidates(fmask, 0.05) if free(*p, masks)], 8.0, 14.0)
    for x, y in pts:
        edge = sample(inside_d, x, y) < 10
        g = sample(sand, x, y)
        pb = 0.2 + (0.25 if edge else 0) + 0.4 * g
        r = rng.random()
        m = (pick([("Berk_A", 1), ("Berk_B", 1)]) if r < pb else
             oak() if r < pb + (1 - pb) * 0.62 else pick([("Beuk_A", 1), ("Beuk_B", 1)]))
        bos.append(item(m, x, y, masks))
    # bosrand: band van 4 m binnen tot 8 m buiten het bos: struiken en wat berken
    band = ((inside_d > 0) & (inside_d <= 4)) | ((outside_d > 0) & (outside_d <= 8))
    for x, y in poisson([p for p in candidates(band, 0.03) if free(*p, masks)], 9.0, 16.0, sp)[0]:
        bos.append(item(pick([("Berk_A", 1), ("Berk_B", 1)]), x, y, masks))
    ssp = Spacing(2.0)
    for x, y in [p for p in candidates(band, 0.05) if free(*p, masks)]:
        if ssp.ok(x, y, 2.2):
            ssp.add(x, y)
            onder.append(item(pick([("Hazelaar_A", 0.3), ("Hazelaar_B", 0.3), ("Meidoorn_A", 0.2),
                                    ("Meidoorn_B", 0.2)]), x, y, masks))
    # ondergroei binnen het bos: groepjes varens, losse struiken, dood hout
    inner = fmask & (inside_d > 2)
    for x, y in [p for p in candidates(inner, 0.004) if free(*p, masks)]:     # groepjes varens
        for _ in range(rng.integers(3, 8)):
            fx, fy = x + rng.normal(0, 1.8), y + rng.normal(0, 1.8)
            if free(fx, fy, masks) and ssp.ok(fx, fy, 0.7):
                ssp.add(fx, fy); onder.append(item("fern_02", fx, fy, masks))
    for x, y in [p for p in candidates(inner, 0.008) if free(*p, masks)]:
        if ssp.ok(x, y, 1.5):
            ssp.add(x, y)
            m = pick([("shrub_02", 3), ("shrub_03", 3), ("shrub_04", 3), ("dead_tree_trunk", 1), ("tree_stump_01", 1.2),
                      ("tree_stump_02", 1.2), ("dry_branches_medium_01", 2), ("root_cluster_01", 1.2)])
            onder.append(item(m, x, y, masks))
    return bos, onder, fmask


# --- 3. solitaire bomen -----------------------------------------------------------------------------------------------
def build_solitair(masks, mud, fmask, hedge_sp, n_target=45):
    ok = (~masks["blocked"]) & (~masks["town"]) & (mud < 0.25) & (~ndimage.binary_dilation(fmask, iterations=40))
    ok &= masks["wall_dist"] > 40
    # voorkeur voor akkerranden: 6-25 m van een oude weg of pad
    rd = ndimage.distance_transform_edt(~masks["roads_block"])
    w = np.where((rd > 3) & (rd < 25), 3.0, 1.0)
    cands = [p for p in candidates(ok, 0.002, w) if free(*p, masks)]
    out, sp = [], Spacing(60.0)
    for i in rng.permutation(len(cands)):
        x, y = cands[i]
        if len(out) >= n_target:
            break
        if sp.ok(x, y, 70.0) and hedge_sp_ok(hedge_sp, x, y, 6.0):
            sp.add(x, y)
            out.append(item(oak() if rng.random() < 0.7 else pick([("Beuk_A", 1), ("Beuk_B", 1)]), x, y, masks))
    return out


def hedge_sp_ok(items, x, y, r):
    return all((it["_rd"][0] - x) ** 2 + (it["_rd"][1] - y) ** 2 >= r * r for it in items)


# --- 4. keien ---------------------------------------------------------------------------------------------------------
def build_keien(masks, sand, forest):
    heath = np.clip(ramp(HM, 7.0, 10.0) * (1 - forest) * (0.4 + sand), 0, 1)
    heath[masks["town"]] = 0
    centers = candidates(heath > 0.15, 0.0015, heath + 1e-6)
    out, sp = [], Spacing(18.0)
    for cx, cy in centers:
        if not sp.ok(cx, cy, 18.0) or not free(cx, cy, masks):
            continue
        sp.add(cx, cy)
        for _ in range(rng.integers(1, 6)):
            x, y = cx + rng.normal(0, 3.0), cy + rng.normal(0, 3.0)
            if free(x, y, masks):
                out.append(item("rock_moss_set_01" if rng.random() < 0.45 else "stone_01", x, y, masks))
    return out


# --- 5. erf -----------------------------------------------------------------------------------------------------------
def local_pt(x, y, a, u, v):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    return x + u * ca - v * sa, y + u * sa + v * ca


def nettle_cluster(cx, cy, n, spread, masks, sp, out, town_ok=False):
    for _ in range(n):
        x, y = cx + rng.normal(0, spread), cy + rng.normal(0, spread)
        if free(x, y, masks, town_ok) and sp.ok(x, y, 0.6):
            sp.add(x, y); out.append(item("nettle_plant", x, y, masks, rng.uniform(0.7, 1.2)))


def build_erf(masks):
    out, sp = [], Spacing(2.0)
    for x, y, a, L, Wd, is_farm in FARMS:
        if is_farm:
            # mesthoop en achtererf bij de deeldeuren (-X), wat langs de zijkanten
            spots = [(-L / 2 - rng.uniform(5, 9), rng.uniform(-Wd / 2, Wd / 2), 8),
                     (-L / 2 - rng.uniform(3, 6), Wd / 2 + rng.uniform(3, 5), 6),
                     (rng.uniform(-L / 3, L / 3), -Wd / 2 - rng.uniform(3, 5), 5),
                     (rng.uniform(-L / 3, L / 3), Wd / 2 + rng.uniform(3, 5), 5),
                     (L / 2 + rng.uniform(3, 5), -Wd / 2 - rng.uniform(1, 3), 4)]
            for u, v, n in spots:
                nettle_cluster(*local_pt(x, y, a, u, v), n + int(rng.integers(0, 4)), 1.4, masks, sp, out)
            for _ in range(3):
                bx, by = local_pt(x, y, a, rng.uniform(-L / 2 - 8, L / 2 + 6),
                                  rng.choice([-1, 1]) * (Wd / 2 + rng.uniform(3, 7)))
                if free(bx, by, masks) and sp.ok(bx, by, 1.5):
                    sp.add(bx, by); out.append(item("dry_branches_medium_01", bx, by, masks))
        else:
            for _ in range(3):
                ang = rng.uniform(0, 2 * math.pi); r = MILL_RADIUS + rng.uniform(3, 6)
                nettle_cluster(x + r * math.cos(ang), y + r * math.sin(ang), 5, 1.2, masks, sp, out)
    # stad: achter een deel van de huizen (achtergevel = tegenover de straatkant), alleen in blokbinnenterreinen
    houses = BLK["houses"]
    centers = np.array([h["center"] for h in houses])
    for h in houses:
        if rng.random() > 0.8:
            continue
        sign = -h.get("front", 1)
        a = h["yaw_deg"]; L = h["length"]
        for _ in range(8):                         # eerste vrije plek achter het huis (de erven zijn smal)
            u = sign * (L / 2 + BUILD_MARGIN + rng.uniform(0.5, 6.0))
            bx, by = local_pt(*h["center"], a, u, rng.uniform(-h["width"] / 2, h["width"] / 2))
            if free(bx, by, masks, True):
                break
        else:
            continue
        if np.sum(np.hypot(centers[:, 0] - bx, centers[:, 1] - by) < 15) < 3:     # geen straat of plein
            continue
        if not sample(masks["town"], bx, by):
            continue
        if rng.random() < 0.2:
            if free(bx, by, masks, True) and sp.ok(bx, by, 1.5):
                sp.add(bx, by); out.append(item("dry_branches_medium_01", bx, by, masks))
        else:
            nettle_cluster(bx, by, int(rng.integers(2, 6)), 1.0, masks, sp, out, town_ok=True)
    return out


# --- 6. bomen in de stad ----------------------------------------------------------------------------------------------
def build_stad_bomen(masks, max_n=10):
    clear = ndimage.distance_transform_edt(~masks["buildings"])      # vrije ruimte rond gebouwen(+2 m)
    market = [p["pos"] for p in BLK["props"] if p["model"] == "SM_Prop_Marktkraam"]
    ok = masks["town"] & (masks["wall_dist"] > WALL_MARGIN + 3) & (clear >= 3) & ~masks["blocked"]
    rr, cc = np.nonzero(ok)
    xs, ys = X0 + cc, Y1 - rr
    out, sp = [], Spacing(12.0)
    # kerkhof: binnen 22 m van de kerk (niet op de markt)
    if BLK.get("church"):
        kx, ky = BLK["church"]["rect"][:2]
        sel = np.hypot(xs - kx, ys - ky) < 32
        for i in rng.permutation(np.flatnonzero(sel)):
            x, y = float(xs[i]), float(ys[i])
            if len(out) >= max_n // 2:
                break
            if any(math.dist((x, y), m) < 14 for m in market) or not sp.ok(x, y, 10.0):
                continue
            sp.add(x, y); out.append(item(pick([("Eik_A", 1), ("Beuk_A", 1), ("Beuk_B", 1)]), x, y, masks, rng.uniform(0.8, 1.0)))
    # achtererven met veel ruimte (blokbinnenterrein)
    centers = np.array([h["center"] for h in BLK["houses"]])
    sel = clear[rr, cc] >= 5
    for i in rng.permutation(np.flatnonzero(sel)):
        if len(out) >= max_n:
            break
        x, y = float(xs[i]), float(ys[i])
        if np.sum(np.hypot(centers[:, 0] - x, centers[:, 1] - y) < 20) < 6 or not sp.ok(x, y, 25.0):
            continue
        if any(math.dist((x, y), m) < 14 for m in market) or math.dist((x, y), BLK["castle"]["center"]) < 35:
            continue
        sp.add(x, y); out.append(item(pick([("Eik_B", 1), ("Beuk_A", 1)]), x, y, masks, rng.uniform(0.75, 0.95)))
    return out


# --- voorbeeldplaatje -------------------------------------------------------------------------------------------------
COLORS = {"hagen": (255, 215, 60), "bos": (20, 90, 30), "bosrand_onder": (150, 230, 90), "solitair": (255, 60, 200),
          "keien": (200, 200, 210), "erf": (255, 120, 20), "stad_bomen": (0, 230, 255)}


def preview(cats, forest, sand, path, out_png, width=2048):
    gy, gx = np.gradient(HM)
    shade = np.clip(0.75 + (gx * -0.7 + gy * 0.7) * 1.2, 0.3, 1.2)
    t = ramp(HM, -1, 14)[..., None]
    base = (np.array([0.42, 0.55, 0.32]) * (1 - t) + np.array([0.75, 0.68, 0.45]) * t) * shade[..., None] * 0.8
    base = base * (1 - 0.5 * forest[..., None]) + np.array([0.5, 0.45, 0.35]) * 0.35 * path[..., None] * (path[..., None] > 0.3)
    base = base * (1 - 0.3 * sand[..., None]) + np.array([0.9, 0.82, 0.55]) * 0.3 * sand[..., None]
    base[WATER] = [0.18, 0.3, 0.55]
    img = Image.fromarray((np.clip(base, 0, 1) * 255).astype("u1"))
    k = width / W
    img = img.resize((width, int(round(H * k))), Image.BILINEAR)
    d = ImageDraw.Draw(img)
    P = lambda x, y: ((x - X0) * k, (Y1 - y) * k)
    d.line([P(*p) for p in BLK["ring"] + BLK["ring"][:1]], fill=(60, 40, 30), width=3)
    for hs in BLK["houses"]:
        d.polygon([P(*p) for p in rect_poly(*hs["center"], hs["length"], hs["width"], hs["yaw_deg"])], outline=(40, 30, 30))
    for x, y, a, L, Wd, _ in FARMS:
        d.polygon([P(*p) for p in rect_poly(x, y, L, Wd, a)], fill=(120, 60, 40), outline=(0, 0, 0))
    order = ["bosrand_onder", "keien", "erf", "hagen", "bos", "solitair", "stad_bomen"]
    for cat in order:
        col = COLORS[cat]
        for it in cats.get(cat, []):
            x, y = it["_rd"]; X, Y = P(x, y)
            r = 2.5 if it["m"] in TREES else 1.0
            if cat == "solitair" or cat == "stad_bomen":
                r = 4
            d.ellipse([X - r, Y - r, X + r, Y + r], fill=col)
    # legenda
    for i, cat in enumerate(order):
        d.rectangle([10, 10 + i * 22, 26, 26 + i * 22], fill=COLORS[cat], outline=(0, 0, 0))
        d.text((32, 12 + i * 22), f"{cat} ({len(cats.get(cat, []))})", fill=(255, 255, 255))
    img.save(out_png)


def main():
    mud, sand, forest, path = bodemkanalen()
    masks = build_masks(path)
    hagen, n_erfhaag = build_hagen(masks, forest)
    bos, onder, fmask = build_bos(masks, forest, sand)
    solitair = build_solitair(masks, mud, fmask, [it for it in hagen if it["m"] in TREES])
    keien = build_keien(masks, sand, forest)
    erf = build_erf(masks)
    stad = build_stad_bomen(masks)
    cats = {"hagen": hagen, "bos": bos, "bosrand_onder": onder, "solitair": solitair, "keien": keien, "erf": erf,
            "stad_bomen": stad}

    # controle: niets binnen de muur behalve erf/stad_bomen, niets in water/gebouwen
    for cat, items in cats.items():
        for it in items:
            assert not sample(masks["blocked"], *it["_rd"]), (cat, it)
            if cat not in ("erf", "stad_bomen"):
                assert not sample(masks["town"], *it["_rd"]), (cat, it)

    preview(cats, forest, sand, path, T / "scatter_preview.png")
    stats = {"total": sum(len(v) for v in cats.values()),
             "wind_true": sum(it["wind"] for v in cats.values() for it in v),
             "per_categorie": {k: len(v) for k, v in cats.items()},
             "per_mesh": dict(sorted(Counter(it["m"] for v in cats.values() for it in v).items())),
             "per_categorie_mesh": {k: dict(sorted(Counter(it["m"] for it in v).items())) for k, v in cats.items()},
             "hagen_rond_erven": n_erfhaag, "seed": SEED}
    for v in cats.values():
        for it in v:
            del it["_rd"]
    data = {"version": 1, "origin_rd": list(ORIGIN_RD[:]), "axes": "X oost, Y zuid, cm; Z = maaiveld in cm (NAP)",
            "categories": cats, "stats": stats}
    data["origin_rd"] = [int(ORIGIN_RD[0]), int(ORIGIN_RD[1])]
    (T / "scatter.json").write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print(f"Strooiing klaar: {stats['total']} stuks, {stats['wind_true']} met wind -> {T / 'scatter.json'}")
    for k, v in stats["per_categorie_mesh"].items():
        print(f"  {k:14s} {stats['per_categorie'][k]:5d}  {v}")


if __name__ == "__main__":
    main()
