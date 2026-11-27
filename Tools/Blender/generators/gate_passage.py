"""Doorgang van een stadspoort om te beleven (roadmap "Poorten v4" punt 5, 2026-11-15).

Gebruikt door hattem_gates_1535.py (vijf poorten) en hattem_dijkpoort.py. Volgens
docs/research/POORTEN_1535_VERGELIJKING.md (A6):
- kruisribben van zandsteen onder het spitsboogtongewelf, op consoles, met een sluitsteen per travee
  (Hoenwaard 1468 "gewelfd en bevloerd" ✅ [P1]; Sassenpoort kruisgewelf met sluitsteen ✅ [P2]);
- een deur naar de trap in één zijwand (Dijkpoort: trap in de muurdikte ✅ [P5]; Gentpoort: wenteltrap ✅ [P10]);
- schietgaten in de zijwanden (Broederpoort ✅ [P6]);
- een nis met een stenen bank voor de wacht (❓; om te schuilen bij regen en de wacht te spreken).

Alles valt tussen de deuren (stadszijde, die draaien de doorgang in) en de valheksleuf (veldzijde).
Lokaal: X = de doorgang naar buiten, Y = langs de muur, Z = omhoog (zoals de poortgeneratoren).
"""
import math

from church_kit_v1 import arc_bar, arch_profile, bm_box, bm_hull, profile_prism, wall_frame

DOOR_CLEAR = 1.7      # vrije ruimte achter de deuren (een vleugel is 1,6 m breed)
SLOT_CLEAR = 0.35     # vrije ruimte voor de valheksleuf
NICHE_W, NICHE_D = 1.8, 0.6


def vault_point(pw, spring, x, y, drop=0.0):
    """Punt op het spitsboogtongewelf boven (x, y), plus de normaal naar binnen (omlaag/naar het midden)."""
    ay = min(abs(y), pw / 2 - 1e-4)
    z = spring + math.sqrt(max(pw * pw - (ay + pw / 2) ** 2, 0.0))
    s = 1.0 if y >= 0 else -1.0
    ny, nz = (-(pw / 2) - ay) / pw * s, (spring - z) / pw       # naar het middelpunt van de boog (aan de andere kant)
    return (x + 0.0, y + ny * drop, z + nz * drop), (0.0, ny, nz)


def rib(g, pts, nrms, lats, w, h, mat="MI_Zandsteen"):
    """Rib langs een rij punten op het gewelf: breedte w (opzij), dikte h (naar binnen); 2 cm in het gewelf."""
    def corners(p, n, l):
        return [(p[0] + l[0] * a * w / 2 + n[0] * d, p[1] + l[1] * a * w / 2 + n[1] * d, p[2] + l[2] * a * w / 2 + n[2] * d)
                for a in (-1, 1) for d in (-0.03, h)]
    for i in range(len(pts) - 1):
        g.add(mat, bm_hull(corners(pts[i], nrms[i], lats[i]) + corners(pts[i + 1], nrms[i + 1], lats[i + 1])))


def _console(g, x, side, pw, spring):
    """Console (kraagsteen) onder de aanzet van de ribben, tegen de zijwand; kleiner in een smalle doorgang."""
    y, k = side * pw / 2, min(1.0, pw / 3.2)
    g.add("MI_Zandsteen", bm_hull([(x + a * 0.2 * k, y, spring + 0.08) for a in (-1, 1)] +
                                  [(x + a * 0.2 * k, y - side * 0.24 * k, spring + 0.08) for a in (-1, 1)] +
                                  [(x + a * 0.14 * k, y - side * 0.2 * k, spring - 0.25 * k) for a in (-1, 1)] +
                                  [(x + a * 0.1 * k, y, spring - 0.55 * k) for a in (-1, 1)]))


def _keystone(g, x, pw, spring):
    crown = vault_point(pw, spring, x, 0.0)[0][2]
    ring = [(x + 0.24 * math.cos(a), 0.24 * math.sin(a)) for a in (i * math.pi / 4 for i in range(8))]
    g.add("MI_Zandsteen", bm_hull([(u, v, crown + 0.02) for u, v in ring] + [(u, v, crown - 0.2) for u, v in ring] +
                                  [(x, 0.0, crown - 0.3)]))


def _wall(side, x, pw):
    """Frame op de zijwand van de doorgang: normaal de doorgang in, t loopt langs X (aan beide kanten +X)."""
    if side > 0:
        return wall_frame((x, pw / 2), (0, -1))
    return lambda t, d, z, _f=wall_frame((x, -pw / 2), (0, 1)): _f(-t, d, z)


def _stair_door(g, op, side, x, pw, w=0.9, spring=1.95, depth=0.75):
    f = _wall(side, x, pw)
    prof = arch_profile(w, 0.0, spring, "spits", 8)
    op._cutter(profile_prism(f, prof, 0.3, -depth), "MI_Zandsteen")
    arc_bar(g, f, arch_profile(w + 0.2, 0.0, spring, "spits", 8)[2:], 0.04, -0.03, 0.2, "MI_Zandsteen")   # (zie _niche)
    g.add("MI_Eiken", profile_prism(f, prof, -depth + 0.1, -depth + 0.03, 0.99))
    for z in (0.35, 1.55):                                         # twee ijzeren gehengen
        g.add("MI_IJzer", bm_hull([f(t, d, zz) for t in (-w / 2 + 0.02, w * 0.25) for d in (-depth + 0.1, -depth + 0.115)
                                   for zz in (z, z + 0.06)]))
    frame = prof[1:] + [prof[0]]
    for (t0, z0), (t1, z1) in zip(frame, frame[1:]):              # zandstenen omlijsting
        ln = math.hypot(t1 - t0, z1 - z0) or 1.0
        nt, nz = (z1 - z0) / ln * 0.11, -(t1 - t0) / ln * 0.11     # naar buiten
        g.add("MI_Zandsteen", bm_hull([f(t + a * nt, d, z + a * nz) for t, z in ((t0, z0), (t1, z1))
                                       for a in (0.0, 1.0) for d in (0.03, -0.12)]))
    # drempel: een versleten zandstenen trede in de deuropening
    g.add("MI_Zandsteen", bm_hull([f(t, d, z) for t in (-w / 2, w / 2) for d in (0.05, -depth + 0.1) for z in (-0.1, 0.1)]))


def _slit(g, op, side, x, pw, z0=1.15, z1=2.15, splay=0.4, depth=1.0):
    """Schietgat: een uitgeschuinde inham (smal en hoog, schuine dorpel) die overgaat in een smalle sleuf die diep
    de muur in loopt; achterin donker. (v1 was een brede ondiepe kast: oogde als een lege nis.)"""
    f = _wall(side, x, pw)
    op._cutter(bm_hull([f(t, 0.3, z) for t in (-0.27, 0.27) for z in (z0 - 0.35, z1 + 0.25)] +
                       [f(t, 0.0, z) for t in (-0.25, 0.25) for z in (z0 - 0.3, z1 + 0.22)] +
                       [f(t, -splay, z) for t in (-0.05, 0.05) for z in (z0, z1)]), "MI_Zandsteen")
    op._cutter(bm_hull([f(t, d, z) for t in (-0.05, 0.05) for d in (-splay + 0.05, -depth) for z in (z0, z1)]),
               "MI_Zandsteen")
    g.add("MI_GlasInLood", bm_hull([f(t, d, z) for t in (-0.07, 0.07) for d in (-depth + 0.03, -depth + 0.01)
                                    for z in (z0 - 0.02, z1 + 0.02)]))       # donker: de schacht loopt verder


def niche_size(spring):
    """Breedte en aanzet van de nis: de spitsboog van de nis moet onder de aanzet van het gewelf blijven."""
    ns = min(1.75, spring - 1.4)
    return min(NICHE_W, (spring - 0.15 - ns) / 0.866), ns


def _niche(g, op, side, x, pw, spring):
    """Nis met een stenen bank en een eiken zitplank; geeft de collision-blokken van de bank terug."""
    f = _wall(side, x, pw)
    (w, ns), d = niche_size(spring), NICHE_D
    op._cutter(profile_prism(f, arch_profile(w, 0.0, ns, "spits", 10), 0.3, -d), "MI_Baksteen_Groot")
    # zandstenen boogrand over de snijrand (2026-11-27, feedback 12: langs de boog van de nis liep een stippellijn van
    # licht = haarscheurtjes in de boolean-rand; de grote poortbogen hebben al zo'n rand en geen naad)
    arc_bar(g, f, arch_profile(w + 0.2, 0.0, ns, "spits", 10)[2:], 0.04, -0.03, 0.2, "MI_Zandsteen")
    # achterwand: de naad zat achterin (gewelfje tegen de achterwand); een bakstenen plaat iets groter dan de nis, 3 cm
    # voor de snijwand, dekt hem af (randen verdwijnen in het metselwerk)
    g.add("MI_Baksteen_Groot", profile_prism(f, arch_profile(w + 0.12, 0.0, ns + 0.06, "spits", 10), -d + 0.03, -d - 0.04))
    bench = [f(t, dd, z) for t in (-w / 2, w / 2) for dd in (-d, 0.08) for z in (0.0, 0.4)]
    g.add("MI_Zandsteen", bm_hull(bench))
    g.add("MI_Eiken", bm_hull([f(t, dd, z) for t in (-w / 2 + 0.04, w / 2 - 0.04) for dd in (-d + 0.04, 0.12)
                               for z in (0.4, 0.46)]))
    return [bm_hull([f(t, dd, z) for t in (-w / 2, w / 2) for dd in (-d, 0.12) for z in (0.0, 0.46)])]


def plan(door_x, slot_x, pw=3.2, nw=NICHE_W):
    """Welke onderdelen er in de doorgang passen, met de x-posities. Een deurvleugel is pw/2 breed en draait de
    doorgang in, dus de vrije ruimte begint pw/2 + 0,1 achter de deuren."""
    x_lo, x_hi = door_x + min(DOOR_CLEAR, pw / 2 + 0.1), slot_x - SLOT_CLEAR
    span = x_hi - x_lo
    bays = max(1, round(span / 2.6))
    edges = [x_lo + span * i / bays for i in range(bays + 1)]
    feats = []                     # (soort, kant, x); kant = +1/-1, de trap komt op stair_side
    if span >= 3.6:                # deur naar de trap, nis met bank tegenover, schietgaten ernaast
        feats += [("door", 1, x_lo + 0.75), ("niche", -1, x_lo + 0.25 + nw / 2), ("slit", 1, x_hi - 0.5),
                  ("slit", -1, x_hi - 0.5)]
        if span >= 6.0:
            feats += [("slit", 1, (x_lo + x_hi) / 2 + 0.6), ("niche", -1, x_hi - 1.6 - nw / 2)]
    elif span >= 2.4:
        feats += [("door", 1, x_lo + 0.6), ("niche", -1, (x_lo + x_hi) / 2)]
    else:
        feats += [("slit", 1, (x_lo + x_hi) / 2), ("slit", -1, (x_lo + x_hi) / 2)]
    return edges, feats


def build_passage(g, op, door_x, slot_x, hx, hy, pw, spring, z_top, stair_side=1, plinth=0.0):
    """Zet ribben, consoles, sluitstenen, trapdeur, nis(sen) en schietgaten in de doorgang.
    Geeft de collision van de twee zijmuren terug (gesplitst rond de nissen) plus die van de banken."""
    nw, ns = niche_size(spring)
    edges, feats = plan(door_x, slot_x, pw, nw)
    n = 24
    # gordelbogen op de traveegrenzen, kruisribben per travee
    for x in edges:
        pts, nrms = zip(*[vault_point(pw, spring, x, -pw / 2 + pw * i / n) for i in range(n + 1)])
        k = min(1.0, pw / 3.2)
        rib(g, pts, nrms, [(1, 0, 0)] * len(pts), 0.26 * k, 0.17 * k)
        for side in (-1, 1):
            _console(g, x, side, pw, spring)
    for x0, x1 in zip(edges, edges[1:]):
        for y0 in (-pw / 2, pw / 2):
            pts, nrms, lats = [], [], []
            dx, dy = x1 - x0, -2 * y0
            ln = math.hypot(dx, dy)
            lat = (-dy / ln, dx / ln, 0.0)
            for i in range(n + 1):
                s = i / n
                p, nr = vault_point(pw, spring, x0 + dx * s, y0 + dy * s)
                pts.append(p), nrms.append(nr), lats.append(lat)
            rib(g, pts, nrms, lats, 0.18 * k, 0.13 * k)
        _keystone(g, (x0 + x1) / 2, pw, spring)

    extra, recess = [], {1: [], -1: []}
    for kind, s, x in feats:
        side = s * stair_side
        if kind == "door":
            _stair_door(g, op, side, x, pw)
        elif kind == "slit":
            _slit(g, op, side, x, pw)
        else:
            extra += _niche(g, op, side, x, pw, spring)
            recess[side].append((x - nw / 2, x + nw / 2))

    ucx = []
    for side in (1, -1):                                   # zijmuur, met een inham waar een nis zit (zitten kan)
        y_in, y_out = side * pw / 2, side * hy
        xs = [-hx] + [v for r in sorted(recess[side]) for v in r] + [hx]
        for i in range(0, len(xs) - 1, 2):
            ucx.append(bm_box(xs[i], xs[i + 1], *sorted((y_in, y_out)), plinth, z_top))
        for a, b in sorted(recess[side]):
            ucx.append(bm_box(a, b, *sorted((y_in + side * NICHE_D, y_out)), plinth, z_top))
            ucx.append(bm_box(a, b, *sorted((y_in, y_in + side * NICHE_D)), ns + 0.5 * nw, z_top))   # boven de nis
    return ucx + extra, feats
