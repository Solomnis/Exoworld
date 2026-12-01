"""Eigen naadloze texturen voor de kerk van binnen (2026-12-01): plavuizen en rustig zandsteen.

Gebruik:  python Tools/Textures/gen_kerk_binnen.py
Maakt Art/Textures/Era1500/<naam>/T_<naam>_D/N/ARM.png (niet in git; dit script maakt ze opnieuw) en tile.json:
- Plavuizen_Binnen: gebakken klei van 22 cm, 10 x 10 tegels (2,2 m), per tegel een eigen tint, versleten randen, voegen.
- Steen_Binnen: licht, fijnkorrelig zandsteen (2 m) voor pijlers, bogen en ribben; met een donkerdere tint voor zerken.
Dat de kerk in 1535 plavuizen had, is een aanname (docs/research/KERK_INTERIEUR_1535.md).
Normal: DirectX (groen omlaag). ARM: rood = AO, groen = ruwheid, blauw = metaal (0). Materialen: setup_church_materials.py.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2] / "Art/Textures/Era1500"
SIZE = 2048


class Maker:
    def __init__(self, name, tile_m, seed):
        self.name, self.tile_m, self.px = name, tile_m, SIZE / tile_m
        self.rng = np.random.default_rng(seed)

    def noise(self, s):
        """Naadloze ruis (gemiddelde 0, spreiding 1); s = vervaging in meters."""
        n = ndimage.gaussian_filter(self.rng.standard_normal((SIZE, SIZE)), s * self.px, mode="wrap")
        return (n - n.mean()) / n.std()

    def save(self, color, height, rough, ao):
        gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * self.px / 2
        gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * self.px / 2
        n = np.dstack((-gx, -gy, np.ones_like(gx)))
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        out = ROOT / self.name
        out.mkdir(parents=True, exist_ok=True)
        maps = {"D": color, "N": n * 0.5 + 0.5, "ARM": np.dstack((ao, rough, np.zeros_like(ao)))}
        ok = True
        for key, arr in maps.items():
            img = (np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)
            Image.fromarray(img).save(out / f"T_{self.name}_{key}.png")
            a = img.astype(np.float32)
            # naad vergelijken met dezelfde stap binnenin: bij plavuizen met de andere voegen (zelfde plek in de tegel)
            for axis in (0, 1):
                d = np.abs(np.roll(a, -1, axis) - a).mean(axis=(1 - axis, 2))
                ok = ok and d[-1] <= np.percentile(d, 99.5) * 1.3 + 0.1
        (out / "tile.json").write_text(json.dumps({"size_m": [self.tile_m, self.tile_m]}), encoding="utf-8")
        slope = np.degrees(np.arccos(n[..., 2]))
        print(f"{self.name}: naden {'goed' if ok else 'ZICHTBAAR'}, kleur {color.mean((0, 1)).round(3)}, "
              f"spreiding {color.std():.3f}, helling gemiddeld {slope.mean():.1f}, 99% onder {np.percentile(slope, 99):.1f} graden")


def plavuizen():
    m = Maker("Plavuizen_Binnen", 2.2, 221535)
    count = 10
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    # voegen iets grillig (2 mm), maar naadloos doorlopend
    xx = xx + 0.0012 * m.px * m.noise(0.02)
    yy = yy + 0.0012 * m.px * m.noise(0.02)
    cell = SIZE / count
    u, v = xx / cell, yy / cell
    iu, iv = np.floor(u).astype(int) % count, np.floor(v).astype(int) % count
    edge = np.minimum(np.minimum(u % 1, 1 - u % 1), np.minimum(v % 1, 1 - v % 1)) * cell / m.px     # m tot de rand
    joint = np.clip((0.0035 - edge) / 0.0012, 0, 1)                      # voeg ~7 mm breed
    worn = np.clip(1 - edge / 0.018, 0, 1) * (1 - joint)                 # afgesleten randen
    tone = m.rng.normal(0, 1, (count, count))[iv, iu]
    hue = m.rng.normal(0, 1, (count, count))[iv, iu]
    tilt_u, tilt_v = (m.rng.normal(0, 1, (count, count))[iv, iu] for _ in range(2))
    base = np.array((0.455, 0.300, 0.228))                               # sRGB, dof roodbruin
    shade = 1 + 0.085 * tone + 0.03 * m.noise(0.03) + 0.02 * m.noise(0.002) + 0.06 * worn
    color = base * shade[..., None] * np.dstack((1 + 0.025 * hue, np.ones_like(hue), 1 - 0.03 * hue))
    mortar = np.array((0.44, 0.40, 0.34)) * (1 + 0.04 * m.noise(0.01))[..., None]
    color = color * (1 - joint[..., None]) + mortar * joint[..., None]
    height = (0.0003 * m.noise(0.03) + 0.00003 * m.noise(0.0015) - 0.0010 * worn ** 2 - 0.0022 * joint
              + (1 - joint) * 0.0007 * (tilt_u * (u % 1 - 0.5) + tilt_v * (v % 1 - 0.5)))
    height = ndimage.gaussian_filter(height, 0.8, mode="wrap")
    rough = 0.74 + 0.05 * m.noise(0.05) - 0.05 * (1 - worn) * (1 - joint) + 0.15 * joint
    m.save(color, height, np.clip(rough, 0.5, 1), 1 - 0.35 * joint)


def steen():
    m = Maker("Steen_Binnen", 2.0, 331535)
    wide, mid, grain = m.noise(0.18), m.noise(0.03), m.noise(0.0012)
    tone = 1 + 0.022 * wide + 0.018 * mid + 0.022 * grain
    warm = 0.010 * m.noise(0.15)
    color = np.array((0.700, 0.655, 0.560)) * tone[..., None] * np.dstack((1 + warm, np.ones_like(warm), 1 - 1.6 * warm))
    pits = np.clip(m.noise(0.003) - 2.2, 0, 1)                           # enkele kleine putjes
    height = 0.0006 * wide + 0.0004 * mid + 0.00007 * grain - 0.0006 * pits
    m.save(color, height, np.clip(0.86 + 0.02 * mid + 0.01 * grain, 0.7, 1), 1 - 0.3 * pits)


if __name__ == "__main__":
    plavuizen()
    steen()
