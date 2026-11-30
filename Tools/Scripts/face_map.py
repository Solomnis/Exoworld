"""Koppelt puntnummers van het vaste model aan die van een ander character (hoofden verschillen in grootte en plek).

    python Tools/Scripts/face_map.py <vast.json> <eigen.json> <uit.json> [nummers=22,33,...]
Beide bestanden (face_points3d.py) moeten HETZELFDE gezicht bevatten: één keer op het vaste model en één keer op het
character zelf. Zoekt schaal, draaiing en verschuiving (2026-11-30: het hoofd van Jeremy is 14% groter dan dat van
Talora) en koppelt een nummer alleen als het punt binnen 1,5 mm ligt en het volgende minstens 2x zo ver weg is.
"""
import json
import sys

import numpy as np

a, b = (np.array(json.load(open(f))["points"]) for f in sys.argv[1:3])
ids = [int(x) for x in (sys.argv[4] if len(sys.argv) > 4 else "22,33,19,18,44,20,53,37,48,32,5,4,50,14,67,45").split(",")]


def similarity(A, B):
    ma, mb = A.mean(0), B.mean(0)
    U, S, Vt = np.linalg.svd((A - ma).T @ (B - mb))
    d = np.array([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))])
    R = Vt.T @ np.diag(d) @ U.T
    s = (S * d).sum() / ((A - ma) ** 2).sum()
    return s, R, mb - s * R @ ma


best = None
for s0 in (0.85, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15):
    for dz in np.arange(-4, 4.1, 2):
        s, R = s0, np.eye(3)
        t = np.median(b, 0) - s * np.median(a, 0) + [0, 0, dz]
        for _ in range(60):
            D = np.linalg.norm((s * (R @ a.T)).T[:, None] + t - b[None], axis=2)
            i1, i2 = D.argmin(1), D.argmin(0)
            m = [(i, i1[i]) for i in range(len(a)) if i2[i1[i]] == i]
            dd = np.array([D[p] for p in m])
            m = [p for p, x in zip(m, dd) if x <= np.quantile(dd, 0.6)]
            if len(m) < 12:
                break
            s, R, t = similarity(a[[i for i, _ in m]], b[[j for _, j in m]])
        D = np.linalg.norm((s * (R @ a.T)).T[:, None] + t - b[None], axis=2)
        score = (D.min(1) < 0.1).sum()
        if 0.8 < s < 1.25 and (best is None or score > best[0]):
            best = (score, s, R, t, D)
score, s, R, t, D = best
angle = np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)))
print(f"{score} van {len(a)} punten binnen 1 mm; schaal {s:.4f}, draaiing {angle:.2f} graden")
if score < 0.5 * len(a) or angle > 3:
    sys.exit("STOP: de twee modellen passen niet goed op elkaar")
out = {}
for k in ids:
    order = D[k].argsort()
    d1, d2 = D[k][order[0]] * 10, D[k][order[1]] * 10
    ok = d1 < 1.5 and d2 > 2 * d1 and order[0] not in out.values()
    print(f"{k:3d} -> {order[0]:3d}: {d1:5.2f} mm, volgende {d2:5.2f} mm {'' if ok else ' NIET gekoppeld'}")
    if ok:
        out[k] = int(order[0])
json.dump({str(k): v for k, v in out.items()}, open(sys.argv[3], "w"))
print(f"{len(out)} van {len(ids)} gekoppeld")
