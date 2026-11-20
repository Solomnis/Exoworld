"""Kopshout-atlas voor brandhout (set dressing, roadmap fase 2 huizen v3 stap 6, 2026-11-20).

Blad van 1 m = 2048 px met 2 x 2 cellen van 0,5 m. Elke cel is één kopse kant: een schijf (straal DISC = 0,2 m) met
jaarringen rond het hart, spinthout aan de rand, een dunne schorsrand, radiale krimpscheuren en een donker hart. Per cel
een andere ouderdom: A/B vers gekloofd (geelbruin), C iets vergrijsd, D oud en grijs.

De generator (kit_houses_1535.py, build_brandhout) legt de UV van een kopse kant per blok zo dat het hart van het blok op
het midden van een cel valt en de straal van het blok op DISC (UV in meters, blad 1 m -> MI_Kopshout met Tegel 1 m en
Module 1 m: per huis schuift het hele blad, niet de schijven). De V-omkering van de FBX-import (1 - v) wisselt alleen de
rijen van de atlas, dat maakt niet uit.

Uitvoer: Art/Textures/Shared/Bouw/kopshout/kopshout_<diff|nor_dx|arm>_2k.jpg + rol 'Kopshout' in sources.json
         (setup_building_materials.py -> MI_Kopshout).
Gebruik: python Tools/Textures/gen_kopshout.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

REPO = Path(__file__).resolve().parents[2]
BOUW = REPO / "Art/Textures/Shared/Bouw"
OUT_ID = "kopshout"
SIZE = 2048
CELL = SIZE // 2
DISC = 0.2                      # m: straal van de schijf in een cel (cel = 0,5 m)
PX = SIZE                       # px per m
# per cel: (kleur vroeghout sRGB, kleur laathout, vergrijzing 0..1, aantal ringen)
CELLS = (((168, 128, 80), (122, 84, 48), 0.0, 34),        # in het spel (2026-11-20) oogden lichtere waarden zalmroze
         ((176, 136, 86), (128, 88, 50), 0.15, 26),
         ((156, 126, 92), (112, 84, 58), 0.45, 40),
         ((132, 122, 108), (96, 86, 76), 0.8, 30))
BARK = np.array((58, 44, 32), float) / 255
GREY = np.array((140, 136, 128), float) / 255


def srgb(c):
    return np.array(c, float) / 255


def cell(rng, early, late, grey, rings):
    n = CELL
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    cx = cy = (n - 1) / 2
    dx, dy = (xx - cx) / PX, (yy - cy) / PX                 # m
    r = np.hypot(dx, dy)
    th = np.arctan2(dy, dx)
    # vervormde straal: ringen zijn niet rond (excentrisch hart, golvende groei)
    warp = ndimage.gaussian_filter(rng.standard_normal((n, n)), 40) * 0.6
    ecc = 0.012 * np.cos(th - rng.uniform(0, 6.28))
    rr = (r + ecc * r / DISC + warp * 0.004) / DISC          # 0 hart .. 1 rand
    # ringbreedte neemt naar buiten iets af (oude boom groeit langzamer)
    # onregelmatige ringbreedtes (goede en slechte groeijaren)
    bounds = np.concatenate(([0.0], np.cumsum(rng.uniform(0.45, 1.6, rings))))
    bounds /= bounds[-1]
    t = np.interp(np.clip(rr, 0, 1.2) ** 0.85, bounds, np.arange(rings + 1), right=rings + (rr.max() - 1) * rings)
    frac = t - np.floor(t)
    late_w = 0.3 + 0.12 * ndimage.gaussian_filter(rng.standard_normal((n, n)), 60)
    ring = np.clip((frac - (1 - late_w)) / 0.12, 0, 1) * np.clip((1 - frac) / 0.05 + 0.2, 0, 1)
    ring *= (0.7 + 0.3 * np.cos(np.floor(t) * 2.3))   # sommige jaren donkerder
    col = srgb(early)[None, None, :] * (1 - ring[..., None]) + srgb(late)[None, None, :] * ring[..., None]
    # spint (lichter) en kern (iets donkerder)
    spint = np.clip((rr - 0.8) / 0.06, 0, 1)[..., None]
    col = col * (1 - 0.18 * spint) + 0.18 * spint * np.array((0.86, 0.76, 0.6))
    col *= (0.92 + 0.08 * np.clip(rr / 0.6, 0, 1))[..., None]
    # zaag/bijl: fijne strepen in één richting + vlekken
    a = rng.uniform(0, 3.14)
    streak = ndimage.gaussian_filter(rng.standard_normal((n, n)), (1.0, 18.0))
    streak = ndimage.rotate(streak, np.degrees(a), reshape=False, mode="wrap")
    blot = ndimage.gaussian_filter(rng.standard_normal((n, n)), 25)
    col *= (1 + 0.06 * streak / (streak.std() + 1e-6) * 0.5 + 0.05 * blot / (blot.std() + 1e-6))[..., None]
    # krimpscheuren: 3-6 radiale scheuren vanaf de rand naar binnen (V-vormig), een paar vanaf het hart
    crack = np.zeros((n, n))
    for _ in range(rng.integers(3, 7)):
        ang = rng.uniform(-np.pi, np.pi)
        depth = rng.uniform(0.35, 0.8)                        # hoe ver naar binnen (vanaf de rand)
        wid = rng.uniform(0.004, 0.012)
        d = np.angle(np.exp(1j * (th - ang - 0.025 * np.sin(rr * 7 + ang * 3))))
        across = np.abs(d) * r                                 # m dwars op de scheur
        inner = 1 - depth
        prof = np.clip((rr - inner) / max(depth, 1e-3), 0, 1)   # dichtbij de rand het breedst
        crack = np.maximum(crack, np.clip(1 - across / (wid * prof + 1e-4), 0, 1) * (rr < 1.0) * (prof > 0))
    pith = np.clip(1 - r / 0.006, 0, 1)
    col = col * (1 - 0.75 * crack[..., None]) + 0.75 * crack[..., None] * np.array((0.12, 0.09, 0.06))
    col = col * (1 - 0.6 * pith[..., None]) + 0.6 * pith[..., None] * np.array((0.3, 0.2, 0.12))
    # vergrijzing: van de rand naar binnen, plus vlekken
    g = np.clip(grey * (0.7 + 0.3 * rr + 0.3 * blot / (blot.std() + 1e-6)), 0, 1)[..., None]
    lum = col.mean(axis=2, keepdims=True)
    col = col * (1 - g) + g * (GREY * (0.6 + 0.6 * lum))
    # schorsrand en daarbuiten schors (wordt alleen zichtbaar als een blok iets buiten de schijf valt)
    bark = np.clip((rr - 1.0) / 0.03, 0, 1)[..., None]
    bn = ndimage.gaussian_filter(rng.standard_normal((n, n)), 3)
    col = col * (1 - bark) + bark * BARK * (1 + 0.25 * bn[..., None])
    # hoogte: scheuren diep, laathout iets hoger (vroeghout slijt), schors hoger
    h = 0.5 + 0.04 * ring - 0.45 * crack - 0.2 * pith + 0.1 * bark[..., 0] + 0.02 * streak / (streak.std() + 1e-6)
    rough = 0.82 + 0.1 * crack + 0.05 * g[..., 0] - 0.04 * ring
    ao = 1 - 0.55 * crack
    return np.clip(col, 0, 1), h, rough, ao


def normal_from_height(h, strength):
    gy, gx = np.gradient(h)
    nx, ny = -gx * strength, gy * strength          # DirectX-groen (Unreal): G omgedraaid t.o.v. OpenGL
    nz = np.ones_like(h)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack((nx / l, ny / l, nz / l), axis=2) * 0.5 + 0.5


def save(a, name):
    (BOUW / OUT_ID).mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").save(BOUW / OUT_ID / name, quality=94)


def main():
    rng = np.random.default_rng(1535)
    D = np.zeros((SIZE, SIZE, 3)); H = np.zeros((SIZE, SIZE)); R = np.zeros_like(H); A = np.ones_like(H)
    for i, (early, late, grey, rings) in enumerate(CELLS):
        y0, x0 = (i // 2) * CELL, (i % 2) * CELL
        c, h, r, a = cell(rng, early, late, grey, rings)
        D[y0:y0 + CELL, x0:x0 + CELL] = c
        H[y0:y0 + CELL, x0:x0 + CELL] = h
        R[y0:y0 + CELL, x0:x0 + CELL] = r
        A[y0:y0 + CELL, x0:x0 + CELL] = a
    save(D, f"{OUT_ID}_diff_2k.jpg")
    save(normal_from_height(ndimage.gaussian_filter(H, 0.8), 40.0), f"{OUT_ID}_nor_dx_2k.jpg")
    save(np.stack((A, np.clip(R, 0, 1), np.zeros_like(H)), axis=2), f"{OUT_ID}_arm_2k.jpg")
    src_file = BOUW / "sources.json"
    sources = json.loads(src_file.read_text(encoding="utf-8"))
    sources["Kopshout"] = {
        "id": OUT_ID, "name": "Kopshout-atlas (procedureel)", "size_m": 1.0, "resolution": "2k",
        "license": "eigen werk, Tools/Textures/gen_kopshout.py", "cells": 2, "disc_m": DISC,
        "use": "MI_Kopshout: kopse kanten van brandhout (atlas 2x2, UV per blok in kit_houses_1535.py)"}
    sources["Schors"] = {
        "id": "jolcham_oak_bark_01", "dir": "../Schors/jolcham_oak_bark_01", "name": "Jolcham Oak Bark 01",
        "size_m": 1.0, "license": "CC0 (Poly Haven)", "url": "https://polyhaven.com/a/jolcham_oak_bark_01",
        "use": "MI_Schors: schors op brandhout (Tools/Terrain/download_ground_textures.py --schors)"}
    src_file.write_text(json.dumps(sources, indent=2, ensure_ascii=False), encoding="utf-8")
    print("[EW] kopshout klaar:", BOUW / OUT_ID)


if __name__ == "__main__":
    main()
