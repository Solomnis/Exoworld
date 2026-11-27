"""Controle hoogtekaart op moderne rechte werken (2026-11-27, afspraak "automatische controles" (d); feedback 50: "je hebt
van de hoogtekaart autowegen toegevoegd aan de map van 1500").

De hoogtekaart komt uit AHN4 (nu). Moderne wegen op een dijklichaam, spoordijken, rechte sloten en perceelranden zijn
smalle, lange, rechte verhogingen of verlagingen. Werkwijze:
  1. rest = hoogte - mediaan over 31 m (het glooiende land valt weg, smalle dingen blijven over);
  2. masker |rest| > DREMPEL, buiten de stadsring (+40 m) en buiten water (+15 m);
  3. samenhangende stukken; per stuk lengte/breedte via de hoofdassen; lang (> MIN_LEN) en smal (verhouding > 6) = verdacht.
Uitvoer: docs/audit/hoogtekaart_<datum>.md + .png (kaartje: rood = verhoging, blauw = verlaging, nummers = lijst).

Gebruik:  python Tools/Terrain/audit_heightmap.py
"""
import datetime
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

REPO = Path(__file__).resolve().parents[2]
T = REPO / "Art/Terrain/Hattem_1535"
DREMPEL = 0.35       # m
MIN_LEN = 60.0       # m
ORIGIN_RD = (201330.0, 498760.0)

meta = json.loads((T / "heightmap.json").read_text(encoding="utf-8"))
Wp, Hp = meta["width_px"], meta["height_px"]
raw = np.fromfile(T / f"heightmap_{Wp}x{Hp}.r16", dtype="<u2").reshape(Hp, Wp)
z = (raw.astype(np.float32) - 32768) / 128.0 * meta["zscale_cm"] / 100.0
X0, YT = meta["rd_top_left"]


def px(x, y):
    return (x - X0, YT - y)


blk = json.loads((T / "blockout.json").read_text(encoding="utf-8"))
skip = Image.new("1", (Wp, Hp), 0)
ImageDraw.Draw(skip).polygon([px(x, y) for x, y in blk["ring"]], fill=1)
skip = ndimage.binary_dilation(np.array(skip), iterations=40)
water = z < (np.percentile(z, 2) + 0.6)                       # waterbodems liggen het laagst
wfile = T / "water.json"
if wfile.exists():
    wimg = Image.new("1", (Wp, Hp), 0)
    wd = json.loads(wfile.read_text(encoding="utf-8"))
    for poly in wd.get("polygons", wd.get("water", [])):
        pts = poly.get("poly", poly) if isinstance(poly, dict) else poly
        if len(pts) >= 3:
            ImageDraw.Draw(wimg).polygon([px(x, y) for x, y in pts], fill=1)
    water |= np.array(wimg)
skip |= ndimage.binary_dilation(water, iterations=15)

rest = z - ndimage.median_filter(z, size=31)
found = []
for sign, name in ((1, "verhoging"), (-1, "verlaging")):
    m = (sign * rest > DREMPEL) & ~skip
    m = ndimage.binary_opening(m, iterations=1)
    lab, n = ndimage.label(m)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        ys, xs = np.nonzero(lab[sl] == i)
        if len(xs) < 40:
            continue
        xs = xs + sl[1].start
        ys = ys + sl[0].start
        c = np.cov(np.vstack([xs, ys]))
        ev, evec = np.linalg.eigh(c)
        major = 4.0 * np.sqrt(max(ev[1], 1e-6))        # ~ volle lengte (2 x 2 sigma)
        minor = 4.0 * np.sqrt(max(ev[0], 1e-6))
        if major < MIN_LEN or major / max(minor, 1.0) < 6.0:
            continue
        h = float(np.mean(sign * rest[ys, xs]))
        cx, cy = float(xs.mean()), float(ys.mean())
        found.append({"soort": name, "lengte": major, "breedte": minor, "hoogte": h, "px": (cx, cy),
                      "rd": (X0 + cx, YT - cy), "dir": evec[:, 1], "pix": (xs, ys)})
found.sort(key=lambda f: -f["lengte"] * f["hoogte"])

day = datetime.date.today().isoformat()
out_dir = REPO / "docs" / "audit"
out_dir.mkdir(parents=True, exist_ok=True)
img = Image.fromarray(np.clip((z - z.min()) / (z.max() - z.min()) * 255, 0, 255).astype(np.uint8)).convert("RGB")
d = ImageDraw.Draw(img)
for k, f in enumerate(found, 1):
    col = (255, 40, 40) if f["soort"] == "verhoging" else (40, 120, 255)
    xs, ys = f["pix"]
    for x, y in zip(xs[::3], ys[::3]):
        img.putpixel((int(x), int(y)), col)
    d.text((f["px"][0] + 4, f["px"][1] - 4), str(k), fill=(255, 255, 0))
img.thumbnail((1270, 1020))
img.save(out_dir / f"hoogtekaart_{day}.png")
lines = [f"# Controle hoogtekaart {day}", "",
         f"Rest na mediaan over 31 m, drempel {DREMPEL} m, lang > {MIN_LEN:.0f} m en smal (lengte/breedte > 6), buiten stad "
         f"(+40 m) en water (+15 m). **{len(found)} verdachte rechte werken** (kaartje: hoogtekaart_{day}.png).", "",
         "| # | soort | lengte (m) | breedte (m) | hoogte (m) | RD midden | Unreal x, y |", "|---|---|---|---|---|---|---|"]
for k, f in enumerate(found, 1):
    ux, uy = (f["rd"][0] - ORIGIN_RD[0]) * 100, (ORIGIN_RD[1] - f["rd"][1]) * 100
    lines.append(f"| {k} | {f['soort']} | {f['lengte']:.0f} | {f['breedte']:.1f} | {f['hoogte']:.2f} | "
                 f"{f['rd'][0]:.0f}, {f['rd'][1]:.0f} | {ux:.0f}, {uy:.0f} |")
(out_dir / f"hoogtekaart_{day}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"[EW] audit-hoogtekaart: {len(found)} verdachte rechte werken -> {out_dir / f'hoogtekaart_{day}.md'}")
