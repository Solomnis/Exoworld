"""Trim sheet voor natuursteen (roadmap fase 2, huizen v3 stap 4c, 2026-11-19): dorpels, lijsten, plinten, afdekplaten.

Uit de fotoscan van de rol Zandsteen (worn_rock_natural_01, 2 m = 2048 px, naadloos) worden liggende stroken van vaste
breedte gesneden (STRIPS, in m: 3 cm .. 60 cm). Elke strook krijgt aan beide lange randen een afgesleten, hier en daar
afgeschilferde ribbe (lichter vers steen, ruwer, lager in de hoogtekaart -> echte schilfers via Nanite-displacement) en
over de hele hoogte van het blad dezelfde stootvoegen (JOINTS, in m langs U): blokken van ~0,6-0,75 m met een donkere
mortelvoeg. Tussen de stroken zit een rand die de buurregel herhaalt (geen kleurlekken bij mipmaps).

Let op: de FBX-import keert V om (1 - v in meters) -> MI_ZandsteenTrim heeft VerschuifV 0,5 (setup_building_materials.py).
De generator (Tools/Blender/generators/hattem_houses.py, Part.box met MI_Zandsteen) legt per vlak van een stenen balk de
strook die het best bij de breedte van dat vlak past (V dwars, 0..1 over de hele breedte -> de ribbe valt op de echte
rand) en U langs de balk in meters (voor- en bovenvlak delen dus dezelfde voegen). De indeling staat ook in
sources.json (rol ZandsteenTrim: strips, joints), die leest de generator.

Uitvoer: Art/Textures/Shared/Bouw/zandsteen_trim/zandsteen_trim_<diff|nor_dx|arm|disp>_2k.jpg + rol 'ZandsteenTrim' in
         Art/Textures/Shared/Bouw/sources.json (setup_building_materials.py -> MI_ZandsteenTrim).
Gebruik: python Tools/Textures/gen_trim_steen.py      (eerst download_building_textures.py)
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

REPO = Path(__file__).resolve().parents[2]
BOUW = REPO / "Art/Textures/Shared/Bouw"
OUT_ID = "zandsteen_trim"
PX = 1024                       # px per m (blad 2 m = 2048 px)
SIZE = 2048
WIDTHS = (0.03, 0.05, 0.08, 0.12, 0.18, 0.25, 0.40, 0.60)
GAP = 0.024                     # m tussen de stroken (en aan de randen)
JOINTS = (0.0, 0.71, 1.37)      # m langs U (blad herhaalt per 2 m): blokken 0,71 / 0,66 / 0,63 m


def layout():
    """[(v0, w)] in UV-meters (v = 0 onderaan het blad, zoals in Blender)."""
    out, v = [], GAP
    for w in WIDTHS:
        out.append((round(v, 4), w))
        v += w + GAP
    assert v <= 2.0 + 1e-6, v
    return out


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def load(src_id, m):
    im = Image.open(BOUW / src_id / f"{src_id}_{m}_2k.jpg")
    a = np.asarray(im).astype(np.float32) / 255.0
    if a.shape[:2] != (SIZE, SIZE):
        sys.exit(f"{src_id}_{m}: verwacht {SIZE}x{SIZE}, kreeg {a.shape}")
    return a


def save(a, name):
    a = np.clip(a, 0, 1)
    mode = "L" if a.ndim == 2 else "RGB"
    Image.fromarray((a * 255 + 0.5).astype(np.uint8), mode).save(BOUW / OUT_ID / name, quality=94)


def build(src_id):
    diff, nor, arm, disp = (load(src_id, m) for m in ("diff", "nor_dx", "arm", "disp"))
    rng = np.random.default_rng(1535)
    out_d, out_n, out_a, out_h = diff.copy(), nor.copy(), arm.copy(), disp.copy()
    mask_any = np.zeros(SIZE, bool)                  # rijen die bij een strook horen
    xs = np.arange(SIZE, dtype=np.float32)

    def noise1(sigma, n=SIZE):                       # naadloos langs U (wrap)
        v = ndimage.gaussian_filter1d(rng.standard_normal(n), sigma, mode="wrap")
        return v / (np.abs(v).max() + 1e-6)

    def noise2(sigma, shape):
        v = ndimage.gaussian_filter(rng.standard_normal(shape), sigma, mode="wrap")
        return v / (np.abs(v).max() + 1e-6)

    # stootvoegen (gemeenschappelijk voor alle stroken): afstand tot de dichtstbijzijnde voeg in px, langs U met wrap
    jx = np.array(JOINTS) * PX
    dj = np.min(np.abs(((xs[None, :] - jx[:, None]) + SIZE / 2) % SIZE - SIZE / 2), axis=0)
    for v0, w in layout():
        r0 = int(round((2.0 - v0 - w) * PX))         # bovenste beeldrij van de strook
        r1 = int(round((2.0 - v0) * PX))
        h = r1 - r0
        rows = np.arange(h, dtype=np.float32)[:, None] + 0.5
        e = np.minimum(rows, h - rows)               # afstand tot de dichtstbijzijnde lange rand (px)
        top = rows < h / 2
        # schilfers: per rand een diepte die langs U varieert, alleen op plekken (vlekkerig), hooguit 1/3 van de strook
        depth = np.zeros((h, SIZE), np.float32)
        for side in (True, False):
            dep = np.clip(noise1(18) * 26 + noise1(4) * 6 - 6, 0, None)        # px, vaak 0
            dep = np.minimum(dep, h / 3)
            depth = np.where(top == side, dep[None, :], depth)
        rough_edge = noise2(2.5, (h, SIZE)) * 2.5
        chip = smoothstep(0.5, -0.5, e - depth + rough_edge) * (depth > 1.5)
        # bij de voegen: hoekjes eraf
        cj = smoothstep(14, 4, dj)[None, :] * smoothstep(14, 4, e) * (noise2(3, (h, SIZE)) > -0.1)
        chip = np.maximum(chip, cj * 0.9)
        arris = smoothstep(9, 0, e)                  # afgesleten ribbe: lichter, gladder
        joint = smoothstep(3.2, 1.6, dj)[None, :] * np.ones((h, 1), np.float32)
        joint_ao = smoothstep(10, 2, dj)[None, :] * np.ones((h, 1), np.float32)
        sl = slice(r0, r1)
        d = diff[sl]
        lum = d.mean(axis=2, keepdims=True)
        fresh = np.clip(d * 0.6 + lum * 0.5 + 0.06, 0, 1)                   # vers gebroken steen: lichter, minder kleur
        d = d * (1 + 0.10 * arris[..., None])
        d = d * (1 - chip[..., None]) + fresh * chip[..., None]
        mortar = np.array([0.36, 0.34, 0.30])
        d = d * (1 - joint[..., None]) + mortar * (0.8 + 0.2 * lum) * joint[..., None]
        d = d * (1 - 0.35 * joint_ao * (1 - joint))[..., None]
        out_d[sl] = d
        a = arm[sl].copy()
        a[..., 0] = a[..., 0] * (1 - 0.45 * joint_ao) * (1 - 0.25 * chip * (1 - chip) * 4)   # AO: voegen, schilferrand
        a[..., 1] = np.clip(a[..., 1] - 0.06 * arris + 0.08 * chip + 0.1 * joint, 0, 1)      # ruwheid
        out_a[sl] = a
        hh = disp[sl] - 0.22 * chip - 0.35 * joint - 0.05 * arris
        out_h[sl] = hh
        mask_any[r0:r1] = True
    # randen tussen de stroken: dichtstbijzijnde stookrij herhalen
    idx = np.where(mask_any)[0]
    near = idx[np.abs(np.arange(SIZE)[:, None] - idx[None, :]).argmin(axis=1)]
    for arr in (out_d, out_n, out_a, out_h):
        arr[:] = arr[near]
    return out_d, out_n, out_a, out_h


def main():
    src_file = BOUW / "sources.json"
    sources = json.loads(src_file.read_text(encoding="utf-8"))
    src = sources.get("Zandsteen")
    if not src or src.get("size_m") != 2.0:
        sys.exit("rol Zandsteen ontbreekt of is geen 2 m-scan: eerst download_building_textures.py (PX klopt dan niet)")
    (BOUW / OUT_ID).mkdir(exist_ok=True)
    d, n, a, h = build(src["id"])
    for m, arr in (("diff", d), ("nor_dx", n), ("arm", a), ("disp", h)):
        save(arr, f"{OUT_ID}_{m}_2k.jpg")
    sources["ZandsteenTrim"] = {
        "id": OUT_ID, "name": "Zandsteen trim sheet (uit Worn Rock Natural 01)", "size_m": 2.0, "resolution": "2k",
        "authors": src.get("authors", []), "license": "CC0 (Poly Haven), bewerkt met Tools/Textures/gen_trim_steen.py",
        "url": src.get("url", ""), "strips": [list(s) for s in layout()], "joints": list(JOINTS),
        "use": "MI_ZandsteenTrim: dorpels, lijsten, plinten, afdekplaten (strook per vlak, V dwars, U langs in m)"}
    src_file.write_text(json.dumps(sources, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[EW] trim steen -> {BOUW / OUT_ID} ({len(WIDTHS)} stroken: {layout()})")


if __name__ == "__main__":
    main()
