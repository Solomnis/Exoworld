"""Haarkorrel voor de paardenvacht (v13, 2026-12-05; oordeel v12: "korrel zonder haarrichting", P1/P2).

Tegelende textuur met korte haartjes die allemaal langs V lopen (+/- 8 graden). M_EW_Paard (Tools/Unreal/import_paard.py,
vacht_v13) legt hem driedubbel geprojecteerd (zij/boven/voor) over het lijf in rustpositie, met per projectie een vaste
haarrichting (naar achteren en omlaag, op de benen omlaag, op het hoofd naar de neus). Daardoor volgt de korrel de
haarrichting in plaats van de UV-indeling.

Kanalen (lineair, geen sRGB):
  R = helling dwars op de haren (dh/du, 0,5 = vlak)  -> normaalverstoring dwars op de haarrichting
  G = hoogte van de haren (0..1)                       -> kleur/ruwheid per haartje
  B = grove ruis (tegelend)                            -> stof ongelijk verdelen

  python Tools/Textures/paard_korrel.py   -> Art/Textures/Era1500/Animals/Paard/T_Paard_Haarkorrel.png
"""
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[2] / "Art/Textures/Era1500/Animals/Paard/T_Paard_Haarkorrel.png"
N = 512                     # 1 tegel = 'KorrelSchaal' cm in het materiaal (standaard 12 cm -> ~0,25 mm per pixel)


def haartjes(rng, n=14000):
    h = np.zeros((N, N), np.float32)
    for _ in range(n):
        L = rng.uniform(22, 60)                         # lengte in px (~0,6-1,5 cm)
        w = rng.uniform(0.7, 1.4)                       # halve breedte in px
        a = np.deg2rad(rng.normal(0, 5))                # afwijking van V
        amp = rng.uniform(0.4, 1.0)
        cx, cy = rng.uniform(0, N), rng.uniform(0, N)
        r = int(L / 2 + 3)
        ys, xs = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
        dx, dy = xs + (cx % 1), ys + (cy % 1)
        along = dx * np.sin(a) + dy * np.cos(a)
        across = dx * np.cos(a) - dy * np.sin(a)
        t = along / (L / 2)
        prof = np.exp(-(across / w) ** 2) * np.clip(1 - t * t, 0, 1) ** 0.5 * (0.55 + 0.45 * (t + 1) / 2)   # punt dunner
        val = amp * prof
        iy = (np.arange(-r, r + 1) + int(cy)) % N
        ix = (np.arange(-r, r + 1) + int(cx)) % N
        sub = h[np.ix_(iy, ix)]
        h[np.ix_(iy, ix)] = np.maximum(sub, val)        # haren liggen over elkaar: maximum, niet optellen
    return h


def ruis(rng, cellen=(4, 8, 16)):
    out = np.zeros((N, N), np.float32)
    for i, c in enumerate(cellen):
        g = np.tile(rng.random((c, c)).astype(np.float32), (3, 3))          # 3x3 tegels schalen, midden = tegelend
        img = Image.fromarray(g, "F").resize((3 * N, 3 * N), Image.BICUBIC)
        a = np.asarray(img, np.float32)[N:2 * N, N:2 * N]
        out += a / (2 ** i)
    out -= out.min()
    return out / out.max()


def main():
    rng = np.random.default_rng(13)
    h = haartjes(rng)
    h = h / h.max()
    dh = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5   # dwars op de haren (u)
    r = np.clip(0.5 + dh * 1.6, 0, 1)
    b = ruis(rng)
    img = np.stack([r, h, b], -1)
    Image.fromarray((img * 255 + 0.5).astype(np.uint8), "RGB").save(OUT)
    print(f"[EW] haarkorrel: {OUT} (gem. hoogte {h.mean():.2f}, bedekking {(h > 0.2).mean():.0%})")


if __name__ == "__main__":
    main()
