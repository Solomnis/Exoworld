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
        self.gat_rand = set() # randpunten van een gat (gezichtsopening), zie gat_snap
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

    def paneel(self, naam, omtrek, plaats, gat=None, rand_vast=True, knopen_u=(), knopen_v=(), knopen_omtrek=True,
               gat_snap=None):
        """omtrek: lijst (u, v) in meter (veelhoek, met de klok mee of tegen); plaats(u, v) -> Vector (3D-start);
        gat(u, v) -> True voor vakjes die weg moeten (halsgat). knopen_u/v: extra netlijnen (naadeinden, halsgat);
        de hoeken van de omtrek zijn knopen (knopen_omtrek=False bij een omtrek met bogen: anders veel smalle vakjes).
        gat_snap(u, v) -> (u, v) op de rand van het gat (bv. ovaal): randpunten van het gat komen daar precies op te
        liggen (nette gezichtsopening) en staan in p.gat_rand. Net = regelmatig (~stap), rechthoeken passen precies."""
        p = Paneel(naam, len(self.panelen))
        self.panelen.append(p)
        us = [q[0] for q in omtrek]
        vs = [q[1] for q in omtrek]
        U = self._lijnen(min(us), max(us), (list(us) if knopen_omtrek else []) + list(knopen_u))
        V = self._lijnen(min(vs), max(vs), (list(vs) if knopen_omtrek else []) + list(knopen_v))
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
            idx = len(self.co)
            if op_rand and rand_vast:               # schuine randen netjes op de omtrek leggen (rechthoek: geen effect)
                q, d = _dichtst_op_rand((u, v), omtrek)
                if d < 0.75 * max(du, dv):
                    u, v = q
                elif gat_snap:                      # niet op de omtrek: rand van het gat
                    u, v = gat_snap(u, v)
                    p.gat_rand.add(idx)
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

    def paneel_pool(self, naam, r0, r1, hoek, plaats, n_hoek, n_r):
        """Cirkelsegment (straal r0..r1, `hoek` rad, midden langs +v) als poolnet: n_r ringen x n_hoek vakjes; bogen en
        zijranden liggen exact op de omtrek (nette zoom). u = r sin(psi), v = r cos(psi)."""
        p = Paneel(naam, len(self.panelen))
        self.panelen.append(p)
        for j in range(n_r + 1):
            r = r0 + (r1 - r0) * j / n_r
            for i in range(n_hoek + 1):
                psi = -hoek / 2 + hoek * i / n_hoek
                u, v = r * math.sin(psi), r * math.cos(psi)
                idx = len(self.co)
                self.co.append(Vector(plaats(u, v)))
                self.plat.append((u, v))
                p.punten[(i, j)] = idx
                p.uv[idx] = (u, v)
                if i in (0, n_hoek) or j in (0, n_r):
                    p.rand.add(idx)
        for j in range(n_r):
            for i in range(n_hoek):
                self.vlakken.append(([p.punten[(i, j)], p.punten[(i + 1, j)], p.punten[(i + 1, j + 1)],
                                      p.punten[(i, j + 1)]], p.nr))
        p.du = p.dv = min((r1 - r0) / n_r, hoek * r0 / n_hoek)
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
        return self.naai_lijst(self.rand(pa, *seg_a), self.rand(pb, *seg_b), naam)

    def naai_lijst(self, ra, rb, naam=None):
        """Naad tussen twee lijsten (t, puntindex), t = 0..1 langs de naad (ook voor gebogen randen)."""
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


def mouw_plaats(as_, s0, omtrek, straal, breed=None):
    """Plaats(u, v) voor een mouw (rechthoek omtrek x lengte) als halfopen koker om de arm: u = 0 voor-onder,
    u = omtrek/2 boven (schouderlijn), u = omtrek achter-onder; v = 0 bij de schouder, v langs de arm.
    Ronde 7: breed(v) = breedte van de (taps toelopende) mouw op v; de koker wordt evenredig nauwer."""
    def f(u, v):
        t, boven, voor = as_.stelsel(s0 + v)
        k = breed(v) / omtrek if breed else 1.0
        phi = (omtrek / 2 - u) / straal              # u < omtrek/2: naar voren (hoek blijft gelijk)
        return as_.punt(s0 + v) + (boven * math.cos(phi) + voor * math.sin(phi)) * straal * k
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
             krimp=0.0, zoom=None, extra_botsers=(), meet_elke=10, kwaliteit=12, naden=None, vast=None):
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
    if w.get("buig_groep") and o.vertex_groups.get(w["buig_groep"]):   # ronde 8: stijfheid per gebied
        s.vertex_group_bending = w["buig_groep"]
        s.bending_stiffness_max = w["bending_max"]
    s.tension_damping = s.compression_damping = s.shear_damping = 5.0
    s.bending_damping = 0.5
    s.use_sewing_springs = True
    s.sewing_force_max = 0.0                         # 0 = geen limiet
    s.rest_shape_key = o.data.shape_keys.key_blocks["Patroon"]
    if vast:                                         # vastgespeld (bv. rand van de gezichtsopening): blijft op de start
        s.vertex_group_mass = vast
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
    for n, pp in ((n, pp) for n, pp in (naden or {}).items() if pp):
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


def strijk(o, iteraties=6, lam=0.5, mu=-0.53):
    """Hele stuk licht strijken na het samenvoegen (ronde 3): Taubin-filter (stap lam, dan terug mu) haalt de sim-ruis
    van één vakje weg (in het spel hoekige trapjes op Yadgars rug) zonder te krimpen; de grote plooien blijven.
    Randen (zoom, hals, mouwopening) blijven liggen. (bmesh smooth_laplacian_vert met volumebehoud ontplofte op de
    samengevoegde naden: punten met veel buren.)"""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    buren = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
    vrij = [i for i, v in enumerate(bm.verts) if not v.is_boundary and buren[i]]
    pos = [v.co.copy() for v in bm.verts]
    for _ in range(iteraties):
        for f in (lam, mu):
            nieuw = {i: pos[i] + (sum((pos[j] for j in buren[i]), Vector()) / len(buren[i]) - pos[i]) * f for i in vrij}
            for i, q in nieuw.items():
                pos[i] = q
    for v, q in zip(bm.verts, pos):
        v.co = q
    bm.normal_update()
    bm.to_mesh(o.data)
    bm.free()
    print(f"STRIJK: {o.name} {iteraties}x Taubin ({lam}/{mu})")


def render(objs, pad, kleuren=None, richting="voor", midden=(0, 0, 1.1), schaal=1.1, res=(700, 900), kleur=None):
    """Workbench-render (snel, zonder GPU-belichting): ortho-camera voor (-y) of zij (+x). kleur: "VERTEX" = actieve
    vertexkleur (ronde 5: materiaal + slijtage)."""
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = kleur or ("OBJECT" if kleuren else "MATERIAL")   # zonder kleuren: materiaalkleur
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
def _seg_dichtst(p, a, b):
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / max(1e-12, dx * dx + dy * dy)))
    q = (ax + dx * t, ay + dy * t)
    return q, math.dist(p, q)


def overslag_lijnen(maat):
    """Ronde 7 (R4, moodboard #1/#2/#8): hals en sluiting van het voorpand (patroonmaat u, v; u > 0 = links van de
    drager). soort "kruis": het linkerpand slaat over naar rechts; zijn rand loopt van de linkerhals (A) schuin naar
    de rechterzijnaad onder de arm (B) en is daar vastgestrikt; boven ligt een V open (hemd zichtbaar), punt P op de
    rand op diepte `diep` onder de schouderlijn. soort "open": open voorkant, V van de hals tot `diep`, twee randen.
    Geeft dict met hoeken en randen (lijst lijnstukken waarlangs een beleg ligt)."""
    ov = maat["overslag"]
    W, Lb = maat["breedte"], maat["lengte"]
    hb, hv = maat["hals_breed"] / 2, maat["hals_voor"]
    A, Cr = (hb, Lb - hv), (-hb, Lb - hv)
    vP = Lb - ov["diep"]
    if ov.get("soort", "kruis") == "kruis":
        B = (-W / 2, ov.get("zij_v", Lb - maat["mouw_omtrek"] / 2 - 0.08))
        t = (A[1] - vP) / (A[1] - B[1])
        P = (A[0] + (B[0] - A[0]) * t, vP)
        return dict(soort="kruis", A=A, B=B, C=Cr, P=P, randen=[(A, B)], gat=[(A, P), (Cr, P)])
    w = ov.get("onder", 0.012)
    PL, PR = (w, vP), (-w, vP)
    return dict(soort="open", A=A, C=Cr, PL=PL, PR=PR, randen=[(A, PL), (Cr, PR)], gat=[(A, PL), (Cr, PR), (PL, PR)])


def overslag_hals(maat):
    """gat(u, v), gat_snap(u, v), knopen_u, knopen_v voor het voorpand met overslag/open voorkant."""
    L = overslag_lijnen(maat)
    Lb, hb = maat["lengte"], maat["hals_breed"] / 2
    if L["soort"] == "kruis":
        poly = [L["A"], L["C"], L["P"]]
    else:
        poly = [L["A"], L["C"], L["PR"], L["PL"]]
    segs = L["gat"] + [((hb, Lb), L["A"]), ((-hb, Lb), L["C"])]

    def gat(u, v):
        return (abs(u) < hb and v > L["A"][1]) or _binnen_veelhoek((u, v), poly)

    def snap(u, v):
        return min((_seg_dichtst((u, v), a, b) for a, b in segs), key=lambda x: x[1])[0]
    pts = poly + [(hb, Lb), (-hb, Lb)]
    return gat, snap, tuple(sorted({round(p[0], 4) for p in pts})), tuple(sorted({round(p[1], 4) for p in pts}))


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
    ov = maat.get("overslag")
    if ov:                                            # ronde 7 (R4): overslag of open voorkant, hals = V
        vgat, vsnap, ku, kv = overslag_hals(maat)
        voor = k.paneel("voor", rechthoek(W, Lb), lambda u, v: Vector((*vb(u), z0 + v)), gat=vgat, gat_snap=vsnap,
                        knopen_u=ku, knopen_v=(oksel, oksel - g) + kv)
    else:
        voor = k.paneel("voor", rechthoek(W, Lb), lambda u, v: Vector((*vb(u), z0 + v)),
                        gat=lambda u, v: abs(u) < hb and v > Lb - hv, knopen_u=(-hb, hb),
                        knopen_v=(oksel, oksel - g, Lb - hv))
    achter = k.paneel("achter", rechthoek(W, Lb), lambda u, v: Vector((*ab(u), z0 + v)),
                      gat=lambda u, v: abs(u) < hb and v > Lb - ha, knopen_u=(-hb, hb),
                      knopen_v=(oksel, oksel - g, Lb - ha))
    mouwen, gussets = {}, {}
    # ronde 7 (R13): mouw taps naar de pols (mouw_pols = omtrek aan de pols; trapezium vanaf de gusset)
    # (proef: trapezium-patroon liet de mouwen in de simulatie instorten - rek 270-340 %; standaard daarom krimp in
    # de simulatie, zie mahrokh_bovenstuk; het trapezium alleen met maat["mouw_taps"] == "patroon")
    tp = (C - maat.get("mouw_pols", C)) / 2 if maat.get("mouw_taps") == "patroon" else 0.0
    mouw_breed = (lambda v: C - 2 * tp * max(0.0, (v - g) / (Ls - g))) if tp > 1e-4 else None
    mouw_omtrek = [(0, 0), (C, 0), (C, g), (C - tp, Ls), (tp, Ls), (0, g)] if tp > 1e-4 else \
        [(0, 0), (C, 0), (C, Ls), (0, Ls)]
    for sx in (1, -1):
        mouwen[sx] = k.paneel(f"mouw_{'l' if sx > 0 else 'r'}", mouw_omtrek,
                              mouw_plaats(armen[sx], armen["mouw_s0"], C, armen["mouw_straal"], mouw_breed),
                              knopen_u=(C / 2,), knopen_v=(g,))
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
        k.naai(m, ((0, g), (tp, Ls)), m, ((C, g), (C - tp, Ls)), f"mouwnaad_{sx}")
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


def mahrokh_botslichaam(arm, shirt, slacks, krimp=0.003, rok=0.022, zmap=None, romp_in=0.0, arm_in=0.0, plat=None):
    """Eén gesloten, glad botslichaam voor romp + armen van het MetaHuman-lichaam (Ada/Mahrokh): romp per hoogte en
    richting uit de blouse (alleen romppunten), onder de 0,95 m de broek + `rok` (de rok zit daar), armen als capsules
    langs de botten (straal uit de mouwen van de blouse), hals als capsule; alles `krimp` naar binnen."""
    torso, armpts = [], []
    for v in shirt.data.vertices:
        (armpts if _hoofdgroep(shirt, v).startswith(ARMGROEPEN) else torso).append(v.co.copy())
    if zmap:                                         # Taro: boorden van de hoodie hebben romp-gewichten en maakten
        torso = [p for p in torso if abs(p.x) < 0.27]   # vliezen van de taille naar de polsen (stof bleef haken)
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
        if romp_in and z > 0.97:                              # ronde 7 (R13): hoodie van Taro is ruim; romp
            r = [x - romp_in * min(1.0, (z - 0.97) / 0.06) for x in r]   # dichter op het lijf (niet de heup/rok)
        ringen.append((z, cy, r))
    if plat:                                                  # ronde 8 (R1, regisseur v09: "romp bloest boven de
        # sjerp"): Taro's hoodie bolt bij de buik (zak/onderband) 4 cm vóór de borst uit; het botslichaam boven de
        # sjerp mag voor en opzij niet verder uitsteken dan de borst (z_ref) + `voor`/`zij` (lineair tot 0 bij z_ref)
        z0, zr = plat.get("z0", 0.97), plat.get("z_ref", 1.16)
        ref = min(ringen, key=lambda q: abs(q[0] - zr))
        hoek = [2 * math.pi * i / seg for i in range(seg)]
        ry = [ref[1] + ref[2][i] * math.sin(a) for i, a in enumerate(hoek)]
        rx = [abs(ref[2][i] * math.cos(a)) for i, a in enumerate(hoek)]
        n = 0
        for j, (z, cy, r) in enumerate(ringen):
            if not (z0 <= z < ref[0]):
                continue
            t = (ref[0] - z) / (ref[0] - z0)
            for i, a in enumerate(hoek):
                s_, c_ = math.sin(a), math.cos(a)
                lim = r[i]
                if s_ < -0.2:                                 # voorkant (-y)
                    lim = min(lim, (ry[i] - plat.get("voor", 0.010) * t - cy) / s_)
                if abs(c_) > 0.5:                             # zijkant
                    lim = min(lim, (rx[i] + plat.get("zij", 0.010) * t) / abs(c_))
                if lim < r[i] - 1e-4:
                    n += 1
                    r[i] = max(lim, 0.6 * r[i])
        print(f"BOTSLICHAAM plat: {n} straalvakjes boven de sjerp ingetrokken (ref z {ref[0]:.2f})")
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
        if zmap:                                              # mannen (Taro): botten naar vrouwenmaat, zoals de vormen
            for q in (S, E, W):
                q.z = zmap(q.z)
        assen[sx] = As([S, E, W])
        for A, B in ((S, E), (E, W)):
            d = (B - A).normalized()
            L = (B - A).length
            rr = sorted((p - A - d * (p - A).dot(d)).length for p in armpts
                        if 0.0 < (p - A).dot(d) < L and (p - A - d * (p - A).dot(d)).length < 0.10)
            r = rr[int(len(rr) * 0.7)] if rr else 0.045
            if arm_in:                                        # ronde 7: arm dichter op het lijf (hoodiemouw ruim)
                r = max(r - arm_in, 0.036 if A == S else 0.030)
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


def mahrokh_bovenstuk(arm, shirt, slacks, maat=None, stof="wol", uit=None, naam="Tuniek", zmap=None, romp=None,
                      oksel_x=0.20, mouw_straal=0.105, strijken=None, romp_in=0.0, arm_in=0.0, plat=None):
    """Genaaide T-tuniek (voor, achter, 2 mouwen, 2 gussets) om het MetaHuman-lichaam, gevallen en samengevoegd.
    zmap/romp/oksel_x/mouw_straal: voor mannen (Taro, in vrouwenmaat gerekend). Geeft (tuniek, botslichaam, log)."""
    botser, assen = mahrokh_botslichaam(arm, shirt, slacks, zmap=zmap, romp_in=romp_in, arm_in=arm_in, plat=plat)
    armen = dict(assen)
    armen["mouw_s0"], armen["mouw_straal"] = 0.10, mouw_straal
    armen["oksel"] = {sx: (sx * oksel_x, -0.02, 1.03) for sx in (1, -1)}
    romp = romp or dict(cx=0.0, cy=-0.02, a=0.215, b=0.25, zoom_z=0.80)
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
    pols = maat.get("mouw_pols")
    if pols and t1 > t0 and maat.get("mouw_taps") == "krimp":     # (proef: krimp liet de mouwen ook instorten)   # ronde 7 (R13): mouw taps naar de pols door
        g = o.vertex_groups["Taille"]                 # krimp van de onderste 65 % van de mouw (zelfde krimpgroep)
        kr = maat.get("taille_krimp", 0.22)
        Ls = maat["mouw_lengte"]
        want = min(kr, 1.0 - pols / maat["mouw_omtrek"])
        for p in k.panelen:
            if p.naam.startswith("mouw"):
                for i, (u, v) in p.uv.items():
                    t = min(1.0, max(0.0, (v - 0.35 * Ls) / (0.55 * Ls)))
                    if t > 0:
                        g.add([i], want * t / kr, "REPLACE")
    log = simuleer(o, botser, k.paren, zoom=zoom, stof=stof, naden=k.naden,
                   krimp_groep="Taille" if t1 > t0 else None, krimp=maat.get("taille_krimp", 0.0))
    log["gat_samen"] = naden_dicht(o, k.paren)
    if strijken:
        strijk(o, *strijken)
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


def uv_kaart(o, paneel="voor"):
    """Ronde 7: functie (u, v) in patroonmaat -> (3D-punt, normaal) op het gevallen stuk `paneel` (UV = patroonmaat,
    dus vóór mahrokh_borduur aanroepen); None buiten het stuk."""
    from mathutils.geometry import barycentric_transform, intersect_point_tri_2d
    from mathutils.kdtree import KDTree
    panelen = list(o.get("panelen", []))
    pan = o.data.attributes["paneel"].data
    uvl = o.data.uv_layers[0].data
    tris = []
    for poly in o.data.polygons:
        if panelen[pan[poly.index].value] != paneel:
            continue
        li = list(poly.loop_indices)
        for a, b, c in ((li[0], li[1], li[2]), (li[0], li[2], li[3])) if len(li) == 4 else ((li[0], li[1], li[2]),):
            uvs = [Vector((*uvl[x].uv, 0.0)) for x in (a, b, c)]
            cos = [o.data.vertices[o.data.loops[x].vertex_index].co.copy() for x in (a, b, c)]
            tris.append((uvs, cos, poly.normal.copy()))
    kd = KDTree(len(tris))
    for i, (uvs, _, _) in enumerate(tris):
        kd.insert(sum(uvs, Vector()) / 3, i)
    kd.balance()

    def f(u, v):
        p = Vector((u, v, 0.0))
        for _, i, _ in kd.find_n(p, 16):
            uvs, cos, n = tris[i]
            if intersect_point_tri_2d(p.xy, uvs[0].xy, uvs[1].xy, uvs[2].xy):
                return barycentric_transform(p, *uvs, *cos), n
        return None
    return f


def overslag_band(o, maat, breed=None, lift=0.0024, stap=0.010, naam="Overslag"):
    """Ronde 7 (R4): beleg langs de rand van de overslag (of beide randen van een open voorkant): een strook stof die
    `lift` boven het voorpand ligt (rand met dikte en schaduw: de overslag leest als twee lagen). Ligt aan de kant
    van het pand (weg van de halsopening). Geeft (strook, eindpunt B en normaal) - B = plek van de strik (kruis)."""
    L = overslag_lijnen(maat)
    breed = breed or maat["overslag"].get("beleg", 0.03 if L["soort"] == "kruis" else 0.022)
    kaart = uv_kaart(o)
    pg = [L["A"], L["C"], L["P"]] if L["soort"] == "kruis" else [L["A"], L["C"], L["PR"], L["PL"]]
    mid = (sum(p[0] for p in pg) / len(pg), sum(p[1] for p in pg) / len(pg))
    bm = bmesh.new()
    uvlay = bm.loops.layers.uv.new("DiffuseUV")
    eind = None
    nt = 4
    for a, b in L["randen"]:
        d = Vector(b) - Vector(a)
        lengte = d.length
        d.normalize()
        n = Vector((-d.y, d.x))
        if n.dot(Vector(mid) - Vector(a)) > 0:       # weg van de halsopening (kant van het pand)
            n = -n
        rijen = []
        for k in range(int(lengte / stap) + 1):
            s_ = min(lengte, k * stap)
            rij = []
            for j in range(nt + 1):
                t = 0.005 + breed * j / nt                # net naast de rand (op de rand zelf valt hij soms buiten)
                q = Vector(a) + d * s_ + n * t
                r = kaart(q.x, q.y)
                if r is None:
                    rij = None
                    break
                pos, nor = r
                if nor.y > 0.3 and pos.y < 0:          # voorpand: normaal naar buiten (-y)
                    nor = -nor
                rij.append(pos + nor * lift * (1.0 - 0.6 * j / nt))
            if rij is None:
                continue
            rijen.append((k, rij))
        if L["soort"] == "kruis" and rijen:
            kk, rij = rijen[max(0, len(rijen) - 4)]
            q = Vector(a) + d * min(lengte, kk * stap) + n * (breed * 0.25)
            pos, nor = kaart(q.x, q.y)
            if nor.y > 0.3 and pos.y < 0:
                nor = -nor
            eind = (pos + nor * lift, nor.normalized())
        vs = [[bm.verts.new(p) for p in rij] for _, rij in rijen]
        for k in range(len(vs) - 1):
            if rijen[k + 1][0] != rijen[k][0] + 1:   # gat in de strook: niet overbruggen
                continue
            for j in range(nt):
                f = bm.faces.new([vs[k][j], vs[k + 1][j], vs[k + 1][j + 1], vs[k][j + 1]])
                f.smooth = True
                for loop, (x, y) in zip(f.loops, ((k, j), (k + 1, j), (k + 1, j + 1), (k, j + 1))):
                    loop[uvlay].uv = (x * stap, y * breed / nt)
    bm.normal_update()
    if bm.faces:                                      # normalen naar voren (-y)
        if sum(f.normal.y for f in bm.faces) > 0:
            for f in bm.faces:
                f.normal_flip()
    me = bpy.data.meshes.new(naam)
    bm.to_mesh(me)
    bm.free()
    s = bpy.data.objects.new(naam, me)
    bpy.context.collection.objects.link(s)
    print(f"OVERSLAG {L['soort']}: {len(me.vertices)} punten, eind {tuple(round(c, 3) for c in eind[0]) if eind else None}")
    return s, eind, L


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


# ---------------------------------------------------------------------------------------------------------------
# hoofddoek (vrouwen): kap + schoudercape als patroon (2026-12-03, ronde 2)
# ---------------------------------------------------------------------------------------------------------------
# ronde 7: zachter (was buigen 0,7: stijve voorpanden); proef met 0,38 / afschuif 12 opende de kruin (gat boven)
# ronde 8 (R3, regisseur v09: "doekpanden stijf en dik"): kap stijf (0,5, kruin blijft dicht), cape soepeler en
# zwaarder (vertexgroep Buig: 1 = kap, 0 = cape) zodat de panden langs schouders en borst vallen
STOF_DOEK = dict(mass=0.16, tension=40.0, shear=15.0, bending=0.22, air=1.0, buig_groep="Buig", bending_max=0.5)
STOF_DOEK_R7 = dict(mass=0.12, tension=40.0, shear=15.0, bending=0.5, air=1.0)
STOF_DOEK_OUD = dict(mass=0.12, tension=40.0, shear=15.0, bending=0.7, air=1.0)    # linnen, net 1,6 cm (0,18/0,45 verfrommelde, 0,06/1,2 stond als karton)


def hoofdveld(face, cx=0.0, cy=-0.012, z0=1.24, z1=1.56, dz=0.0075, seg=64, glad=10):
    """Vorm van hoofd en hals (vrouwenmaat) als straal per hoogte en richting, uit de punten van het gezichtsmodel
    (gladgestreken, nooit binnen het hoofd). Boven z1 een koepel tot `kruin`. Geeft R(z, a, kruin=1.60) in meter;
    a = hoek atan2(y - cy, x - cx) (voor = -pi/2, links/+x = 0)."""
    nz = int(round((z1 - z0) / dz)) + 1
    raw = [[0.0] * seg for _ in range(nz)]
    for p in face:
        j = int(round((p.z - z0) / dz))
        if 0 <= j < nz:
            i = int(round((math.atan2(p.y - cy, p.x - cx) % (2 * math.pi)) / (2 * math.pi) * seg)) % seg
            raw[j][i] = max(raw[j][i], math.hypot(p.x - cx, p.y - cy))
    for row in raw:                                  # lege vakjes vullen met de buren
        for _ in range(seg):
            if all(row):
                break
            row[:] = [x if x > 0 else max(row[i - 1], row[(i + 1) % seg]) for i, x in enumerate(row)]
    r = [row[:] for row in raw]
    for _ in range(glad):
        r = [[max(sum(r[min(nz - 1, max(0, j + a))][(i + b) % seg] for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9.0,
                  raw[j][i]) for i in range(seg)] for j in range(nz)]

    def R(z, a, kruin=1.60):
        if z > z1:
            t = min(1.0, (z - z1) / (kruin - z1))
            return R(z1, a) * math.sqrt(max(0.0, 1.0 - t * t))
        fj = (max(z, z0) - z0) / dz
        j0 = min(nz - 2, int(fj))
        wj = min(1.0, fj - j0)
        fi = (a % (2 * math.pi)) / (2 * math.pi) * seg
        i0 = int(fi) % seg
        wi = fi - int(fi)
        i1 = (i0 + 1) % seg
        lo = r[j0][i0] * (1 - wi) + r[j0][i1] * wi
        hi = r[j0 + 1][i0] * (1 - wi) + r[j0 + 1][i1] * wi
        return lo * (1 - wj) + hi * wj
    R.cx, R.cy = cx, cy
    return R


def hoofd_botslichaam(R, z0=1.26, extra=0.010, kruin=1.61, seg=48):
    """Gesloten glad botslichaam voor hoofd en hals (+ `extra` voor het haar onder de doek), koepel tot `kruin`."""
    ringen = []
    z = z0
    while z < kruin - 0.004:
        ringen.append((z, [(R.cx + (R(z, a, kruin) + extra) * math.cos(a), R.cy + (R(z, a, kruin) + extra) * math.sin(a))
                           for a in (2 * math.pi * i / seg for i in range(seg))]))
        z += 0.0075 if z < 1.57 else 0.004
    o = botslichaam("HoofdBotser", ringen, (), voxel=0.005, glad=4, krimp=0.0)
    o.hide_render = True
    return o


def samen_botslichaam(naam, objs, voxel=0.006, glad=3, max_vlakken=40000):
    """Eén gesloten botslichaam uit meerdere gesloten vormen (kopieën, samengevoegd, voxel-remesh = vereniging)."""
    kopie = []
    for o in objs:
        c = o.copy()
        c.data = o.data.copy()
        c.parent = None
        c.matrix_world = o.matrix_world.copy()
        bpy.context.collection.objects.link(c)
        for m in list(c.modifiers):
            if m.type not in ("SOLIDIFY",):
                c.modifiers.remove(m)
        bpy.context.view_layer.objects.active = c
        for x in bpy.context.view_layer.objects:
            x.select_set(x == c)
        for m in list(c.modifiers):
            bpy.ops.object.modifier_apply(modifier=m.name)
        kopie.append(c)
    for x in bpy.context.view_layer.objects:
        x.select_set(x in kopie)
    bpy.context.view_layer.objects.active = kopie[0]
    bpy.ops.object.join()
    o = kopie[0]
    o.name = naam
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    r = o.modifiers.new("Voxel", "REMESH")
    r.mode, r.voxel_size, r.adaptivity = "VOXEL", voxel, 0.0
    sm = o.modifiers.new("Glad", "SMOOTH")
    sm.factor, sm.iterations = 0.5, glad
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    if len(o.data.polygons) > max_vlakken:
        dm = o.modifiers.new("Dun", "DECIMATE")
        dm.ratio = max_vlakken / len(o.data.polygons)
        bpy.ops.object.modifier_apply(modifier="Dun")
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    for p in o.data.polygons:
        p.use_smooth = True
    o.modifiers.new("Botsing", "COLLISION")
    c = o.collision
    c.thickness_outer, c.thickness_inner, c.cloth_friction, c.damping = 0.004, 0.02, 6.0, 0.1
    o.hide_render = True
    print(f"BOTSLICHAAM {naam}: {len(o.data.vertices)} punten, open randen {_open_randen(o)}")
    return o


def _spiegel_paren(p, kies, tol=1e-4):
    """Naadparen tussen randpunten (u, v) en hun spiegelbeeld (-u, v) van hetzelfde stuk (symmetrisch net)."""
    rand = [(i, p.uv[i]) for i in p.rand if i not in p.gat_rand]
    paren = []
    for i, (u, v) in rand:
        if u > tol and kies(u, v):
            j, d = min(((j, math.hypot(uu + u, vv - v)) for j, (uu, vv) in rand), key=lambda x: x[1])
            if d < tol * 10:
                paren.append((i, j))
    return paren


def maat_hoofddoek():
    """Hoofddoek (maqna'a-achtig): kap om het hoofd met ovale gezichtsopening, naad over de kruin en achter langs,
    en een ronde schoudercape (hele cirkel, rond halsgat) aan de onderrand van de kap; tot v07 kin bedekt (v08: voor
    open, zie open_hals); ovaal
    van de haarlijn (1,565 m) tot onder de lip (1,405 m)."""
    # ronde 5 (R5, "dikke capuchon" in het spel): kap dichter op het hoofd (marge 2 -> 1,3 cm), gezichtsopening ruimer
    # (48 -> 54 graden, 8 -> 8,6 cm hoog: omlijst het gezicht in plaats van een bivakmuts), cape langer (22 -> 26 cm)
    # zodat hij over schouders en borst valt in plaats van als een kraag uit te steken (30 cm: vouwde op de arm)
    # ronde 6 ("van voren nog een capuchon"): opening hoger (voorhoofd/haarlijn vrij, tot 1,595 m) en breder, rand
    # onregelmatig (golf), alleen de bovenste helft vastgespeld: langs de wangen valt de doek los
    return dict(omtrek=0.64, kap_hoog=0.265, z_onder=1.385, ovaal_z=1.50, ovaal_hoek=58.0, ovaal_hoog=0.095,
                hoek_rond=0.09, cape=0.26, cape_hoek=240.0, marge=0.013, golf=(0.06, 0.035), vast_tot=-0.15,
                open_hals=0.06, omtrek_onder=0.76, stap=0.016, kruin_dip=0.05, kruin_breed=0.12)
    # ronde 6, proef 2 (opening alleen groter/losser las in Blender nog steeds als kap): de doek is voor open, van de
    # kin tot de borst (open_hals = halve breedte van de split aan de hals, patroonmaat; 0 = kin bedekt zoals
    # tot v07). Kin en hals vrij, de doek valt langs de wangen en hangt met twee voorpanden over de borst; de cape is
    # voor open (naad achter vervalt) in plaats van achter. omtrek_onder: de kap wijdt onder het midden van de opening
    # uit (trapezium, 64 -> 76 cm aan de hals): de doek valt vanaf de slapen langs de wangen in plaats van ze te volgen.


def hoofddoek_patroon(face, tuniek, naam="Hoofddoek", maat=None, uit=None, lijf=None):
    """Hoofddoek als genaaid kledingstuk: kap (rechthoek; bovenrand en achterrand met zichzelf gespiegeld genaaid =
    naad over de kruin en midden achter; ovaal gat = gezichtsopening, rand vastgespeld op een ovaal om het gezicht)
    + cape (hele cirkel, halsgat aan de onderrand van de kap). Botst met hoofd/hals en met de
    gevallen tuniek. Start: kap als koker om het hoofd (boven open, de kruinnaad trekt hem dicht), cape plat
    boven de schouders. Geeft (doek, botslichaam, log); vrouwenmaat (z)."""
    from mathutils.kdtree import KDTree
    m = dict(maat_hoofddoek(), **(maat or {}))
    C, Hb, zb, rr = m["omtrek"], m["kap_hoog"], m["z_onder"], m["hoek_rond"]
    Cb = m.get("omtrek_onder", C)                     # omtrek van de onderrand (aan de hals)
    hw = m["ovaal_hoek"] / 360.0 * C
    hh = m["ovaal_hoog"]
    vc = m["ovaal_z"] - zb

    def C_op(v):                                      # omtrek van de kap op hoogte v (patroon): trapezium tot vc
        return Cb + (C - Cb) * min(1.0, max(0.0, v / vc))
    R = hoofdveld(face)
    cx, cy = R.cx, R.cy
    hoofd = hoofd_botslichaam(R)
    # één gesloten botslichaam: hoofd/hals + lijf (botslichaam van de tuniek) + de tuniek zelf 3 cm naar binnen dik
    # (proef 1: met de open tuniek als botser schoof de cape onder de halsrand van de tuniek, rek 650 %)
    dik = tuniek.copy()
    dik.data = tuniek.data.copy()
    dik.modifiers.clear()
    bpy.context.collection.objects.link(dik)
    sd = dik.modifiers.new("Dik", "SOLIDIFY")
    sd.thickness, sd.offset, sd.use_rim = 0.03, -1.0, True
    botser = samen_botslichaam("DoekBotser", [hoofd, dik] + ([lijf] if lijf else []))
    for x in (hoofd, dik):
        bpy.data.objects.remove(x)
    # hoogte van de tuniek per (x, y): de cape start altijd 3 cm erboven
    mw = tuniek.matrix_world
    tp = [mw @ v.co for v in tuniek.data.vertices]
    kd = KDTree(len(tp))
    for i, q in enumerate(tp):
        kd.insert((q.x, q.y, 0.0), i)
    kd.balance()

    def tuniek_z(x, y):
        return max((tp[i].z for _, i, _ in kd.find_range((x, y, 0.0), 0.045)), default=-1.0)

    def r_kap(z, a):                                  # hals: minstens de omtrek van de kap; boven het ovaal: koepel
        if z > m["ovaal_z"] + hh:                     # (proef 5: als rechte koker 7 cm boven het hoofd -> vouw voorhoofd)
            return max(R(z, a, kruin=1.645) + m["marge"], 0.05)
        return max(R(min(z, 1.56), a) + m["marge"], C_op(z - zb) / (2 * math.pi) if z < 1.42 else 0.0)

    def plaats_kap(u, v):
        a = -math.pi / 2 + 2 * math.pi * u / C_op(v)
        z = zb + v
        r = r_kap(z, a)
        return Vector((cx + r * math.cos(a), cy + r * math.sin(a), z))

    k = Kledingstuk(naam, m["stap"])
    hoek = []
    for sx in (1, -1):                                # afgeronde hoeken boven-achter (geen punt achter op het hoofd)
        c = (sx * (C / 2 - rr), Hb - rr)
        hoek.append([(c[0] + sx * rr * math.cos(t), c[1] + rr * math.sin(t))
                     for t in (math.pi / 2 * q / 8 for q in range(9))])
    # ronde 3: bovenrand voor (u = 0) iets ingezakt (abnaad als een coupenaad): met een rechte bovenrand werd het
    # voorste eind van de kruinnaad een vouw van 180 graden en stond er in het spel een puntje boven het voorhoofd
    dip, dw = m["kruin_dip"], m["kruin_breed"]
    kuil = [(u, Hb - dip * (1.0 - abs(u) / dw) ** 2) for u in (dw * (1 - 2 * q / 12) for q in range(13))] if dip else []
    omtrek = [(-Cb / 2, 0.0), (Cb / 2, 0.0)] + ([(C / 2, vc)] if Cb != C else []) + hoek[0] + kuil + hoek[1][::-1]
    omtrek += [(-C / 2, vc)] if Cb != C else []
    g1, g2 = m.get("golf", (0.0, 0.0))

    def ovaal(u, v):                                  # ronde 6: onregelmatige rand (straal golft met de hoek)
        th = math.atan2((v - vc) / hh, u / hw)
        g = 1.0 + g1 * math.sin(3 * th + 0.7) + g2 * math.sin(7 * th + 2.1)
        return ((u / hw) ** 2 + ((v - vc) / hh) ** 2) / (g * g)

    def op_ovaal(u, v):
        s = math.sqrt(max(1e-9, ovaal(u, v)))
        return u / s, vc + (v - vc) / s
    w0 = m.get("open_hals", 0.0)

    def breed_onder(v):                               # halve breedte van de opening onder het midden (open voor)
        return max(w0, hw * math.sqrt(max(0.0, 1.0 - ((vc - v) / vc) ** 2)))

    def gat(u, v):
        if w0 and v < vc:
            return abs(u) < breed_onder(v)
        return ovaal(u, v) < 1.0

    def snap(u, v):
        if w0 and v < vc:
            return math.copysign(breed_onder(v), u), v
        return op_ovaal(u, v)
    kap = k.paneel("kap", omtrek, plaats_kap, gat=gat, knopen_omtrek=False,
                   knopen_u=(-hw, 0.0, hw) + ((-w0, w0) if w0 else ()), knopen_v=(vc - hh, vc + hh), gat_snap=snap)
    # cape: cirkelsegment (cape_hoek graden), opening achter = naad. Proef 3 (hele cirkel, plat gestart): stond als
    # een stijve kraag; proef 2 (270 graden, samengedrukte kegel): verfrommeld. Nu: isometrische kegel (precies het
    # platte patroon opgerold), buiten de kap en zo hoog dat hij vrij boven de schouders start; de naad trekt hem omlaag.
    Th = math.radians(m["cape_hoek"])
    ri = (Cb - 2 * w0) / Th                            # open voor: binnenboog = onderrand van de kap zonder split
    ro = ri + m["cape"]
    kc = Th / (2 * math.pi)
    hel = math.sqrt(max(0.0, 1.0 - kc * kc))
    boog = lambda r_, n=48: [(r_ * math.sin(t), r_ * math.cos(t)) for t in (-Th / 2 + Th * q / n for q in range(n + 1))]
    ruim = 0.035                                      # start buiten de kap
    proef = []
    for q in range(48):
        a_ = -math.pi / 2 + 2 * math.pi * q / 48
        for d in (0.0, 0.04, 0.08, 0.12, 0.16, 0.22):
            r = r_kap(zb, a_) + ruim + kc * d
            proef.append(tuniek_z(cx + r * math.cos(a_), cy + r * math.sin(a_)) + 0.035 + hel * d)
    z_cape = max(zb + 0.02, max(proef))

    def plaats_cape(u, v):
        rho, psi = math.hypot(u, v), math.atan2(u, v)
        a = (math.pi / 2 + psi / kc * (1 - 2 * w0 / Cb)) if w0 else (-math.pi / 2 + psi / kc)   # open: midden achter
        r = r_kap(zb, a) + ruim + kc * (rho - ri)
        return Vector((cx + r * math.cos(a), cy + r * math.sin(a), z_cape - hel * (rho - ri)))
    # poolnet (exacte bogen en rechte zijranden; een recht net op een boog gaf een zoom met tandjes)
    n_r = max(2, round(m["cape"] / m["stap"]))
    n_h = 2 * round(Th * (ri + ro) / 2 / m["stap"] / 2)
    cape = k.paneel_pool("cape", ri, ro, Th, plaats_cape, n_h, n_r)
    # naden
    k.paren += (kn := _spiegel_paren(kap, lambda u, v: v > 1e-4 or u > Cb / 2 - 1e-4))
    k.naden["kruin_rug"] = kn
    tol = 0.3 * m["stap"]

    def op_zijrand(u, v):
        return abs(abs(math.atan2(u, v)) - Th / 2) * math.hypot(u, v) < tol
    cn = [] if w0 else _spiegel_paren(cape, op_zijrand)   # open voor: zijranden van de cape = vrije voorpanden
    k.paren += cn
    k.naden["cape_rug"] = cn
    if w0:                                            # van de split rechts (u = w0) om achter heen naar links
        onder = sorted((((kap.uv[i][0] - w0) % Cb) / (Cb - 2 * w0), i) for i in kap.rand
                       if kap.uv[i][1] < 1e-4 and abs(kap.uv[i][0]) > w0 - 1e-4)
    else:
        onder = sorted(((kap.uv[i][0] + Cb / 2) / Cb, i) for i in kap.rand if kap.uv[i][1] < 1e-4)
    binnen = sorted(((math.atan2(*cape.uv[i]) + Th / 2) / Th, i) for i in cape.rand
                    if math.hypot(*cape.uv[i]) < ri + tol)
    k.naai_lijst(onder, binnen, "kap_cape")
    o = k.bouw()
    g = o.vertex_groups.new(name="Vast")
    # ronde 6: alleen de bovenste helft van de opening vast (voorhoofd/slapen); langs wangen en kin valt de rand los
    boven = {i for i in kap.gat_rand if kap.uv[i][1] > vc + m.get("vast_tot", -2.0) * hh}
    g.add(sorted(boven), 1.0, "REPLACE")
    # tweede rij om de opening half vast (nette, vlakke rand; proef 3: de rand boven het voorhoofd klapte om)
    bm_rand = set()
    for f, _ in k.vlakken:
        if any(i in boven for i in f):
            bm_rand.update(i for i in f if i not in kap.gat_rand)
    g.add(sorted(bm_rand), 1.0, "REPLACE")
    gb = o.vertex_groups.new(name="Buig")            # ronde 8: kap stijf, cape soepel (overgang 4 cm)
    for i, (u, v) in kap.uv.items():
        gb.add([i], 1.0, "REPLACE")
    for i, (u, v) in cape.uv.items():
        w_ = max(0.0, 1.0 - (math.hypot(u, v) - ri) / 0.04)
        if i not in kap.uv:
            gb.add([i], w_, "REPLACE")
    zoom = [i for i in cape.rand if math.hypot(*cape.uv[i]) > ro - tol]
    print(f"HOOFDDOEK patroon: kap {len(kap.punten)} punten (gezichtsrand {len(kap.gat_rand)} vast), cape "
          f"{len(cape.punten)} (start z {z_cape:.3f}), naden kruin/rug {len(kn)}, cape-rug {len(cn)}, kap-cape {len(k.naden['kap_cape'])}")
    log = simuleer(o, botser, k.paren, zoom=zoom, stof=STOF_DOEK, naden=k.naden, vast="Vast", naai_beelden=15,
                   val_beelden=105)
    log["gat_samen"] = naden_dicht(o, k.paren)
    o.vertex_groups.remove(o.vertex_groups["Vast"])
    if o.vertex_groups.get("Buig"):
        o.vertex_groups.remove(o.vertex_groups["Buig"])
    pos = [v.co.copy() for v in o.data.vertices]
    log["binnen_tuniek"] = binnen_schil(pos, tuniek)
    log["binnen_hoofd"] = binnen_botser(pos, botser)
    print(f"HOOFDDOEK klaar: naadgat {log['naadgat'] * 100:.2f} cm (na samenvoegen {log['gat_samen'] * 100:.2f} cm "
          f"voor), binnen hoofd {log['binnen_hoofd']}, onder de tuniek {log['binnen_tuniek']}, zoom "
          f"{log['zoom_start']:.3f} -> {log['zoom_eind']:.3f} m (laatste 20 beelden {log['zoom_laatste20'] * 100:+.1f} cm),"
          f" {len(o.data.vertices)} punten")
    return o, botser, log


def binnen_schil(pos, schil, diep=0.025):
    """Aantal punten aan de binnenkant van een open schil (tuniek, zonder modifiers), hoogstens `diep` eronder."""
    me = schil.data
    mw = schil.matrix_world
    bvh = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    n = 0
    for p in pos:
        loc, nor, _, d = bvh.find_nearest(p)
        if loc is not None and d < diep and (p - loc).dot(nor) < -0.001:
            n += 1
    return n


if __name__ == "__main__":
    main()
