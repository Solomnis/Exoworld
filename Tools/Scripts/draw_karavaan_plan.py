"""Plattegrond van het eerste stuk karavaanland (roadmap 2.1, 2026-12-02). Voorstel: alle maten en plekken zijn ontwerp.

Gebruik:  python Tools/Scripts/draw_karavaan_plan.py  ->  docs/design/karavaanland/plan_gebied1.png
De plekken staan in PLACES (m, oorsprong linksonder, noord boven); docs/design/karavaanland/PLAN_GEBIED1.md gebruikt dezelfde getallen.
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/design/karavaanland/plan_gebied1.png"
SIZE, PX = 500.0, 2                                  # m, pixels per meter
W = int(SIZE * PX)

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
    # kloof: de route snijdt door de eerste terrasrand, van (150, 140) naar (250, 230)
    u = max(0.0, min(1.0, ((x - 150) * 100 + (y - 140) * 90) / (100 ** 2 + 90 ** 2)))
    d = math.hypot(x - (150 + 100 * u), y - (140 + 90 * u))
    if 0.0 < u < 1.0 and d < 40:
        floor_ = 18 + 22 * u
        h = min(h, floor_ + max(0.0, d - 6) * 2.2)
    return h


PLACES = {
    "Roverskamp (beneden, tussen duinen en rotsen)": ("rect", (55, 60, 110, 105), (170, 60, 50)),
    "Kloof met rotsgraf in de wand": ("dot", (205, 195), (120, 70, 140)),
    "Karavanserai De Drie Lantaarns (40 x 40 m)": ("rect", (255, 225, 295, 265), (196, 160, 110)),
    "Dorp: arme huizen bij de serai, hoger midden": ("rect", (300, 300, 350, 345), (175, 150, 120)),
    "Waterplaats: bron, waterhut, reservoir": ("rect", (380, 395, 396, 408), (90, 140, 190)),
    "Rijke huizen met tuinen (bovenaan)": ("rect", (410, 430, 480, 485), (205, 185, 140)),
}
ROUTES = [  # (naam, punten, kleur)
    ("karavaanroute", [(0, 60), (60, 120), (150, 140), (205, 185), (250, 230), (275, 245), (330, 320), (420, 420), (500, 470)], (110, 80, 40)),
    ("roverspad door een geul", [(110, 90), (160, 120), (190, 170)], (170, 60, 50)),
    ("watergoten en qanat", [(388, 400), (340, 340), (300, 280), (285, 262)], (90, 140, 190)),
    ("trap naar de rijke huizen", [(350, 345), (390, 400), (420, 432)], (60, 110, 60)),
]


def main():
    xs = np.linspace(0, SIZE, W)
    img = np.zeros((W, W, 3), np.uint8)
    hs = np.array([[height(x, SIZE - y) for x in xs] for y in xs])
    lo, hi = hs.min(), hs.max()
    shade = (hs - lo) / (hi - lo)
    gy, gx = np.gradient(hs, SIZE / W)
    light = np.clip(0.75 + 0.9 * (-gx * 0.7 + gy * 0.7) / (1 + np.hypot(gx, gy)), 0.35, 1.25)    # licht van linksboven
    base = np.array([214, 196, 160])
    img[:] = np.clip(base * (0.8 + 0.2 * shade[..., None]) * light[..., None], 0, 255).astype(np.uint8)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype("arial.ttf", 18)
        fb = ImageFont.truetype("arialbd.ttf", 22)
    except OSError:
        f = fb = ImageFont.load_default()

    def P(x, y):
        return (x * PX, (SIZE - y) * PX)

    # hoogtelijnen elke 10 m
    for level in range(10, int(hi) + 1, 10):
        mask = (hs >= level)
        edge = mask ^ np.roll(mask, 1, 0) | mask ^ np.roll(mask, 1, 1)
        ys, xs_ = np.nonzero(edge)
        for yy, xx in zip(ys[::2], xs_[::2]):
            d.point((xx, yy), fill=(150, 130, 100))
    for name, pts, col in ROUTES:
        d.line([P(*p) for p in pts], fill=col, width=5 if name == "karavaanroute" else 3)
    legend = []
    for num, (name, (kind, g, col)) in enumerate(PLACES.items(), 1):
        legend.append(f"{num}  {name}")
        if kind == "rect":
            d.rectangle([P(g[0], g[3]), P(g[2], g[1])], fill=col, outline=(40, 30, 20), width=3)
            if name.startswith("Karavanserai"):
                d.rectangle([P(g[0] + 10, g[3] - 10), P(g[2] - 10, g[1] + 10)], fill=(230, 210, 170), outline=(40, 30, 20))
            tx, ty = P((g[0] + g[2]) / 2 - 3, (g[1] + g[3]) / 2 + 5)
        elif kind == "dot":
            x, y = P(*g)
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=col, outline=(20, 20, 20), width=2)
            tx, ty = x - 30, y - 12
        else:
            tx, ty = P(*g)
        d.ellipse([tx - 4, ty - 2, tx + 22, ty + 24], fill=(255, 255, 255), outline=(20, 20, 20), width=2)
        d.text((tx + 4, ty), str(num), fill=(0, 0, 0), font=fb)
    routes = ["--  karavaanroute (bruin)", "--  roverspad door een geul (rood)", "--  watergoten en qanat (blauw)",
              "--  trap naar de rijke huizen (groen)", "hoger = rijker; beneden duinen en rovers"]
    box = [P(215, 140), P(498, 2)]
    d.rectangle(box, fill=(250, 245, 235), outline=(40, 30, 20), width=2)
    for i, line in enumerate(legend + routes):
        d.text((box[0][0] + 8, box[0][1] + 6 + i * 24), line, fill=(20, 20, 20), font=f)
    d.text(P(4, 40), "zuidwest: naar Aleppo", fill=(60, 40, 20), font=f)
    d.text(P(300, 497), "-> Shekaf (hoger, ca. 6 km)", fill=(60, 40, 20), font=f)
    d.text(P(20, 200), "duinen en ruwe grond", fill=(70, 60, 50), font=f)
    d.text(P(330, 260), "akkers (qanatwater)", fill=(60, 90, 50), font=f)
    # schaalbalk 100 m en noordpijl
    d.line([P(20, 10), P(120, 10)], fill=(0, 0, 0), width=4)
    d.text(P(50, 22), "100 m", fill=(0, 0, 0), font=f)
    d.polygon([P(30, 470), P(22, 450), P(38, 450)], fill=(0, 0, 0))
    d.text(P(25, 490), "N", fill=(0, 0, 0), font=fb)
    d.text((10, 10), "Karavaanland, gebied 1 (500 x 500 m) - VOORSTEL v2", fill=(0, 0, 0), font=fb)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT)
    print(f"{OUT} ({W}x{W}), hoogte {lo:.0f}..{hi:.0f} m")


if __name__ == "__main__":
    main()
