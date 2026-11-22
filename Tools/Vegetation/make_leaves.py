"""
Tekent bladtexturen voor de bomen en hagen van 1535 (eik, beuk, berk, hazelaar, meidoorn).

Per soort een atlas van 2x2 bladeren (2048 px, elk vak 1024 px; steel onderaan in het midden, top boven),
elk blad iets anders (vorm, kleur, vlekjes). Bladvormen naar de flora:
  - eik (Quercus robur): omgekeerd eirond, 4-6 diepe ronde lobben per kant, oortjes aan de voet, korte steel
  - beuk (Fagus sylvatica): elliptisch, gave golvende rand, 6-8 rechte nervenparen
  - berk (Betula pendula): driehoekig-ruitvormig, dubbel gezaagd, toegespitst
  - hazelaar (Corylus avellana): rond met hartvormige voet, dubbel gezaagd, korte spits
  - meidoorn (Crataegus monogyna): diep 3-5-lobbig, klein
Uitvoer: Art/Textures/Shared/Blad/T_Blad_<Soort>_CA.png (kleur + alfa), _N.png (normal, DirectX),
         _T.png (doorschijnendheid). Daarnaast berkenschors afgeleid van sakura_bark (Art/Textures/Shared/Schors).
Gebruik: python Tools/Vegetation/make_leaves.py
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Art/Textures/Shared/Blad"
BARK = REPO / "Art/Textures/Shared/Schors"
CELL = 1024
SS = 2  # supersampling


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def value_noise(shape, scale, rng):
    """Zachte ruis: grof rooster opgeschaald (bicubisch)."""
    h, w = shape
    g = rng.random((max(2, int(h / scale)) + 2, max(2, int(w / scale)) + 2)).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im).astype(np.float32) / 255.0


# ---------------------------------------------------------------- vormen: halve breedte w(t), t = 0 voet .. 1 top
def shape_beuk(t, r):
    env = np.sin(np.pi * np.clip(t, 1e-6, 1) ** (0.85 + 0.1 * r[0])) ** 0.9
    wave = 1 + 0.035 * np.sin(t * np.pi * (14 + 2 * r[1]))
    return 0.36 * env * wave


def shape_eik(t, r):
    env = np.sin(np.pi * np.clip(t, 1e-6, 1) ** 1.6) ** 0.7           # breedst op ~65% (omgekeerd eirond)
    k = 4.0 + r[0] * 1.0                                             # aantal lobben per kant
    lobes = 0.30 + 0.70 * np.abs(np.cos(np.pi * k * t + r[1])) ** 0.45
    ears = 0.18 * np.exp(-((t - 0.04) / 0.05) ** 2)                  # oortjes aan de voet
    return 0.40 * env * lobes + ears * 0.6


def shape_berk(t, r):
    peak = 0.32
    up = np.clip(t / peak, 0, 1) ** 0.7
    down = np.clip((1 - t) / (1 - peak), 0, 1) ** (1.25 + 0.2 * r[0])
    env = np.where(t < peak, up, down)
    saw = 1 + 0.05 * (np.mod(t * 26, 1) - 0.5) + 0.03 * (np.mod(t * 13, 1) - 0.5)
    return 0.38 * env * saw


def shape_hazelaar(t, r):
    env = np.sin(np.pi * np.clip(t, 1e-6, 1) ** 0.85) ** 0.45
    tip = 1 - 0.55 * smoothstep(0.86, 1.0, t)
    heart = 1 - 0.45 * np.exp(-((t - 0.0) / 0.07) ** 2)
    saw = 1 + 0.045 * (np.mod(t * 22 + r[1], 1) - 0.5) + 0.03 * (np.mod(t * 11, 1) - 0.5)
    return 0.48 * env * tip * heart * saw


def shape_meidoorn(t, r):
    env = np.sin(np.pi * np.clip(t, 1e-6, 1) ** 1.4) ** 0.6           # wigvormige voet, breedst op ~60%
    k = 2.0 + r[0] * 0.3                                             # 2 diepe lobben per kant + eindlob
    lobes = 0.15 + 0.85 * np.abs(np.cos(np.pi * k * t + 0.15 * r[1]))
    saw = 1 + 0.06 * (np.mod(t * 18, 1) - 0.5)
    return 0.50 * env * np.maximum(lobes, 0.08 + 0.1 * (1 - t)) * saw


def shape_appel(t, r):
    env = np.sin(np.pi * np.clip(t, 1e-6, 1) ** (1.05 + 0.1 * r[0])) ** 0.75   # eirond, korte toegespitste top
    tip = 1 - 0.35 * smoothstep(0.88, 1.0, t)
    saw = 1 + 0.03 * (np.mod(t * 30 + r[1], 1) - 0.5)                    # fijn gezaagd
    return 0.33 * env * tip * saw


def shape_wilg(t, r):
    """Schietwilg (Salix alba, knotwilg): smal lancetvormig (~7x zo lang als breed), lang toegespitst, fijn klierachtig gezaagd."""
    env = np.sin(np.pi * np.clip(t, 1e-6, 1) ** (0.8 + 0.1 * r[0])) ** 0.8
    tip = 1 - 0.5 * smoothstep(0.75, 1.0, t)
    saw = 1 + 0.04 * (np.mod(t * 40 + r[1], 1) - 0.5)
    return 0.085 * env * tip * saw


def shape_vlier(t, r):
    """Vlier (Sambucus nigra): deelblaadje van het geveerde blad, eirond-elliptisch met lange spits, scherp gezaagd."""
    env = np.sin(np.pi * np.clip(t, 1e-6, 1) ** (0.9 + 0.1 * r[0])) ** 0.6
    tip = 1 - 0.6 * smoothstep(0.8, 1.0, t)
    saw = 1 + 0.06 * (np.mod(t * 24 + r[1], 1) - 0.5)
    return 0.27 * env * tip * saw


SPECIES = {
    # naam: vorm, steel (deel van de lengte), kleur (lineair-achtige sRGB 0-1), aderhoek, nervenparen
    "Eik": dict(shape=shape_eik, petiole=0.06, base=(0.20, 0.30, 0.10), tip=(0.26, 0.36, 0.12), slant=0.55, veins=6),
    "Beuk": dict(shape=shape_beuk, petiole=0.08, base=(0.24, 0.40, 0.12), tip=(0.30, 0.46, 0.14), slant=0.85, veins=7),
    "Berk": dict(shape=shape_berk, petiole=0.16, base=(0.30, 0.44, 0.14), tip=(0.36, 0.50, 0.16), slant=0.7, veins=6),
    "Hazelaar": dict(shape=shape_hazelaar, petiole=0.07, base=(0.24, 0.38, 0.12), tip=(0.30, 0.44, 0.14), slant=0.75, veins=6),
    "Meidoorn": dict(shape=shape_meidoorn, petiole=0.12, base=(0.18, 0.32, 0.10), tip=(0.22, 0.38, 0.12), slant=0.6, veins=4),
    # Appel (2026-11-20, boomgaard): dof grijsgroen, viltige onderkant -> iets lichter/grijzer dan beuk
    "Appel": dict(shape=shape_appel, petiole=0.14, base=(0.22, 0.34, 0.13), tip=(0.28, 0.40, 0.16), slant=0.7, veins=7),
    # Wilg en vlier (2026-11-21, roadmap "Biodiversiteit": knotwilg- en vliermesh). Achteraan: zaadjes van de rest blijven gelijk.
    # Wilg: grijsgroen met zilverige glans (zijdeharige onderkant); vlier: donker, frisgroen
    "Wilg": dict(shape=shape_wilg, petiole=0.04, base=(0.29, 0.34, 0.23), tip=(0.35, 0.40, 0.27), slant=0.4, veins=12),
    "Vlier": dict(shape=shape_vlier, petiole=0.03, base=(0.16, 0.30, 0.09), tip=(0.21, 0.36, 0.11), slant=0.6, veins=7),
}


def leaf_rows(spec, r, margin, n_rows=48):
    """Omtrek van het blad als rijen (v, x_links, x_rechts) in celcoordinaten 0..1 (x naar rechts, v = 0 voet .. 1 top).
    Zelfde vorm als de texture; gebruikt door de Blender-generator voor bladeren als echte geometrie."""
    p = spec["petiole"]
    bend = (r[2] - 0.5) * 0.08
    rows = []
    vs = list(np.linspace(0.0, p, 4)) + list(p + (1 - p) * np.linspace(0, 1, n_rows) ** 0.9)
    for v in vs:
        t = (v - p) / (1 - p)
        if v < p:
            half_l = half_r = 0.012 + 0.006 * (1 - v / max(p, 1e-3))
        else:
            w = float(spec["shape"](np.array([t]), r)[0])
            half_l, half_r = w, w * (1 + 0.04 * (r[3] - 0.5))
            if t >= 0.999:
                half_l = half_r = 0.0
        c = bend * math.sin(math.pi * min(max(v, 0), 1))
        # u (-1..1) -> x = 0.5 + u/2 ; v -> y_cel = margin + (1 - v) * (1 - 2 margin) (beeld-y, naar beneden)
        rows.append([round(float(v), 5), round(0.5 + (c - half_l) / 2, 5), round(0.5 + (c + half_r) / 2, 5)])
    return rows


def draw_leaf(spec, rng):
    n = CELL * SS
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float32)
    margin = 0.04
    v = 1 - (ys / n - margin) / (1 - 2 * margin)          # 0 onderaan (steel), 1 boven
    u = (xs / n - 0.5) * 2                                  # -1..1
    r = rng.random(4)
    # licht asymmetrisch en gebogen
    bend = (r[2] - 0.5) * 0.08
    u = u - bend * np.sin(np.pi * np.clip(v, 0, 1))
    p = spec["petiole"]
    t = (v - p) / (1 - p)
    w = spec["shape"](t, r) * (1 + 0.04 * (u > 0) * (r[3] - 0.5))
    blade = (np.abs(u) < w) & (t >= 0) & (t <= 1)
    stalk = (v >= 0) & (v < p + 0.02) & (np.abs(u) < 0.012 + 0.006 * (1 - v / max(p, 1e-3)))
    alpha = (blade | stalk).astype(np.float32)

    # nerven: hoofdnerf + zijnerven (schuin omhoog)
    au = np.abs(u)
    mid = np.exp(-(au / (0.010 * (1.2 - 0.7 * np.clip(t, 0, 1)))) ** 2)
    s = t - spec["slant"] * au
    lat_phase = np.mod(s * spec["veins"] + 0.3, 1.0)
    lat = np.exp(-(np.minimum(lat_phase, 1 - lat_phase) / 0.035) ** 2) * smoothstep(0.0, 0.05, au)
    lat *= np.clip(1 - au / np.maximum(w, 1e-3), 0, 1) ** 0.5   # vervagen naar de rand
    fine = value_noise((n, n), 18, rng)
    net = smoothstep(0.55, 0.75, np.abs(np.sin(xs * 0.11 + fine * 6)) * np.abs(np.sin(ys * 0.09 + fine * 5)))
    veins = np.clip(mid * 1.0 + lat * 0.7 + net * 0.08, 0, 1)

    # kleur
    base = np.array(spec["base"], np.float32)
    tip = np.array(spec["tip"], np.float32)
    grad = np.clip(t, 0, 1)[..., None]
    col = base * (1 - grad) + tip * grad
    hue = (r[0] - 0.5) * 0.10
    col = col * np.array([1 + hue, 1, 1 - hue * 0.5], np.float32)
    big = value_noise((n, n), 160, rng)[..., None]
    small = value_noise((n, n), 10, rng)[..., None]
    col = col * (0.85 + 0.25 * big) * (0.94 + 0.12 * small)
    col = col * (1 + 0.35 * veins[..., None]) + np.array([0.03, 0.03, 0.0]) * veins[..., None]
    edge = smoothstep(0.80, 1.0, au / np.maximum(w, 1e-3))[..., None]
    col = col * (1 - 0.25 * edge) + np.array([0.10, 0.08, 0.02]) * edge * 0.25
    # een paar bruine vlekjes / vraatplekjes
    spots = smoothstep(0.86, 0.92, value_noise((n, n), 40, rng)) * (rng.random() < 0.7)
    col = col * (1 - spots[..., None] * 0.6) + np.array([0.25, 0.16, 0.06]) * spots[..., None] * 0.6
    holes = smoothstep(0.93, 0.95, value_noise((n, n), 55, rng)) * (rng.random() < 0.15)
    alpha = alpha * (1 - holes)
    stalk_col = np.array([0.30, 0.32, 0.12], np.float32)
    col = np.where(stalk[..., None] & ~blade[..., None], stalk_col, col)

    # hoogte -> normal (nerven liggen iets dieper aan de bovenkant)
    height = -veins * 1.0 + 0.3 * small[..., 0]
    gy, gx = np.gradient(height)
    strength = 6.0
    nx, ny, nz = -gx * strength, -gy * strength, np.ones_like(gx)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz)
    nrm = np.stack([nx / norm, -ny / norm, nz / norm], -1)   # DirectX: groen omgekeerd
    trans = np.clip(0.75 - 0.5 * veins - 0.2 * spots, 0, 1)

    def down(a, mode=Image.LANCZOS):
        im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
        return im.resize((CELL, CELL), mode)

    # kleur doorlopen voorbij de rand (tegen witte/zwarte randen bij mipmaps)
    col_img = down(np.clip(col, 0, 1))
    a_img = down(alpha)
    bleed = col_img.filter(ImageFilter.GaussianBlur(12))
    a_np = np.asarray(a_img).astype(np.float32)[..., None] / 255.0
    col_np = np.asarray(col_img).astype(np.float32) * np.clip(a_np * 4, 0, 1) + np.asarray(bleed).astype(np.float32) * (1 - np.clip(a_np * 4, 0, 1))
    return (col_np.astype(np.uint8), np.asarray(a_img), np.asarray(down(nrm * 0.5 + 0.5)), np.asarray(down(trans)),
            leaf_rows(spec, r, margin))


def make_species(name, spec, seed):
    rng = np.random.default_rng(seed)
    size = CELL * 2
    ca = np.zeros((size, size, 4), np.uint8)
    nm = np.zeros((size, size, 3), np.uint8)
    tr = np.zeros((size, size), np.uint8)
    cells = []
    for i in range(4):
        cy, cx = divmod(i, 2)
        c, a, n, t, rows = draw_leaf(spec, rng)
        cells.append({"cell": [cx, cy], "rows": rows})
        sl = (slice(cy * CELL, (cy + 1) * CELL), slice(cx * CELL, (cx + 1) * CELL))
        ca[sl[0], sl[1], :3] = c
        ca[sl[0], sl[1], 3] = a
        nm[sl[0], sl[1]] = n
        tr[sl] = t
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(ca, "RGBA").save(OUT / f"T_Blad_{name}_CA.png")
    Image.fromarray(nm, "RGB").save(OUT / f"T_Blad_{name}_N.png")
    Image.fromarray(tr, "L").save(OUT / f"T_Blad_{name}_T.png")
    # voor het bladmateriaal van de PVE (MA_Foliage_Trees): "Normal" = R,G normal + B doorschijnendheid
    nt = np.dstack([nm[..., 0], nm[..., 1], tr])
    Image.fromarray(nt, "RGB").save(OUT / f"T_Blad_{name}_NT.png")
    import json
    (OUT / f"T_Blad_{name}_omtrek.json").write_text(json.dumps({"margin": 0.04, "cells": cells}), encoding="utf-8")
    print(f"[EW] blad {name}: {OUT / f'T_Blad_{name}_CA.png'}")


def make_birch_bark():
    src = BARK / "sakura_bark"
    if not (src / "sakura_bark_diff_2k.jpg").exists():
        print("[EW] sakura_bark ontbreekt: eerst download_ground_textures.py --schors")
        return
    dst = BARK / "berk_afgeleid"
    dst.mkdir(parents=True, exist_ok=True)
    d = np.asarray(Image.open(src / "sakura_bark_diff_2k.jpg").convert("RGB")).astype(np.float32) / 255.0
    lum = d.mean(-1)
    rng = np.random.default_rng(1535)
    rel = (lum - lum.mean()) / (lum.std() + 1e-4)
    white = np.array([0.80, 0.78, 0.72], np.float32)
    col = white * (0.92 + 0.08 * np.clip(rel, -2, 2)[..., None] * 0.5)
    # lenticellen: dunne liggende streepjes (eigen ruis, sterk horizontaal uitgerekt)
    hh, ww = lum.shape
    ln = rng.random((hh // 6, 40)).astype(np.float32)
    ln = np.asarray(Image.fromarray((ln * 255).astype(np.uint8)).resize((ww, hh), Image.BICUBIC)).astype(np.float32) / 255.0
    lent = smoothstep(0.80, 0.86, ln) * 0.85
    patches_n = value_noise(lum.shape, 90, rng)
    stretch = np.asarray(Image.fromarray((patches_n * 255).astype(np.uint8)).resize((lum.shape[1] // 2, lum.shape[0] // 24)).resize(
        (lum.shape[1], lum.shape[0]), Image.BICUBIC)).astype(np.float32) / 255.0   # liggende vlekken
    patches = smoothstep(0.86, 0.90, stretch) * 0.9
    dark = np.clip(lent * 0.8 + patches, 0, 1)[..., None]
    col = col * (1 - dark) + np.array([0.06, 0.055, 0.05]) * dark
    Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(dst / "berk_afgeleid_diff_2k.png")
    for k in ("nor_dx", "arm"):
        Image.open(src / f"sakura_bark_{k}_2k.jpg").save(dst / f"berk_afgeleid_{k}_2k.png")
    print(f"[EW] berkenschors: {dst}")


def main():
    for i, (name, spec) in enumerate(SPECIES.items()):
        make_species(name, spec, 1535 + i)
    make_birch_bark()


if __name__ == "__main__":
    main()
