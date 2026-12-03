"""Padmasker voor het karavaanland (2026-12-03, verfijnen: grijze routestenen weg, echte paden). Uit ROUTES in
karavaan_gebied1.py: zachte banen (aangestampte aarde) over het speelgebied van 500 x 500 m, 1024 x 1024 px.
Rood = pad (0..1). Pixel (i, j): gebied x = i / 1024 * 500, y = j / 1024 * 500 (j van boven = y laag).
De landschapsmaterialen (setup_karavaan_landscape_material.py) lezen het op wereldpositie.

  python Tools/Terrain/build_karavaan_paden.py
Uitvoer: Art/Terrain/Karavaan_Gebied1/T_Karavaan_Paden.png
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from karavaan_gebied1 import ROUTES, SIZE  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Art/Terrain/Karavaan_Gebied1/T_Karavaan_Paden.png"
N = 1024
BREEDTE = {"karavaanroute": 3.5, "poort": 3.0, "roverspad": 1.4}   # halve breedte in m ❓; water/trap: geen pad


def main():
    xs = (np.arange(N) + 0.5) / N * SIZE
    X, Y = np.meshgrid(xs, xs)                       # X[j, i] = x, Y[j, i] = y
    mask = np.zeros((N, N), np.float32)
    for name, pts, _ in ROUTES:
        key = name.split()[0]
        half = BREEDTE.get(key)
        if not half:
            continue
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            dx, dy = x1 - x0, y1 - y0
            L2 = dx * dx + dy * dy
            t = np.clip(((X - x0) * dx + (Y - y0) * dy) / L2, 0, 1)
            d = np.hypot(X - (x0 + t * dx), Y - (y0 + t * dy))
            # rand slingert een beetje, zachte overgang van ~1,5 m
            wobble = 0.6 * np.sin(X * 0.21 + Y * 0.13) + 0.4 * np.sin(Y * 0.37 - X * 0.09)
            m = np.clip((half + wobble - d) / 1.5 + 0.5, 0, 1)
            mask = np.maximum(mask, m)
    img = (mask * 255).astype(np.uint8)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(img, "L").save(OUT)
    print(f"{OUT} ({N}x{N}), pad {100 * (mask > 0.5).mean():.2f} % van het gebied")


if __name__ == "__main__":
    main()
