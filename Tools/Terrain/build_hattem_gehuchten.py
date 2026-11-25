"""
Gehuchten en losse erven buiten de muur van Hattem, 1535 (roadmap "Meer huizen en gehuchten buiten het centrum", stap b+c,
2026-11-23). Plekken, aantallen en regels: docs/research/GEHUCHTEN_1535.md ("Voorgestelde plekken" en "Generatorregels").

Per plek (SITES) zoekt het script vlakke, droge grond en zet daar erven neer:
  - het huis (los hoes, Tools/Blender/generators/hattem_farm.py: A/B/C boerderij, D/E keuterij) ligt op grond die over de
    voetprint + 3 m minder dan MAX_SLOPE verloopt, >= 12 m van water, >= 4 m van een weg/pad, niet in de stad, niet op
    open ruimtes/doelen/bruggen, en het maaiveld ligt hoger dan de natte laagte rondom (regel 3);
  - de deeldeuren (lokaal -X) wijzen naar de dichtstbijzijnde weg, met +-25 graden spreiding (regel 4); een erf ligt aan
    een weg of aan een kort eigen pad (4-45 m van de weg, regel 6);
  - afstand tussen hoofdhuizen: per plek 'gap' (gehucht 35 m, lint bij een poort 15-20 m), ook tot de bestaande boerderijen;
  - nooit gedeelde muren of rijtjes: de plek met de hoogste score wint, daarna wordt de omgeving afgestreept.
Zandkamp 40 (wens van de gebruiker) staat vast op het adres (PDOK: RD 200716,9; 498926,3).

Aankleding per erf (stap c), in het assenstelsel van het huis (-X deeldeuren, +X woonkant): putwip aan de woonkant,
moestuin (bedden) voor de woonkant, houtstapel tegen een zijgevel, bij keuterijen soms een losse hooiberg, kippenren
of waslijn; elk stuk wordt getoetst (geen water, geen weg, niet in een ander huis). De vaste set van de oude boerderijen
(kar, hooivork, zakken, ton, kuip, hakblok: _farm_props in build_hattem_blockout.py) komt er ook bij.

Invoer:  Art/Terrain/Hattem_1535/{blockout.json, heightmap.json, heightmap_*.r16, water_mask.npy, landmask_4096.png}
Uitvoer: Art/Terrain/Hattem_1535/gehuchten.json (+ gehuchten_preview.png); blockout.json wordt bijgewerkt: "farms" en
         "props" met een sleutel "gehucht" worden vervangen (build_hattem_blockout.py leest gehuchten.json ook zelf).
Daarna:  build_hattem_landmask.py -> build_hattem_groundmask3.py -> build_hattem_scatter.py -> Blender-export van
         Hattem_Boerderijen.blend -> editor: import_assets.py --filter SM_Boerderij_ ; setup_hattem_blockout.py --farms-only ;
         setup_hattem_blockout.py --props-only ; setup_hattem_market.py --no-import ; setup_landscape_material.py ;
         setup_hattem_scatter.py
Gebruik: python Tools/Terrain/build_hattem_gehuchten.py [--preview-only]
"""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_hattem_blockout import FARM_SIZES, _farm_props  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
T = ROOT / "Art/Terrain/Hattem_1535"
OUT = T / "gehuchten.json"

# (naam, RD-kader x0, y0, x1, y1, huizen in volgorde van plaatsing, minimale afstand tussen hoofdhuizen, bron/zekerheid)
# Huizen: A 20x10, B 18x9, C 24x11 (boerderij), D 13x7,5 en E 10,5x6,8 (keuterij/ambachtshuis).
SITES = [
    # 1 Het Dorp: de 4 bestaande boerderijen (build_hattem_blockout.py FARMS) + keuterijen/ambachtshuizen naar de poort
    ("Het Dorp", (200730, 498735, 201075, 498880), "DEEDE", 26.0, "✅ bestaan [21][28] / ⚠️ aantal"),
    # 2 Gaedsberg (oude Hattem aan de Waai); Melatenhuis + kapel komen later (roadmap stap e)
    ("Gaedsberg", (199990, 498730, 200270, 498930), "BDE", 35.0, "✅ bestaan / ⚠️ plek"),
    # 3 Nieuwstad: verspreide huizen met tuinen buiten de Nieuwstadpoort (lint, kortere afstand)
    ("Nieuwstad", (201330, 498400, 201620, 498625), "ADEDE", 20.0, "✅ naam / ⚠️ ligging"),
    # 4 buiten de Dijkpoort bij het veer: veerhuis, smidse, schippershuis
    ("Dijkpoort-buiten", (201170, 498880, 201430, 499040), "DEE", 18.0, "⚠️"),
    # 5 Molecaten: bij de watermolen (versterkt huis komt later)
    ("Molecaten", (200250, 497730, 200470, 497910), "BE", 30.0, "✅ [11]"),
    # 7 Zwijnenberg, 8 Duister (lint aan de enkrand), 9 Steeg (kruising van zandwegen): TMK-namen [30]
    ("Zwijnenberg", (200410, 498970, 200600, 499100), "AE", 40.0, "❓ [30]"),
    ("Duister", (200320, 498170, 200470, 498410), "ADBE", 38.0, "⚠️ [30]"),
]
# 9 Steeg (2026-11-23) weggelaten: op onze kaart loopt daar geen weg (0 kandidaten) en de bron is een TMK-naam ❓
# 6 Zandkamp 40 (8051 XD): vast op het adres; deeldeuren naar het pad naar de Dorpsweg (zuid)
FIXED = [("Zandkamp", "B", (200716.9, 498926.3), None, "⚠️ plausibel, geen bron voor dit erf")]

MAX_SLOPE = {"A": 0.8, "B": 0.8, "C": 0.8, "D": 0.9, "E": 0.9}   # m verschil over de voetprint + 3 m
ROAD_MIN, ROAD_MAX = 4.0, 45.0
WATER_MIN = 12.0
FARM_GAP_EXISTING = 30.0     # tot de bestaande boerderijen / de watermolen (watermolen: straal 15 m extra)
SEED = 1535

# Aankleding per huissoort: (model, lokaal x, lokaal y, draaiing, kans); x/y als fractie-vrije meters, L/W ingevuld
def erf_extra(kind, L, W, rng):
    hw, hl = W / 2, L / 2
    out = []
    side = rng.choice([-1, 1])                                  # welke zijgevel de houtstapel krijgt
    out.append(("SM_Erf_Putwip", hl + rng.uniform(4.0, 6.0), -side * (hw + rng.uniform(2.5, 4.5)), rng.uniform(0, 360), 1.0))
    # moestuin voor de woonkant: twee of drie bedden naast elkaar, haaks op het huis
    nb = 3 if kind in "ABC" else 2
    gx = hl + rng.uniform(7.0, 9.0)
    for i in range(nb):
        out.append((rng.choice(["SM_Erf_Bed_A", "SM_Erf_Bed_B"]), gx, side * 1.0 + (i - (nb - 1) / 2) * 1.6, 0.0, 1.0))
    out.append(("SM_Erf_Houtstapel", rng.uniform(-hl / 3, hl / 3), side * (hw + 0.55), 0.0 if side > 0 else 180.0, 1.0))
    if kind in "DE":
        out.append(("SM_Boerderij_Hooiberg", -hl - rng.uniform(6.5, 8.0), -side * (hw + 3.0), rng.uniform(-10, 10),
                    0.55 if kind == "D" else 0.3))
        out.append(("SM_Erf_Mesthoop", -hl - 2.5, side * (hw - 0.5), rng.uniform(0, 360), 0.9))
        out.append(("SM_Prop_Hakblok", hl + 1.8, side * (hw + 1.5), rng.uniform(0, 360), 0.8))
        out.append(("SM_Prop_Ton", hl - 1.2, -side * (hw + 0.6), 0.0, 0.6))
    out.append(("SM_Erf_Kippenren", rng.uniform(-hl + 2, hl - 2), -side * (hw + rng.uniform(4.0, 6.0)), 0.0 if side < 0 else 180.0, 0.45))
    out.append(("SM_Erf_Waslijn", hl + rng.uniform(3.0, 5.0), side * (hw + 4.5), 90.0, 0.35))
    return [o for o in out if rng.random() < o[4]]


# straal (m) van elk erfstuk voor de toetsing (huizen, water, weg)
ITEM_R = {"SM_Boerderij_Hooiberg": 2.6, "SM_Erf_Putwip": 1.2, "SM_Erf_Bed_A": 1.0, "SM_Erf_Bed_B": 1.0,
          "SM_Erf_Houtstapel": 0.8, "SM_Erf_Mesthoop": 1.4, "SM_Erf_Kippenren": 1.6, "SM_Erf_Waslijn": 2.0}


def load():
    meta = json.loads((T / "heightmap.json").read_text(encoding="utf-8"))
    W, H = meta["width_px"], meta["height_px"]
    q = np.fromfile(T / f"heightmap_{W}x{H}.r16", dtype="<u2").reshape(H, W).astype("f8")
    hm = (q - 32768) / 128.0 * meta["zscale_cm"] / 100.0
    water = np.load(T / "water_mask.npy").astype(bool)
    path = np.asarray(Image.open(T / "landmask_4096.png").split()[3].resize((W, H), Image.BILINEAR), dtype="f8") / 255.0
    blk = json.loads((T / "blockout.json").read_text(encoding="utf-8"))
    return meta, hm, water, path, blk


def rect_poly(cx, cy, L, W, yaw, m=0.0):
    a = math.radians(yaw); c, s = math.cos(a), math.sin(a)
    L2, W2 = L / 2 + m, W / 2 + m
    return [(cx + u * c - v * s, cy + u * s + v * c) for u, v in ((-L2, -W2), (L2, -W2), (L2, W2), (-L2, W2))]


def local(cx, cy, yaw, u, v):
    a = math.radians(yaw); c, s = math.cos(a), math.sin(a)
    return cx + u * c - v * s, cy + u * s + v * c


def main():
    preview_only = "--preview-only" in sys.argv
    meta, hm, water, path, blk = load()
    H, W = hm.shape
    X0, Y1 = meta["rd_top_left"]
    P = lambda x, y: (x - X0, Y1 - y)                         # RD -> pixel (kolom, rij)

    def S(grid, x, y):
        c, r = int(round(x - X0)), int(round(Y1 - y))
        return grid[r, c] if 0 <= c < W and 0 <= r < H else None

    # --- rasters (1 m) --------------------------------------------------------------------------------------------
    roads = path > 0.3
    # eigen erfpaden (vorige run, via landmask) tellen niet als weg, anders schuiven de erven bij elke run
    if blk.get("erf_paths"):
        eimg = Image.new("L", (W, H), 0)
        for line in blk["erf_paths"]["lines"]:
            (ax, ay), (bx_, by_) = line[-2], line[-1]           # laatste 5 m (aansluiting op de weg) laten staan
            seg = math.hypot(bx_ - ax, by_ - ay) or 1.0
            t = max(0.0, 1.0 - 5.0 / seg)
            short = line[:-1] + [[ax + (bx_ - ax) * t, ay + (by_ - ay) * t]]
            ImageDraw.Draw(eimg).line([P(*q) for q in short], fill=255, width=7)
        roads &= ~(np.asarray(eimg) > 0)
    # de pad-strook rond een boerderij (gevelstrook in de landmask) is geen weg: 5 m rond de gebouwen weghalen, en
    # wat daarna als klein los stukje overblijft ook
    fimg = Image.new("L", (W, H), 0)
    for f in blk.get("farms", []):
        if "Boerderij" in f["model"] and "gehucht" not in f:     # eigen erven van een vorige run niet (stabiel)
            L, Wd = FARM_SIZES[f["model"].split("_")[-1]]
            ImageDraw.Draw(fimg).polygon([P(*q) for q in rect_poly(*f["pos"], L, Wd, f["yaw_deg"], 5.0)], fill=255)
    roads &= ~(np.asarray(fimg) > 0)
    lab, n = ndimage.label(roads)
    sizes = ndimage.sum(roads, lab, range(1, n + 1))
    roads = np.isin(lab, 1 + np.flatnonzero(sizes >= 80))     # 80: het weggetje bij de Nieuwstadpoort is 91 px
    road_d, road_idx = ndimage.distance_transform_edt(~roads, return_indices=True)
    water_d = ndimage.distance_transform_edt(~water)
    blocked = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(blocked)
    d.polygon([P(*p) for p in blk["ring"]], fill=255)          # binnen de muur
    for h in blk["houses"]:
        d.polygon([P(*p) for p in rect_poly(*h["center"], h["length"], h["width"], h["yaw_deg"], 2.0)], fill=255)
    for osp in blk.get("open_spaces", []):
        d.polygon([P(*p) for p in osp["poly"]], fill=255)
    for g in blk["gates"]:
        gx, gy = P(*g["pos"]); d.ellipse([gx - 30, gy - 30, gx + 30, gy + 30], fill=255)   # poort + bolwerk/brug
    bridges = T / "bridges.json"
    if bridges.exists():
        for b in json.loads(bridges.read_text(encoding="utf-8")).get("bridges", []):
            (bx, by), ba, bl = b["rd"], math.radians(b["yaw_rd"]), b["length"] / 2 + 8.0
            d.line([P(bx - bl * math.cos(ba), by - bl * math.sin(ba)), P(bx + bl * math.cos(ba), by + bl * math.sin(ba))],
                   fill=255, width=16)
    blocked = np.asarray(blocked) > 0
    # de ring zelf ligt op de muur; 40 m buiten de muur alleen bij de lint-plekken (dichter bij de poorten)
    town_d = ndimage.distance_transform_edt(~blocked)
    # natte laagte: maaiveld vergeleken met het 10%-kwantiel in een straal van ~60 m (regel 3: 0,5-2 m erboven)
    low = ndimage.percentile_filter(hm[::4, ::4], 10, size=31)
    low = np.kron(low, np.ones((4, 4)))[:H, :W]
    rise = hm - low

    # --- bestaande gebouwen buiten de muur ------------------------------------------------------------------------
    old_farms = [f for f in blk.get("farms", []) if "gehucht" not in f]
    placed = []                                                # (x, y, yaw, L, W)
    for f in old_farms:
        if "Boerderij" in f["model"]:
            L, Wd = FARM_SIZES[f["model"].split("_")[-1]]
            placed.append((*f["pos"], f["yaw_deg"], L, Wd))
        else:
            placed.append((*f["pos"], f["yaw_deg"], 30.0, 30.0))   # watermolen + kolk

    def footprint_ok(x, y, yaw, L, Wd, kind):
        poly = rect_poly(x, y, L, Wd, yaw, 3.0)
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        c0, c1 = int(min(xs) - X0), int(max(xs) - X0) + 1
        r0, r1 = int(Y1 - max(ys)), int(Y1 - min(ys)) + 1
        if c0 < 0 or r0 < 0 or c1 >= W or r1 >= H:
            return None
        m = Image.new("L", (c1 - c0, r1 - r0), 0)
        ImageDraw.Draw(m).polygon([(px - X0 - c0, Y1 - py - r0) for px, py in poly], fill=255)
        m = np.asarray(m) > 0
        sub = hm[r0:r1, c0:c1][m]
        if sub.max() - sub.min() > MAX_SLOPE[kind]:
            return None
        if water_d[r0:r1, c0:c1][m].min() < WATER_MIN or blocked[r0:r1, c0:c1][m].any():
            return None
        if road_d[r0:r1, c0:c1][m].min() < ROAD_MIN - 3.0:     # voetprint (+3 m) mag de weg niet raken
            return None
        return float(sub.mean())

    def gap_ok(x, y, L, Wd, gap):
        for (fx, fy, fa, fL, fW) in placed:
            need = max(gap, FARM_GAP_EXISTING if (fL, fW) != (30.0, 30.0) else 30.0)
            if math.hypot(fx - x, fy - y) < need + (L + fL) / 4:
                return False
        return True

    def facing(x, y, rng):
        c, r = int(round(x - X0)), int(round(Y1 - y))
        rr, cc = road_idx[0][r, c], road_idx[1][r, c]
        rx, ry = X0 + cc, Y1 - rr
        dx, dy = rx - x, ry - y                              # naar de weg
        return (math.degrees(math.atan2(-dy, -dx)) + rng.uniform(-25, 25)) % 360.0, float(road_d[r, c])

    rng = random.Random(SEED)
    new_farms, log = [], []
    for name, kind, pos, yaw, note in FIXED:
        L, Wd = FARM_SIZES[kind]
        x, y = pos
        if yaw is None:
            yaw, _ = facing(x, y, rng)
        ok = footprint_ok(x, y, yaw, L, Wd, kind)
        log.append(f"{name}: vast op {x:.1f}, {y:.1f}, hoek {yaw:.0f}, voetprint {'ok' if ok is not None else 'NIET vlak/vrij'}")
        new_farms.append({"model": f"SM_Boerderij_{kind}", "pos": [x, y], "yaw_deg": round(yaw, 1), "gehucht": name,
                          "note": note})
        placed.append((x, y, yaw, L, Wd))

    for name, (x0, y0, x1, y1), kinds, gap, note in SITES:
        srng = random.Random(f"{SEED}-{name}")
        cands = []
        for yy in np.arange(y0, y1, 3.0):
            for xx in np.arange(x0, x1, 3.0):
                xx2, yy2 = xx + srng.uniform(-1.4, 1.4), yy + srng.uniform(-1.4, 1.4)
                rd = S(road_d, xx2, yy2)
                if rd is None or not (ROAD_MIN + 5 <= rd <= ROAD_MAX) or S(water_d, xx2, yy2) < WATER_MIN + 5:
                    continue
                rs = S(rise, xx2, yy2)
                # score: dicht bij de weg (maar niet erop), iets boven de laagte, wat ruis tegen een rooilijn
                score = -abs(rd - 14.0) / 10.0 + min(rs, 2.0) * 0.6 - max(0.0, rs - 3.0) * 0.3 + srng.uniform(0, 1.2)
                cands.append((score, xx2, yy2))
        cands.sort(reverse=True)
        got = 0
        for kind in kinds:
            L, Wd = FARM_SIZES[kind]
            for score, x, y in cands:
                if not gap_ok(x, y, L, Wd, gap):
                    continue
                yaw, rd = facing(x, y, srng)
                if footprint_ok(x, y, yaw, L, Wd, kind) is None:
                    continue
                if S(rise, x, y) < 0.3:                         # in de natte laagte: niet
                    continue
                new_farms.append({"model": f"SM_Boerderij_{kind}", "pos": [round(x, 2), round(y, 2)],
                                  "yaw_deg": round(yaw, 1), "gehucht": name, "note": note})
                placed.append((x, y, yaw, L, Wd))
                got += 1
                break
        log.append(f"{name}: {got}/{len(kinds)} erven ({len(cands)} kandidaten)")

    # --- erfpaden: van de deeldeuren naar de dichtstbijzijnde weg (regel 6), licht gebogen --------------------------
    erf_paths = []
    for f in new_farms:
        L, Wd = FARM_SIZES[f["model"].split("_")[-1]]
        x, y = f["pos"]
        sx, sy = local(x, y, f["yaw_deg"], -L / 2 - 2.0, 0.0)
        c, r = int(round(sx - X0)), int(round(Y1 - sy))
        if road_d[r, c] < 3.0:
            continue
        ex, ey = X0 + road_idx[1][r, c], Y1 - road_idx[0][r, c]
        prng = random.Random(f"pad-{x:.0f}-{y:.0f}")
        n = max(2, int(math.hypot(ex - sx, ey - sy) / 12))
        nx, ny = -(ey - sy), ex - sx
        nl = math.hypot(nx, ny) or 1.0
        bend = prng.uniform(-0.12, 0.12) * math.hypot(ex - sx, ey - sy)
        line = []
        for i in range(n + 1):
            t = i / n
            o = bend * math.sin(math.pi * t) + (prng.uniform(-0.8, 0.8) if 0 < i < n else 0.0)
            line.append([round(sx + (ex - sx) * t + nx / nl * o, 2), round(sy + (ey - sy) * t + ny / nl * o, 2)])
        erf_paths.append(line)

    # --- aankleding -----------------------------------------------------------------------------------------------
    houses_rects = [(fx, fy, fa, fL, fW) for fx, fy, fa, fL, fW in placed if (fL, fW) != (30.0, 30.0)]

    def item_ok(x, y, r, own):
        if S(water_d, x, y) is None or S(water_d, x, y) < r + 3 or S(road_d, x, y) < r + 1.5 or S(blocked, x, y):
            return False
        for (fx, fy, fa, fL, fW) in houses_rects:
            a = math.radians(fa); u = (x - fx) * math.cos(a) + (y - fy) * math.sin(a)
            v = -(x - fx) * math.sin(a) + (y - fy) * math.cos(a)
            if abs(u) < fL / 2 + r + 0.3 and abs(v) < fW / 2 + r + 0.3 and (fx, fy) != own[:2]:
                return False
            if (fx, fy) == own[:2] and abs(u) < fL / 2 + r * 0.5 and abs(v) < fW / 2 + r * 0.5 and r > 0.9:
                return False
        return True

    props, used = [], []
    for f in new_farms + [dict(f, gehucht="Het Dorp (oud)") for f in old_farms if "Boerderij" in f["model"]]:
        kind = f["model"].split("_")[-1]
        L, Wd = FARM_SIZES[kind]
        x, y = f["pos"]; yaw = f["yaw_deg"]
        frng = random.Random(f"{SEED}-{x:.0f}-{y:.0f}")
        items = erf_extra(kind, L, Wd, frng)
        if "oud" not in f["gehucht"]:                            # de oude boerderijen hebben deze set al (blockout)
            items += [(m, u, v, a, 1.0) for m, u, v, a in _farm_props(L, Wd)
                      if not (kind in "DE" and m.startswith("SM_Prop_Kar") and frng.random() < 0.5)]
        for m, u, v, a, _p in items:
            if kind in "DE" and m.startswith("SM_Prop_Kar"):
                u, v = u + 2.0, v                                # kleinere keuterij: kar dichter bij de deel
            px_, py_ = local(x, y, yaw, u, v)
            r = ITEM_R.get(m, 0.7)
            if not item_ok(px_, py_, r, (x, y)) or any(math.hypot(px_ - qx, py_ - qy) < r + qr for qx, qy, qr in used):
                continue
            used.append((px_, py_, r))
            props.append({"model": m, "pos": [round(px_, 3), round(py_, 3)], "yaw_deg": round((yaw + a) % 360, 2),
                          "z": 0.0, "gehucht": f["gehucht"], "r": r})

    stats = {}
    for f in new_farms:
        stats[f["gehucht"]] = stats.get(f["gehucht"], 0) + 1
    data = {"bron": "Tools/Terrain/build_hattem_gehuchten.py; docs/research/GEHUCHTEN_1535.md",
            "frame": "RD (m); yaw = graden tegen de klok in vanaf oost voor lokaal +X (woonkant); deeldeuren aan -X",
            "farms": new_farms, "props": props, "erf_paths": {"w": 2.2, "lines": erf_paths},
            "stats": {"erven": len(new_farms), "per_gehucht": stats, "stukken": len(props)}}
    for line in log:
        print(line)
    print(f"{len(new_farms)} nieuwe erven, {len(props)} erfstukken")

    # --- voorbeeldplaat -------------------------------------------------------------------------------------------
    k = 1
    bx0, by0, bx1, by1 = int(X0) + 1, int(Y1 - H) + 2, 201650, 499120
    img = Image.fromarray(np.clip((hm[int(Y1 - by1):int(Y1 - by0), int(bx0 - X0):int(bx1 - X0)] - 0) / 10 * 200 + 30, 0, 255)
                          .astype(np.uint8)).convert("RGB")
    dr = ImageDraw.Draw(img)
    Q = lambda x, y: ((x - bx0) * k, (by1 - y) * k)
    sub_r = roads[int(Y1 - by1):int(Y1 - by0), int(bx0 - X0):int(bx1 - X0)]
    sub_w = water[int(Y1 - by1):int(Y1 - by0), int(bx0 - X0):int(bx1 - X0)]
    arr = np.asarray(img).copy()
    arr[sub_r] = (200, 180, 120)
    arr[sub_w] = (60, 90, 160)
    img = Image.fromarray(arr); dr = ImageDraw.Draw(img)
    for name, (x0, y0, x1, y1), *_ in SITES:
        dr.rectangle([Q(x0, y1), Q(x1, y0)], outline=(90, 90, 90))
        dr.text(Q(x0 + 2, y1 - 2), name, fill=(0, 0, 0))
    for f in old_farms:
        if "Boerderij" in f["model"]:
            L, Wd = FARM_SIZES[f["model"].split("_")[-1]]
            dr.polygon([Q(*p) for p in rect_poly(*f["pos"], L, Wd, f["yaw_deg"])], fill=(120, 120, 120), outline=(0, 0, 0))
    for f in new_farms:
        L, Wd = FARM_SIZES[f["model"].split("_")[-1]]
        dr.polygon([Q(*p) for p in rect_poly(*f["pos"], L, Wd, f["yaw_deg"])], fill=(170, 60, 40), outline=(0, 0, 0))
        dx, dy = local(*f["pos"], f["yaw_deg"], -L / 2 - 4, 0)
        dr.line([Q(*f["pos"]), Q(dx, dy)], fill=(255, 255, 0), width=1)         # deeldeuren
    for line in erf_paths:
        dr.line([Q(*q) for q in line], fill=(230, 210, 150), width=2)
    for p in props:
        qx, qy = Q(*p["pos"]); r = max(1, p["r"])
        dr.ellipse([qx - r, qy - r, qx + r, qy + r], outline=(20, 120, 20))
    img.save(T / "gehuchten_preview.png")
    if preview_only:
        return

    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    blk["farms"] = [f for f in blk.get("farms", []) if "gehucht" not in f] + new_farms
    blk["props"] = [p for p in blk.get("props", []) if "gehucht" not in p] + props
    blk["erf_paths"] = {"w": 2.2, "lines": erf_paths}
    (T / "blockout.json").write_text(json.dumps(blk, indent=1), encoding="utf-8")
    print(f"-> {OUT.name}, blockout.json bijgewerkt ({len(blk['farms'])} gebouwen buiten de stad, {len(blk['props'])} rekwisieten)")


if __name__ == "__main__":
    main()
