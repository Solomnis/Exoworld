"""
Watervlakken voor L_Hattem_1535: IJssel, uiterwaardplassen, oude rivierarm, stukken stadsgracht.

Invoer (uit build_hattem_heightmap.py): Art/Terrain/Hattem_1535/water_mask.npy, heightmap.json, heightmap_2541x2033.r16.
Per waterlichaam:
  1. peil kiezen: de IJssel (+ wat ermee verbonden is) op IJSSEL_PEIL; de rest op "oever min marge" (laag percentiel van
     de maaiveldhoogte in een ring net buiten het masker), voor uiterwaardplassen ook niet hoger dan de IJssel;
  2. het vlak = masker + aangrenzende grond die lager ligt dan het peil (lage oever loopt onder), daarna 2 m verbreed,
     zodat de rand van het vlak ONDER de oever ligt: de waterlijn ontstaat waar het landschap het vlak snijdt;
  3. buitencontour volgen (gaten/eilanden niet nodig: het landschap steekt er vanzelf boven uit), vereenvoudigen
     (Douglas-Peucker) en controleren: geen zelfdoorsnijding, en hoeveel van de rand boven het water uitsteekt;
  4. wegschrijven in Unreal-coördinaten (cm; X = oost, Y = zuid, oorsprong = binnenstad RD 201330, 498760),
     tegen de klok in in (X, Y) zoals GeometryScript AppendTriangulatedPolygon dat wil.

Uitvoer: Art/Terrain/Hattem_1535/water.json + water_preview.png. In de editor: Tools/Unreal/setup_hattem_water.py.
Gebruik:  python Tools/Terrain/build_hattem_water.py
"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Art/Terrain/Hattem_1535"
ORIGIN_RD = (201330.0, 498760.0)          # zelfde als Tools/Unreal/setup_hattem_map.py

# Zomerpeil van de IJssel bij Hattem rond 1535 (m NAP). Onderbouwing (zie ook water.json -> "bron"):
#  - de Zuiderzee stond toen gemiddeld rond NAP -0,1..-0,2 m (NAP = gemiddeld hoogwater van het IJ, 1684), en de
#    IJssel verhangt bij lage afvoer zo'n 1-2 cm/km tussen Kampen (rkm ~995) en Hattem (rkm ~978);
#  - de huidige laagwaterstanden: Eefde (rkm ~925) NAP +1,35..+1,44 m bij extreem laag water (RWS 2020); bij Hattem/
#    Katerveer ligt zomerwater nu rond NAP +0,3..+0,8 m (IJsselmeer -0,1..-0,3 m stroomafwaarts);
#  - de waterlijn in de AHN4-uitsnede (rand van "geen waarde" langs de rivier) ligt op NAP +0,55..+0,7 m.
#  -> +0,5 m NAP: zomer, gewone lage afvoer, net onder de laagste oeverpunten in het terrein.
IJSSEL_PEIL = 0.50
BANK_MARGIN = 0.12        # m: stilstaand water zoveel onder de lage oever (laag percentiel van de ring)
BANK_PCT = 3              # percentiel van de oeverring dat als "laagste oever" telt (minder gevoelig voor ruis)
GROW_MAX = 10             # px (= m): zover mag het water over lage oever doorlopen
EDGE_PAD = 2              # px: vlak zoveel verbreden, zodat de rand onder de oever ligt
SIMPLIFY_TOL = 0.75       # m: Douglas-Peucker
MIN_AREA = 80             # m2: kleinere stukjes overslaan

# Zaadpunten (RD) -> naam, soort; uit KEEP_WATER in build_hattem_heightmap.py
SEEDS = [((202034, 499333), "IJssel", "rivier"),
         ((201541, 499107), "Voorgang", "rivier")]
# build_hattem_heightmap.py schrijft water_seeds.json (ook de gegraven watergangen van 1535, met vast peil); die wint.
FIXED_LEVELS = {}
MOAT_BOX = (201060, 498540, 201580, 498980)        # RD xmin, ymin, xmax, ymax (zelfde als in build_hattem_heightmap.py)

# Materiaal per soort (setup_hattem_water.py maakt er een materiaalinstantie van)
LOOK = {
    # stroomsnelheid m/s, verstrooiing/absorptie per m (lineair RGB), ruwheid, golfschaal m
    "rivier": {"flow": 0.45, "scatter": [0.55, 0.50, 0.32], "absorb": [0.60, 0.32, 0.30], "rough": 0.06, "tile": 5.0},
    "plas":   {"flow": 0.0, "scatter": [0.30, 0.36, 0.20], "absorb": [0.80, 0.40, 0.45], "rough": 0.035, "tile": 3.0},
    "arm":    {"flow": 0.0, "scatter": [0.25, 0.33, 0.16], "absorb": [0.90, 0.45, 0.55], "rough": 0.035, "tile": 3.0},
    "gracht": {"flow": 0.02, "scatter": [0.32, 0.36, 0.16], "absorb": [1.00, 0.55, 0.65], "rough": 0.04, "tile": 2.5},
}


# ------------------------------------------------------------------------------------------------ hulpjes
def px_to_world(col, row, meta):
    """Pixel (kolom, rij) van de hoogtekaart -> Unreal cm (X oost, Y zuid)."""
    x_rd = meta["rd_top_left"][0] + col
    y_rd = meta["rd_top_left"][1] - row
    return (x_rd - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y_rd) * 100.0


def rd_to_px(x, y, meta):
    return int(round(x - meta["rd_top_left"][0])), int(round(meta["rd_top_left"][1] - y))


def trace_outer(region):
    """Buitencontour langs pixelranden (hoekpunten op halve pixels), als lijst (kolom, rij), gesloten zonder herhaling."""
    pad = np.pad(region, 1)
    r, c = np.nonzero(pad)
    edges = {}
    # randen met het gebied rechts (in beeldcoördinaten, rij omlaag): per pixel met de klok mee om de pixel heen
    # hoekpunt (x, y) = (kolom - 0.5, rij - 0.5) in pad-coördinaten; we werken met gehele hoeken (c, r) = linksboven
    up = ~pad[r - 1, c]; dn = ~pad[r + 1, c]; lf = ~pad[r, c - 1]; rt = ~pad[r, c + 1]
    for rr, cc, a, b, cd, ce in ((r[up], c[up], 0, 0, 1, 0),          # bovenrand: (c,r) -> (c+1,r)
                                 (r[rt], c[rt], 1, 0, 1, 1),          # rechts: (c+1,r) -> (c+1,r+1)
                                 (r[dn], c[dn], 1, 1, 0, 1),          # onder: (c+1,r+1) -> (c,r+1)
                                 (r[lf], c[lf], 0, 1, 0, 0)):         # links: (c,r+1) -> (c,r)
        for y, x in zip(rr.tolist(), cc.tolist()):
            s = (x + a, y + b)
            e = (x + cd, y + ce)
            edges.setdefault(s, []).append(e)
    # cycli volgen; bij een knijppunt (2 uitgaande randen) de scherpste bocht naar rechts nemen -> geen kruisingen
    loops = []
    while edges:
        start = next(iter(edges))
        loop = [start]
        prev = None
        cur = start
        while True:
            outs = edges[cur]
            if len(outs) == 1:
                nxt = outs.pop()
            else:
                d0 = (cur[0] - prev[0], cur[1] - prev[1]) if prev else (1, 0)
                # rechtsaf in beeldcoördinaten (y omlaag): (dx,dy) -> (-dy, dx)
                pref = [(-d0[1], d0[0]), d0, (d0[1], -d0[0])]
                nxt = None
                for p in pref:
                    cand = (cur[0] + p[0], cur[1] + p[1])
                    if cand in outs:
                        nxt = cand
                        break
                if nxt is None:
                    nxt = outs[0]
                outs.remove(nxt)
            if not outs:
                del edges[cur]
            prev, cur = cur, nxt
            if cur == start:
                break
            loop.append(cur)
        loops.append(loop)
    best = max(loops, key=lambda lp: abs(signed_area(np.array(lp, float))))
    # terug naar hoogtekaart-pixels: pad = 1, hoek (c, r) ligt op pixel (c - 1.5, r - 1.5)
    return np.array(best, float) - 1.5


def signed_area(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y))


def drop_collinear(p):
    keep = []
    n = len(p)
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) > 1e-9:
            keep.append(b)
    return np.array(keep)


def dp_open(p, tol):
    """Douglas-Peucker op een open lijn (iteratief)."""
    n = len(p)
    keep = np.zeros(n, bool)
    keep[0] = keep[-1] = True
    stack = [(0, n - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        a, b = p[i], p[j]
        seg = b - a
        L = math.hypot(*seg)
        q = p[i + 1:j] - a
        d = np.abs(q[:, 0] * seg[1] - q[:, 1] * seg[0]) / L if L > 1e-9 else np.hypot(q[:, 0], q[:, 1])
        k = int(np.argmax(d))
        if d[k] > tol:
            m = i + 1 + k
            keep[m] = True
            stack += [(i, m), (m, j)]
    return p[keep]


def dp_closed(p, tol):
    i0 = 0
    i1 = int(np.argmax(np.hypot(*(p - p[i0]).T)))
    a = dp_open(np.vstack([p[i0:i1 + 1]]), tol)
    b = dp_open(np.vstack([p[i1:], p[:1]]), tol)
    return np.vstack([a[:-1], b[:-1]])


def self_intersections(p):
    """Aantal kruisende niet-aangrenzende randen (numpy, O(n^2))."""
    n = len(p)
    a = p
    b = np.roll(p, -1, axis=0)
    count = 0
    for i in range(n):
        j = np.arange(i + 2, n)
        if i == 0:
            j = j[j != n - 1]
        if not len(j):
            continue
        p1, p2 = a[i], b[i]
        q1, q2 = a[j], b[j]

        def orient(u, v, w):
            return (v[..., 0] - u[..., 0]) * (w[..., 1] - u[..., 1]) - (v[..., 1] - u[..., 1]) * (w[..., 0] - u[..., 0])
        o1 = orient(p1, p2, q1); o2 = orient(p1, p2, q2)
        o3 = orient(q1, q2, p1[None]); o4 = orient(q1, q2, p2[None])
        count += int(np.sum((o1 * o2 < 0) & (o3 * o4 < 0)))
    return count


def edge_check(poly, z, level, w, h):
    """Bemonster de rand om de 0,5 m: aandeel waar het maaiveld onder het peil ligt (zichtbare rand), kaartrand telt niet."""
    pts = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        n = max(1, int(math.hypot(*(b - a)) / 0.5))
        t = np.arange(n) / n
        pts.append(a[None] + (b - a)[None] * t[:, None])
    pts = np.vstack(pts)
    c = np.clip(np.round(pts[:, 0]).astype(int), 0, w - 1)
    r = np.clip(np.round(pts[:, 1]).astype(int), 0, h - 1)
    inner = (pts[:, 0] > 1) & (pts[:, 0] < w - 2) & (pts[:, 1] > 1) & (pts[:, 1] < h - 2)
    low = inner & (z[r, c] < level)
    return float(low.sum()) / max(1, int(inner.sum())), pts[low]


# ------------------------------------------------------------------------------------------------ hoofdprogramma
def beek_bodies(meta):
    """Beek met aflopend peil als lint (beek.json van build_hattem_heightmap.py): punten + z per punt (cm, t.o.v. de pivot)."""
    f = OUT / "beek.json"
    if not f.exists():
        return []
    b = json.loads(f.read_text(encoding="utf-8"))
    ring = [(x, y, z) for (x, y), z in zip(b["left"], b["level"])] + [(x, y, z) for (x, y), z in zip(b["right"][::-1], b["level"][::-1])]
    world = [((x - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y) * 100.0, z * 100.0) for x, y, z in ring]
    # Unreal: Y naar het zuiden -> tegen de klok in nodig voor append_triangulated_polygon
    area = sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(world, world[1:] + world[:1]))
    if area < 0:
        world = world[::-1]
    piv = (sum(p[0] for p in world) / len(world), sum(p[1] for p in world) / len(world))
    first, last = b["left"][0], b["left"][-1]
    d = ((last[0] - first[0]) * 100.0, (first[1] - last[1]) * 100.0)
    n = max((d[0] ** 2 + d[1] ** 2) ** 0.5, 1e-6)
    look = dict(LOOK["gracht"]); look["flow"] = 0.35
    print(f"  -> Molecatense_beek (lint) {len(world)} punten, peil {b['level'][0]:+.2f} -> {b['level'][-1]:+.2f}")
    return [{"id": "Molecatense_beek", "name": "Molecatense beek", "kind": "beek", "level_m": 0.0, "level_cm": 0.0, "area_m2": int(abs(area) / 2e4),
             "level_reason": "aflopend peil per punt (beek.json)", "flow_dir": [round(d[0] / n, 4), round(d[1] / n, 4)],
             "look": look, "pivot_cm": [round(piv[0], 1), round(piv[1], 1), 0.0],
             "points_cm": [[round(x, 1), round(y, 1)] for x, y, _ in world], "z_cm": [round(z, 1) for _, _, z in world]}]


def main():
    meta = json.loads((OUT / "heightmap.json").read_text(encoding="utf-8"))
    w, h = meta["width_px"], meta["height_px"]
    raw = np.fromfile(OUT / f"heightmap_{w}x{h}.r16", dtype="<u2").reshape(h, w)
    z = (raw.astype("f8") - 32768.0) / 128.0 * meta["zscale_cm"] / 100.0
    mask = np.load(OUT / "water_mask.npy")
    assert mask.shape == (h, w), mask.shape
    if (OUT / "beek_mask.npy").exists():
        mask &= ~np.load(OUT / "beek_mask.npy")      # beek heeft een aflopend peil: apart lint (hieronder)

    labels, n = ndimage.label(mask, structure=np.ones((3, 3)))
    print(f"masker: {mask.sum()} m2 in {n} stukken")
    seeds = SEEDS
    sf = OUT / "water_seeds.json"
    if sf.exists():
        js = json.loads(sf.read_text(encoding="utf-8"))
        seeds = [((s["rd"][0], s["rd"][1]), s["name"], s["kind"]) for s in js]
        for s in js:
            if s.get("level") is not None:
                FIXED_LEVELS[s["name"]] = s["level"]

    # 1. naam + soort per maskerstuk
    info = {}
    for (x, y), name, kind in seeds:
        c, r = rd_to_px(x, y, meta)
        lab = labels[r, c]
        if lab == 0:
            print(f"  waarschuwing: zaadpunt {name} ligt niet in water")
            continue
        info.setdefault(lab, (name, kind))          # eerste naam wint (uiterwaard west valt binnen de IJssel)
    bx0, by0, bx1, by1 = MOAT_BOX
    c0, r0 = rd_to_px(bx0, by1, meta); c1, r1 = rd_to_px(bx1, by0, meta)
    for i, sl in enumerate(ndimage.find_objects(labels)):
        lab = i + 1
        if lab not in info and sl[0].start >= r0 and sl[0].stop <= r1 and sl[1].start >= c0 and sl[1].stop <= c1:
            info[lab] = ("stadsgracht", "gracht")
        info.setdefault(lab, ("klein water", "plas"))

    # 2. peil per stuk
    ring_cache = {}
    river_labs = [lab for lab, (_, k) in info.items() if k == "rivier"]
    pieces = []
    for lab in range(1, n + 1):
        name, kind = info[lab]
        comp = labels == lab
        ring = ndimage.binary_dilation(comp, iterations=5) & ~ndimage.binary_dilation(comp, iterations=1) & ~mask
        border = np.zeros_like(ring); border[[0, -1], :] = True; border[:, [0, -1]] = True
        ring &= ~ndimage.binary_dilation(border, iterations=3)
        bank = float(np.percentile(z[ring], BANK_PCT)) if ring.any() else float("nan")
        bed_med = float(np.median(z[comp]))
        if name in FIXED_LEVELS:
            level = FIXED_LEVELS[name]
            why = "vast peil (gegraven 1535, WATER_1535_VOORSTEL.md)"
        elif kind == "rivier":
            level = IJSSEL_PEIL
            why = "IJssel-zomerpeil"
        else:
            level = bank - BANK_MARGIN
            why = f"oever p{BANK_PCT} {bank:+.2f} - {BANK_MARGIN:.2f}"
            if kind == "plas" and level > IJSSEL_PEIL:
                level, why = IJSSEL_PEIL, "IJssel-zomerpeil (plas in de uiterwaard)"
        level = round(level, 2)
        ring_cache[lab] = bank
        pieces.append({"lab": lab, "name": name, "kind": kind, "level": level, "why": why, "bank": bank,
                       "bed_med": bed_med, "bed_min": float(z[comp].min()), "area_mask": int(comp.sum())})
        print(f"  {name:26s} {comp.sum():7d} m2  bodem med {bed_med:+.2f} min {z[comp].min():+.2f}  "
              f"oever p{BANK_PCT} {bank:+.2f}  -> peil {level:+.2f} ({why})")

    # 3. vlak per groep (zelfde naam + peil -> samen; zo overlappen IJssel-delen niet met hetzelfde peil)
    groups = {}
    for p in pieces:
        groups.setdefault((p["name"], p["kind"], p["level"]), []).append(p)
    bodies = []
    preview_regions = []
    for (name, kind, level), plist in groups.items():
        comp = np.isin(labels, [p["lab"] for p in plist])
        near = ndimage.distance_transform_edt(~comp) <= GROW_MAX
        low = (z < level) & near
        lab_low, _ = ndimage.label(low | comp)
        keep_ids = np.unique(lab_low[comp])
        grown = np.isin(lab_low, keep_ids[keep_ids > 0])
        region = ndimage.binary_dilation(grown, iterations=EDGE_PAD)
        # sluiten met een rand eromheen (anders vreet de erosie 2 px van de kaartrand af)
        region = ndimage.binary_closing(np.pad(region, 4, mode="edge"), iterations=2)[4:-4, 4:-4]
        region = ndimage.binary_fill_holes(region)
        wet = comp & (z < level)
        sub, m = ndimage.label(region)
        for k in range(1, m + 1):
            piece = sub == k
            area = int(piece.sum())
            if area < MIN_AREA:
                continue
            outline = trace_outer(piece)
            outline = drop_collinear(outline)
            poly = dp_closed(outline, SIMPLIFY_TOL)
            tol = SIMPLIFY_TOL
            crossings = self_intersections(poly)
            while crossings and tol > 0.2:
                tol *= 0.6
                poly = dp_closed(outline, tol)
                crossings = self_intersections(poly)
            if signed_area(poly) < 0:          # tegen de klok in in (X, Y) = (kolom, rij) -> normaal +Z in Unreal
                poly = poly[::-1]
            leak, leak_pts = edge_check(poly, z, level, w, h)
            dz = level - z[piece]
            depth_max = float(dz.max())
            wet_frac = float((wet & piece).sum()) / max(1, int((comp & piece).sum()))
            # stroomrichting: hoofdas van het vlak, stroomafwaarts = naar het noordwesten (Zwolle/Kampen)
            rr, cc = np.nonzero(piece)
            pts = np.stack([cc, rr], 1).astype(float)
            pts -= pts.mean(0)
            evals, evecs = np.linalg.eigh(np.cov(pts.T))
            axis = evecs[:, -1]
            if axis[0] + axis[1] > 0:
                axis = -axis
            look = dict(LOOK[kind])
            world = np.array([px_to_world(x, y, meta) for x, y in poly])
            pivot = (world.min(0) + world.max(0)) / 2.0
            idx = len([b for b in bodies if b["name"] == name])
            body_id = name.replace(" ", "_").replace("(", "").replace(")", "")
            body_id = f"{body_id}_{idx}" if idx or m > 1 else body_id
            bodies.append({
                "id": body_id, "name": name, "kind": kind,
                "level_m": level, "level_cm": round(level * 100.0, 1), "level_reason": plist[0]["why"],
                "area_m2": area, "mask_area_m2": int((comp & piece).sum()),
                "wet_fraction_of_mask": round(wet_frac, 3), "max_depth_m": round(depth_max, 2),
                "bank_low_m": [round(p["bank"], 2) for p in plist],
                "bed_median_m": [round(p["bed_med"], 2) for p in plist],
                "visible_edge_fraction": round(leak, 4), "self_intersections": crossings,
                "simplify_tol_m": round(tol, 3),
                "flow_dir": [round(float(axis[0]), 4), round(float(axis[1]), 4)] if look["flow"] > 0 else [0.0, 0.0],
                "look": look,
                "pivot_cm": [round(float(pivot[0]), 1), round(float(pivot[1]), 1), round(level * 100.0, 1)],
                "points_cm": [[round(float(x), 1), round(float(y), 1)] for x, y in world],
            })
            preview_regions.append((piece, poly, leak_pts, kind))
            print(f"  -> {body_id:28s} {area:7d} m2, {len(poly):4d} punten (tol {tol:.2f} m), peil {level:+.2f}, "
                  f"diepte max {depth_max:.1f} m, nat {wet_frac*100:.0f}% van het masker, zichtbare rand "
                  f"{leak*100:.1f}%, kruisingen {crossings}")

    data = {
        "source": "Tools/Terrain/build_hattem_water.py (masker + hoogtekaart uit build_hattem_heightmap.py)",
        "units": "cm, Unreal-wereld: X = oost, Y = zuid, Z = NAP; oorsprong RD (201330, 498760)",
        "winding": "tegen de klok in in (X, Y) -> normaal +Z (GeometryScript AppendTriangulatedPolygon)",
        "ijssel_peil_m": IJSSEL_PEIL,
        "bron": ["Zuiderzee ~NAP -0,1..-0,2 m voor de afsluiting; verhang Beneden-IJssel bij lage afvoer 1-2 cm/km",
                 "RWS memo kans op lage waterstanden Eefde (2020): laagste waterstand Eefde NAP +1,35 m",
                 "AHN4-waterlijn langs de IJssel bij Hattem: NAP +0,55..+0,7 m"],
        "bodies": bodies + beek_bodies(meta),
    }
    (OUT / "water.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")

    # 4. voorbeeld: reliëf, watervlakken, contouren, punten, rode stippen waar de rand zichtbaar zou zijn
    gy, gx = np.gradient(z)
    shade = np.clip((-gx * 0.7 + gy * 0.7) / np.sqrt(gx ** 2 + gy ** 2 + 1) * 0.8 + 0.6, 0, 1)
    hn = np.clip((z + 3) / 16.0, 0, 1)
    rgb = np.stack([0.45 + 0.4 * hn, 0.50 + 0.3 * hn, 0.38 + 0.2 * hn], -1) * shade[..., None]
    rgb[mask] = rgb[mask] * 0.6 + np.array([0.25, 0.15, 0.05]) * 0.4       # maskerbodem: bruin
    colors = {"rivier": (0.15, 0.35, 0.75), "plas": (0.15, 0.6, 0.7), "arm": (0.2, 0.65, 0.4), "gracht": (0.7, 0.3, 0.7)}
    for piece, _, _, kind in preview_regions:
        rgb[piece] = rgb[piece] * 0.35 + np.array(colors[kind]) * 0.65
    img = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype("u1"))
    dr = ImageDraw.Draw(img)
    for _, poly, leak_pts, kind in preview_regions:
        pts = [(float(x), float(y)) for x, y in poly]
        dr.line(pts + pts[:1], fill=(255, 255, 255), width=1)
        for x, y in pts:
            dr.point((x, y), fill=(255, 230, 0))
        for x, y in leak_pts:
            dr.ellipse((x - 2, y - 2, x + 2, y + 2), outline=(255, 0, 0))
    allmask = np.zeros_like(mask)
    for piece, _, _, _ in preview_regions:
        allmask |= piece
    rr, cc = np.nonzero(allmask)
    box = (max(0, cc.min() - 40), max(0, rr.min() - 40), min(w, cc.max() + 40), min(h, rr.max() + 40))
    img.crop(box).save(OUT / "water_preview.png")
    print(f"Klaar: {len(bodies)} watervlakken, {sum(len(b['points_cm']) for b in bodies)} punten -> "
          f"{OUT / 'water.json'} + water_preview.png (uitsnede px {box})")


if __name__ == "__main__":
    main()
