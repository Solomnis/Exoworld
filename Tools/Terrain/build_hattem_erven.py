"""
Erfregel voor Hattem 1535 (roadmap "Erfregel", 2026-11-20; ontwerp docs/research/OPEN_RUIMTES_1535.md §4).

Kale zij- en achtergevels aan vrije grond worden aangekleed en achtererven ingericht, met de modellen uit
Tools/Blender/generators/erf_1535.py (SM_Erf_*) en props_1535.py (SM_Prop_*):
  - gevel (zij of achter, niet de straatkant, niet waar al een tuin uit hattem_houses.py ligt), >= 2,2 m vrij:
      afdak (40 %, gevel >= 5 m, >= 3,5 m vrij, geen deur/raam erachter), houtstapel (50 %, niet voor een deur of een
      laag raam), regenton (30 %, op een hoek), bank naast een deur in die gevel (30 %);
  - achtererf (achterkant >= 5 m vrij, tot de straat ingekort, erf >= 24 m2): kippenren (35 %), waslijn (40 %), mesthoop achterin (40 %),
      fruitboom (50 % bij > 80 m2; geplaatst door build_hattem_scatter.py, categorie tuin), 1 op 4 'slordig' (kar/ton/kuip);
  - putwip: ~1 per 4 erven, >= 25 m van elke andere put, >= 8 m van een mesthoop.
Alles op een vaste reeks per huis (random.Random op het BAG-id), zodat een nieuwe run hetzelfde geeft.

Elk voorwerp wordt getoetst op zijn hele voetprint (raster van 0,4 m): niet in een huis (+0,3 m), niet in een tuin, niet
op straat (NWB-hartlijn binnen de muur: straten < 2,6 m, wallen < 2,0 m, stegen/voetpaden < 1,3 m), niet op de walgang (< 6 m van de muurlijn), niet bij poorten/torens, niet
in open ruimtes/kerkhof/markt, niet in het water, en het maaiveld onder de voetprint verloopt < 0,6 m.

Invoer: Art/Terrain/Hattem_1535/{blockout.json, huizen_v2.json, huizen_kit.json, heightmap, water_mask.npy},
        Art/Terrain/Hattem_raw/nwb.json
Uitvoer: Art/Terrain/Hattem_1535/erven.json (+ erven_preview.png)
Plaatsing: Tools/Unreal/setup_hattem_erven.py (leest erven.json naast de open ruimtes).

Gebruik:  python Tools/Terrain/build_hattem_erven.py
"""
import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[2]
T = REPO / "Art/Terrain/Hattem_1535"
NWB = REPO / "Art/Terrain/Hattem_raw/nwb.json"
OUT = T / "erven.json"

HOUSE_CLEAR = 0.3       # m rond andere huizen
STREET_CLEAR = 2.6      # m tot een straat-hartlijn (stegen/voetpaden 1,3 m, wallen 2,0 m)
WALGANG = 6.0           # m langs de binnenkant van de muurlijn
GATE_CLEAR = 9.0
TOWER_CLEAR = 5.5
MIN_GAP = 2.2           # m vrij voor een gevel om iets neer te zetten
SLOPE_MAX = 0.6         # m hoogteverschil onder een voetprint
PUT_SPACING = 25.0
# halve maten (langs lokaal X, Y) en afstand van het draaipunt tot de muur (rug aan -Y)
SIZE = {"Erf_Afdak": (2.0, 1.25), "Erf_Houtstapel": (1.25, 0.3), "Erf_Regenton": (0.35, 0.35), "Prop_Bank": (0.2, 0.8),
        "Erf_Kippenren": (1.6, 1.05), "Erf_Waslijn": (2.2, 0.4), "Erf_Mesthoop": (1.4, 1.0), "Erf_Putwip": (3.3, 1.0),
        "Prop_Kar": (2.0, 0.9), "Prop_Ton": (0.35, 0.35), "Prop_Kuip": (0.45, 0.45)}
WALL_OFFSET = {"Erf_Afdak": 1.27, "Erf_Houtstapel": 0.28, "Erf_Regenton": 0.45, "Prop_Bank": 0.35}

blk = json.loads((T / "blockout.json").read_text(encoding="utf-8"))
plan = json.loads((T / "huizen_v2.json").read_text(encoding="utf-8"))["panden"]
kit = json.loads((T / "huizen_kit.json").read_text(encoding="utf-8"))
meta = json.loads((T / "heightmap.json").read_text(encoding="utf-8"))
W, H = meta["width_px"], meta["height_px"]
X0, Y1 = meta["rd_top_left"]
HM = (np.fromfile(T / f"heightmap_{W}x{H}.r16", dtype="<u2").reshape(H, W).astype("f8") - 32768) / 128 * meta["zscale_cm"] / 100
WATER = np.load(T / "water_mask.npy").astype(bool)


# --- geometrie -----------------------------------------------------------------------------------
def house_angle(h):
    return h["yaw_deg"] + (180.0 if h.get("front", 1) < 0 else 0.0)


def from_local(h, u, v):
    a = math.radians(house_angle(h))
    cx, cy = h["center"]
    return (cx + u * math.cos(a) - v * math.sin(a), cy + u * math.sin(a) + v * math.cos(a))


def inside(p, poly):
    x, y = p
    c = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def dseg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 < 1e-9 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def rect(cx, cy, ang, hx, hy):
    a = math.radians(ang)
    co, si = math.cos(a), math.sin(a)
    return [(cx + u * co - v * si, cy + u * si + v * co) for u, v in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))]


def samples(cx, cy, ang, hx, hy, step=0.4):
    a = math.radians(ang)
    co, si = math.cos(a), math.sin(a)
    nu, nv = max(1, int(2 * hx / step)), max(1, int(2 * hy / step))
    for i in range(nu + 1):
        for j in range(nv + 1):
            u, v = -hx + 2 * hx * i / nu, -hy + 2 * hy * j / nv
            yield cx + u * co - v * si, cy + u * si + v * co


def hgt(x, y):
    c, r = int(round(x - X0)), int(round(Y1 - y))
    return HM[min(max(r, 0), H - 1), min(max(c, 0), W - 1)], WATER[min(max(r, 0), H - 1), min(max(c, 0), W - 1)]


# --- hindernissen --------------------------------------------------------------------------------
houses = {h["id"][-6:]: h for h in blk["houses"]}
ring = [tuple(p) for p in blk["ring"]]
ring_segs = list(zip(ring, ring[1:] + ring[:1]))


def street_segments():
    segs = []
    for f in json.loads(NWB.read_text(encoding="utf-8"))["features"]:
        g = f["geometry"]
        for line in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
            pts = [(q[0], q[1]) for q in line]
            if sum(inside(q, ring) for q in pts) >= max(1, len(pts) // 2):
                pr = f["properties"]
                name = (pr.get("sttNaam") or "").lower()
                # vrije afstand tot de hartlijn: stegen/voetpaden smal, wallen (langs de muur) middel, straten breed
                clr = 1.3 if ("steeg" in name or pr.get("bstCode") == "VP") else (2.0 if name.endswith("wal") else STREET_CLEAR)
                segs += [(a, b, clr) for a, b in zip(pts, pts[1:])]
    return segs


STREETS = street_segments()
HOUSE_RECTS = []      # (id, poly) in RD, met speling
for hid, info in plan.items():
    h = houses.get(hid)
    if h is None or info.get("drop"):
        continue
    x0, x1, y0, y1 = info["box"]
    c = HOUSE_CLEAR
    HOUSE_RECTS.append((hid, [from_local(h, u, v) for u, v in ((x0 - c, y0 - c), (x1 + c, y0 - c), (x1 + c, y1 + c), (x0 - c, y1 + c))]))
GARDENS = []
for hid, info in plan.items():
    h = houses.get(hid)
    if h is None or info.get("drop"):
        continue
    for g in info.get("gardens", []):
        a0, a1, b0, b1 = g["rect"]
        GARDENS.append([from_local(h, u, v) for u, v in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))])
AREAS = [o["poly"] for o in blk.get("open_spaces", [])] + ([blk["kerkhof"]["poly"]] if blk.get("kerkhof") else [])
if blk.get("church"):
    AREAS.append(blk["church"]["footprint"])
POINTS = [(tuple(g["pos"]), GATE_CLEAR) for g in blk["gates"]] + [(tuple(t["pos"]), TOWER_CLEAR) for t in blk["towers"]]
POINTS += [(tuple(p["pos"]), 2.5) for p in blk["props"]]                       # markt, putten, kramen
cx_, cy_ = blk["castle"]["center"]
POINTS.append(((cx_, cy_), 40.0))
taken = []            # al geplaatste voetprints (poly)


def bbox(poly):
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    return min(xs), max(xs), min(ys), max(ys)


HOUSE_BB = [(hid, poly, bbox(poly)) for hid, poly in HOUSE_RECTS]


def free(cx, cy, ang, hx, hy, own=None):
    """own = id van het eigen huis: de muur waar het tegenaan staat telt niet (het voorwerp raakt de gevel)."""
    zs = []
    for p in samples(cx, cy, ang, hx, hy):
        if not inside(p, ring):
            return False
        if min(dseg(p, a, b) for a, b in ring_segs) < WALGANG:
            return False
        for hid, poly, (xa, xb, ya, yb) in HOUSE_BB:
            if xa <= p[0] <= xb and ya <= p[1] <= yb and inside(p, poly) and hid != own:
                return False
        if any(inside(p, g) for g in GARDENS) or any(inside(p, a) for a in AREAS) or any(inside(p, t) for t in taken):
            return False
        if any(math.dist(p, q) < r for q, r in POINTS):
            return False
        if any(dseg(p, a, b) < clr for a, b, clr in STREETS if abs(a[0] - p[0]) < 80 and abs(a[1] - p[1]) < 80):
            return False
        z, wet = hgt(*p)
        if wet:
            return False
        zs.append(z)
    return max(zs) - min(zs) < SLOPE_MAX


def own_ok(cx, cy, ang, hx, hy, h, box):
    """Het voorwerp mag het eigen huis niet in steken (alleen raken): geen monsterpunt binnen de eigen rechthoek."""
    a = math.radians(house_angle(h))
    co, si = math.cos(a), math.sin(a)
    hx0, hy0 = h["center"]
    x0, x1, y0, y1 = box
    for p in samples(cx, cy, ang, hx * 0.95, hy * 0.95):
        u = (p[0] - hx0) * co + (p[1] - hy0) * si
        v = -(p[0] - hx0) * si + (p[1] - hy0) * co
        if x0 + 0.05 < u < x1 - 0.05 and y0 + 0.05 < v < y1 - 0.05:
            return False
    return True


# --- per huis ------------------------------------------------------------------------------------
SIDE_OF_GARDEN = {"x0": "b", "x1": "f", "y0": "l", "y1": "r"}


def openings(hid, box):
    """Deuren en ramen per gevel: lijst (zijde, positie langs de gevel, halve breedte, deur?, laag raam?)."""
    out = []
    x0, x1, y0, y1 = box
    for it in kit.get(f"SM_Huis_{hid}", []):
        m = it["m"]
        if not (m.startswith("SM_Kit_Deur") or m.startswith("SM_Kit_Kozijn")):
            continue
        u, v, z = it["t"]
        door = m.startswith("SM_Kit_Deur")
        low = z < 1.2                      # t = onderkant van het kozijn; houtstapel (1,6 m) niet voor een laag raam
        for side, d, pos in (("b", abs(u - x0), v), ("f", abs(u - x1), v), ("l", abs(v - y0), u), ("r", abs(v - y1), u)):
            if d < 0.6:
                out.append((side, pos, 0.6 if door else 0.85, door, low))
    return out


def wall_line(box, side):
    """(start, eind) van de gevel in lokale (u, v) en de buitennormaal (lokaal)."""
    x0, x1, y0, y1 = box
    return {"b": (((x0, y1), (x0, y0)), (-1, 0)), "f": (((x1, y0), (x1, y1)), (1, 0)),
            "l": (((x0, y0), (x1, y0)), (0, -1)), "r": (((x1, y1), (x0, y1)), (0, 1))}[side]


items, trees, erven, stats = [], [], [], {"gevels": 0, "erven": 0}


def place(name, x, y, ang, own=None, h=None, box=None, extra=None):
    hx, hy = SIZE[name]
    if not free(x, y, ang, hx, hy, own):
        return False
    if h is not None and not own_ok(x, y, ang, hx, hy, h, box):
        return False
    taken.append(rect(x, y, ang, hx + 0.15, hy + 0.15))
    it = {"m": name, "x": round(x, 3), "y": round(y, 3), "yaw": round(ang % 360.0, 2)}
    if extra:
        it.update(extra)
    items.append(it)
    return True


def dress_wall(h, hid, box, side, ops, rng, gap_of):
    (a, b), (nu, nv) = wall_line(box, side)
    L = math.dist(a, b)
    tu, tv = (b[0] - a[0]) / L, (b[1] - a[1]) / L            # langs de gevel (lokaal)
    hang = math.radians(house_angle(h))
    n_rd = (nu * math.cos(hang) - nv * math.sin(hang), nu * math.sin(hang) + nv * math.cos(hang))
    theta = math.degrees(math.atan2(n_rd[1], n_rd[0]))      # buitennormaal in RD-graden
    wall_ops = [(pos, half, door, low) for s, pos, half, door, low in ops if s == side]
    # positie langs de gevel van a naar b: pos van openingen is u (zijden l/r) of v (zijde b); omrekenen naar t
    def t_of(pos):
        return (pos - (a[0] if side in ("l", "r") else a[1])) * (tu if side in ("l", "r") else tv)
    blocked = [(t_of(p) - hf, t_of(p) + hf, door, low) for p, hf, door, low in wall_ops]
    used = []

    def span_ok(t0, t1, avoid_windows):
        if t0 < 0.3 or t1 > L - 0.3:
            return False
        for s0, s1, door, low in blocked:
            if t0 < s1 + 0.3 and t1 > s0 - 0.3 and (door or avoid_windows == "all" or (avoid_windows == "low" and low)):
                return False
        return not any(t0 < u1 + 0.4 and t1 > u0 - 0.4 for u0, u1 in used)

    def put(name, t, ang_off=-90.0):
        off = WALL_OFFSET[name]
        lu, lv = a[0] + tu * t + nu * off, a[1] + tv * t + nv * off
        x, y = from_local(h, lu, lv)
        hx = SIZE[name][0] if ang_off == -90.0 else SIZE[name][1]
        if place(name, x, y, theta + ang_off, own=hid, h=h, box=box):
            used.append((t - hx, t + hx))
            return True
        return False

    # ontwerp §4: elke vrije gevel krijgt 1-2 dingen; kandidaten in een vaste volgorde per huis, posities langs de hele
    # gevel (stappen van 0,5 m) tot er een past. Eerste versie (vaste kansen, 5 posities) gaf maar 11 van ~140 gevels.
    want = 1 if L < 6.0 or rng.random() < 0.5 else 2
    cands = []
    if L >= 5.0 and gap_of(side) >= 3.5 and rng.random() < 0.4:
        cands.append(("Erf_Afdak", 2.0, "all", -90.0))
    cands.append(("Erf_Houtstapel", 1.25, "low", -90.0))
    if rng.random() < 0.35:                                   # regenton eigen kans (anders 188 tonnen: viel overal in)
        cands.append(("Erf_Regenton", 0.35, "none", -90.0))
    doors = [(s0 + s1) / 2 for s0, s1, door, low in blocked if door]
    if doors and rng.random() < 0.5:
        cands.insert(0, ("Prop_Bank", 0.8, "none", 0.0))
    n = 0
    for name, half, avoid, ang_off in cands:
        if n >= want:
            break
        if name == "Prop_Bank":
            ts = [doors[0] + 1.6, doors[0] - 1.6]
        else:
            ts = [half + 0.35 + 0.5 * k for k in range(int((L - 2 * half - 0.7) / 0.5) + 1)]
            rng.shuffle(ts)
            if name == "Erf_Regenton":                       # op een hoek, onder de goot
                ts = [0.7, L - 0.7] if rng.random() < 0.5 else [L - 0.7, 0.7]
        for t in ts:
            if span_ok(t - half, t + half, avoid) and put(name, t, ang_off):
                n += 1
                break
    return n


def back_yard(h, hid, box, gap, rng):
    x0, x1, y0, y1 = box
    depth = min(gap / 2 if gap < 30 else 15.0, 15.0)
    if gap < 5.0:
        return None

    def clear_line(d):
        """Achterrand (u = x0 - d) en de lijn halverwege: vrij van straat, walgang, andere huizen en water."""
        for uu in (x0 - d, x0 - d / 2):
            for k in range(int(y1 - y0) + 1):
                p = from_local(h, uu, y0 + (y1 - y0) * k / max(1, int(y1 - y0)))
                if not inside(p, ring) or min(dseg(p, a, b) for a, b in ring_segs) < WALGANG:
                    return False
                if any(dseg(p, a, b) < clr + 0.5 for a, b, clr in STREETS if abs(a[0] - p[0]) < 80 and abs(a[1] - p[1]) < 80):
                    return False
                if any(xa <= p[0] <= xb and ya <= p[1] <= yb and inside(p, poly) and hid_ != hid
                       for hid_, poly, (xa, xb, ya, yb) in HOUSE_BB) or hgt(*p)[1]:
                    return False
        return True
    while depth >= 4.0 and not clear_line(depth):        # erf houdt op bij de straat (88 huizen hebben er ook een achter)
        depth -= 0.5
    area = depth * (y1 - y0)
    if depth < 4.0 or area < 24.0:              # smalle huizen (5-7 m): 40 m2 uit het ontwerp haalde bijna niemand
        return None
    hang = house_angle(h)
    erf = {"id": hid, "poly": [from_local(h, u, v) for u, v in ((x0 - depth, y0), (x0, y0), (x0, y1), (x0 - depth, y1))],
           "center": from_local(h, x0 - depth / 2, (y0 + y1) / 2), "mest": None}
    W_ = y1 - y0

    def try_put(name, u_lo, u_hi, ang_rel, n=16, extra=None):
        for _ in range(n):
            u = rng.uniform(u_lo, u_hi)
            v = rng.uniform(y0 + 1.2, y1 - 1.2) if W_ > 2.6 else (y0 + y1) / 2
            x, y = from_local(h, u, v)
            if place(name, x, y, hang + ang_rel, own=hid, h=h, box=box, extra=extra):
                return (x, y)
        return None
    far, near = x0 - depth + 1.2, x0 - 2.8
    if near <= far:
        near = far + 0.1
    n = 0
    if rng.random() < 0.35 and try_put("Erf_Kippenren", far, near, 90.0 * rng.choice((0, 1))):
        n += 1
    if rng.random() < 0.4 and try_put("Erf_Waslijn", far, near, 90.0):
        n += 1
    if rng.random() < 0.4:
        p = try_put("Erf_Mesthoop", x0 - depth + 1.0, x0 - depth + 2.0, rng.uniform(0, 180))
        if p:
            erf["mest"] = p
            n += 1
    if rng.random() < 0.25:                                    # slordig erf
        nm = rng.choice(("Prop_Kar", "Prop_Ton", "Prop_Kuip"))
        if try_put(nm, far, near, rng.uniform(0, 360)):
            n += 1
    if area > 80 and rng.random() < 0.5:
        for _ in range(6):
            u, v = rng.uniform(x0 - depth + 2.0, x0 - 3.5), rng.uniform(y0 + 1.5, y1 - 1.5) if W_ > 3 else (y0 + y1) / 2
            x, y = from_local(h, u, v)
            if free(x, y, 0.0, 1.6, 1.6, hid) and all(math.dist((x, y), (t["x"], t["y"])) > 5 for t in trees):
                taken.append(rect(x, y, 0.0, 1.2, 1.2))
                trees.append({"x": round(x, 2), "y": round(y, 2)})
                n += 1
                break
    erf["n"] = n
    return erf


def main():
    for hid in sorted(plan):
        info = plan[hid]
        h = houses.get(hid)
        if h is None or info.get("drop"):
            continue
        rng = random.Random(int(hid) * 31 + 7)
        box = info["box"]
        front = "b" if info.get("flip") else "f"
        garden_sides = {SIDE_OF_GARDEN[g["wand"]] for g in info.get("gardens", [])}
        ops = openings(hid, box)
        gaps = info.get("gaps", {})
        for s in ("l", "r", "b", "f"):
            if s == front or s in garden_sides or gaps.get(s, 0.0) < MIN_GAP:
                continue
            stats["gevels"] += dress_wall(h, hid, box, s, ops, rng, lambda k: gaps.get(k, 0.0)) > 0
        back = "b" if front == "f" else "f"
        if back not in garden_sides and front == "f":
            e = back_yard(h, hid, box, gaps.get("b", 0.0), rng)
            if e:
                erven.append(e)
    # putten: ~1 per 4 erven, >= 25 m uit elkaar (ook van de put in de open ruimte), >= 8 m van een mesthoop
    puts = [(201467.9, 498659.2)] + [tuple(p["pos"]) for p in blk["props"] if "Put" in p["model"]]
    mest = [e["mest"] for e in erven if e["mest"]]
    order = random.Random(1535).sample(erven, len(erven))
    target = max(1, len(erven) // 4)
    n_put = 0
    for e in order:
        if n_put >= target:
            break
        cx, cy = e["center"]
        if any(math.dist((cx, cy), q) < PUT_SPACING for q in puts):
            continue
        h = houses[e["id"]]
        rng = random.Random(int(e["id"]) * 17 + 3)
        for _ in range(8):
            x, y = cx + rng.uniform(-3, 3), cy + rng.uniform(-3, 3)
            ang = house_angle(h) + rng.choice((0.0, 90.0))
            if any(math.dist((x, y), m) < 8 for m in mest):
                continue
            if place("Erf_Putwip", x, y, ang):
                puts.append((x, y))
                n_put += 1
                break
    stats.update(erven=len(erven), putten=n_put, bomen=len(trees), stukken=len(items),
                 per_soort={k: sum(1 for i in items if i["m"] == k) for k in sorted({i["m"] for i in items})})
    OUT.write_text(json.dumps({"bron": "Tools/Terrain/build_hattem_erven.py", "frame": "RD (m); yaw = graden tegen de klok "
                               "in vanaf oost voor lokaal +X; rug van afdak/houtstapel aan lokaal -Y (tegen de gevel)",
                               "items": items, "trees": trees,
                               "erven": [{"id": e["id"], "poly": [[round(x, 2), round(y, 2)] for x, y in e["poly"]]}
                                         for e in erven], "stats": stats}, indent=1), encoding="utf-8")
    preview()
    print(f"erven: {stats}")


def preview(x0=201130, x1=201560, y0=498560, y1=498930, S=4):
    img = Image.new("RGB", (int((x1 - x0) * S), int((y1 - y0) * S)), (60, 70, 50))
    d = ImageDraw.Draw(img)
    P = lambda x, y: ((x - x0) * S, (y1 - y) * S)
    for a, b, clr in STREETS:
        d.line([P(*a), P(*b)], fill=(150, 130, 100), width=int(2 * clr * S))
    d.line([P(*p) for p in ring + ring[:1]], fill=(200, 0, 0), width=3)
    for _, poly in HOUSE_RECTS:
        d.polygon([P(*p) for p in poly], outline=(255, 170, 0))
    for g in GARDENS:
        d.polygon([P(*p) for p in g], outline=(0, 200, 255))
    for e in erven:
        d.polygon([P(*p) for p in e["poly"]], outline=(120, 255, 120))
    col = {"Erf_Afdak": (255, 255, 255), "Erf_Houtstapel": (170, 100, 40), "Erf_Regenton": (90, 90, 255),
           "Erf_Putwip": (0, 255, 255), "Erf_Mesthoop": (90, 60, 20), "Erf_Kippenren": (255, 230, 0),
           "Erf_Waslijn": (255, 0, 255)}
    for it in items:
        hx, hy = SIZE[it["m"]]
        d.polygon([P(*p) for p in rect(it["x"], it["y"], it["yaw"], hx, hy)], fill=col.get(it["m"], (200, 200, 200)))
    for t in trees:
        d.ellipse([P(t["x"] - 2, t["y"] + 2), P(t["x"] + 2, t["y"] - 2)], outline=(0, 255, 0), width=2)
    img.save(T / "erven_preview.png")


if __name__ == "__main__":
    main()
