"""Vloer van de holle kerk (2026-12-01): plavuizen met zerken; gebruikt door hattem_church_hollow.py.

Bron: de lijst van 1917 noemt grafzerken uit de 16e-18e eeuw; welke er in 1535 al lagen is onbekend. Plek, aantal, maten en
tekens zijn dus verzonnen (❓). Bewust geen namen, teksten, jaartallen of echte wapens: alleen een rand en een eenvoudig
teken (kruis, ruit, ring of niets), vaak weggesleten. De zerken liggen oost-west, in rijen.
De zerken steken 4 mm boven de plavuizen uit en het reliëf nog eens 1-3 mm; de botsing blijft de vlakke vloer.
Eigen toevalsgetallen, zodat de buitenkant van de kerk gelijk blijft.
"""
import math
import random

SEED = 15351
RISE, SLAB_T = 0.004, 0.06


def rect(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def slab_marks(rng, u, v, L, B):
    """Reliëf op een zerk: lijst van (vlakke vorm, hoogte)."""
    wear = rng.random()                              # 1 = helemaal weggesleten
    if wear > 0.82:
        return []
    h = 0.003 * (1 - wear) + 0.0008
    e, w = 0.09, 0.022                               # rand: afstand en breedte
    a, b = L / 2 - e, B / 2 - e
    out = [rect(u - a, u + a, v - b, v - b + w), rect(u - a, u + a, v + b - w, v + b),
           rect(u - a, u - a + w, v - b + w, v + b - w), rect(u + a - w, u + a, v - b + w, v + b - w)]
    kind = rng.choice(("kruis", "kruis", "ruit", "ring", "niets"))
    if kind == "kruis":
        s = 0.030
        out += [rect(u - 0.45, u + 0.40, v - s, v + s), rect(u - 0.24, u - 0.24 + 2 * s, v - 0.2, v - s),
                rect(u - 0.24, u - 0.24 + 2 * s, v + s, v + 0.2)]
    elif kind == "ruit":
        for k in range(4):                           # vier balkjes in een ruit
            p = [(u + 0.26 * math.cos(q * math.pi / 2), v + 0.20 * math.sin(q * math.pi / 2)) for q in (k, k + 1)]
            i = [(u + (x - u) * 0.82, v + (y - v) * 0.82) for x, y in p]
            out.append([p[0], p[1], i[1], i[0]])
    elif kind == "ring":
        for k in range(16):
            q0, q1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
            out.append([(u + r * math.cos(q), v + r * math.sin(q)) for r, q in ((0.2, q0), (0.2, q1), (0.165, q1), (0.165, q0))])
    return [(p, h) for p in out]


def layout(areas, pillars, pillar_r, keep_free):
    """Zerken in rijen per gebied (u0, u1, v0, v1, kans); geeft (u, v, lengte, breedte)."""
    rng = random.Random(SEED)
    slabs = []
    for u0, u1, v0, v1, chance in areas:
        v = v0 + 0.15
        while v < v1 - 0.75:
            B = min(rng.uniform(0.82, 1.08), v1 - 0.1 - v)
            u = u0 + rng.uniform(0.15, 1.4)
            while True:
                L = rng.uniform(1.75, 2.15)
                if u + L > u1 - 0.1:
                    break
                cu, cv = u + L / 2, v + B / 2
                near = any(abs(cu - pu) < L / 2 + pillar_r + 0.06 and abs(cv - pv) < B / 2 + pillar_r + 0.06 for pu, pv in pillars)
                taken = any(cu + L / 2 > a and cu - L / 2 < b and cv + B / 2 > c and cv - B / 2 < d for a, b, c, d in keep_free)
                if not near and not taken and rng.random() < chance:
                    slabs.append((cu, cv, L, B))
                u += L + rng.choice((0.03, 0.03, rng.uniform(0.2, 1.3)))
            v += B + rng.choice((0.03, 0.22, 0.44))
    return slabs


def check(slabs, pillars, pillar_r, inside):
    """Geen overlap, niet onder een pijler en helemaal binnen een ruimte. inside(u, v) -> bool."""
    bad = {"overlap": 0, "pijler": 0, "buiten": 0}
    for i, (u, v, L, B) in enumerate(slabs):
        for x, y, m, w in slabs[:i]:
            bad["overlap"] += abs(u - x) < (L + m) / 2 - 1e-6 and abs(v - y) < (B + w) / 2 - 1e-6
        for pu, pv in pillars:
            dx, dy = max(abs(pu - u) - L / 2, 0), max(abs(pv - v) - B / 2, 0)
            bad["pijler"] += math.hypot(dx, dy) < pillar_r
        bad["buiten"] += not all(inside(u + a * L / 2, v + b * B / 2) for a in (-1, 0, 1) for b in (-1, 0, 1))
    print(f"[EW] zerken: {len(slabs)} stuks, fouten {bad} -> {'goed' if slabs and not any(bad.values()) else 'NIET GOED'}")
    return bool(slabs) and not any(bad.values())


def build(g, slabs, floor_z, mat, mark_mat, prism):
    rng = random.Random(SEED + 1)
    marks = 0
    for u, v, L, B in slabs:
        top = floor_z + RISE
        g.add(mat, prism(rect(u - L / 2, u + L / 2, v - B / 2, v + B / 2), top - SLAB_T, top))
        for plan, h in slab_marks(rng, u, v, L, B):
            area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(plan, plan[1:] + plan[:1]))
            g.add(mark_mat, prism(plan if area > 0 else plan[::-1], top - 0.002, top + h))      # donkerder: anders onzichtbaar
            marks += 1
    return marks
