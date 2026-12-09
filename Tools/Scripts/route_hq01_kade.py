"""Kaderoute HQ01 (order 002 punt 1e, 2026-12-09): van buiten de Dijkpoort langs de westoever van de oude arm naar de
veerstoep - de tweede terugweg uit QUESTS/S3 ("terug via de dijk of langs de kade").

Hoe: water uit Art/Terrain/Hattem_1535/preview.png (blauw), hoogte uit heightmap_2541x2033.r16 (1 m/px). A* over het
land met 2 m afstand tot het water; in een strook van 2-12 m langs het water ("langs de kade"), daarbuiten duur;
helling > 50 % verboden. Daarna punten weglaten zolang de rechte lijn droog en vlak genoeg blijft.
Uitvoer: UE-punten "x y" per regel, of --ps voor één PowerShell-regel; --png <pad> voor een controlebeeld.
"""
import heapq
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

REPO = Path(__file__).resolve().parents[2]
T = REPO / "Art" / "Terrain" / "Hattem_1535"
W, H = 2541, 2033
X0, Y0 = 200000, 499732              # RD van pixel (0, 0) (heightmap.json rd_top_left)
START = (201450.0, 498990.0)         # waar het veerpad de dijk op komt; daarna het laatste stuk veerpad naar de brug (dijktalud 37 % te steil)
END = (201750.0, 499325.0)           # veerstoep (begin van de veerpadroute)
WIN = (1300, 350, 1850, 900)         # venster in pixels (x0, y0, x1, y1)


def px(p):
    return int(round(p[0] - X0)), int(round(Y0 - p[1]))


def ue(x, y):
    return round((x + X0 - 201330) * 100), round((498760 - (Y0 - y)) * 100)


def main():
    pv = np.array(Image.open(T / "preview.png").convert("RGB")).astype(int)
    water = pv[:, :, 2] > pv[:, :, 1] + 20
    z = (np.fromfile(T / "heightmap_2541x2033.r16", dtype="<u2").reshape(H, W).astype(float) - 32768) / 128 * 0.25
    x0, y0, x1, y1 = WIN
    wat = water[y0:y1, x0:x1]
    zz = z[y0:y1, x0:x1]
    dist = ndimage.distance_transform_edt(~wat)                 # m tot het water
    gy, gx = np.gradient(zz)
    slope = np.hypot(gx, gy)
    free = (dist > 2.0) & (slope < 0.50)                        # droog; capsule loopt tot ~97 %, 50 % is ruim
    cost = np.where(dist <= 12.0, 1.0, 1.0 + 0.6 * (dist - 12.0))  # strook 2-12 m langs het water; daarbuiten duur
    cost = cost + 20.0 * np.maximum(slope - 0.15, 0.0)          # steiler dan 15 % duur (dijktalud bij de Dijkpoort: 37 %, 2026-12-09)
    s = (px(START)[1] - y0, px(START)[0] - x0)
    e = (px(END)[1] - y0, px(END)[0] - x0)
    rr, cc = np.ogrid[:free.shape[0], :free.shape[1]]
    for p in (s, e):                                            # brughoofd en stoep liggen zelf aan het water
        free |= ((rr - p[0]) ** 2 + (cc - p[1]) ** 2 <= 400) & ~wat
    best = {s: 0.0}
    came = {}
    pq = [(0.0, s)]
    nb = [(-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1), (-1, -1, 1.414), (-1, 1, 1.414), (1, -1, 1.414), (1, 1, 1.414)]
    while pq:
        c, cur = heapq.heappop(pq)
        if cur == e:
            break
        if c > best.get(cur, 1e18):
            continue
        for dy, dx, w in nb:
            n = (cur[0] + dy, cur[1] + dx)
            if not (0 <= n[0] < free.shape[0] and 0 <= n[1] < free.shape[1]) or not free[n]:
                continue
            nc = c + w * cost[n]
            if nc < best.get(n, 1e18):
                best[n] = nc
                came[n] = cur
                heapq.heappush(pq, (nc, n))
    if e not in came:
        sys.exit("geen droge route gevonden")
    path = [e]
    while path[-1] != s:
        path.append(came[path[-1]])
    path.reverse()

    def clear(a, b):
        n = int(np.hypot(b[0] - a[0], b[1] - a[1])) + 1
        for t in np.linspace(0, 1, n):
            p = (int(round(a[0] + (b[0] - a[0]) * t)), int(round(a[1] + (b[1] - a[1]) * t)))
            near_end = min(np.hypot(p[0] - q[0], p[1] - q[1]) for q in (s, e)) < 20.0
            if not free[p] or (dist[p] > 12.0 and not near_end):   # langs de oever blijven (behalve bij brug en stoep)
                return False
        return True

    def dry(a, b):
        n = int(np.hypot(b[0] - a[0], b[1] - a[1])) + 1
        return all(free[int(round(a[0] + (b[0] - a[0]) * t)), int(round(a[1] + (b[1] - a[1]) * t))] for t in np.linspace(0, 1, n))

    # Douglas-Peucker (4 m): volgt de oever, maar met stukken van tientallen meters. De vorige "zo ver mogelijk rechtdoor"
    # gaf stukjes van 1-3 m waar de looptest (elk stuk vanuit stilstand) nooit op snelheid kwam (2026-12-09).
    def dp(lo, hi, eps=4.0):
        if hi - lo <= 1:
            return [path[lo], path[hi]]
        a, b = np.array(path[lo], float), np.array(path[hi], float)
        ab = b - a
        n = np.hypot(*ab) or 1.0
        best, idx = 0.0, -1
        for k in range(lo + 1, hi):
            d = abs(ab[0] * (path[k][1] - a[1]) - ab[1] * (path[k][0] - a[0])) / n
            if d > best:
                best, idx = d, k
        if best > eps or not dry(path[lo], path[hi]):   # 4 m tolerantie houdt hem al op de oever
            if idx < 0:
                idx = (lo + hi) // 2
            return dp(lo, idx, eps)[:-1] + dp(idx, hi, eps)
        return [path[lo], path[hi]]

    sys.setrecursionlimit(10000)
    simple = dp(0, len(path) - 1)
    # stukjes < 15 m (bochtjes in de oever) samenvoegen met de buren zolang de rechte lijn droog blijft
    changed = True
    while changed:
        changed = False
        for k in range(1, len(simple) - 1):
            a, m, b = simple[k - 1], simple[k], simple[k + 1]
            short = min(np.hypot(m[0] - a[0], m[1] - a[1]), np.hypot(b[0] - m[0], b[1] - m[1])) < 15.0
            if short and dry(a, b):
                del simple[k]
                changed = True
                break
    length = sum(np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(simple, simple[1:]))
    pts = [ue(c + x0, r + y0) for r, c in simple]
    if "--png" in sys.argv:
        out = sys.argv[sys.argv.index("--png") + 1]
        im = Image.open(T / "preview.png").convert("RGB").crop(WIN)
        d = ImageDraw.Draw(im)
        d.line([(c, r) for r, c in simple], fill=(255, 0, 0), width=2)
        im.save(out)
    print(f"# {len(pts)} punten, {length:.0f} m", file=sys.stderr)
    if "--ps" in sys.argv:
        print(", ".join(f"@({x}.0, {y}.0)" for x, y in pts))
    else:
        for x, y in pts:
            print(x, y)


if __name__ == "__main__":
    main()
