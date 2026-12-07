"""Hoogtekaart voor het blokmodel van karavaanland, gebied 1 (2026-12-02, roadmap 2.2).

Gebruik:  python Tools/Terrain/build_karavaan_heightmap.py
Uitvoer:  Art/Terrain/Karavaan_Gebied1/heightmap_<N>x<N>.r16 + heightmap.json (niet in git? r16 wel klein genoeg; zie .gitignore)

1 pixel = 1 m. Het landschap is 1017 x 1017 m: het speelgebied van 500 x 500 m in het midden, met 258 m rand die naar
bergen oploopt (height_outside), zodat je de rand van de wereld niet ziet. 1017 = 8 x 127 + 1.
Hoogte in RAW16 zoals de Hattem-kaart: waarde = 32768 + h * 128 / (zscale_cm / 100); zscale 100 cm -> bereik +-256 m.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from karavaan_gebied1 import SIZE, height, height_outside  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Art/Terrain/Karavaan_Gebied1"
N = 4065                                             # 32 x 127 + 1; 4 km met de bergen erin (2026-12-02, was 1017)
MARGIN = (N - 1 - SIZE) / 2.0                        # m rand rondom
ZSCALE_CM = 400.0                                    # bereik +-1024 m (bergen tot ~1000 m), stap 3 cm
VERWEERD = True                                      # lichtstudie v06: verweerde graten (add_ridges)


def perlin(n, wl, rng):
    """Klassieke Perlin-ruis (gradiënten op een rooster, golflengte wl px), -1..1, met numpy."""
    g = int(n / wl) + 2
    ang = rng.random((g + 1, g + 1)) * 2 * np.pi
    gx, gy = np.cos(ang), np.sin(ang)
    off = rng.random(2) * wl
    c = (np.arange(n) + off[0]) / wl
    r = (np.arange(n) + off[1]) / wl
    X, Y = np.meshgrid(c, r)
    xi, yi = X.astype(int), Y.astype(int)
    xf, yf = X - xi, Y - yi

    def dot(ix, iy, dx, dy):
        return gx[iy, ix] * dx + gy[iy, ix] * dy

    n00 = dot(xi, yi, xf, yf)
    n10 = dot(xi + 1, yi, xf - 1, yf)
    n01 = dot(xi, yi + 1, xf, yf - 1)
    n11 = dot(xi + 1, yi + 1, xf - 1, yf - 1)
    u = xf * xf * xf * (xf * (xf * 6 - 15) + 10)
    v = yf * yf * yf * (yf * (yf * 6 - 15) + 10)
    return ((n00 * (1 - u) + n10 * u) * (1 - v) + (n01 * (1 - u) + n11 * u) * v) * 1.41


def ridged(n, seed, base_m=700.0, octaves=6):
    """Geribbelde Perlin-ruis (0..1): lange scherpe graten met dalen ertussen (2026-12-03; de bergen leken ronde bulten,
    een eerste poging met opgeschaalde waardenruis gaf bobbels)."""
    rng = np.random.default_rng(seed)
    total = np.zeros((n, n), np.float32)
    weight = np.ones((n, n), np.float32)
    amp, wl, norm = 1.0, base_m, 0.0
    for _ in range(octaves):
        p = perlin(n, wl, rng).astype(np.float32)
        sig = (1.0 - np.abs(p)) ** 2 * weight
        weight = np.clip(sig * 1.6, 0.0, 1.0)
        total += sig * amp
        norm += amp
        amp *= 0.5
        wl *= 0.5
    return total / norm


def box_blur(a, r):
    """Snelle vervaging (twee keer een schuivend gemiddelde over r px, rijen en kolommen)."""
    for _ in range(2):
        for axis in (0, 1):
            c = np.cumsum(np.pad(a, [(r + 1, r) if k == axis else (0, 0) for k in range(2)], mode="edge"), axis=axis)
            hi = np.take(c, np.arange(2 * r + 1, c.shape[axis]), axis=axis)
            lo = np.take(c, np.arange(0, c.shape[axis] - 2 * r - 1), axis=axis)
            a = (hi - lo) / (2 * r + 1)
    return a


def add_ridges(h):
    """Buiten het speelgebied: (1) de randhoogte vervagen (anders liepen terrassen en kuilen als strepen recht naar buiten),
    (2) graten erbij, sterker naarmate het verder en hoger is. Het gebied zelf blijft gelijk."""
    idx = np.arange(N, dtype=np.float32)
    x = idx[None, :] - MARGIN
    y = SIZE + MARGIN - idx[:, None]
    dx = np.maximum(0.0, np.maximum(-x, x - SIZE))
    dy = np.maximum(0.0, np.maximum(-y, y - SIZE))
    out = np.sqrt(dx * dx + dy * dy)
    blurred = box_blur(h.astype(np.float32), 40)
    k = np.clip(out / 120.0, 0.0, 1.0)
    h = h * (1 - k) + blurred * k
    w = np.clip(out / 350.0, 0.0, 1.0) * np.clip(h / 450.0, 0.25, 1.0)
    # lichtstudie v06 (oordeel v05 L8): scherpe alpine graten gaven veel contrast in de verte; refs #13/#14 (Kharanaq,
    # Zagros-voorland) tonen verweerde, afgeronde heuvels. Minder fijne octaven (6 -> 4, kleinste golflengte ~90 m) en
    # de graten ~25 m afgerond. Oude vorm: VERWEERD = False.
    r = box_blur(ridged(N, 1535, octaves=5), 6) if VERWEERD else ridged(N, 1535)   # 4 oct. + 12 px gaf ronde bulten
    return np.minimum(990.0, h + 340.0 * (r - 0.3) * w)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    h = np.zeros((N, N))
    for row in range(N):
        y = SIZE + MARGIN - row                      # rij 0 = noord
        for col in range(N):
            x = col - MARGIN
            inside = 0.0 <= x <= SIZE and 0.0 <= y <= SIZE
            h[row, col] = height(x, y) if inside else height_outside(x, y)
    h = add_ridges(h)
    if h.max() > 1000 or h.min() < -1000:
        raise SystemExit(f"hoogte buiten bereik: {h.min():.1f}..{h.max():.1f} m")
    raw = np.clip(np.round(32768 + h * 128.0 / (ZSCALE_CM / 100.0)), 0, 65535).astype("<u2")
    path = OUT / f"heightmap_{N}x{N}.r16"
    path.write_bytes(raw.tobytes())
    meta = {"width_px": N, "height_px": N, "zscale_cm": ZSCALE_CM, "margin_m": MARGIN, "size_m": SIZE,
            "uitleg": "1 px = 1 m; rij 0 = noord; gebied-coördinaat (x, y) = (kolom - margin, size + margin - rij)"}
    (OUT / "heightmap.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    inner = h[int(MARGIN):int(MARGIN + SIZE) + 1, int(MARGIN):int(MARGIN + SIZE) + 1]
    print(f"{path} ({N}x{N}), gebied {inner.min():.1f}..{inner.max():.1f} m, rand tot {h.max():.1f} m")


if __name__ == "__main__":
    main()
