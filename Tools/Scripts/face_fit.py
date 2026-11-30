"""Zoekt de mix van MetaHuman-presets waarvan het gezicht (van voren) het best bij een voorbeeldportret past.

    python Tools/Scripts/face_fit.py <punten.json> [--keep 0.05] [--p3d map] [--ref MHC_X --mix Victor:0.6,Orlando:0.4]
                                     [--presets a,b,c]
Standaard: Talora (B5). Voor een ander personage: --ref = een character met een bekende mix (--mix) voor de controle
en als beginpunt, --presets = de presets die mee mogen doen, --p3d = map met hun punten (op hetzelfde vaste model).
Portretten van echte mensen: alleen met toestemming; bewaar hun foto's en punten niet in de projectmap (OneDrive/git).

Invoer (map Saved/MetaHuman/landmarks): p3d/<naam>.json per preset en van B5 (Tools/Unreal/face_points3d.py), en
punten.json = {"<nummer van het 3D-punt>": [x, y, gewicht], ...} in pixels van het portret (y omlaag).
Alle punten komen van één vast model (face_points3d.py --base), want de nummers verschillen per character. De nummers
22/33/19/18 (ooghoeken) enz. horen bij MHC_Talora_B1 als vast model; met een ander vast model zijn ze anders.

Werkwijze: de punten van een mix zijn (bijna) het gemiddelde van de punten van de presets. Dat wordt eerst nagerekend
met het --ref-character, waarvan we de mix en de echte punten kennen. Daarna: gewichten >= 0, samen 1, zo dicht mogelijk bij het
portret na verschuiven/draaien/schalen, met --keep als rem om bij die mix in de buurt te blijven.
Een portret zegt niets over de diepte (neus, profiel): bekijk het resultaat dus altijd van alle kanten.
"""
import json
import sys
from pathlib import Path

import numpy as np



def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


P3D = Path(arg("--p3d", str(Path(__file__).resolve().parents[2] / "Saved/MetaHuman/landmarks/p3d")))
PRESETS = arg("--presets", "Sunita,Jelena,Vivian,Etta,Celeste,Aera,Tuya,Asha,Ada,Zuri").split(",")
REF = arg("--ref", "MHC_Talora_B5")
REFMIX = {k: float(v) for k, v in
          (p.split(":") for p in arg("--mix", "Jelena:0.25,Etta:0.15,Sunita:0.1,Celeste:0.3,Aera:0.2").split(","))}


def load(name):
    return np.array(json.load(open(P3D / f"{name}.json"))["points"])


def centred(p):
    return p - p.mean(axis=0)


def align(src, dst, w):
    """Gelijkvormigheid (schaal, draaiing, verschuiving) die src het best op dst legt; geeft src daarna terug."""
    w = w / w.sum()
    ms, md = (src * w[:, None]).sum(0), (dst * w[:, None]).sum(0)
    s, d = src - ms, dst - md
    a = (w * (s * d).sum(1)).sum()
    b = (w * (s[:, 0] * d[:, 1] - s[:, 1] * d[:, 0])).sum()
    n = (w * (s ** 2).sum(1)).sum()
    c, t = a / n, b / n
    return s @ np.array([[c, t], [-t, c]]) + md


def project(v):
    """Dichtstbijzijnde gewichten >= 0 met som 1."""
    u = np.sort(v)[::-1]
    css = np.cumsum(u) - 1
    k = np.nonzero(u - css / np.arange(1, len(v) + 1) > 0)[0][-1]
    return np.maximum(v - css[k] / (k + 1), 0)


P = np.array([load(n) for n in PRESETS])
w5 = np.array([REFMIX.get(n, 0.0) for n in PRESETS])
w5 = w5 / w5.sum()

real = load(REF)
pred = np.tensordot(w5, P, 1)
err = np.linalg.norm(centred(pred)[:, :] - centred(real), axis=1) * 10
spread = np.linalg.norm(np.array([centred(p) for p in P]) - centred(real), axis=2).mean() * 10
print(f"controle met {REF}: voorspeld tegen echt gemiddeld {err.mean():.2f} mm, hoogste {err.max():.2f} mm "
      f"(presets onderling: {spread:.2f} mm)")
if err.max() > 1.0:
    sys.exit("STOP: de controle klopt niet (meer dan 1 mm); de uitkomst is dan onbruikbaar")

target = json.load(open(sys.argv[1], encoding="utf-8"))
keep = float(arg("--keep", "0.05"))
idx = np.array([int(k) for k in target])
T = np.array([[v[0], -v[1]] for v in target.values()], float)       # y omhoog, zoals z
W = np.array([v[2] for v in target.values()], float)
eye = np.linalg.norm(T[list(idx).index(22)] - T[list(idx).index(18)])
F = P[:, idx][:, :, [0, 2]]                                          # vooraanzicht: x en z


def cost(w):
    fit = align(np.tensordot(w, F, 1), T, W)
    r = np.linalg.norm(fit - T, axis=1) / eye
    return (W * r ** 2).sum() / W.sum(), r


def total(w):
    return cost(w)[0] * 1000 + keep * ((w - w5) ** 2).sum()


best = w5.copy()
for start in [w5] + [np.eye(len(PRESETS))[i] for i in range(len(PRESETS))]:
    w, step = start.copy(), 0.2
    cur = total(w)
    while step > 1e-5:
        g = np.array([(total(w + e) - total(w - e)) / 2e-4 for e in np.eye(len(w)) * 1e-4])
        g -= g.mean()
        new = project(w - step * g / (np.linalg.norm(g) + 1e-12))
        val = total(new)
        if val < cur - 1e-9:
            w, cur = new, val
        else:
            step *= 0.5
    if cur < total(best):
        best = w

for name, w in [("REF", w5)] + [(n, np.eye(len(PRESETS))[i]) for i, n in enumerate(PRESETS)] + [("NIEUW", best)]:
    c, r = cost(w)
    print(f"{name:8s} afwijking {100 * np.sqrt(c):5.2f}% van de oogafstand")
c5, r5 = cost(w5)
cb, rb = cost(best)
print("per punt (REF -> nieuw, %):", ", ".join(f"{i}: {100 * a:.1f}->{100 * b:.1f}" for i, a, b in zip(idx, r5, rb)))
print("mix:", ",".join(f"{n}:{x:.2f}" for n, x in sorted(zip(PRESETS, best), key=lambda t: -t[1]) if x >= 0.005))
