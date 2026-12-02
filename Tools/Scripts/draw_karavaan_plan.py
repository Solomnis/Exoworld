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

# hoogte (m boven de dalbodem): dal in het westen, noordrug, zuidrug, plateau in het oosten, kloof erdoorheen
def height(x, y):
    h = 0.06 * max(0.0, x - 120)                                     # helling naar het oosten
    h += 60 * math.exp(-((y - 470) / 70) ** 2)                       # noordrug
    h += 35 * math.exp(-((y - 20) / 60) ** 2)                        # zuidrug
    h += 30 / (1 + math.exp(-(x - 360) / 15))                        # plateau oost
    # kloof: lijn van (320, 250) naar (500, 430), ~14 m breed op de bodem
    t = max(0.0, min(1.0, ((x - 320) * 180 + (y - 250) * 180) / (180 ** 2 * 2)))
    d = math.hypot(x - (320 + 180 * t), y - (250 + 180 * t))
    if x > 300:
        h = min(h, 2 + 0.03 * (x - 300) + max(0.0, d - 7) * 3.5)
    return h


PLACES = {
    "Karavanserai (40 x 40 m)": ("rect", (150, 150, 190, 190), (196, 160, 110)),
    "Waterhut + reservoir": ("rect", (220, 318, 236, 330), (90, 140, 190)),
    "Rotsgraf (in de kloofwand, 6 m hoog)": ("dot", (398, 352), (120, 70, 140)),
    "Roverskamp (plateau, uitkijkpost)": ("rect", (405, 160, 455, 205), (170, 60, 50)),
    "Kloof (8-20 m breed, wanden 30-60 m)": ("none", (420, 360), None),
}
ROUTES = [  # (naam, punten, kleur)
    ("karavaanroute", [(0, 175), (150, 170), (190, 172), (300, 240), (330, 262), (420, 352), (500, 432)], (110, 80, 40)),
    ("geitenpad naar de bron", [(190, 185), (215, 260), (228, 318)], (60, 110, 60)),
    ("roverspad (geul)", [(455, 190), (470, 260), (430, 330)], (170, 60, 50)),
    ("qanatschachten", [(260, 470), (250, 420), (240, 370), (228, 330)], (90, 140, 190)),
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
    routes = ["--  karavaanroute (bruin)", "--  geitenpad naar de bron (groen)", "--  qanatschachten (blauw)",
              "--  roverspad door een geul (rood)"]
    box = [P(255, 115), P(498, 2)]
    d.rectangle(box, fill=(250, 245, 235), outline=(40, 30, 20), width=2)
    for i, line in enumerate(legend + routes):
        d.text((box[0][0] + 8, box[0][1] + 6 + i * 24), line, fill=(20, 20, 20), font=f)
    d.text(P(4, 205), "westen: naar Aleppo", fill=(60, 40, 20), font=f)
    d.text(P(300, 480), "-> Shekaf (ca. 6 km, op een richel)", fill=(60, 40, 20), font=f)
    d.text(P(60, 470), "noordrug (+60 m)", fill=(70, 60, 50), font=f)
    d.text(P(60, 40), "zuidrug (+35 m)", fill=(70, 60, 50), font=f)
    d.text(P(200, 290), "akkers en tuinen (qanatwater)", fill=(60, 90, 50), font=f)
    # schaalbalk 100 m en noordpijl
    d.line([P(20, 10), P(120, 10)], fill=(0, 0, 0), width=4)
    d.text(P(50, 22), "100 m", fill=(0, 0, 0), font=f)
    d.polygon([P(30, 70), P(22, 50), P(38, 50)], fill=(0, 0, 0))
    d.text(P(25, 90), "N", fill=(0, 0, 0), font=fb)
    d.text((10, 10), "Karavaanland, gebied 1 (500 x 500 m) - VOORSTEL", fill=(0, 0, 0), font=fb)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT)
    print(f"{OUT} ({W}x{W}), hoogte {lo:.0f}..{hi:.0f} m")


if __name__ == "__main__":
    main()
