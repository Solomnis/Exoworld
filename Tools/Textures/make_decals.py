"""Maakt de decal-texturen voor de huizen (roadmap fase 2, huizen v3 stap 4a: decals v1).

Regenstrepen onder vensterdorpels: water loopt van de dorpel af en neemt vuil, kalk en algen mee. Vier varianten naast
elkaar in één atlas (elke cel 512 x 1024 px; op de gevel ~1 m breed x tot 1,6 m lang, het bouwset-vlakje rekt mee):
  - bovenaan een vuilrand direct onder de dorpel (5-15 cm), over de hele breedte, onregelmatig;
  - druiplijnen (12-26 per cel) vanaf willekeurige punten onder de dorpel, verschillend lang, iets slingerend, smaller en
    zwakker naar beneden; een deel groenig (algen);
  - een zachte waas die naar beneden uitdooft, met ruis onderbroken; randen links/rechts zacht.
RGB = kleur van de streep (donker grijsbruin .. groengrijs), A = dekking (max ~0,75). sRGB, PNG.

Gebruik:  python Tools/Textures/make_decals.py
Uitvoer:  Art/Textures/Shared/Bouw/decals/regen_atlas.png  (Unreal: Tools/Unreal/setup_decals.py -> T_Decal_Regen)
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Art/Textures/Shared/Bouw/decals"
CW, CH, CELLS = 512, 1024, 4


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def cell(seed):
    rng = np.random.default_rng(seed)

    def noise(sigma, shape=(CH, CW)):
        n = ndimage.gaussian_filter(rng.standard_normal(shape), sigma, mode="reflect")
        return n / (np.abs(n).max() + 1e-6)

    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    v = yy / CH                                   # 0 = onder de dorpel, 1 = onderkant
    u = xx / CW
    edge = smoothstep(0.0, 0.08, u) * smoothstep(1.0, 0.92, u)       # zachte zijkanten

    # vuilrand onder de dorpel
    band_h = 0.05 + 0.05 * (0.5 + 0.5 * noise(30, (1, CW)))         # per kolom 5-10 % van de cel
    band = smoothstep(band_h * 1.6, band_h * 0.4, v) * (0.7 + 0.25 * noise(6))

    # waas: dooft naar beneden uit, per kolom anders lang
    reach = 0.5 + 0.45 * (0.5 + 0.5 * noise(45, (1, CW)))
    wash = (1.0 - smoothstep(0.0, 1.0, v / reach)) ** 1.2 * (0.45 + 0.12 * noise(12)) * (0.6 + 0.4 * (0.5 + 0.5 * noise(70)))

    # brede banen: water loopt vooral bij de uiteinden van de dorpel en op een paar plekken ertussen af
    runs = np.zeros((CH, CW), np.float32)
    xs = [rng.uniform(0.08, 0.16), rng.uniform(0.84, 0.92)] + list(rng.uniform(0.2, 0.8, rng.integers(1, 4)))
    for x0 in xs:
        wid = rng.uniform(14, 48) * (1.0 + 0.5 * v)                 # wordt naar beneden iets breder (uitlopend)
        ln = rng.uniform(0.6, 1.0)
        xc = x0 * CW + 8 * noise(60, (CH, 1)) * rng.uniform(0.5, 2.0)
        prof = np.exp(-((xx - xc) / wid) ** 2) * (0.75 + 0.25 * noise(4))
        runs = np.maximum(runs, prof * (1.0 - smoothstep(0.0, 1.0, v / ln)) ** 0.8 * rng.uniform(0.55, 0.85))

    # druiplijnen
    drip = np.zeros((CH, CW), np.float32)
    green = np.zeros((CH, CW), np.float32)
    for _ in range(rng.integers(12, 27)):
        x0 = rng.uniform(0.06, 0.94) * CW
        ln = rng.uniform(0.15, 0.95) ** 1.3                           # meer korte dan lange
        w0 = rng.uniform(2.5, 9.0)
        amp, per, ph = rng.uniform(1.0, 6.0), rng.uniform(80, 260), rng.uniform(0, 6.28)
        strength = rng.uniform(0.5, 0.9)
        xc = x0 + amp * np.sin(yy / per + ph) + 0.6 * amp * np.sin(yy / (per * 0.37) + 2 * ph)
        w = w0 * (1.0 - 0.6 * np.clip(v / ln, 0, 1)) + 0.5
        line = np.clip(1.0 - np.abs(xx - xc) / w, 0.0, 1.0) ** 0.8
        fall = (1.0 - smoothstep(0.0, 1.0, v / ln)) ** 0.7
        blob = smoothstep(ln * 0.97, ln * 0.85, v) + smoothstep(ln * 0.9, ln, v) * smoothstep(ln * 1.05, ln, v) * 0.6
        d = line * fall * strength * np.clip(blob, 0, 1)
        drip = np.maximum(drip, d)
        if rng.random() < 0.35:
            green = np.maximum(green, d)

    breakup = np.clip(0.75 + 0.35 * noise(3) + 0.2 * noise(20), 0.0, 1.0)
    a = np.clip(np.maximum(np.maximum(np.maximum(band, wash), runs), drip) * breakup * edge, 0.0, 1.0) ** 0.75
    # v1 was te zwak: onder de bovenste 4 cm gemiddeld < 0,16 dekking -> in het spel onzichtbaar (2026-11-19)
    a = np.clip(a, 0.0, 0.9)

    dirt = np.array([0.11, 0.095, 0.075])            # grijsbruin vuil
    algae = np.array([0.09, 0.11, 0.06])           # groengrijs
    lime = np.array([0.42, 0.40, 0.36])            # uitgeloogde kalk: lichtere randjes van de lijnen
    g = np.clip(green * 1.4, 0, 1)[..., None]
    rgb = dirt * (1 - g) + algae * g
    rim = np.clip(drip * (1 - drip) * 2.2 * (0.5 + 0.5 * noise(8)), 0, 1)[..., None] * 0.25
    rgb = rgb * (1 - rim) + lime * rim
    rgb = rgb * (0.85 + 0.3 * (0.5 + 0.5 * noise(10)))[..., None]
    return np.dstack([np.clip(rgb, 0, 1), a])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    atlas = np.concatenate([cell(1535 + 17 * i) for i in range(CELLS)], axis=1)
    lin = atlas[..., :3]
    srgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - 0.055)
    img = np.dstack([srgb, atlas[..., 3]])
    Image.fromarray((img * 255 + 0.5).astype(np.uint8), "RGBA").save(OUT / "regen_atlas.png")
    print(f"[EW] decals -> {OUT / 'regen_atlas.png'} ({CW * CELLS}x{CH}, {CELLS} varianten)")


if __name__ == "__main__":
    main()
