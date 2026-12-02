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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    h = np.zeros((N, N))
    for row in range(N):
        y = SIZE + MARGIN - row                      # rij 0 = noord
        for col in range(N):
            x = col - MARGIN
            inside = 0.0 <= x <= SIZE and 0.0 <= y <= SIZE
            h[row, col] = height(x, y) if inside else height_outside(x, y)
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
