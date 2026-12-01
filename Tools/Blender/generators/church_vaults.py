"""Gewelven voor de holle Sint-Andreaskerk (2026-12-01); gebruikt door hattem_church_hollow.py.

Bron (docs/research/KERK_INTERIEUR_1535.md): kruisribgewelven over schip, zijbeuken en noordkapel, netgewelven over koor en
zuidkapel (lijst 1917; of ze er in 1535 allemaal al waren is onzeker). Hoogtes, ribben en het netpatroon zijn eigen
aannames (❓).

Alle kappen hebben dezelfde spitse doorsnede h(x): x = 0 in het midden (kruin), x = 1 bij de muur (geboorte).
- Cross: kruisgewelf over een rechthoek; hoogte uit min(|s|, |t|), dus de graten lopen precies over de diagonalen.
- Net: spits tongewelf dat tegen een 3/8-sluiting eindigt, met steekkappen (smaller naar binnen) boven de vensters en
  ribben in een net. De ribben beginnen tussen de steekkappen en snijden ze niet.
De kappen zijn open vellen met de voorkant naar beneden, net onder de vlakke plafonds; aan de muurkant lopen ze er iets in.
"""
import math

import bmesh
from mathutils import Vector


def h(x):
    x = min(max(abs(x), 0.0), 1.0)
    return math.sqrt(max((4.0 - (1.0 + x) ** 2) / 3.0, 0.0))


def h_inverse(y):
    """x waarvoor h(x) = y."""
    return math.sqrt(max(4.0 - 3.0 * y * y, 0.0)) - 1.0


class Cross:
    def __init__(self, name, u0, u1, v0, v1, zs, zc, walls="", clip=None):
        self.clip = clip                     # (u van, u tot): kap en ribben eindigen hier (in de muur, niet erbuiten)
        self.name, self.zs, self.zc, self.walls = name, zs, zc, walls        # walls: zijden die in een muur doorlopen (wezn)
        self.um, self.vm, self.a, self.b = (u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2
        self.box = (u0, u1, v0, v1)

    def has(self, u, v, eps=0.06):
        u0, u1, v0, v1 = self.box
        return u0 - eps <= u <= u1 + eps and v0 - eps <= v <= v1 + eps

    def z(self, u, v):
        return self.zs + (self.zc - self.zs) * h(min(abs(u - self.um) / self.a, abs(v - self.vm) / self.b))

    def sheet(self, n=14):
        base = [math.sin(math.pi / 2 * k / n) for k in range(-n, n + 1)]
        su = ([-1.03] if "w" in self.walls else []) + base + ([1.03] if "e" in self.walls else [])
        sv = ([-1.03] if "z" in self.walls else []) + base + ([1.03] if "n" in self.walls else [])
        bm = bmesh.new()
        lo, hi = self.clip or (-1e9, 1e9)
        us = [self.um + s * self.a for s in su]
        if self.clip:                                  # rijen buiten de grens weg, een rij precies op de grens erbij
            keep = sorted({u for u in us if lo < u < hi} | {u for u in (lo, hi) if min(us) < u < max(us)})
            us, su = keep, [(u - self.um) / self.a for u in keep]
        g = [[bm.verts.new((u, self.vm + t * self.b, self.z(u, self.vm + t * self.b))) for t in sv] for u in us]
        for i in range(len(su) - 1):
            for j in range(len(sv) - 1):
                a, b, c, d = g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j]      # met de klok mee = voorkant omlaag
                if (su[i] + su[i + 1]) * (sv[j] + sv[j + 1]) > 0:                    # splitsing langs de graat
                    bm.faces.new((a, b, c))
                    bm.faces.new((a, c, d))
                else:
                    bm.faces.new((a, b, d))
                    bm.faces.new((b, c, d))
        return bm

    def rib_lines(self):
        u0, u1, v0, v1 = self.box
        out = [((u0, v0), (u1, v1), 0.18), ((u0, v1), (u1, v0), 0.18)]                # kruisribben
        if self.clip:                                  # afkappen op de lijn zelf (de rib volgt dan nog steeds de graat)
            lo, hi = self.clip

            def cut(p, q):
                f = [0.0, 1.0]
                for lim in (lo, hi):
                    if (p[0] - lim) * (q[0] - lim) < 0:
                        k = (lim - p[0]) / (q[0] - p[0])
                        f[0 if (p[0] < lo if lim == lo else p[0] > hi) else 1] = k
                return tuple((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k) for k in f)
            out = [(*cut(a, b), w) for a, b, w in out]
        if "w" not in self.walls:
            out.append(((u0, v0), (u0, v1), 0.28))                                  # gordelboog
        return out

    def bosses(self):
        return [(self.um, self.vm)]


class Net:
    def __init__(self, name, u0, uc, vc, r, zs, zc, lunettes, lines, fixed_depth=None):
        """lunettes: (punt op de muur, normaal naar buiten, breedte, tophoogte); lines: ribben in het vlak.
        Een steekkap moet eindigen waar de ton net zo hoog is als zijn top (afstand D van de muur). Hield hij eerder op
        (vaste diepte 1,4-1,9 m, tot 2026-12-01), dan bleef er een trapje over boven het raam. Hij wordt daarom smaller
        tot 2 x D en is bij D vanzelf verdwenen. fixed_depth: alleen om die oude fout te testen."""
        lunettes = [(p, n, w, apex, fixed_depth or 2.0 * r * (1.0 - h_inverse((apex - zs) / (zc - zs))))
                    for p, n, w, apex in lunettes]
        self.name, self.u0, self.uc, self.vc, self.r, self.zs, self.zc = name, u0, uc, vc, r, zs, zc
        self.lunettes, self.lines = lunettes, lines
        k = math.sqrt(0.5)
        self.normals = [(0, 1), (0, -1), (1, 0), (k, k), (k, -k)]

    def x(self, u, v):
        return max(((u - self.uc) * nu + (v - self.vc) * nv) / self.r for nu, nv in self.normals)

    def has(self, u, v, eps=0.06):
        return u >= self.u0 - eps and self.x(u, v) <= 1.0 + eps / self.r

    def z(self, u, v):
        best = self.zs + (self.zc - self.zs) * h(max(self.x(u, v), 0.0))
        for (pu, pv), (nu, nv), w, apex, depth in self.lunettes:
            du, dv = u - pu, v - pv
            d, t = -(du * nu + dv * nv), -du * nv + dv * nu
            half = w / 2 * (1.0 - max(d, 0.0) / depth)
            if d < depth and abs(t) < half:
                best = max(best, self.zs + (apex - self.zs) * h(t / half))
        return best

    def over(self, u, v):
        """> 0 waar een steekkap boven de ton uitkomt; overal doorlopend, dus de rand is precies te vinden."""
        ton = self.zs + (self.zc - self.zs) * h(max(self.x(u, v), 0.0))
        return self.z(u, v) - ton if self.z(u, v) > ton + 1e-5 else self.side(u, v) - ton - 1e-5

    def side(self, u, v):
        return self.zs                               # hoogte van een steekkap op zijn rand (h = 0)

    def edge_point(self, p, q):
        """Punt tussen p (binnen een steekkap) en q (erbuiten) op de rand, door halveren."""
        for _ in range(24):
            m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            if self.over(*m) > 0:
                p = m
            else:
                q = m
        return q

    def sheet(self, step=0.12):
        bm = bmesh.new()
        nu = math.ceil((self.uc + self.r + 0.1 - self.u0 + 0.05) / step)
        nv = math.ceil((2 * self.r + 0.2) / step)
        verts = {}

        def vert(i, j):
            if (i, j) not in verts:
                u, v = self.u0 - 0.05 + i * step, self.vc - nv * step / 2 + j * step
                verts[i, j] = bm.verts.new((u, v, self.z(u, v)))
            return verts[i, j]

        def near(i, j):
            return self.has(self.u0 - 0.05 + i * step, self.vc - nv * step / 2 + j * step, 0.05)
        for i in range(nu):
            for j in range(nv):
                if any(near(a, b) for a in (i, i + 1) for b in (j, j + 1)):
                    bm.faces.new((vert(i, j), vert(i, j + 1), vert(i + 1, j + 1), vert(i + 1, j)))
        # driehoeken die de rand van een steekkap kruisen, precies op die rand splitsen (anders een kartelrand, 2026-12-01)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        out = bmesh.new()
        new, cuts = {}, {}

        def copy(v):
            if v not in new:
                new[v] = out.verts.new(v.co)
            return new[v]

        def cut(a, b):                               # a binnen, b buiten
            key = (a, b)
            if key not in cuts:
                u, v = self.edge_point((a.co.x, a.co.y), (b.co.x, b.co.y))
                cuts[key] = out.verts.new((u, v, self.z(u, v)))
            return cuts[key]
        inside = {v: self.over(v.co.x, v.co.y) > 0 for v in bm.verts}
        for f in bm.faces:
            vs = list(f.verts)
            n_in = sum(inside[v] for v in vs)
            if n_in in (0, 3):
                out.faces.new([copy(v) for v in vs])
                continue
            while inside[vs[0]] != (n_in == 1) or inside[vs[1]] == inside[vs[0]] or inside[vs[2]] == inside[vs[0]]:
                vs = vs[1:] + vs[:1]                 # vs[0] = het hoekpunt dat alleen staat
            a, b, c = vs
            pab = cut(a, b) if inside[a] else cut(b, a)
            pac = cut(a, c) if inside[a] else cut(c, a)
            out.faces.new((copy(a), pab, pac))
            out.faces.new((pab, copy(b), copy(c)))
            out.faces.new((pab, copy(c), pac))
        bm.free()
        return out

    def rib_lines(self):
        return [(a, b, 0.17) for a, b in self.lines]

    def bosses(self):
        return [(self.uc, self.vc)]


def add_rib(g, mat, vault, a, b, width, hull, n=18):
    """Rib langs het gewelf boven de lijn a -> b, hangt ~0,16 m onder de kap. hull(punten) -> bmesh."""
    direction = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized()
    side = Vector((-direction.y, direction.x, 0))
    pts = []
    for k in range(n + 1):
        f = 0.5 - 0.5 * math.cos(math.pi * k / n)                  # fijner bij de uiteinden (daar is de kap steil)
        u, v = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        pts.append(Vector((u, v, vault.z(u, v))))
    for p, q in zip(pts, pts[1:]):
        t = (q - p)
        if t.length < 1e-4:
            continue
        t.normalize()
        inward = side.cross(t)                                     # bij de kruin recht omlaag, bij de geboorte naar binnen
        if side.cross(direction).z > 0:
            inward = -inward
        e = t * 0.015                                              # kleine overlap, geen naden
        ring = []
        for c in (p - e, q + e):
            ring += [c - inward * 0.05 + side * width / 2, c - inward * 0.05 - side * width / 2,
                     c + inward * 0.08 + side * width / 2, c + inward * 0.08 - side * width / 2,
                     c + inward * 0.16 + side * width / 5, c + inward * 0.16 - side * width / 5]
        g.add(mat, hull(ring))


def build(g, vaults, kalk, stone, hull, prism):
    """Kappen (kalk), ribben en sluitstenen (zandsteen) toevoegen. Geeft het aantal ribben terug."""
    count = 0
    for vt in vaults:
        g.p.add(kalk, vt.sheet(), uv=True, recalc=False)           # open vel: normalen niet laten gokken
        for a, b, width in vt.rib_lines():
            add_rib(g, stone, vt, a, b, width, hull)
            count += 1
        for u, v in vt.bosses():
            z = vt.z(u, v)
            plan = [(u + 0.24 * math.cos(math.pi / 8 + k * math.pi / 4), v + 0.24 * math.sin(math.pi / 8 + k * math.pi / 4))
                    for k in range(8)]
            g.add(stone, prism(plan, z - 0.24, z - 0.02))
    return count


def check_steps(vaults, step=0.01, limit=0.05):
    """Zoekt trapjes: plekken waar de hoogte van een netgewelf over 1 mm ineens meer dan `limit` (m) verspringt."""
    ok = True
    for vt in vaults:
        if not isinstance(vt, Net):
            continue
        worst, where, n = 0.0, None, 0
        for p, nrm, w, apex, depth in vt.lunettes:
            d = 0.15                                 # dicht bij de muur is de kap vanzelf heel steil
            while d < vt.r:
                for t in (-0.3, -0.1, -0.02, 0.0, 0.02, 0.1, 0.3):
                    u, v = p[0] - nrm[0] * d - nrm[1] * t, p[1] - nrm[1] * d + nrm[0] * t
                    jump = abs(vt.z(u, v) - vt.z(u - nrm[0] * 0.001, v - nrm[1] * 0.001))
                    n += jump > limit
                    if jump > worst:
                        worst, where = jump, (round(u, 2), round(v, 2))
                d += 0.001
        ok = ok and n == 0
        print(f"[EW] trapjes {vt.name}: grootste sprong {worst * 100:.1f} cm bij {where}, {n} plekken -> {'goed' if n == 0 else 'NIET GOED'}")
    return ok


def check_windows(vaults, windows, wall, arch_top):
    """Blijft elk venster helemaal onder de kap? windows: (punt buiten, normaal, breedte, begin van de boog, soort)."""
    bad, tested, least = [], 0, (9.9, None)
    for p, n, w, spring, kind in windows:
        ln = math.hypot(*n)
        nu, nv = n[0] / ln, n[1] / ln
        base = (p[0] - nu * (wall + 0.02), p[1] - nv * (wall + 0.02))
        vt = [v for v in vaults if v.has(*base)]
        # hoge en lage ruimtes liggen niet boven elkaar: er hoort precies een gewelf te zijn (op een grens: het hoogste)
        if not vt:
            bad.append((p, "geen gewelf gevonden"))
            continue
        tested += 1
        for k in range(-20, 21):
            t = w / 2 * k / 20
            u, v = base[0] - nv * t, base[1] + nu * t
            room = [q.z(u, v) for q in vt if q.has(u, v)]
            gap = (max(room) if room else -9.9) - arch_top(t, w, spring, kind)
            if gap < least[0]:
                least = (gap, p)
            if gap < 0.0:
                bad.append((p, round(t, 2), round(gap, 2)))
                break
    print(f"[EW] gewelven: {tested} van {len(windows)} vensters nagerekend, kleinste ruimte {least[0] * 100:.0f} cm bij "
          f"{least[1]}; afgedekt: {bad or 'geen'}")
    return not bad
