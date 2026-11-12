"""Eigen bodemtexturen voor grond v2 (roadmap fase 2): straatkeien voor de Markt en de hoofdstraten van Hattem 1535.

Straatkeien = veldkeien (zwerfkeien van 8-16 cm uit de Veluwse stuwwal: grijs en roze graniet, donkere en gele
kwartsiet) dicht tegen elkaar in aangestampte aarde gezet, de koppen glad gesleten, de voegen vol aarde en zand.

Werkwijze: numpy/scipy maakt de naadloze vorm (Voronoi-cellen = keien, vervormd met ruis; per kei een eigen kleur,
hoogte en helling), ImageMagick doet de rest: vuil in de laagtes (naadloos vervaagd met -virtual-pixel tile),
omgevingsschaduw uit de hoogte, korrel, en het wegschrijven.

Uitvoer: Art/Textures/Shared/Landscape/straatkeien/straatkeien_<diff|nor_dx|arm>_2k.jpg en de rol 'Keien' in
         Art/Textures/Shared/Landscape/sources.json (setup_landscape_material.py leest die).

Gebruik:  python Tools/Textures/gen_ground_1535.py        (vereist `magick` in PATH, numpy, scipy, Pillow)
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[2]
LAND = REPO / "Art/Textures/Shared/Landscape"
N = 2048
TILE_M = 2.4
GRID = 21                           # keien per rij: 2,4 m / 21 = 11,4 cm gemiddeld
SEED = 1535

# keikleuren (sRGB 0..1) met gewicht: grijs graniet, grijsbruin, roze graniet, donker (basalt/lydiet), gele kwartsiet
PALETTE = [((0.50, 0.49, 0.47), 30), ((0.45, 0.42, 0.38), 26), ((0.52, 0.45, 0.42), 12), ((0.31, 0.31, 0.31), 12),
           ((0.56, 0.52, 0.44), 9), ((0.61, 0.60, 0.58), 11)]
AARDE = (0.20, 0.155, 0.11)         # voeg: donkere aangestampte aarde


def magick(*args):
    r = subprocess.run(["magick", *[str(a) for a in args]], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"magick mislukt: {' '.join(str(a) for a in args)}\n{r.stderr}")
    return r.stdout


def noise(rng, sigma_px):
    """Naadloze ruis 0..1 (wit, in het frequentiedomein vervaagd -> vanzelf periodiek)."""
    f = np.fft.rfft2(rng.standard_normal((N, N)))
    ky = np.fft.fftfreq(N)[:, None]
    kx = np.fft.rfftfreq(N)[None, :]
    f *= np.exp(-2 * (np.pi * sigma_px) ** 2 * (kx ** 2 + ky ** 2))
    n = np.fft.irfft2(f, s=(N, N))
    n -= n.min()
    return n / n.max()


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def save(arr, path):
    a = (np.clip(arr, 0, 1) * 255).round().astype("u1")
    Image.fromarray(a, "L" if a.ndim == 2 else "RGB").save(path)


def keien(tmp):
    rng = np.random.default_rng(SEED)
    cell = N / GRID
    gy, gx = np.mgrid[0:GRID, 0:GRID]
    pts = np.stack([(gx + 0.5 + rng.uniform(-0.40, 0.40, gx.shape)) * cell,
                    (gy + 0.5 + rng.uniform(-0.40, 0.40, gy.shape)) * cell], -1).reshape(-1, 2)
    # maatverschil: een deel van de keien weg (buren worden groot), en kleine keitjes ertussen
    pts = pts[rng.random(len(pts)) > 0.10]
    pts = np.concatenate([pts, rng.uniform(0, N, (int(len(pts) * 0.12), 2))])
    n = len(pts)
    tiled = np.concatenate([pts + (dx * N, dy * N) for dy in (-1, 0, 1) for dx in (-1, 0, 1)])
    tree = cKDTree(tiled)

    yy, xx = np.mgrid[0:N, 0:N].astype("f8")
    # omtrek van de keien onregelmatig: de pixelcoördinaten verschuiven met ruis (tot ~1 cm)
    wx, wy = noise(rng, 14) - 0.5, noise(rng, 14) - 0.5
    q = np.stack([(xx + wx * 34).ravel(), (yy + wy * 34).ravel()], -1)
    dist, idx = tree.query(q, k=3, workers=-1)
    e1 = (dist[:, 1] - dist[:, 0]) / 2                               # afstand tot de dichtstbijzijnde celgrens (px)
    e2 = (dist[:, 2] - dist[:, 0]) / 2                               # tot de op een na dichtstbijzijnde (hoek)
    r_hoek = 3.4 * N / (TILE_M * 100)                                # hoeken afronden met straal 3,4 cm
    edge = (r_hoek - np.sqrt(np.maximum(r_hoek - e1, 0) ** 2 + np.maximum(r_hoek - e2, 0) ** 2)).reshape(N, N)
    edge = np.where((e1 >= r_hoek).reshape(N, N), e1.reshape(N, N), edge)
    stone = (idx[:, 0] % n).reshape(N, N)
    rel = (q - tiled[idx[:, 0]]).reshape(N, N, 2) / cell             # plek binnen de kei (-0.7..0.7)

    px_per_cm = N / (TILE_M * 100)
    voeg = rng.uniform(0.15, 0.5, n)[stone] * px_per_cm              # halve voegbreedte per kei: 0,15-0,5 cm
    s = smooth(edge, voeg, voeg + 2.0 * px_per_cm)                   # 0 in de voeg, 1 op de kop (ronding 2 cm)
    dome = 1 - (1 - s) ** 2.4
    # per kei: hoogte (sommige verzakt), helling, bolling van de kop
    lift = rng.uniform(0.0, 0.22, n)[stone]
    tilt = (rng.uniform(-0.16, 0.16, n)[stone] * rel[..., 0] + rng.uniform(-0.16, 0.16, n)[stone] * rel[..., 1])
    bol = rng.uniform(0.02, 0.10, n)[stone] * (1 - (rel ** 2).sum(-1) * 2.2)
    fijn = noise(rng, 1.2)
    midden = noise(rng, 6)
    grof = noise(rng, 90)
    aarde_h = 0.30 + 0.10 * noise(rng, 5) + 0.05 * fijn              # voeg ligt lager, korrelig
    kop = 0.62 + lift + tilt + bol + 0.035 * (midden - 0.5) + 0.02 * (fijn - 0.5)
    # aarde over de keien: in vlekken ligt de voeg hoger en verdwijnen lage keien half onder de grond
    overlay = smooth(grof, 0.52, 0.75) * 0.24
    h = np.maximum(aarde_h + overlay, aarde_h * (1 - dome) + kop * dome)
    bloot = smooth(aarde_h * (1 - dome) + kop * dome - (aarde_h + overlay), 0.0, 0.035)   # 1 = steen zichtbaar
    h = (h - h.min()) / (h.max() - h.min())

    # kleur per kei + spikkels (graniet) + wolken
    cols = np.array([c for c, _ in PALETTE])
    wts = np.array([w for _, w in PALETTE], dtype="f8")
    pick = rng.choice(len(cols), n, p=wts / wts.sum())
    base = cols[pick] * rng.uniform(0.82, 1.12, (n, 1)) + rng.uniform(-0.008, 0.008, (n, 3))
    spikkel = rng.uniform(0.05, 0.3, n)[stone]                       # hoe korrelig deze kei is
    korrel = noise(rng, 0.7)
    c = base[stone] * (1 + (korrel - 0.5)[..., None] * spikkel[..., None] * 2.2) * (0.9 + 0.2 * midden[..., None])
    # gesleten kop iets lichter, rand donkerder (vuil tegen de flank)
    c *= (0.72 + 0.34 * smooth(dome, 0.35, 1.0))[..., None]
    aarde = np.array(AARDE) * (0.75 + 0.5 * noise(rng, 3))[..., None] * (0.9 + 0.2 * korrel[..., None])
    # zandkorrels in de voeg: lichte puntjes
    zand = smooth(noise(rng, 0.9), 0.72, 0.8)[..., None] * np.array([0.25, 0.22, 0.17])
    diff = (aarde + zand) * (1 - bloot[..., None]) + c * bloot[..., None]

    rough = 0.94 * (1 - bloot) + (0.80 - 0.20 * smooth(dome, 0.5, 1.0) + 0.1 * (korrel - 0.5)) * bloot

    # normal (DirectX: groen = omlaag in het beeld), periodiek via np.roll; reliëf ~2,5 cm
    relief_px = 2.5 * px_per_cm / 0.62 * 1.0
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * relief_px
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * relief_px
    nrm = np.stack([-dx, -dy, np.ones_like(h)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)

    save(diff, tmp / "diff0.png")
    save(h, tmp / "h.png")
    save(rough, tmp / "rough.png")
    save(nrm * 0.5 + 0.5, tmp / "nor.png")
    save(1 - bloot, tmp / "voeg.png")


def afwerken(tmp, out):
    out.mkdir(parents=True, exist_ok=True)
    name = out.name
    # omgevingsschaduw: de hoogte min haar naadloos vervaagde omgeving (laagtes tussen de keien worden donker)
    magick(tmp / "h.png", "(", "+clone", "-virtual-pixel", "tile", "-blur", "0x8", ")",
           "-compose", "mathematics", "-define", "compose:args=0,-2.6,2.6,0.9", "-composite",
           "-level", "0%,100%", "-virtual-pixel", "tile", "-blur", "0x1.2", tmp / "ao.png")
    # vuil: donkere, iets warme waas in de laagtes (ao) en in grote vlekken; naadloos
    magick("-size", f"{N}x{N}", "xc:", "-seed", "77", "+noise", "Random", "-colorspace", "Gray",
           "-virtual-pixel", "tile", "-blur", "0x60", "-auto-level", "-level", "35%,75%", tmp / "vlek.png")
    magick(tmp / "diff0.png",
           "(", tmp / "ao.png", "-level", "20%,95%", ")", "-compose", "multiply", "-composite",
           "(", "-size", f"{N}x{N}", "xc:rgb(92,74,54)", ")",
           "(", tmp / "vlek.png", "-negate", "-evaluate", "multiply", "0.28", ")",
           "-compose", "over", "-composite",
           "-modulate", "100,88,100", "-quality", "94", out / f"{name}_diff_2k.jpg")
    magick(tmp / "nor.png", "-quality", "95", out / f"{name}_nor_dx_2k.jpg")
    # arm: R = omgevingsschaduw, G = ruwheid, B = metaal (0)
    magick(tmp / "ao.png", tmp / "rough.png", "(", "-size", f"{N}x{N}", "xc:black", ")",
           "-combine", "-quality", "94", out / f"{name}_arm_2k.jpg")
    magick(tmp / "h.png", "-quality", "94", out / f"{name}_disp_2k.jpg")


def gemiddelde_lineair(path):
    a = np.asarray(Image.open(path).convert("RGB"), dtype="f8") / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return [round(float(v), 4) for v in lin.reshape(-1, 3).mean(0)]


def main():
    out = LAND / "straatkeien"
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        keien(tmp)
        afwerken(tmp, out)
    src = LAND / "sources.json"
    sources = json.loads(src.read_text(encoding="utf-8"))
    sources["Keien"] = {
        # setup_landscape_material.py tegelt alle lagen 1,5x groter dan size_m; hier teruggerekend zodat de tegel
        # echt TILE_M meter is (keien van ~11 cm)
        "id": "straatkeien", "name": "Straatkeien (veldkeien in aarde)", "size_m": round(TILE_M / 1.5, 3),
        "authors": ["Exoworld (Tools/Textures/gen_ground_1535.py)"], "license": "eigen werk",
        "url": "", "avg_lin": gemiddelde_lineair(out / "straatkeien_diff_2k.jpg"),
    }
    src.write_text(json.dumps(sources, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("straatkeien klaar:", sources["Keien"]["avg_lin"])


if __name__ == "__main__":
    main()
