"""Looproute HQ01 binnen de muren: van net buiten de Dijkpoort naar de klantkant van de touwslagerskraam (stal 7),
langs de straten (order 002, 2026-12-09).

Waarom: Test-Route-HQ01 liep van de poort in een rechte lijn naar de markt; in de weekbuild loopt dat tegen een huis.
Hoe: bezettingsraster van 0,5 m uit Art/Terrain/Hattem_1535/blockout.json (huizen als gedraaide rechthoeken + 1 m marge,
torens, kerk, kasteel) en de marktkramen (Tools/Unreal/market_layout.py, 3 x 2 m + marge); A* door de vrije cellen;
daarna punten weglaten zolang de rechte lijn vrij blijft. Uitvoer: UE-punten "x y" per regel (stdout), of --ps voor één
regel om in Test-Route-HQ01.ps1 te plakken. Met --png een controlebeeld naar de scratchpad.
"""
import heapq
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "Tools" / "Unreal"))
import market_layout as ml  # noqa: E402

RES = 0.5                                  # m per cel
X0, Y0, X1, Y1 = 201250.0, 498700.0, 201450.0, 498920.0   # venster rond poort en markt (RD, m)
START = (201381.4, 498894.0)               # buiten de Dijkpoort (= oud punt UE 5140, -13400)
GATE_IN = (201381.0, 498862.0)             # net binnen de poort


def ue(p):
    return round((p[0] - 201330.0) * 100.0), round((498760.0 - p[1]) * 100.0)


def main():
    b = json.loads((REPO / "Art/Terrain/Hattem_1535/blockout.json").read_text(encoding="utf-8"))
    nx, ny = int((X1 - X0) / RES), int((Y1 - Y0) / RES)
    xs = X0 + (np.arange(nx) + 0.5) * RES
    ys = Y0 + (np.arange(ny) + 0.5) * RES
    gx, gy = np.meshgrid(xs, ys)                # [ny, nx]
    occ = np.zeros((ny, nx), bool)

    def rect(cx, cy, length, width, yaw_deg, margin):
        a = math.radians(yaw_deg)
        dx, dy = gx - cx, gy - cy
        u = dx * math.cos(a) + dy * math.sin(a)
        v = -dx * math.sin(a) + dy * math.cos(a)
        return (np.abs(u) <= length / 2 + margin) & (np.abs(v) <= width / 2 + margin)

    for h in b["houses"]:
        occ |= rect(h["center"][0], h["center"][1], h["length"], h["width"], h["yaw_deg"], 1.0)
    for t in b["towers"]:
        occ |= np.hypot(gx - t["pos"][0], gy - t["pos"][1]) < 5.0
    for _, cx, cy, ang, _ in ml.STALLS:
        occ |= rect(cx, cy, 3.0, 2.0, ang, 0.8)
    # stadsmuur: de ring als lijn van 1,5 m + marge, behalve bij de Dijkpoort (doorgang 6 m)
    ring = b["ring"] + [b["ring"][0]]
    for (ax, ay), (bx, by) in zip(ring[:-1], ring[1:]):
        L = math.hypot(bx - ax, by - ay)
        for k in range(int(L / 0.25) + 1):
            px, py = ax + (bx - ax) * k / max(L / 0.25, 1), ay + (by - ay) * k / max(L / 0.25, 1)
            if math.hypot(px - 201381.4, py - 498874.0) < 4.0:
                continue
            occ |= np.hypot(gx - px, gy - py) < 1.6

    _, cx, cy, ang, _ = ml.STALLS[7]
    goal = ml.rel(cx, cy, ang, 0.0, -2.2)        # klantkant (zelfde punt als 'kraam' in setup_hq01_veer.py)

    def cell(p):
        return int((p[1] - Y0) / RES), int((p[0] - X0) / RES)

    def free(c):
        return 0 <= c[0] < ny and 0 <= c[1] < nx and not occ[c]

    s, g = cell(GATE_IN), cell(goal)
    for c in (s, g):
        if occ[c]:
            occ[c] = False                        # begin- en eindpunt zelf altijd vrij
    dist = {s: 0.0}
    prev = {}
    pq = [(0.0, s)]
    steps = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
    while pq:
        _, c = heapq.heappop(pq)
        if c == g:
            break
        for dy, dx in steps:
            n = (c[0] + dy, c[1] + dx)
            if not free(n):
                continue
            nd = dist[c] + math.hypot(dy, dx)
            if nd < dist.get(n, 1e18):
                dist[n] = nd
                prev[n] = c
                heapq.heappush(pq, (nd + math.hypot(n[0] - g[0], n[1] - g[1]), n))
    if g not in prev:
        sys.exit("geen vrije route gevonden")
    path = [g]
    while path[-1] != s:
        path.append(prev[path[-1]])
    path.reverse()

    def line_free(a, c):
        n = int(max(abs(c[0] - a[0]), abs(c[1] - a[1])) * 2) + 1
        return all(free((round(a[0] + (c[0] - a[0]) * k / n), round(a[1] + (c[1] - a[1]) * k / n))) for k in range(n + 1))

    keep = [path[0]]
    i = 0
    while i < len(path) - 1:
        j = len(path) - 1
        while j > i + 1 and not line_free(path[i], path[j]):
            j -= 1
        keep.append(path[j])
        i = j
    pts = [START, GATE_IN] + [(X0 + (c[1] + 0.5) * RES, Y0 + (c[0] + 0.5) * RES) for c in keep[1:]]
    length = sum(math.dist(a, c) for a, c in zip(pts[:-1], pts[1:]))
    uep = [ue(p) for p in pts]
    if "--ps" in sys.argv:
        print(" ".join(f"@({x}.0, {y}.0)," for x, y in uep).rstrip(","))
    else:
        for x, y in uep:
            print(x, y)
    print(f"# {len(pts)} punten, {length:.0f} m (poort -> kraam)", file=sys.stderr)
    if "--png" in sys.argv:
        from PIL import Image, ImageDraw
        img = Image.fromarray(np.where(occ, 60, 220).astype("u1")[::-1]).convert("RGB")
        d = ImageDraw.Draw(img)
        d.line([((p[0] - X0) / RES, (Y1 - p[1]) / RES) for p in pts], fill=(220, 40, 40), width=2)
        img = img.resize((nx * 2, ny * 2))
        img.save(sys.argv[sys.argv.index("--png") + 1])


if __name__ == "__main__":
    main()
