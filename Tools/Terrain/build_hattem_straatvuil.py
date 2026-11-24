"""Straatvuil 1535: mest, stro en plassen in de straten, bij de putten en bij de stallen (roadmap visuele review c2,
2026-11-24).

Plekken (RD-meters, zelfde kaart als de rest van Tools/Terrain):
  - langs de middengoot (landmask3: A = goot toegestaan, R = keien; landlat = afstand tot de hartlijn): om de ~6 m iets
    (mest, stro of een langwerpige plas in de goot), gedraaid langs de straat;
  - op de Markt: losse mest en stro tussen de kramen (niet bij de put);
  - bij elke put (waterput Markt, putwippen op de erven): een modderplek en 2-3 plassen;
  - bij elke mesthoop: mest, stro en een plas gier;
  - voor de deeldeuren van de boerderijen (lokaal -X): modder, stro, mest en een plas.
Soorten: mest (Modulate-vlakje, donkerder), modder (bestaande SM_Kit_Decal_Modder_*), stro en plas (belicht, uitgesneden;
plassen groeien met MPC_EW_Weer.Nat). Unreal: Tools/Unreal/setup_hattem_straatvuil.py.

Gebruik:  python Tools/Terrain/build_hattem_straatvuil.py
Uitvoer:  Art/Terrain/Hattem_1535/straatvuil.json (+ straatvuil_preview.png)
"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
T = ROOT / "Art/Terrain/Hattem_1535"
SIZE = 4096
LAT_RANGE_M = 4.0                 # zelfde als RANGE_M in build_hattem_groundmask3.py
GOOT_STAP_M = 3.5               # rastercel; met de buurcellen ~7 m tussen dingen in de goot
MARKT = (201383.0, 498768.0, 38.0)   # midden en straal van de Markt (RD)
WATERPUT_MARKT = (201380.5, 498772.0)   # setup_hattem_market.py
SEED = 1535

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_hattem_blockout import FARM_SIZES  # noqa: E402


def main():
    rng = np.random.default_rng(SEED)
    meta = json.loads((T / "heightmap.json").read_text(encoding="utf-8"))
    W, H = meta["width_px"], meta["height_px"]
    X0, Y1 = meta["rd_top_left"]
    sx, sy = SIZE / W, SIZE / H
    m3 = np.asarray(Image.open(T / "landmask3_4096.png").convert("RGBA")).astype(np.float32) / 255.0
    lat = np.asarray(Image.open(T / "landlat_4096.png").convert("L")).astype(np.float32) / 255.0
    lat_m = (lat - 0.5) * 2 * LAT_RANGE_M
    gy, gx = np.gradient(lat)                                   # rij = zuid, kolom = oost
    out = []

    def item(k, x, y, yaw, s1, s2):
        out.append({"k": k, "x": round(float(x), 2), "y": round(float(y), 2), "yaw": round(float(yaw) % 360, 1),
                    "sx": round(float(s1), 2), "sy": round(float(s2), 2), "cell": int(rng.integers(0, 4))})

    # 1. goot: pixels op de hartlijn van een keienstraat met goot
    cand = np.argwhere((m3[..., 3] > 0.5) & (m3[..., 0] > 0.4) & (np.abs(lat_m) < 0.35))
    rng.shuffle(cand)
    taken = set()
    cell = GOOT_STAP_M
    n_goot = 0
    for r, c in cand:
        x, y = X0 + (c + 0.5) / sx, Y1 - (r + 0.5) / sy
        if math.hypot(x - MARKT[0], y - MARKT[1]) < MARKT[2] + 2:
            continue
        key = (int(x // cell), int(y // cell))
        if any((key[0] + i, key[1] + j) in taken for i in (-1, 0, 1) for j in (-1, 0, 1)):
            continue
        if rng.random() < 0.2:                                  # niet elke cel: onregelmatig
            taken.add(key)
            continue
        taken.add(key)
        # straatrichting = loodrecht op de gradiënt van de afstand tot de hartlijn (RD: y naar boven = -rij)
        ge, gn = gx[r, c], -gy[r, c]
        yaw = math.degrees(math.atan2(gn, ge)) + 90.0
        side = (rng.random() - 0.5) * 0.4
        nx, ny = math.cos(math.radians(yaw - 90)), math.sin(math.radians(yaw - 90))
        # terug naar de hartlijn (lat_m = afstand met teken langs de gradiënt) en dan een beetje opzij
        gl = math.hypot(ge, gn) + 1e-9
        x, y = x - ge / gl * lat_m[r, c], y - gn / gl * lat_m[r, c]
        px, py = x + nx * side, y + ny * side
        u = rng.random()
        if u < 0.30:
            item("plas", px, py, yaw, rng.uniform(1.0, 1.8), rng.uniform(0.45, 0.65))
        elif u < 0.75:
            item("mest", px, py, yaw + rng.uniform(-40, 40), rng.uniform(0.9, 1.3), rng.uniform(0.9, 1.3))
        else:
            item("stro", px, py, yaw + rng.uniform(-60, 60), rng.uniform(0.9, 1.4), rng.uniform(0.8, 1.2))
        n_goot += 1

    # 2. Markt: losse mest en stro tussen de kramen, niet binnen 5 m van de put
    n_markt = 0
    while n_markt < 28:
        a, d = rng.uniform(0, 2 * math.pi), MARKT[2] * math.sqrt(rng.random())
        x, y = MARKT[0] + d * math.cos(a), MARKT[1] + d * math.sin(a)
        if math.hypot(x - WATERPUT_MARKT[0], y - WATERPUT_MARKT[1]) < 5.0:
            continue
        k = "stro" if rng.random() < 0.55 else "mest"
        s = rng.uniform(0.9, 1.4)
        item(k, x, y, rng.uniform(0, 360), s, s * rng.uniform(0.7, 1.0))
        n_markt += 1

    blk = json.loads((T / "blockout.json").read_text(encoding="utf-8"))
    props = blk["props"]

    def around(cx, cy, rmin, rmax):
        a, d = rng.uniform(0, 2 * math.pi), rng.uniform(rmin, rmax)
        return cx + d * math.cos(a), cy + d * math.sin(a)

    # 3. putten: modder + 2-3 plassen (gemorst water)
    putten = [WATERPUT_MARKT] + [tuple(p["pos"]) for p in props if p.get("model") == "SM_Erf_Putwip"]
    for cx, cy in putten:
        item("modder", *around(cx, cy, 0.6, 1.2), rng.uniform(0, 360), rng.uniform(2.0, 2.8), rng.uniform(1.6, 2.2))
        for _ in range(rng.integers(2, 4)):
            item("plas", *around(cx, cy, 0.9, 2.2), rng.uniform(0, 360), rng.uniform(0.9, 1.5), rng.uniform(0.7, 1.1))

    # 4. mesthopen: mest, stro, een plas gier
    hopen = [tuple(p["pos"]) for p in props if p.get("model") == "SM_Erf_Mesthoop"]
    for cx, cy in hopen:
        for _ in range(2):
            item("mest", *around(cx, cy, 1.6, 2.8), rng.uniform(0, 360), rng.uniform(1.0, 1.4), rng.uniform(1.0, 1.4))
        for _ in range(2):
            item("stro", *around(cx, cy, 1.6, 3.2), rng.uniform(0, 360), rng.uniform(0.7, 1.1), rng.uniform(0.6, 0.9))
        item("plas", *around(cx, cy, 1.8, 2.6), rng.uniform(0, 360), rng.uniform(0.8, 1.3), rng.uniform(0.5, 0.8))

    # 5. deeldeuren (lokaal -X van de boerderij): modder, stro, mest, plas
    n_deur = 0
    for f in blk["farms"]:
        kind = f["model"].split("_")[-1]
        if kind not in FARM_SIZES:
            continue
        L, _ = FARM_SIZES[kind]
        yaw = math.radians(f["yaw_deg"])
        ex, ey = -math.cos(yaw), -math.sin(yaw)                 # naar buiten bij de deeldeuren
        cx, cy = f["pos"][0] + ex * (L / 2 + 2.2), f["pos"][1] + ey * (L / 2 + 2.2)
        item("modder", cx, cy, f["yaw_deg"], rng.uniform(2.6, 3.4), rng.uniform(2.2, 3.0))
        for _ in range(2):
            item("stro", *around(cx, cy, 0.4, 1.8), rng.uniform(0, 360), rng.uniform(0.7, 1.1), rng.uniform(0.6, 0.9))
        item("mest", *around(cx, cy, 0.5, 1.6), rng.uniform(0, 360), rng.uniform(0.9, 1.3), rng.uniform(0.9, 1.3))
        if rng.random() < 0.7:
            item("plas", *around(cx, cy, 0.8, 2.0), rng.uniform(0, 360), rng.uniform(0.8, 1.4), rng.uniform(0.5, 0.8))
        n_deur += 1

    data = {"_uitleg": "Tools/Terrain/build_hattem_straatvuil.py: k = mest|stro|plas|modder, x/y RD (m), yaw graden tegen de "
                       "klok in vanaf oost voor lokaal +X, sx/sy maat (m), cell = atlasvariant 0-3",
            "items": out}
    (T / "straatvuil.json").write_text(json.dumps(data, indent=0), encoding="utf-8")

    # voorbeeld: binnenstad
    x0, x1, y0, y1 = 201050, 201700, 498450, 499100
    S = 1300 / (x1 - x0)
    img = Image.new("RGB", (int((x1 - x0) * S), int((y1 - y0) * S)), (235, 230, 220))
    dr = ImageDraw.Draw(img)
    for h in blk["houses"]:
        (cx, cy), L, Wd, a = h["center"], h["length"], h["width"], math.radians(h["yaw_deg"])
        pts = [(cx + u * math.cos(a) - v * math.sin(a), cy + u * math.sin(a) + v * math.cos(a))
               for u, v in ((-L / 2, -Wd / 2), (L / 2, -Wd / 2), (L / 2, Wd / 2), (-L / 2, Wd / 2))]
        dr.polygon([((x - x0) * S, (y1 - y) * S) for x, y in pts], fill=(200, 190, 175))
    col = {"mest": (90, 60, 20), "stro": (220, 180, 40), "plas": (40, 90, 200), "modder": (120, 100, 80)}
    for it in out:
        X, Y = (it["x"] - x0) * S, (y1 - it["y"]) * S
        dr.ellipse([X - 3, Y - 3, X + 3, Y + 3], fill=col[it["k"]])
    img.save(T / "straatvuil_preview.png")
    from collections import Counter
    print(f"[EW] straatvuil: {len(out)} stuks ({dict(Counter(i['k'] for i in out))}); goot {n_goot}, Markt {n_markt}, "
          f"putten {len(putten)}, mesthopen {len(hopen)}, deeldeuren {n_deur}")


if __name__ == "__main__":
    main()
