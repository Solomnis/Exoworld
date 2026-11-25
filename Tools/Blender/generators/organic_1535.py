"""Organische bouwstenen voor rekwisieten v3 (2026-11-16): gehakte balken, ronde palen, duigen, hoepels, getwijnd touw,
plankjes, spijkers en vlechtwerk. Elke functie geeft een bmesh met UV's terug (toevoegen met uv="keep").

Gebruikt door props_1535.py en market_1535.py (rekwisieten v3). Dezelfde aanpak als hattem_bridges.py v3:
hout = MI_Eikenbalk (nerf langs V, U binnen één strook van 0,25 m), vormen licht krom/taps, alles met een eigen zaad
(rng_for(naam)) zodat een asset bij elke run hetzelfde uitvalt.
"""
import math
import random
import zlib

import bmesh
from mathutils import Vector, noise

TAU = 2 * math.pi
BEAM = "MI_Eikenbalk"
STRIP = 0.25           # m: breedte van één naadvrije strook in de balktextuur (tegel 2 m, 8 stroken)


def rng_for(name, salt=""):
    return random.Random(zlib.crc32(f"{name}{salt}".encode("utf-8")))


def _frame(t, up=None):
    upv = Vector(up) if up else (Vector((0, 0, 1)) if abs(t.z) < 0.95 else Vector((1, 0, 0)))
    s = t.cross(upv).normalized()
    return s, s.cross(t).normalized()


def _strip_u(rng, width):
    return rng.randrange(8) * STRIP + rng.uniform(0.0, max(0.0, STRIP - width))


# --- hout ----------------------------------------------------------------------------------------
def hewn(rng, a, b, w, d, sag=0.0, wob=1.0, up=None, step=0.3):
    """Gehakte balk/plank van a naar b (doorsnede w x d, w langs 'zij', d langs 'boven'): licht krom, taps, getordeerd.
    sag = doorzakking in het midden (m). Zie hattem_bridges.hewn; hier met kleinere afwijkingen voor korte stukken."""
    a, b = Vector(a), Vector(b)
    ln = (b - a).length
    bm = bmesh.new()
    if ln < 1e-3:
        return bm
    t = (b - a) / ln
    s, u = _frame(t, up)
    n = max(2, int(round(ln / step)))
    bow_s = rng.uniform(-1, 1) * min(0.02, 0.008 * ln) * wob
    bow_u = rng.uniform(-1, 1) * min(0.01, 0.004 * ln) * wob - sag
    ph = [rng.uniform(0, 6.28) for _ in range(4)]
    twist = rng.uniform(-1, 1) * 0.04 * wob
    k_w, k_d, taper = rng.uniform(0.95, 1.05), rng.uniform(0.95, 1.05), rng.uniform(-0.05, 0.05) * wob
    uvl = bm.loops.layers.uv.verify()
    rings = []
    for i in range(n + 1):
        f = i / n
        env = math.sin(math.pi * f)
        cs = bow_s * env + 0.003 * wob * math.sin(f * ln * 2.1 + ph[0]) * env
        cu = bow_u * env + 0.002 * wob * math.sin(f * ln * 2.7 + ph[1]) * env
        ww = w * k_w * (1 + taper * (f - 0.5)) * (1 + 0.04 * math.sin(f * ln * 1.7 + ph[2]) * env)
        dd = d * k_d * (1 + 0.035 * math.sin(f * ln * 1.9 + ph[3]) * env)
        ang = twist * (f - 0.5)
        s2 = s * math.cos(ang) + u * math.sin(ang)
        u2 = u * math.cos(ang) - s * math.sin(ang)
        c0 = a + t * (ln * f) + s * cs + u * cu
        rings.append([bm.verts.new(c0 + s2 * (i_ * ww / 2) + u2 * (j_ * dd / 2))
                      for i_, j_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    v0 = rng.uniform(0.0, 2.0)
    for k in range(4):
        width = w if k % 2 == 0 else d
        u0 = _strip_u(rng, width)
        for i in range(n):
            face = bm.faces.new((rings[i][k], rings[i][(k + 1) % 4], rings[i + 1][(k + 1) % 4], rings[i + 1][k]))
            for loop, (du, dv) in zip(face.loops, ((0, i), (1, i), (1, i + 1), (0, i + 1))):
                loop[uvl].uv = (u0 + du * min(width, STRIP), v0 + dv * ln / n)
    for ring in (list(reversed(rings[0])), rings[-1]):
        face = bm.faces.new(ring)
        for loop, (du, dv) in zip(face.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            loop[uvl].uv = (du * min(w, STRIP), v0 + dv * d)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)       # gesloten blok: richting betrouwbaar
    return bm


def pole(rng, a, b, r, segs=9, taper=0.08, cut=0.04, bow=0.02):
    """Ronde, geschilde paal: straal golft, licht krom, dunner naar boven, kop schuin afgezaagd. UV: nerf langs V."""
    a, b = Vector(a), Vector(b)
    ln = (b - a).length
    bm = bmesh.new()
    if ln < 0.02:
        return bm
    t = (b - a) / ln
    s, u = _frame(t)
    n = max(2, int(round(ln / 0.25)))
    bv = (s * rng.uniform(-1, 1) + u * rng.uniform(-1, 1)) * min(bow, 0.012 * ln)
    ph = [rng.uniform(0, 6.28) for _ in range(2)]
    tx, ty = rng.uniform(-cut, cut), rng.uniform(-cut, cut)
    uvl = bm.loops.layers.uv.verify()
    rings = []
    for i in range(n + 1):
        f = i / n
        c = a + t * (ln * f) + bv * math.sin(math.pi * f)
        ring = []
        for j in range(segs):
            ang = TAU * j / segs
            rr = r * (1 + 0.06 * math.sin(3 * ang + ph[0] + f * 4) + 0.035 * math.sin(5 * ang + ph[1])) * (1 - taper * f)
            off = s * math.cos(ang) * rr + u * math.sin(ang) * rr
            if i == n:
                off += t * (tx * math.cos(ang) + ty * math.sin(ang)) * r / 0.1
            ring.append(bm.verts.new(c + off))
        rings.append(ring)
    u0 = _strip_u(rng, STRIP)
    v0 = rng.uniform(0, 2)
    for i in range(n):
        for j in range(segs):
            k = (j + 1) % segs
            f = bm.faces.new((rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]))
            for loop, (jj, ii) in zip(f.loops, ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))):
                loop[uvl].uv = (u0 + STRIP * 0.95 * jj / segs, v0 + ln * ii / n)
    for ring in (list(reversed(rings[0])), rings[-1]):
        f = bm.faces.new(ring)
        for loop in f.loops:
            p = loop.vert.co - (a if ring is not rings[-1] else b)
            loop[uvl].uv = (u0 + STRIP / 2 + p.dot(s), v0 + p.dot(u))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def nail(rng, p, n=(0, 0, 1), size=0.012):
    """Smeedijzeren spijkerkop (vierkant, iets gedraaid) op punt p, bol naar normaal n."""
    p, n = Vector(p), Vector(n).normalized()
    s, u = _frame(n, up=(0, 0, 1) if abs(n.z) < 0.95 else (1, 0, 0))
    a = rng.uniform(0, 1.5)
    h = size * rng.uniform(0.85, 1.15)
    pts = []
    for i in (-1, 1):
        for j in (-1, 1):
            q = s * (i * math.cos(a) - j * math.sin(a)) * h + u * (i * math.sin(a) + j * math.cos(a)) * h
            pts += [p + q - n * 0.006, p + q * 0.8 + n * 0.006]
    from hattem_church import bm_hull
    bm = bm_hull(pts)
    _planar_uv(bm)
    return bm


def _planar_uv(bm, scale=1.0):
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        nn = f.normal
        ax = max(range(3), key=lambda i: abs(nn[i]))
        ui, vi = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[ax]
        for loop in f.loops:
            loop[uv].uv = (loop.vert.co[ui] * scale, loop.vert.co[vi] * scale)


# --- kuiperswerk -------------------------------------------------------------------------------
def staves(rng, rad, h, n, t=0.018, gap=0.0015, top_jit=0.0, chime=0.0, z0=0.0, rows=8, splay=0.0015, center=(0, 0, 0)):
    """Wand van losse duigen. rad(z) = buitenstraal op hoogte z (0..h). Elke duig: eigen breedte (+-15 %), iets naar
    buiten/binnen (splay), bovenkant ongelijk (top_jit), nerf langs V. chime = hoe ver de duigen boven/onder de bodem
    uitsteken (alleen voor de maat, de bodem leg je zelf). Geeft één bmesh met alle duigen."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.verify()
    cx, cy, cz = center
    widths = [rng.uniform(0.85, 1.15) for _ in range(n)]
    tot = sum(widths)
    th = rng.uniform(0, TAU)
    for i in range(n):
        span = TAU * widths[i] / tot
        a0, a1 = th, th + span
        th = a1
        dr = rng.uniform(-splay, splay)
        ztop = h + rng.uniform(-top_jit, top_jit)
        zbot = z0 + rng.uniform(-0.002, 0.002) if z0 == 0.0 else z0
        cols = 3
        grid = []                                    # [row][col][out/in]
        for k in range(rows + 1):
            z = zbot + (ztop - zbot) * k / rows
            r = rad(max(0.0, min(h, z))) + dr
            row = []
            for c in range(cols + 1):
                g = gap / max(r, 0.05) / 2
                ang = a0 + g + (a1 - a0 - 2 * g) * c / cols
                row.append([bm.verts.new((cx + rr * math.cos(ang), cy + rr * math.sin(ang), cz + z)) for rr in (r, r - t)])
            grid.append(row)
        u0 = _strip_u(rng, STRIP * 0.6)
        v0 = rng.uniform(0, 2)
        wid = (a1 - a0) * rad(h / 2)

        def quad(vs, uvs):
            f = bm.faces.new(vs)
            for loop, q in zip(f.loops, uvs):
                loop[uvl].uv = q
        for k in range(rows):
            zk, zk1 = (ztop - zbot) * k / rows, (ztop - zbot) * (k + 1) / rows
            for c in range(cols):
                uu0, uu1 = u0 + min(wid, STRIP) * c / cols, u0 + min(wid, STRIP) * (c + 1) / cols
                quad((grid[k][c][0], grid[k][c + 1][0], grid[k + 1][c + 1][0], grid[k + 1][c][0]),
                     ((uu0, v0 + zk), (uu1, v0 + zk), (uu1, v0 + zk1), (uu0, v0 + zk1)))          # buiten
                quad((grid[k][c][1], grid[k + 1][c][1], grid[k + 1][c + 1][1], grid[k][c + 1][1]),
                     ((uu0, v0 + zk), (uu0, v0 + zk1), (uu1, v0 + zk1), (uu1, v0 + zk)))          # binnen
            for c, sgn in ((0, 1), (cols, -1)):                                                   # zijkanten (voeg)
                vs = (grid[k][c][1], grid[k][c][0], grid[k + 1][c][0], grid[k + 1][c][1])
                quad(vs if sgn > 0 else tuple(reversed(vs)), ((u0, v0 + zk), (u0 + t, v0 + zk), (u0 + t, v0 + zk1), (u0, v0 + zk1)))
        for c in range(cols):                                                                     # kop en voet
            uu0, uu1 = u0 + min(wid, STRIP) * c / cols, u0 + min(wid, STRIP) * (c + 1) / cols
            quad((grid[rows][c][0], grid[rows][c + 1][0], grid[rows][c + 1][1], grid[rows][c][1]),
                 ((uu0, v0), (uu1, v0), (uu1, v0 + t), (uu0, v0 + t)))
            quad((grid[0][c][0], grid[0][c][1], grid[0][c + 1][1], grid[0][c + 1][0]),
                 ((uu0, v0), (uu0, v0 + t), (uu1, v0 + t), (uu1, v0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)       # elke duig is een gesloten blokje
    return bm


def hoop(rng, rad, z, w, th=0.004, tilt=0.006, seg=28, center=(0, 0, 0)):
    """Band om een vat (ijzer of gespleten wilgenhout): ligt iets scheef (tilt = hoogteverschil in m), volgt rad(z)."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.verify()
    cx, cy, cz = center
    ph = rng.uniform(0, TAU)
    rings = []
    for k, dz in enumerate((-w / 2, w / 2)):
        ring = []
        for i in range(seg):
            a = TAU * i / seg
            zz = z + dz + tilt * math.cos(a - ph)
            r = rad(zz) + 0.0005 + th * (0.6 if k == 0 else 1.0)
            ring.append([bm.verts.new((cx + rr * math.cos(a), cy + rr * math.sin(a), cz + zz)) for rr in (r + th, r)])
        rings.append(ring)
    circ = TAU * rad(z)
    for i in range(seg):
        j = (i + 1) % seg
        u0, u1 = circ * i / seg, circ * (i + 1) / seg
        for vs, uvs in (((rings[0][i][0], rings[0][j][0], rings[1][j][0], rings[1][i][0]), ((u0, 0), (u1, 0), (u1, w), (u0, w))),
                        ((rings[1][i][0], rings[1][j][0], rings[1][j][1], rings[1][i][1]), ((u0, w), (u1, w), (u1, w + th), (u0, w + th))),
                        ((rings[0][i][1], rings[0][j][1], rings[0][j][0], rings[0][i][0]), ((u0, -th), (u1, -th), (u1, 0), (u0, 0))),
                        ((rings[0][i][1], rings[1][i][1], rings[1][j][1], rings[0][j][1]), ((u0, 0), (u0, w), (u1, w), (u1, 0)))):
            f = bm.faces.new(vs)
            for loop, q in zip(f.loops, uvs):
                loop[uvl].uv = q
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def board_disc(rng, r, z, t, n=4, gap=0.002, center=(0, 0, 0), rot=None):
    """Bodem/deksel van n planken over een cirkel (straal r), met kieren en kleine hoogteverschillen."""
    from hattem_church import bm_hull
    bm = bmesh.new()
    rot = rng.uniform(0, math.pi) if rot is None else rot
    cr, sr = math.cos(rot), math.sin(rot)
    edges = [-r] + sorted(rng.uniform(-r + 2 * r * (k + 0.7) / n, -r + 2 * r * (k + 1.3) / n) for k in range(n - 1)) + [r]
    for k in range(n):
        x0, x1 = edges[k] + gap / 2, edges[k + 1] - gap / 2
        dz = rng.uniform(-0.002, 0.002)
        pts = []
        for i in range(9):
            x = x0 + (x1 - x0) * i / 8
            y = math.sqrt(max(r * r - x * x, 0.0)) * 0.995
            for yy in (-y, y):
                for zz in (z - t / 2 + dz, z + t / 2 + dz):
                    pts.append((center[0] + x * cr - yy * sr, center[1] + x * sr + yy * cr, center[2] + zz))
        part = bm_hull(pts)
        _planar_uv(part)
        _merge(bm, part)
    return bm


def _merge(dst, src):
    import bpy
    me = bpy.data.meshes.new("tmp_merge")
    src.to_mesh(me)
    src.free()
    dst.from_mesh(me)
    bpy.data.meshes.remove(me)


def merge(dst, src):
    _merge(dst, src)
    return dst


# --- touw en vlechtwerk ----------------------------------------------------------------------------
def rope(pts, r, strands=3, twist=55.0, sides=8, closed=False):
    """Getwijnd touw/teen langs een polylijn: straal golft met 'strands' strengen die om de as draaien
    (twist = radialen per meter). UV: u rond, v langs het touw (m)."""
    pts = [Vector(p) for p in pts]
    if closed:
        pts = pts + [pts[0]]
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.verify()
    rings, a, acc = [], None, [0.0]
    for i in range(1, len(pts)):
        acc.append(acc[-1] + (pts[i] - pts[i - 1]).length)
    for i, p in enumerate(pts):
        if closed and i in (0, len(pts) - 1):
            d = (pts[1] - pts[-2]).normalized()
        else:
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.orthogonal().normalized() if a is None else (a - d * a.dot(d)).normalized()
        b = d.cross(a)
        ring = []
        for k in range(sides):
            ang = TAU * k / sides
            rr = r * (0.82 + 0.18 * math.cos(strands * ang - twist * acc[i]))
            ring.append(bm.verts.new(p + (a * math.cos(ang) + b * math.sin(ang)) * rr))
        rings.append(ring)
    if closed:                                        # laatste ring = eerste ring (naad dicht)
        for v in rings[-1]:
            bm.verts.remove(v)
        rings[-1] = rings[0]
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(sides):
            f = bm.faces.new((r0[k], r0[(k + 1) % sides], r1[(k + 1) % sides], r1[k]))
            for loop, (kk, ii) in zip(f.loops, ((k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1))):
                loop[uvl].uv = (TAU * r * kk / sides, acc[ii])
    if not closed:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def wicker_wall(rng, r0, r1, h, stakes=16, row_h=0.026, oval=0.04, lean=0.01, seg_per_stake=8, sub=4,
                inner_t=0.014, floor_z=0.018, center=(0, 0, 0)):
    """Wilgentenen wand: rijen teen om en om voor/achter de staken (bolle rijen met kleine voegen), staken zichtbaar als
    ribben, licht ovaal en scheef, rijen niet precies gelijk. Geeft (bm buitenkant, bm binnen + bodem, randfunctie
    R(theta) -> straal bovenaan)."""
    cx, cy, cz = center
    rows = max(3, int(round(h / row_h)))
    rh = h / rows
    seg = stakes * seg_per_stake
    ph_oval = rng.uniform(0, math.pi)
    lx, ly = rng.uniform(-lean, lean), rng.uniform(-lean, lean)
    row_ph = [rng.uniform(-0.15, 0.15) for _ in range(rows + 1)]
    row_amp = [rng.uniform(0.75, 1.15) for _ in range(rows + 1)]
    seed = rng.uniform(0, 100)

    def base(th, z):
        f = (z / h) ** 0.8
        r = r0 + (r1 - r0) * f
        r *= 1 + oval * math.cos(2 * (th - ph_oval)) + 0.015 * noise.noise(Vector((math.cos(th) * 2, math.sin(th) * 2, z * 3 + seed)))
        return r

    def weave(th, z):
        k = min(int(z / rh), rows - 1)
        v = z / rh - k
        over = 0.5 + 0.5 * math.cos(stakes / 2 * th + k * math.pi + row_ph[k])
        bump = math.sin(math.pi * v) ** 0.6                     # ronde teen, voeg tussen de rijen
        stake = max(0.0, math.cos(stakes * th + math.pi / 2 * 0)) ** 6
        return (0.0015 + 0.009 * over) * bump * row_amp[k] - 0.004 + 0.003 * stake

    def pos(th, z, rr):
        return (cx + rr * math.cos(th) + lx * z, cy + rr * math.sin(th) + ly * z, cz + z)

    out = bmesh.new()
    uvl = out.loops.layers.uv.verify()
    nz = rows * sub
    grid = []
    for k in range(nz + 1):
        z = h * k / nz
        grid.append([out.verts.new(pos(TAU * i / seg, z, base(TAU * i / seg, z) + weave(TAU * i / seg, min(z, h - 1e-4))))
                     for i in range(seg)])
    circ = TAU * r1
    for k in range(nz):
        for i in range(seg):
            j = (i + 1) % seg
            f = out.faces.new((grid[k][i], grid[k][j], grid[k + 1][j], grid[k + 1][i]))
            for loop, (ii, kk) in zip(f.loops, ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))):
                loop[uvl].uv = (circ * ii / seg, h * kk / nz)
    f = out.faces.new(list(reversed(grid[0])))                    # bodem onder
    for loop in f.loops:
        loop[uvl].uv = (loop.vert.co.x, loop.vert.co.y)
    out.normal_update()

    inn = bmesh.new()
    uvl2 = inn.loops.layers.uv.verify()
    nzi = rows
    g2 = []
    for k in range(nzi + 1):
        z = floor_z + (h - floor_z) * k / nzi
        g2.append([inn.verts.new(pos(TAU * i / seg * 1.0, z, base(TAU * i / seg, z) - inner_t)) for i in range(0, seg, 2)])
    s2 = len(g2[0])
    for k in range(nzi):
        for i in range(s2):
            j = (i + 1) % s2
            f = inn.faces.new((g2[k][i], g2[k + 1][i], g2[k + 1][j], g2[k][j]))     # normaal naar binnen
            for loop, (ii, kk) in zip(f.loops, ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))):
                loop[uvl2].uv = (circ * ii / s2, h * kk / nzi)
    f = inn.faces.new(g2[0])                                       # binnenbodem, normaal omhoog
    for loop in f.loops:
        loop[uvl2].uv = (loop.vert.co.x, loop.vert.co.y)
    inn.normal_update()
    return out, inn, (lambda th: base(th, h)), pos


def grid_surface(fn, nu, nv, closed_u=True, flip=False, uv=None):
    """Raster-oppervlak: fn(i, j) -> punt (i = 0..nu, j = 0..nv). closed_u: i = nu valt samen met i = 0.
    uv(i, j) -> (u, v), anders (i/nu, j/nv). flip draait de normaalrichting om."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.verify()
    ni = nu if closed_u else nu + 1
    vs = [[bm.verts.new(fn(i, j)) for j in range(nv + 1)] for i in range(ni)]
    for i in range(nu):
        i1 = (i + 1) % ni
        for j in range(nv):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if flip:
                q.reverse()
            f = bm.faces.new([vs[ii % ni][jj] for ii, jj in q])
            for loop, (ii, jj) in zip(f.loops, q):
                loop[uvl].uv = uv(ii, jj) if uv else (ii / nu, jj / nv)
    return bm


def sweep_block(rng, prof, a0, a1, steps=5, center=(0, 0, 0), wear=0.003, dz=0.0, dr=0.0):
    """Steen langs een boog: dwarsprofiel prof [(r, z), ...] (gesloten, tegen de klok in gezien met r naar rechts)
    van hoek a0 tot a1. wear = willekeurige afslijting van de hoekpunten (m), dz/dr = verzakking van het blok."""
    bm = bmesh.new()
    cx, cy, cz = center
    rings = []
    tilt = rng.uniform(-0.004, 0.004)
    for k in range(steps + 1):
        a = a0 + (a1 - a0) * k / steps
        ring = []
        for r, z in prof:
            w = rng.uniform(-wear, 0.0) if 0 < k < steps else rng.uniform(-wear, 0.0) * 1.5
            rr = r + dr + w
            zz = z + dz + w + tilt * (k / steps - 0.5)
            ring.append(bm.verts.new((cx + rr * math.cos(a), cy + rr * math.sin(a), cz + zz)))
        rings.append(ring)
    n = len(prof)
    for k in range(steps):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# --- aardewerk v2 (rekwisieten v2 d, 2026-11-25) -------------------------------------------------------------------
def _orient(bm, center, outward=None, up=None):
    """Draait alle vlakken om als de meerderheid de verkeerde kant op wijst: outward=True/False = van/naar de as (xy),
    up=True/False = naar boven/beneden."""
    bm.normal_update()
    s = 0.0
    for f in bm.faces:
        c = f.calc_center_median()
        if outward is not None:
            d = Vector((c.x - center[0], c.y - center[1], 0.0))
            if d.length > 1e-6:
                s += f.normal.dot(d.normalized()) * f.calc_area() * (1 if outward else -1)
        if up is not None:
            s += f.normal.z * f.calc_area() * (1 if up else -1)
    if s < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    for f in bm.faces:
        f.smooth = True
    return bm


def pot(rng, prof, center=(0, 0, 0), seg=32, wall=0.007, oval=0.025, lean=0.02, ribs=0.00012, rim_jit=0.003,
        chips=None, glaze_out=0.35, drips=None, inner=True):
    """Gedraaid aardewerk uit een profiel [(r, z), ...] (z oplopend, onder naar boven). Niet perfect: licht ovaal, scheef
    (lean = verschuiving per m hoogte), draairibbels, ongelijke rand met schilfers. Geeft een dict met bmeshes:
    'buiten' (buitenwand + lip + onderkant), 'binnen' (binnenwand + bodem; leeg als inner=False), 'glazuur' (laag over
    de buitenkant van de rand tot glaze_out x de hoogte omlaag, met druppeltongen; leeg als glaze_out = 0).
    UV: u = omtrek in m, v = hoogte in m."""
    from mathutils import noise as mn
    zs = [z for _, z in prof]
    z0, z1 = zs[0], zs[-1]
    H = z1 - z0
    ph = rng.uniform(0, TAU)
    seed = Vector((rng.uniform(0, 50), rng.uniform(0, 50), rng.uniform(0, 50)))
    if chips is None:
        chips = [rng.uniform(0, TAU) for _ in range(rng.choice((0, 1, 1, 2)))]
    if drips is None:
        drips = [(rng.uniform(0, TAU), rng.uniform(0.04, 0.12) * H / 0.3, rng.uniform(0.05, 0.12)) for _ in range(rng.randint(3, 6))]

    def r_of(z):
        if z <= zs[0]:
            return prof[0][0]
        for (ra, za), (rb, zb) in zip(prof, prof[1:]):
            if za <= z <= zb:
                return ra + (rb - ra) * ((z - za) / (zb - za) if zb > za else 0.0)
        return prof[-1][0]

    def chip(t):                                                    # 0..1: hoe diep een schilfer hier is
        return max([math.exp(-((math.atan2(math.sin(t - c), math.cos(t - c))) / 0.12) ** 2) for c in chips] + [0.0])

    def rim_dz(t):
        return rim_jit * mn.noise(Vector((math.cos(t) * 1.3, math.sin(t) * 1.3, 0.0)) + seed) - 0.009 * chip(t)

    def P(t, z, dr=0.0):
        r = r_of(z) + dr
        r *= 1.0 + oval * math.cos(2 * (t - ph))
        # draairibbels (1,2 en 0,4 mm gaven in Unreal strepen als hoogtelijnen: helling 2pi*a/14 mm; nu 0,12 mm = ~3 graden)
        r += ribs * math.sin((z - z0) / 0.014 * TAU) * min(1.0, (z - z0) / 0.02 + 0.2)
        r += 0.0015 * mn.noise(Vector((math.cos(t) * 2, math.sin(t) * 2, z * 8)) + seed)
        return (center[0] + r * math.cos(t) + lean * (z - z0) * math.cos(ph),
                center[1] + r * math.sin(t) + lean * (z - z0) * math.sin(ph), center[2] + z)

    nz = max(4, int(H / 0.012))
    rows = [z0 + H * j / nz for j in range(nz + 1)]
    U = lambda t, z: (r_of(z) * t, z - z0)
    # buitenwand + lip (twee extra rijen: bovenop en net binnen)
    def outer(i, j):
        t = TAU * i / seg
        if j <= nz:
            z = rows[j]
            return P(t, z + (rim_dz(t) * (j / nz) ** 4 if j == nz else 0.0))
        dz = rim_dz(t)
        return P(t, z1 + dz + 0.003, -wall * 0.5) if j == nz + 1 else P(t, z1 + dz, -wall)
    out = grid_surface(outer, seg, nz + 2, uv=lambda i, j: (TAU * r_of(z1) * i / seg, j * H / nz))
    bot = bmesh.new()
    ring = [bot.verts.new(P(TAU * i / seg, z0)) for i in range(seg)]
    bot.faces.new(ring)
    _merge(out, bot)
    _orient(out, center, outward=True)
    res = {"buiten": out, "binnen": bmesh.new(), "glazuur": bmesh.new()}
    if inner:
        zf = z0 + 0.012
        nin = max(3, int((z1 - zf) / 0.015))
        def inn(i, j):
            t = TAU * i / seg
            z = z1 - (z1 - zf) * j / nin
            return P(t, z + (rim_dz(t) if j == 0 else 0.0), -wall)
        b = grid_surface(inn, seg, nin, uv=lambda i, j: (TAU * r_of(z1) * i / seg, j * (z1 - zf) / nin))
        _orient(b, center, outward=False)
        fl = bmesh.new()
        fr = [fl.verts.new(P(TAU * i / seg, zf, -wall)) for i in range(seg)]
        fl.faces.new(fr)
        _orient(fl, center, up=True)
        _merge(b, fl)
        res["binnen"] = b
    if glaze_out > 0:
        def gz(t):                                                   # onderrand van het glazuur
            d = sum(L * math.exp(-((math.atan2(math.sin(t - c), math.cos(t - c))) / w) ** 2) for c, L, w in drips)
            return max(z0 + 0.01, z1 - glaze_out * H * (0.85 + 0.3 * (0.5 + 0.5 * mn.noise(Vector((math.cos(t), math.sin(t), 3.0)) + seed))) - d)
        gseg = seg * 3
        ng = 6
        def gl(i, j):
            t = TAU * i / gseg
            zb, zt = gz(t), z1 + rim_dz(t) * (1.0 - chip(t))
            z = zb + (zt - zb) * j / ng
            return P(t, z, 0.0018 * (0.7 + 0.3 * min(1.0, j / 2)))      # 1,2 mm x 0,4 gaf doorschijnende klei op de hals
        g = grid_surface(gl, gseg, ng, uv=lambda i, j: (TAU * r_of(z1) * i / gseg, j * 0.02))
        _orient(g, center, outward=True)
        res["glazuur"] = g
    return res
