"""Patroon, naaien en laten vallen (2026-12-03, ew-kleding). Herbruikbare module voor kleding als echt textiel:
platte, regelmatige patroonstukken (net 2-2,5 cm) uit eenvoudige omtrekken (2D-veelhoek, meter), geplaatst om een
lichaam in A-houding, naden als losse randen (sewing springs), eerst naaien zonder zwaartekracht, dan laten vallen
langs één gesloten, glad botslichaam; daarna vastzetten, naden samenvoegen en meten.
Achtergrond en waarden: docs/research/kleding/KLEDING_BLENDER.md (§2-§4, §9).

Proeven (renders naar --uit, standaard de map van dit script):
  blender -b --factory-startup -P Tools/Blender/kleding/patroon.py -- --test a [--uit <map>]   # pop van buizen
  blender -b --factory-startup -P Tools/Blender/kleding/patroon.py -- --test b [--uit <map>]   # Mahrokh (MetaHuman)
In de echte bouw: mahrokh_kleding.py -- --wie mahrokh --stof --patroon (bovenstuk = genaaide tuniek uit dit script).

Werkwijze in het kort:
  k = Kledingstuk("Tuniek", stap=0.022)
  voor = k.paneel("voor", [(u, v), ...], plaats=lambda u, v: Vector(...), gat=lambda u, v: ...)
  k.naai(voor, ((u0, v0), (u1, v1)), achter, ((u0, v0), (u1, v1)))     # randen in dezelfde richting
  o = k.bouw()                       # mesh: vlakken + losse naadranden, UV = patroonmaat, vormsleutel "Patroon" (rust)
  log = simuleer(o, botser, paren=k.paren, ...)   # naaien (zwaartekracht 0) -> vallen (1) -> toepassen
  naden_dicht(o, k.paren)            # losse randen weg, naadpunten paarsgewijs samenvoegen
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HIER = Path(__file__).resolve().parent

# stofwaarden (net 2-2,5 cm), uit KLEDING_BLENDER.md §3
STOFFEN = {
    "linnen": dict(mass=0.25, tension=40.0, shear=20.0, bending=0.8, air=1.0),
    "wol": dict(mass=0.35, tension=50.0, shear=25.0, bending=1.5, air=1.2),
    "katoen": dict(mass=0.2, tension=25.0, shear=12.0, bending=0.4, air=1.0),
}


# ---------------------------------------------------------------------------------------------------------------
# patroonstukken
# ---------------------------------------------------------------------------------------------------------------
def _binnen_veelhoek(p, poly):
    x, y = p
    c = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


def _dichtst_op_rand(p, poly):
    """Dichtstbijzijnde punt op de omtrek van de veelhoek (2D) en de afstand."""
    best, bd = None, 1e9
    P = Vector(p)
    for a, b in zip(poly, poly[1:] + poly[:1]):
        A, B = Vector(a), Vector(b)
        d = B - A
        t = 0.0 if d.length_squared < 1e-12 else max(0.0, min(1.0, (P - A).dot(d) / d.length_squared))
        q = A + d * t
        if (q - P).length < bd:
            best, bd = q, (q - P).length
    return (best.x, best.y), bd


class Paneel:
    def __init__(self, naam, nr):
        self.naam = naam
        self.nr = nr
        self.punten = {}      # (i, j) -> globale puntindex
        self.uv = {}          # globale puntindex -> (u, v) in meter (patroonmaat)
        self.rand = set()     # globale puntindices op de rand van het stuk
        self.du = self.dv = 0.0


class Kledingstuk:
    """Verzamelt patroonstukken en naden en bouwt er één mesh van (vlakken + losse naadranden)."""

    def __init__(self, naam, stap=0.022):
        self.naam = naam
        self.stap = stap
        self.co = []          # 3D-plaats (start van de simulatie)
        self.plat = []        # 2D-patroon (rustvorm, vormsleutel "Patroon")
        self.vlakken = []     # (punten, paneelnr, uv's)
        self.panelen = []
        self.paren = []       # naadparen (a, b) globale puntindices
        self.naden = {}       # naam -> lijst paren

    def _lijnen(self, a, b, knopen):
        """Netlijnen van a tot b, door alle knopen (naadeinden, halsgat): elk stuk ertussen in gelijke vakjes van
        ~stap. Zo liggen naadeinden precies op een punt en hebben twee even lange naadranden evenveel punten."""
        k = sorted({a, b, *(x for x in knopen if a + 1e-6 < x < b - 1e-6)})
        uit = [a]
        for x0, x1 in zip(k, k[1:]):
            n = max(1, round((x1 - x0) / self.stap))
            uit += [x0 + (x1 - x0) * i / n for i in range(1, n + 1)]
        return uit

    def paneel(self, naam, omtrek, plaats, gat=None, rand_vast=True, knopen_u=(), knopen_v=()):
        """omtrek: lijst (u, v) in meter (veelhoek, met de klok mee of tegen); plaats(u, v) -> Vector (3D-start);
        gat(u, v) -> True voor vakjes die weg moeten (halsgat). knopen_u/v: extra netlijnen (naadeinden, halsgat);
        de hoeken van de omtrek zijn altijd knopen. Net = regelmatig (~stap), rechthoeken passen precies."""
        p = Paneel(naam, len(self.panelen))
        self.panelen.append(p)
        us = [q[0] for q in omtrek]
        vs = [q[1] for q in omtrek]
        U = self._lijnen(min(us), max(us), list(us) + list(knopen_u))
        V = self._lijnen(min(vs), max(vs), list(vs) + list(knopen_v))
        nu, nv = len(U) - 1, len(V) - 1
        du, dv = (U[-1] - U[0]) / nu, (V[-1] - V[0]) / nv
        p.du, p.dv = du, dv
        cellen = set()
        for j in range(nv):
            for i in range(nu):
                c = ((U[i] + U[i + 1]) / 2, (V[j] + V[j + 1]) / 2)
                if _binnen_veelhoek(c, omtrek) and not (gat and gat(*c)):
                    cellen.add((i, j))
        tel = {}
        for (i, j) in cellen:
            for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                tel[k] = tel.get(k, 0) + 1
        # rand: punt met minder dan 4 vakjes, of op de buitenrand van het net
        for (i, j), n in sorted(tel.items(), key=lambda kv: (kv[0][1], kv[0][0])):
            u, v = U[i], V[j]
            op_rand = n < 4
            if op_rand and rand_vast:               # schuine randen netjes op de omtrek leggen (rechthoek: geen effect)
                q, d = _dichtst_op_rand((u, v), omtrek)
                if d < 0.75 * max(du, dv):
                    u, v = q
            idx = len(self.co)
            self.co.append(Vector(plaats(u, v)))
            self.plat.append((u, v))
            p.punten[(i, j)] = idx
            p.uv[idx] = (u, v)
            if op_rand:
                p.rand.add(idx)
        for (i, j) in sorted(cellen, key=lambda c: (c[1], c[0])):
            q = [p.punten[k] for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            self.vlakken.append((q, p.nr))
        return p

    def rand(self, p, a, b, tol=None):
        """Randpunten van stuk p op het lijnstuk a -> b (patroonmaat), gesorteerd van a naar b; met parameter t."""
        A, B = Vector(a), Vector(b)
        d = B - A
        L2 = d.length_squared
        tol = tol if tol is not None else 0.3 * min(p.du, p.dv)
        uit = []
        for idx in p.rand:
            P = Vector(p.uv[idx])
            t = (P - A).dot(d) / L2
            if -1e-4 < t < 1 + 1e-4 and (A + d * t - P).length < tol:
                uit.append((t, idx))
        uit.sort()
        return uit

    def naai(self, pa, seg_a, pb, seg_b, naam=None):
        """Naad tussen rand seg_a van stuk pa en rand seg_b van stuk pb (beide (begin, eind) in patroonmaat, zelfde
        richting langs de naad). Ongelijke aantallen: elk punt aan het punt van de andere kant met de dichtstbijzijnde
        relatieve positie (beide kanten), zodat geen punt los blijft."""
        ra, rb = self.rand(pa, *seg_a), self.rand(pb, *seg_b)
        assert ra and rb, f"lege naad {naam}: {len(ra)} / {len(rb)} punten"
        paren = set()
        if len(ra) == len(rb):
            paren = {(a, b) for (_, a), (_, b) in zip(ra, rb)}
        else:
            for bron, doel, om in ((ra, rb, False), (rb, ra, True)):
                for t, i in bron:
                    _, j = min(doel, key=lambda x: abs(x[0] - t))
                    paren.add((j, i) if om else (i, j))
        paren = sorted(paren)
        self.paren += paren
        self.naden[naam or f"naad{len(self.naden)}"] = paren
        return paren

    def bouw(self, uv_naam="DiffuseUV", collectie=None):
        me = bpy.data.meshes.new(self.naam)
        randen = [tuple(p) for p in self.paren]
        me.from_pydata([tuple(c) for c in self.co], randen, [f for f, _ in self.vlakken])
        me.update()
        uv = me.uv_layers.new(name=uv_naam)
        for poly, (f, nr) in zip(me.polygons, self.vlakken):
            poly.use_smooth = True
            for li, vi in zip(poly.loop_indices, f):
                u, v = self.plat[vi]
                uv.data[li].uv = (u, v)                # patroonmaat in meter (draadrichting = v)
        pan = me.attributes.new("paneel", "INT", "FACE")
        for poly, (f, nr) in zip(me.polygons, self.vlakken):
            pan.data[poly.index].value = nr
        o = bpy.data.objects.new(self.naam, me)
        (collectie or bpy.context.collection).objects.link(o)
        # rustvorm = het platte patroon (stukken naast elkaar), zodat de start om het lichaam gebogen mag zijn
        o.shape_key_add(name="Basis", from_mix=False)
        sk = o.shape_key_add(name="Patroon", from_mix=False)
        x0 = 0.0
        for p in self.panelen:
            idxs = list(p.uv)
            us = [p.uv[i][0] for i in idxs]
            for i in idxs:
                u, v = p.uv[i]
                sk.data[i].co = (x0 + u - min(us), 0.0, v)
            x0 += max(us) - min(us) + 0.3
        sk.value = 0.0
        o["panelen"] = [p.naam for p in self.panelen]
        print(f"PATROON {self.naam}: {len(me.vertices)} punten, {len(me.polygons)} vlakken, {len(self.paren)} naadparen, "
              f"stukken {[(p.naam, len(p.punten)) for p in self.panelen]}")
        return o


# ---------------------------------------------------------------------------------------------------------------
# plaatsing
# ---------------------------------------------------------------------------------------------------------------
def ellips_boog(cx, cy, a, b, achter=False, n=4000):
    """Functie s -> (x, y): punt op de ellips (halve assen a in x, b in y) op booglengte s vanaf het midden voor
    (achter=False: -y) of achter (+y); s > 0 = naar +x (links van de persoon). Zo blijft een plat stuk even lang."""
    hoeken = [math.pi * (k / n - 0.5) * 2 for k in range(n + 1)]       # -pi .. pi
    sy = 1.0 if achter else -1.0
    pts = [(cx + a * math.sin(t), cy + sy * b * math.cos(t)) for t in hoeken]
    lengte = [0.0]
    for p, q in zip(pts, pts[1:]):
        lengte.append(lengte[-1] + math.dist(p, q))
    mid = lengte[n // 2]
    def f(s):
        s = s + mid
        lo, hi = 0, n
        while hi - lo > 1:
            m = (lo + hi) // 2
            if lengte[m] < s:
                lo = m
            else:
                hi = m
        w = (s - lengte[lo]) / max(1e-9, lengte[hi] - lengte[lo])
        return pts[lo][0] + (pts[hi][0] - pts[lo][0]) * w, pts[lo][1] + (pts[hi][1] - pts[lo][1]) * w
    return f


class As:
    """Gladde as langs schouder -> elleboog -> pols: kwadratische Bezier (elleboog = stuurpunt, dus geen knik; een
    knik gaf 2x rek aan de buitenkant van de mouw), met booglengte en een meegedragen assenstelsel (parallel
    transport, geen draaiing om de as): boven = wereld-Z loodrecht op de richting bij de schouder, voor = naar -y."""

    def __init__(self, punten, n=60):
        q = [Vector(x) for x in punten]
        if len(q) == 3:
            q = [q[0] * (1 - t) ** 2 + q[1] * 2 * t * (1 - t) + q[2] * t * t for t in (k / n for k in range(n + 1))]
        self.p = q
        self.s = [0.0]
        for a, b in zip(self.p, self.p[1:]):
            self.s.append(self.s[-1] + (b - a).length)
        self._boven = []
        z = Vector((0, 0, 1))
        for k in range(len(self.p)):
            t = self._t(k)
            if not self._boven:
                b = (z - t * z.dot(t)).normalized()
            else:
                b = self._boven[-1]
                b = (b - t * b.dot(t)).normalized()
            self._boven.append(b)

    def _t(self, k):
        a, b = self.p[max(0, k - 1)], self.p[min(len(self.p) - 1, k + 1)]
        return (b - a).normalized()

    def _k(self, s):
        for k in range(len(self.p) - 1):
            if s <= self.s[k + 1]:
                return k
        return len(self.p) - 2

    def punt(self, s):
        for k in range(len(self.p) - 1):
            if s <= self.s[k + 1] or k == len(self.p) - 2:
                w = (s - self.s[k]) / (self.s[k + 1] - self.s[k])
                return self.p[k].lerp(self.p[k + 1], w)

    def richting(self, s, h=0.04):
        return (self.punt(min(self.s[-1], s + h)) - self.punt(max(0.0, s - h))).normalized()

    def stelsel(self, s):
        t = self.richting(s, 0.02)
        k = self._k(s)
        boven = self._boven[k]
        boven = (boven - t * boven.dot(t)).normalized()
        voor = t.cross(boven).normalized()
        if voor.y > 0:
            voor = -voor
        return t, boven, voor


def mouw_plaats(as_, s0, omtrek, straal):
    """Plaats(u, v) voor een mouw (rechthoek omtrek x lengte) als halfopen koker om de arm: u = 0 voor-onder,
    u = omtrek/2 boven (schouderlijn), u = omtrek achter-onder; v = 0 bij de schouder, v langs de arm."""
    def f(u, v):
        t, boven, voor = as_.stelsel(s0 + v)
        phi = (omtrek / 2 - u) / straal              # u < omtrek/2: naar voren
        return as_.punt(s0 + v) + (boven * math.cos(phi) + voor * math.sin(phi)) * straal
    return f


# ---------------------------------------------------------------------------------------------------------------
# botslichaam
# ---------------------------------------------------------------------------------------------------------------
def _capsule(bm, A, B, rA, rB, seg=24):
    """Gesloten afgeknotte kegel met bollen op de uiteinden (overlappend: de voxel-remesh maakt er één vorm van)."""
    A, B = Vector(A), Vector(B)
    d = B - A
    L = d.length
    c = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=rA, radius2=rB, depth=L)
    rot = d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.transform(bm, verts=c["verts"], matrix=rot, space=Matrix.Identity(4))
    bmesh.ops.translate(bm, verts=c["verts"], vec=(A + B) / 2)
    for P, r in ((A, rA), (B, rB)):
        s = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
        bmesh.ops.translate(bm, verts=s["verts"], vec=P)


def _ringbuis(bm, ringen):
    """ringen: lijst (z, [(x, y), ...]) met evenveel punten per ring; gesloten buis (boven en onder dicht)."""
    grid = [[bm.verts.new((x, y, z)) for (x, y) in pts] for z, pts in ringen]
    n = len(grid[0])
    for j in range(len(grid) - 1):
        for i in range(n):
            k = (i + 1) % n
            bm.faces.new([grid[j][i], grid[j][k], grid[j + 1][k], grid[j + 1][i]])
    bm.faces.new(grid[0][::-1])
    bm.faces.new(grid[-1])


def botslichaam(naam, ringen=(), capsules=(), voxel=0.008, glad=8, krimp=0.003, max_vlakken=12000):
    """Eén gesloten, glad botslichaam: romp als ringbuis + capsules (armen, hals), samengevoegd met een voxel-remesh
    (vereniging), gladgestreken, `krimp` naar binnen (net binnen het lichaam) en uitgedund. Normalen naar buiten."""
    bm = bmesh.new()
    if ringen:
        _ringbuis(bm, ringen)
    for c in capsules:
        _capsule(bm, *c)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(naam)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(naam, me)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.view_layer.objects:
        x.select_set(x == o)
    r = o.modifiers.new("Voxel", "REMESH")
    r.mode = "VOXEL"
    r.voxel_size = voxel
    r.adaptivity = 0.0
    s = o.modifiers.new("Glad", "SMOOTH")
    s.factor, s.iterations = 0.6, glad
    if krimp:
        d = o.modifiers.new("Krimp", "DISPLACE")
        d.strength = -krimp
        d.mid_level = 0.0                           # zonder textuur: verplaatsing = strength langs de normaal
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    if len(o.data.polygons) > max_vlakken:
        dm = o.modifiers.new("Dun", "DECIMATE")
        dm.ratio = max_vlakken / len(o.data.polygons)
        bpy.ops.object.modifier_apply(modifier="Dun")
    for p in o.data.polygons:
        p.use_smooth = True
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    o.modifiers.new("Botsing", "COLLISION")
    c = o.collision
    c.thickness_outer = 0.005
    c.thickness_inner = 0.02
    c.cloth_friction = 8.0
    c.damping = 0.1
    print(f"BOTSLICHAAM {naam}: {len(o.data.vertices)} punten, {len(o.data.polygons)} vlakken, "
          f"open randen {_open_randen(o)}")
    return o


def _open_randen(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    n = sum(1 for e in bm.edges if e.is_boundary)
    bm.free()
    return n


# ---------------------------------------------------------------------------------------------------------------
# simulatie en meten
# ---------------------------------------------------------------------------------------------------------------
def _posities(o):
    dg = bpy.context.evaluated_depsgraph_get()
    return [v.co.copy() for v in o.evaluated_get(dg).data.vertices]


def naadgat(pos, paren):
    return max(((pos[a] - pos[b]).length for a, b in paren), default=0.0)


def binnen_botser(pos, botser, marge=0.001):
    """Aantal punten binnen het botslichaam (dieper dan `marge`): dichtstbijzijnde punt + normaal (naar buiten)."""
    dg = bpy.context.evaluated_depsgraph_get()
    bvh = BVHTree.FromObject(botser, dg)
    mw = botser.matrix_world.inverted()
    n = 0
    for p in pos:
        q = mw @ p
        loc, nor, _, d = bvh.find_nearest(q)
        if loc is not None and (q - loc).dot(nor) < 0 and d > marge:
            n += 1
    return n


def simuleer(o, botser, paren, naai_beelden=25, val_beelden=95, stof="linnen", zelf=True, krimp_groep=None,
             krimp=0.0, zoom=None, extra_botsers=(), meet_elke=10, kwaliteit=12, naden=None):
    """Naaien zonder zwaartekracht (beeld 1..naai_beelden), dan zwaartekracht aan en laten vallen; geen pinnen.
    Rustvorm = vormsleutel "Patroon". Meet onderweg het grootste naadgat, de zoomhoogte en de rek; past de stof toe
    op het laatste beeld. zoom = lijst puntindices (onderrand). Geeft een logboek (dict) terug."""
    for b in (botser, *extra_botsers):
        if not b.modifiers.get("Botsing"):
            b.modifiers.new("Botsing", "COLLISION")
            b.collision.thickness_outer = 0.005
            b.collision.cloth_friction = 8.0
    w = STOFFEN[stof] if isinstance(stof, str) else stof
    m = o.modifiers.new("Stof", "CLOTH")
    o.modifiers.move(len(o.modifiers) - 1, 0)
    s, cs = m.settings, m.collision_settings
    s.quality = kwaliteit
    s.mass = w["mass"]
    s.tension_stiffness = s.compression_stiffness = w["tension"]
    s.shear_stiffness = w["shear"]
    s.bending_stiffness = w["bending"]
    s.air_damping = w["air"]
    s.tension_damping = s.compression_damping = s.shear_damping = 5.0
    s.bending_damping = 0.5
    s.use_sewing_springs = True
    s.sewing_force_max = 0.0                         # 0 = geen limiet
    s.rest_shape_key = o.data.shape_keys.key_blocks["Patroon"]
    if krimp_groep:                                  # taille/sjerp: stof in een band laten krimpen (koord)
        s.vertex_group_shrink = krimp_groep
        s.shrink_min = 0.0
        s.shrink_max = krimp
    cs.distance_min = 0.005
    cs.collision_quality = 4
    cs.use_self_collision = zelf
    cs.self_distance_min = 0.004
    cs.self_friction = 5.0
    ew = s.effector_weights
    ew.gravity = 0.0
    ew.keyframe_insert("gravity", frame=1)
    ew.keyframe_insert("gravity", frame=naai_beelden)
    ew.gravity = 1.0
    ew.keyframe_insert("gravity", frame=naai_beelden + 10)
    eind = naai_beelden + val_beelden
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, eind
    m.point_cache.frame_start, m.point_cache.frame_end = 1, eind
    rust = [Vector(k.co) for k in o.data.shape_keys.key_blocks["Patroon"].data]
    vlak_randen = set()
    for p in o.data.polygons:
        vlak_randen.update(p.edge_keys)
    stofranden = [(a, b, (rust[a] - rust[b]).length) for a, b in (e.vertices for e in o.data.edges)
                  if tuple(sorted((a, b))) in vlak_randen]
    log = {"beelden": []}
    zoom_hist = {}
    for f in range(1, eind + 1):
        sc.frame_set(f)
        if f % meet_elke == 0 or f in (1, naai_beelden, eind) or f >= eind - 20 and f % 5 == 0:
            pos = _posities(o)
            gat = naadgat(pos, paren)
            maxrek = max(((pos[a] - pos[b]).length / r for a, b, r in stofranden if r > 1e-6), default=1.0)
            zm = sum(pos[i].z for i in zoom) / len(zoom) if zoom else 0.0
            zoom_hist[f] = zm
            zs = [p.z for p in pos]
            print(f"SIM beeld {f:3d}: naadgat {gat * 100:5.1f} cm, rek max {(maxrek - 1) * 100:5.0f} %, "
                  f"zoom {zm:.3f} m, z {min(zs):.2f}..{max(zs):.2f}, zwaartekracht {ew.gravity:.2f}")
            log["beelden"].append((f, gat, maxrek, zm))
    pos = _posities(o)
    log["naadgat"] = naadgat(pos, paren)
    for n, pp in (naden or {}).items():
        a, b = max(pp, key=lambda q: (pos[q[0]] - pos[q[1]]).length)
        print(f"NAAD {n}: gat {(pos[a] - pos[b]).length * 100:.2f} cm bij {tuple(round(c, 3) for c in pos[a])}")
    log["binnen"] = binnen_botser(pos, botser)
    if zoom:
        log["zoom_start"] = zoom_hist.get(1, 0.0)
        log["zoom_eind"] = zoom_hist[eind]
        log["zoom_laatste20"] = zoom_hist[eind] - zoom_hist.get(eind - 20, zoom_hist[eind])
    a, b, r = max(stofranden, key=lambda x: (pos[x[0]] - pos[x[1]]).length / max(x[2], 1e-6))
    log["rek_eind"] = (pos[a] - pos[b]).length / max(r, 1e-6)
    print(f"REK grootst {(log['rek_eind'] - 1) * 100:.0f} % bij {tuple(round(c, 3) for c in pos[a])}")
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.view_layer.objects:
        x.select_set(x == o)
    # vormsleutels eraf (toepassen van een modifier kan niet met vormsleutels): uitkomst eerst bewaren
    me_uit = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    cos = [v.co.copy() for v in me_uit.vertices]
    o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    o.modifiers.remove(m)
    o.shape_key_clear()
    for v, c in zip(o.data.vertices, cos):
        v.co = c
    o.data.update()
    sc.frame_set(1)
    print(f"SIM klaar: naadgat {log['naadgat'] * 100:.2f} cm, punten binnen botslichaam {log['binnen']}, "
          f"rek max {(log['rek_eind'] - 1) * 100:.0f} %"
          + (f", zoom {log['zoom_start']:.3f} -> {log['zoom_eind']:.3f} m (laatste 20 beelden "
             f"{log['zoom_laatste20'] * 100:+.1f} cm)" if zoom else ""))
    return log


def naden_dicht(o, paren, glad=3, glad_ringen=2):
    """Losse naadranden weg en de naadpunten samenvoegen: groepen (unie-vind) naar hun gemiddelde punt; daarna de
    zone langs de naden licht gladstrijken; naadpunten in vertexgroep "Naad" (masker voor stiklijnen)."""
    ouder = {}
    def vind(a):
        while ouder.get(a, a) != a:
            ouder[a] = ouder.get(ouder[a], ouder[a])
            a = ouder[a]
        return a
    for a, b in paren:
        ra, rb = vind(a), vind(b)
        if ra != rb:
            ouder[max(ra, rb)] = min(ra, rb)
    groepen = {}
    for a in {x for p in paren for x in p}:
        groepen.setdefault(vind(a), []).append(a)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    gv = [[bm.verts[i] for i in g] for g in groepen.values()]
    gat = max((max((v.co - w.co).length for v in g for w in g) for g in gv), default=0.0)
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
    n0 = len(bm.verts)
    naad = []
    for g in gv:
        if len(g) > 1:
            c = sum((v.co for v in g), Vector()) / len(g)
            bmesh.ops.pointmerge(bm, verts=g, merge_co=c)
        naad.append(next(v for v in g if v.is_valid))
    # sim-ruis langs de naden (trapjes van één vakje) wegstrijken: naadpunten + 2 ringen eromheen, randen houden
    zone = set(naad)
    for _ in range(glad_ringen):
        zone |= {e.other_vert(v) for v in list(zone) for e in v.link_edges}
    zone = [v for v in zone if not v.is_boundary]
    for _ in range(glad):
        bmesh.ops.smooth_vert(bm, verts=zone, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    # normalen gelijk richten (het achterpand lag gespiegeld: donkere trapjes langs de naden) en naar buiten
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    mid = sum((v.co for v in bm.verts), Vector()) / max(1, len(bm.verts))
    buiten = sum((f.calc_center_median() - mid).dot(f.normal) for f in bm.faces)
    if buiten < 0:
        for f in bm.faces:
            f.normal_flip()
    bm.normal_update()
    bm.verts.index_update()
    naad_idx = [v.index for v in naad if v.is_valid]
    bm.to_mesh(o.data)
    bm.free()
    (o.vertex_groups.get("Naad") or o.vertex_groups.new(name="Naad")).add(naad_idx, 1.0, "REPLACE")
    print(f"NADEN: {len(groepen)} groepen, {n0 - len(o.data.vertices)} punten samengevoegd, "
          f"grootste gat vóór samenvoegen {gat * 100:.2f} cm")
    return gat


def render(objs, pad, kleuren=None, richting="voor", midden=(0, 0, 1.1), schaal=1.1, res=(700, 900)):
    """Workbench-render (snel, zonder GPU-belichting): ortho-camera voor (-y) of zij (+x)."""
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "OBJECT" if kleuren else "MATERIAL"   # zonder kleuren: materiaalkleur
    sc.display.shading.show_cavity = True
    sc.display.shading.cavity_type = "BOTH"
    sc.display.shading.show_shadows = False
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.film_transparent = False
    zichtbaar = set(objs)
    for o in sc.objects:
        o.hide_render = o.type == "MESH" and o not in zichtbaar
    for o, k in (kleuren or {}).items():
        o.color = (*k, 1.0)
    cam = sc.camera
    if cam is None:
        cd = bpy.data.cameras.new("Cam")
        cam = bpy.data.objects.new("Cam", cd)
        sc.collection.objects.link(cam)
        sc.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = schaal
    M = Vector(midden)
    rich = {"voor": Vector((0, -1, 0)), "zij": Vector((1, 0, 0)), "achter": Vector((0, 1, 0)),
            "schuin": Vector((0.7, -0.7, 0.15)).normalized()}[richting]
    cam.location = M + rich * 4.0
    cam.rotation_euler = (-rich).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(pad)
    bpy.ops.render.render(write_still=True)
    print(f"RENDER: {pad}")


# ---------------------------------------------------------------------------------------------------------------
# T-tuniek (voor, achter, twee mouwen) - de Perzische rechthoeksnit (16e eeuw: rechthoeken, geen gebogen mouwkop)
# ---------------------------------------------------------------------------------------------------------------
def t_tuniek(naam, maat, romp, armen, stap=0.022):
    """maat: dict breedte (pand), lengte (pand, zoom -> schouderlijn), mouw_omtrek, mouw_lengte, hals_breed,
    hals_voor, hals_achter. romp: dict cx, cy, a, b (ellips van de startplaats om de romp), zoom_z (z van de zoom bij
    de start). armen: {+1: As links, -1: As rechts}, mouw_s0 (start langs de as), mouw_straal, oksel {+1/-1: midden
    van de gusset bij de start}. maat["gusset"] (zijde, m; 0 = zonder): vierkantje in de oksel (Perzische tuniek),
    als ruit geplaatst: onderhoek aan de zijnaad, voor/achter aan pand en mouw, bovenhoek aan de mouwnaad.
    Geeft (Kledingstuk, object, zoompunten)."""
    W, Lb = maat["breedte"], maat["lengte"]
    C, Ls = maat["mouw_omtrek"], maat["mouw_lengte"]
    hb, hv, ha = maat["hals_breed"] / 2, maat["hals_voor"], maat["hals_achter"]
    k = Kledingstuk(naam, stap)
    rechthoek = lambda w, h: [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, h), (-w / 2, h)]
    vb = ellips_boog(romp["cx"], romp["cy"], romp["a"], romp["b"], achter=False)
    ab = ellips_boog(romp["cx"], romp["cy"], romp["a"], romp["b"], achter=True)
    z0 = romp["zoom_z"]
    g = maat.get("gusset", 0.0)
    oksel = Lb - C / 2
    voor = k.paneel("voor", rechthoek(W, Lb), lambda u, v: Vector((*vb(u), z0 + v)),
                    gat=lambda u, v: abs(u) < hb and v > Lb - hv, knopen_u=(-hb, hb),
                    knopen_v=(oksel, oksel - g, Lb - hv))
    achter = k.paneel("achter", rechthoek(W, Lb), lambda u, v: Vector((*ab(u), z0 + v)),
                      gat=lambda u, v: abs(u) < hb and v > Lb - ha, knopen_u=(-hb, hb),
                      knopen_v=(oksel, oksel - g, Lb - ha))
    mouwen, gussets = {}, {}
    for sx in (1, -1):
        mouwen[sx] = k.paneel(f"mouw_{'l' if sx > 0 else 'r'}", [(0, 0), (C, 0), (C, Ls), (0, Ls)],
                              mouw_plaats(armen[sx], armen["mouw_s0"], C, armen["mouw_straal"]), knopen_u=(C / 2,),
                              knopen_v=(g,))
        if g:
            up, f = Vector((0, 0, 1)), Vector((0, -1, 0))
            onder = Vector(armen["oksel"][sx]) - up * g / math.sqrt(2)
            gussets[sx] = k.paneel(f"gusset_{'l' if sx > 0 else 'r'}", [(0, 0), (g, 0), (g, g), (0, g)],
                                   lambda u, v, o_=onder: o_ + (f + up) * (u / math.sqrt(2)) + (up - f) * (v / math.sqrt(2)))
    for sx in (1, -1):
        e = sx * W / 2
        k.naai(voor, ((sx * hb, Lb), (e, Lb)), achter, ((sx * hb, Lb), (e, Lb)), f"schouder_{sx}")
        k.naai(voor, ((e, 0), (e, oksel - g)), achter, ((e, 0), (e, oksel - g)), f"zij_{sx}")
        m = mouwen[sx]
        k.naai(m, ((0, 0), (C / 2, 0)), voor, ((e, oksel), (e, Lb)), f"mouwvoor_{sx}")
        k.naai(m, ((C / 2, 0), (C, 0)), achter, ((e, Lb), (e, oksel)), f"mouwachter_{sx}")
        k.naai(m, ((0, g), (0, Ls)), m, ((C, g), (C, Ls)), f"mouwnaad_{sx}")
        if g:
            q = gussets[sx]
            k.naai(voor, ((e, oksel - g), (e, oksel)), q, ((0, 0), (g, 0)), f"gusset_voor_{sx}")
            k.naai(achter, ((e, oksel - g), (e, oksel)), q, ((0, 0), (0, g)), f"gusset_achter_{sx}")
            k.naai(m, ((0, 0), (0, g)), q, ((g, 0), (g, g)), f"gusset_mouwvoor_{sx}")
            k.naai(m, ((C, 0), (C, g)), q, ((0, g), (g, g)), f"gusset_mouwachter_{sx}")
    o = k.bouw()
    zoom = [i for p in (voor, achter) for i, (u, v) in p.uv.items() if v < 1e-4]
    return k, o, zoom


# ---------------------------------------------------------------------------------------------------------------
# proeven
# ---------------------------------------------------------------------------------------------------------------
def _leeg():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def pop_botslichaam():
    """Proef A: pop van buizen met Mahrokhs maten (romp-ellips, armen in A-houding zoals het MetaHuman-skelet)."""
    ringen = []
    seg = 32
    for z, rx, ry, cy in ((0.70, 0.15, 0.12, -0.01), (0.85, 0.17, 0.125, -0.01), (0.95, 0.15, 0.11, -0.02),
                          (1.02, 0.135, 0.10, -0.03), (1.12, 0.155, 0.115, -0.03), (1.20, 0.165, 0.115, -0.02),
                          (1.27, 0.17, 0.105, 0.0), (1.32, 0.15, 0.085, 0.005), (1.35, 0.09, 0.06, 0.01)):
        ringen.append((z, [(rx * math.cos(2 * math.pi * i / seg), cy + ry * math.sin(2 * math.pi * i / seg))
                           for i in range(seg)]))
    armen = {}
    caps = [((0, 0.01, 1.30), (0, 0.01, 1.47), 0.055, 0.05)]           # hals
    for sx in (1, -1):
        S, E, Wp, H = (Vector((sx * 0.14, 0.022, 1.257)), Vector((sx * 0.285, 0.015, 1.068)),
                       Vector((sx * 0.401, -0.126, 0.929)), Vector((sx * 0.44, -0.16, 0.87)))
        caps += [(S, E, 0.05, 0.042), (E, Wp, 0.042, 0.032), (Wp, H, 0.03, 0.022)]
        armen[sx] = As([S, E, Wp])
    return botslichaam("Pop", ringen, caps, krimp=0.0), armen


def maat_mahrokh():
    return dict(breedte=0.58, lengte=0.56, mouw_omtrek=0.44, mouw_lengte=0.30, hals_breed=0.17, hals_voor=0.10,
                hals_achter=0.025, gusset=0.09)


def proef_a(uit):
    _leeg()
    pop, armen = pop_botslichaam()
    armen["mouw_s0"], armen["mouw_straal"] = 0.10, 0.105
    armen["oksel"] = {sx: (sx * 0.205, -0.01, 1.03) for sx in (1, -1)}
    romp = dict(cx=0.0, cy=-0.015, a=0.205, b=0.235, zoom_z=0.88)
    k, o, zoom = t_tuniek("Tuniek_A", maat_mahrokh(), romp, armen)
    log = simuleer(o, pop, k.paren, zoom=zoom, stof="linnen", naden=k.naden)
    gat = naden_dicht(o, k.paren)
    _verslag("A", o, pop, log, gat, uit)


def _verslag(naam, o, botser, log, gat, uit, midden=(0, 0, 1.08)):
    pos = [v.co.copy() for v in o.data.vertices]
    print(f"VERSLAG {naam}: naadgat na sim {log['naadgat'] * 100:.2f} cm, na samenvoegen {gat * 100:.2f} cm, "
          f"binnen botslichaam {binnen_botser(pos, botser)}, rek max {(log['rek_eind'] - 1) * 100:.0f} %, "
          f"zoom {log.get('zoom_start', 0):.3f} -> {log.get('zoom_eind', 0):.3f} m "
          f"(laatste 20 beelden {log.get('zoom_laatste20', 0) * 100:+.1f} cm), {len(o.data.vertices)} punten")
    if uit:
        kl = {o: (0.55, 0.12, 0.10), botser: (0.75, 0.72, 0.68)}
        for r in ("voor", "zij", "achter"):
            render([o, botser], Path(uit) / f"patroon_{naam}_{r}.png", kl, r, midden)


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    test = a[a.index("--test") + 1] if "--test" in a else "a"
    uit = a[a.index("--uit") + 1] if "--uit" in a else str(HIER)
    if test == "a":
        proef_a(uit)
    elif test == "b":
        proef_b(uit)


ARMGROEPEN = ("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")


def _hoofdgroep(o, v):
    best, w = "", 0.0
    for g in v.groups:
        if g.weight > w:
            best, w = o.vertex_groups[g.group].name, g.weight
    return best


def mahrokh_botslichaam(arm, shirt, slacks, krimp=0.003, rok=0.022):
    """Eén gesloten, glad botslichaam voor romp + armen van het MetaHuman-lichaam (Ada/Mahrokh): romp per hoogte en
    richting uit de blouse (alleen romppunten), onder de 0,95 m de broek + `rok` (de rok zit daar), armen als capsules
    langs de botten (straal uit de mouwen van de blouse), hals als capsule; alles `krimp` naar binnen."""
    torso, armpts = [], []
    for v in shirt.data.vertices:
        (armpts if _hoofdgroep(shirt, v).startswith(ARMGROEPEN) else torso).append(v.co.copy())
    broek = [v.co.copy() for v in slacks.data.vertices if abs(v.co.x) < 0.24]
    seg = 32
    ringen = []
    for k in range(31):
        z = 0.78 + 0.02 * k                                   # 0,78 .. 1,38
        band = [p for p in torso if abs(p.z - z) < 0.012]
        bandb = [p for p in broek if abs(p.z - z) < 0.012] if z < 0.97 else []
        alle = band + bandb
        if not alle:
            continue
        cy = (min(p.y for p in alle) + max(p.y for p in alle)) / 2
        r = [0.0] * seg
        for p, extra in [(p, 0.0) for p in band] + [(p, rok) for p in bandb]:
            a = math.atan2(p.y - cy, p.x) % (2 * math.pi)
            i = int(round(a / (2 * math.pi) * seg)) % seg
            r[i] = max(r[i], math.hypot(p.x, p.y - cy) + extra)
        for _ in range(seg):                                  # lege vakjes vullen met de buren
            r = [x if x > 0 else max(r[i - 1], r[(i + 1) % seg]) for i, x in enumerate(r)]
        for _ in range(2):                                    # rond de ring gladstrijken
            r = [max(x, 0.25 * r[i - 1] + 0.5 * x + 0.25 * r[(i + 1) % seg]) * 0.5 +
                 (0.25 * r[i - 1] + 0.5 * x + 0.25 * r[(i + 1) % seg]) * 0.5 for i, x in enumerate(r)]
        ringen.append((z, cy, r))
    # over de hoogte gladstrijken (3 ringen)
    glad = []
    for j, (z, cy, r) in enumerate(ringen):
        buren = ringen[max(0, j - 1):j + 2]
        rr = [sum(b[2][i] for b in buren) / len(buren) for i in range(seg)]
        rr = [max(a, b) * 0.5 + b * 0.5 for a, b in zip(r, rr)]  # niet krimpen waar de blouse uitsteekt (borst)
        glad.append((z, [(rr[i] * math.cos(2 * math.pi * i / seg), cy + rr[i] * math.sin(2 * math.pi * i / seg))
                         for i in range(seg)]))
    mw = arm.matrix_world
    caps = [((0, 0.0, 1.28), (0, 0.025, 1.50), 0.058, 0.055)]       # hals (onder de hoofddoek)
    assen = {}
    for side, sx in (("l", 1), ("r", -1)):
        S, E, W = (mw @ arm.data.bones[f"{b}_{side}"].head_local for b in ("upperarm", "lowerarm", "hand"))
        assen[sx] = As([S, E, W])
        for A, B in ((S, E), (E, W)):
            d = (B - A).normalized()
            L = (B - A).length
            rr = sorted((p - A - d * (p - A).dot(d)).length for p in armpts
                        if 0.0 < (p - A).dot(d) < L and (p - A - d * (p - A).dot(d)).length < 0.10)
            r = rr[int(len(rr) * 0.7)] if rr else 0.045
            caps.append((A, B, r, r * 0.9))
            print(f"ARM {side}: stuk {L:.3f} m, straal {r:.3f} m ({len(rr)} punten)")
        caps.append((W, W + (W - E).normalized() * 0.07, 0.03, 0.022))       # hand
    o = botslichaam("Botslichaam", glad, caps, krimp=krimp)
    o.hide_render = True
    return o, assen


def maat_mahrokh_b():
    """Bovenstuk Mahrokh (wol, kaftan-bovenstuk tot net onder de sjerp): romp blouse ~91 cm + ~29 cm ruimte."""
    return dict(breedte=0.60, lengte=0.62, mouw_omtrek=0.44, mouw_lengte=0.32, hals_breed=0.17, hals_voor=0.10,
                hals_achter=0.025, gusset=0.09, taille=(0.12, 0.19), taille_krimp=0.22)


def mahrokh_bovenstuk(arm, shirt, slacks, maat=None, stof="wol", uit=None, naam="Tuniek"):
    """Genaaide T-tuniek (voor, achter, 2 mouwen, 2 gussets) om het MetaHuman-lichaam, gevallen en samengevoegd.
    Geeft (tuniek, botslichaam, log)."""
    botser, assen = mahrokh_botslichaam(arm, shirt, slacks)
    armen = dict(assen)
    armen["mouw_s0"], armen["mouw_straal"] = 0.10, 0.105
    armen["oksel"] = {sx: (sx * 0.20, -0.02, 1.03) for sx in (1, -1)}
    romp = dict(cx=0.0, cy=-0.02, a=0.215, b=0.25, zoom_z=0.80)
    maat = maat or maat_mahrokh_b()
    k, o, zoom = t_tuniek(naam, maat, romp, armen)
    # sjerp: de stof in een band op taillehoogte laten krimpen (koord); daarboven bloest de stof vanzelf
    t0, t1 = maat.get("taille", (0.0, 0.0))
    if t1 > t0:
        g = o.vertex_groups.new(name="Taille")
        for p in k.panelen[:2]:                       # voor- en achterpand
            for i, (u, v) in p.uv.items():
                w = 1.0 if t0 <= v <= t1 else max(0.0, 1.0 - min(abs(v - t0), abs(v - t1)) / 0.03)
                if w > 0:
                    g.add([i], w, "REPLACE")
    log = simuleer(o, botser, k.paren, zoom=zoom, stof=stof, naden=k.naden,
                   krimp_groep="Taille" if t1 > t0 else None, krimp=maat.get("taille_krimp", 0.0))
    log["gat_samen"] = naden_dicht(o, k.paren)
    if uit:
        _verslag("B", o, botser, log, log["gat_samen"], uit)
    return o, botser, log


def gewichten(o, shirt):
    """Huidgewichten van het dichtstbijzijnde punt van de blouse: voor- en achterpand alleen van romppunten (anders
    kreeg de zijkant bij de onderarm armgewichten), mouwen en gussets van alle punten."""
    from mathutils.kdtree import KDTree
    namen = {g.index: g.name for g in shirt.vertex_groups}
    romp = [v for v in shirt.data.vertices if not _hoofdgroep(shirt, v).startswith(ARMGROEPEN)]
    bomen = {}
    for sleutel, pts in (("romp", romp), ("alle", list(shirt.data.vertices))):
        kd = KDTree(len(pts))
        for i, v in enumerate(pts):
            kd.insert(v.co, i)
        kd.balance()
        bomen[sleutel] = (kd, pts)
    panelen = list(o.get("panelen", []))
    pan = o.data.attributes["paneel"].data
    soort = {}
    for poly in o.data.polygons:
        romp_vlak = panelen[pan[poly.index].value] in ("voor", "achter")
        for vi in poly.vertices:
            soort[vi] = soort.get(vi, True) and romp_vlak       # naadpunt tussen pand en mouw: alle punten
    groepen = {}
    for v in o.data.vertices:
        kd, pts = bomen["romp" if soort.get(v.index, False) else "alle"]
        _, i, _ = kd.find(v.co)
        for g in pts[i].groups:
            n = namen[g.group]
            if n not in groepen:
                groepen[n] = o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
            groepen[n].add([v.index], g.weight, "REPLACE")


def alleen_panden(o, namen=("voor", "achter")):
    """Kopie van het kledingstuk met alleen de vlakken van de genoemde stukken (bv. voor maten van de romp)."""
    panelen = list(o.get("panelen", []))
    c = o.copy()
    c.data = o.data.copy()
    c.modifiers.clear()
    bpy.context.collection.objects.link(c)
    bm = bmesh.new()
    bm.from_mesh(c.data)
    lay = bm.faces.layers.int.get("paneel")
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if panelen[f[lay]] not in namen], context="FACES")
    bm.to_mesh(c.data)
    bm.free()
    return c


def mahrokh_borduur(o, maat, mouwband=0.06, voorband=0.06):
    """Borduurbanden als vlakken van het patroon zelf (geen losse buizen meer): mouwrand (onderste `mouwband` van de
    mouw) en voorband (midden voorpand, van het halsgat tot de zoom). Vlakattribuut "borduur" = 1 en de UV van die
    vlakken als band: u langs de band (meter), v 0..1 dwars (zoals M_EW_Borduur verwacht)."""
    panelen = list(o.get("panelen", []))
    pan = o.data.attributes["paneel"].data
    bor = o.data.attributes.get("borduur") or o.data.attributes.new("borduur", "INT", "FACE")
    uvl = o.data.uv_layers.active
    Ls, Lb, hv = maat["mouw_lengte"], maat["lengte"], maat["hals_voor"]
    n = 0
    for poly in o.data.polygons:
        naam = panelen[pan[poly.index].value]
        uvs = [Vector(uvl.data[li].uv) for li in poly.loop_indices]
        c = sum(uvs, Vector((0, 0))) / len(uvs)
        nieuw = None
        if naam.startswith("mouw") and c.y > Ls - mouwband:
            nieuw = [(q.x, (q.y - (Ls - mouwband)) / mouwband) for q in uvs]
        elif naam == "voor" and abs(c.x) < voorband / 2 and c.y < Lb - hv:
            nieuw = [((Lb - q.y) / 1.15, (q.x + voorband / 2) / voorband) for q in uvs]
        if nieuw:
            bor.data[poly.index].value = 1
            for li, q in zip(poly.loop_indices, nieuw):
                uvl.data[li].uv = q
            n += 1
    print(f"BORDUUR: {n} vlakken (mouwranden + voorband)")


def proef_b(uit):
    sys.path.insert(0, str(HIER))
    import mahrokh_kleding as mk                     # load_body (MetaHuman-lichaam + blouse + broek)
    arm, meshes = mk.load_body()
    shirt, slacks = meshes["f_med_nrw_shirt"], meshes["f_med_nrw_slacks"]
    o, botser, log = mahrokh_bovenstuk(arm, shirt, slacks, uit=uit)
    gewichten(o, shirt)
    mahrokh_borduur(o, maat_mahrokh_b())
    body = meshes["f_med_nrw_body"]
    kl = {o: (0.55, 0.12, 0.10), body: (0.80, 0.66, 0.58), slacks: (0.4, 0.4, 0.42)}
    for r in ("voor", "zij", "schuin"):
        render([o, body, slacks], Path(uit) / f"patroon_B_{r}_lichaam.png", kl, r, (0, 0, 1.0), 1.3)


if __name__ == "__main__":
    main()
