"""Schone kalk voor binnenmuren (kerk, 2026-12-01): eigen, naadloze texturen zonder kale plekken of vochtstrepen.

Gebruik:  python Tools/Textures/gen_kalk_binnen.py [--size 2048]
Maakt Art/Textures/Era1500/Kalk_Binnen/T_Kalk_Binnen_D/N/ARM.png (niet in git; dit script maakt ze opnieuw) en
tile.json. Tools/Unreal/setup_church_materials.py importeert ze voor MI_Kalk_Binnen.
Reden: de gewone Kalk (gen_trim_1535.py) is een scan van beschadigde pleister; goed voor vakwerk buiten, te kapot binnen.
Opbouw: gebroken wit, heel zachte kleurverschillen, kwaststreken van het witten in twee richtingen en fijne korrel.
Normal: DirectX (groen omlaag), net als de andere texturen. ARM: rood = AO, groen = ruwheid, blauw = metaal (0).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(__file__).resolve().parents[2] / "Art/Textures/Era1500/Kalk_Binnen"
TILE_M = 3.0
COLOR = np.array((0.885, 0.868, 0.815))            # sRGB, warm gebroken wit


def main():
    size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 2048
    px = size / TILE_M                              # pixels per meter
    rng = np.random.default_rng(15350)

    def noise(sy, sx=None):
        """Naadloze ruis (gemiddelde 0, spreiding 1); sy en sx = vervaging in meters."""
        n = ndimage.gaussian_filter(rng.standard_normal((size, size)), (sy * px, (sx or sy) * px), mode="wrap")
        return (n - n.mean()) / n.std()

    blend = 0.5 + 0.5 * np.tanh(noise(0.16) * 1.6)  # waar de ene of de andere streekrichting overheerst
    strokes = blend * (noise(0.006, 0.05) + 0.4 * noise(0.0025, 0.04)) + (1 - blend) * (
        noise(0.05, 0.006) + 0.4 * noise(0.04, 0.0025))
    # streken grillig maken: zonder dit zagen de rechte, kruisende lijnen eruit als linnen
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    bend = 0.030 * px
    strokes = ndimage.map_coordinates(strokes, (yy + bend * noise(0.09), xx + bend * noise(0.09)), order=1, mode="grid-wrap")
    strokes = (strokes - strokes.mean()) / strokes.std()
    grain = noise(0.0012)
    bumps = noise(0.035)
    wide = noise(0.20)
    # hoogte in meters: ruime golving, bobbels, kwaststreken en korrel
    height = 0.0012 * wide + 0.00035 * bumps + 0.00010 * strokes + 0.00003 * grain
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * px / 2
    gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * px / 2
    n = np.dstack((-gx, -gy, np.ones_like(gx)))      # rij omlaag = groen omlaag (DirectX)
    n /= np.linalg.norm(n, axis=2, keepdims=True)

    tone = 1.0 + 0.009 * noise(0.28) + 0.0045 * strokes + 0.004 * grain + 0.004 * bumps
    warm = 0.003 * noise(0.22)                       # iets warmer of koeler
    color = COLOR * tone[..., None] * np.dstack((1 + warm, np.ones_like(warm), 1 - 1.5 * warm))
    low = ndimage.gaussian_filter(height, 0.02 * px, mode="wrap") - height
    ao = np.clip(1.0 - 60.0 * np.clip(low, 0, None), 0.85, 1.0)
    rough = np.clip(0.90 + 0.015 * strokes + 0.01 * noise(0.1), 0.8, 1.0)
    maps = {"D": np.clip(color, 0, 1), "N": n * 0.5 + 0.5, "ARM": np.dstack((ao, rough, np.zeros_like(ao)))}

    OUT.mkdir(parents=True, exist_ok=True)
    for key, arr in maps.items():
        img = (arr * 255 + 0.5).astype(np.uint8)
        Image.fromarray(img).save(OUT / f"T_Kalk_Binnen_{key}.png")
        # naad: het verschil over de rand mag niet groter zijn dan tussen gewone buren binnenin
        a = img.astype(np.float32)
        for name, edge, inner in (("links-rechts", np.abs(a[:, 0] - a[:, -1]).mean(), np.abs(np.diff(a, axis=1)).mean()),
                                  ("boven-onder", np.abs(a[0] - a[-1]).mean(), np.abs(np.diff(a, axis=0)).mean())):
            print(f"{key} naad {name}: {edge:.2f} tegen {inner:.2f} binnenin -> {'goed' if edge < inner * 1.3 + 0.1 else 'ZICHTBAAR'}")
    d = maps["D"]
    print(f"kleur gemiddeld {d.mean((0, 1)).round(3)}, spreiding {d.std():.4f}, min {d.min():.2f}, max {d.max():.2f}")
    print(f"helling normal: gemiddeld {np.degrees(np.arccos(n[..., 2])).mean():.1f} graden, "
          f"99% onder {np.percentile(np.degrees(np.arccos(n[..., 2])), 99):.1f}")
    (OUT / "tile.json").write_text(json.dumps({"size_m": [TILE_M, TILE_M]}), encoding="utf-8")


if __name__ == "__main__":
    main()
