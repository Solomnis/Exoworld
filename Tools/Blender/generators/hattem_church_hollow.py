"""Holle versie van de Sint-Andreaskerk (2026-12-01), als LOSSE kopie: SM_Kerk_Hattem_Hol. Nog niet in het spel.

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/hattem_church_hollow.py -- --out pad.blend

Gebruikt hattem_church.build() ongewijzigd en vervangt alleen onderdelen in dit proces (het bestand zelf verandert niet):
- Openings: ruimtes uitsnijden (wit gekalkt), vensters tot binnen open achter het glas, het zuidportaal zonder vaste deur;
- plinth_edge: opening in de plint bij de doorgang van het koor naar de zuidkapel;
- hw.finish: de zes dichte botsingsvormen worden muren, pijlers, vloeren (church_interior_test.py) en plafonds.
De toevalsgetallen worden in dezelfde volgorde gebruikt (ook voor de weggelaten deur), zodat de buitenkant gelijk blijft.
Maten binnen zijn aannames (❓, docs/research/KERK_INTERIEUR_1535.md). Gewelven: church_vaults.py (net onder de
vlakke plafonds en het massieve dak). Nog geen deuren of inrichting; de toren blijft dicht. Na het maken volgen een stralentest (gaten en vlakken die van binnen omgekeerd zijn) en
een obstakeltest (botsing of zichtbare steen in deur en doorgangen; vond op 2026-12-01 de plint, daarna hersteld).
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hattem_church as hc  # noqa: E402
import church_interior_test as plan  # noqa: E402
import church_vaults as cv  # noqa: E402
import church_floor as cf  # noqa: E402
import church_doors as cd  # noqa: E402

hw, STONE, OAK, IRON = hc.hw, hc.STONE, hc.OAK, hc.IRON
NAME = "SM_Kerk_Hattem_Hol"
KALK = "MI_Kalk_Binnen"          # schone kalk zonder verwering (Tools/Unreal/setup_church_materials.py)
W, F = plan.WALL, plan.FLOOR
N, C, NC, SC, T = hc.NAVE, hc.CHOIR, hc.N_CHAPEL, hc.S_CHAPEL, hc.TOWER
U0, U1 = N["u0"] + W, N["u1"] - W                    # binnenkant schip
TOP = dict(aisle=8.2, nave=16.5, choir=14.5, nc=7.8, sc=8.0)          # vlakke plafonds (voorlopig)
Z_CAP = 3.4                                         # bovenkant pijlers, begin van de arcadebogen
# het koor is breder dan het hoge schip: de westmuur van het koor blijft dus staan, anders zit er boven het dak van de
# zijbeuk een gat naar buiten (gevonden met de stralentest, 2026-12-01)
CHOIR_IN = hc.apse_plan(C["u0"] + W, C["uc"], C["vc"], C["r"] - W)
SC_IN = hc.apse_plan(SC["u0"] + W, SC["uc"], SC["vc"], SC["r"] - W)
NC_IN = (NC["u0"] + W, NC["u1"] - W, NC["v0"] + W, NC["v1"] - W)
# doorgangen: (punt, normaal, breedte, begin van de boog, d0, d1)
PASSAGES = [((C["u0"], C["vc"]), (1, 0), 2 * (C["r"] - W) - 1.4, 5.0, W + 0.15, -W - 0.1),        # triomfboog
            ((4.0, -6.45), (1, 0), 1.2, 2.2, W + 0.15, -W - 0.1),                                  # zuidbeuk - kapel
            ((4.0, 7.65), (1, 0), 2.9, 2.6, W + 0.15, -W - 0.1),                                   # noordbeuk - kapel
            ((9.3, C["vc"] - C["r"]), (0, -1), 2.6, 2.4, W + 0.15, -W - 0.15)]                     # koor - zuidkapel

STEEN = "MI_Zandsteen_Binnen"     # schoon zandsteen zonder verwering en zonder afgeschuinde randjes (veel driehoeken)
PLAVUIS = "MI_Plavuizen_Binnen"
ZERK, TEKEN = "MI_Zerk_Binnen", "MI_Zerk_Teken_Binnen"
WINDOWS = []                                        # (punt, normaal, breedte, begin van de boog, soort) voor de gewelfcontrole


CLIP = (U0 - 0.15, U1 + 0.15)    # einde van kappen en ribben van schip en zijbeuken (in de muur)


def make_vaults(fixed_depth=None):
    """Geboorte- en kruinhoogtes ❓. Grenzen (gemeten 2026-12-01): onderkant dak zijbeuken ~8,13 m, koor ~14,22 m;
    vlakke plafonds schip ~16,47, noordkapel ~7,77 en zuidkapel ~7,98 m."""
    out = []
    for i in range(hc.BAYS):                        # hele traveeën, zodat kap en venster op een lijn liggen (de
        a, b = N["u0"] + plan.BAY * i, N["u0"] + plan.BAY * (i + 1)      # eerste en laatste lopen in de muur door)
        w = "w" if i == 0 else ""
        out += [cv.Cross(f"zuidbeuk {i}", a, b, N["vs"] + W, N["cs"], 3.8, 8.0, w + "zn", CLIP),
                cv.Cross(f"noordbeuk {i}", a, b, N["cn"], N["vn"] - W, 3.8, 8.0, w + "zn", CLIP),
                cv.Cross(f"schip {i}", a, b, N["cs"] + W, N["cn"] - W, 10.5, 16.4, w + "zn", CLIP)]
    u0, u1, v0, v1 = NC_IN
    um = 10.3                                       # tussen de twee noordvensters (u = 7,2 en 13,4)
    out += [cv.Cross("noordkapel 0", u0, um, v0, v1, 3.8, 7.75, "wzn"), cv.Cross("noordkapel 1", um, u1, v0, v1, 3.8, 7.75, "ezn")]
    k = math.sqrt(0.5)

    def apse(uc, vc, rr, width, apex):
        return [((uc + rr * a, vc + rr * b), (a, b), width, apex) for a, b in ((1, 0), (k, k), (k, -k))]
    # koor: noord- en zuidvenster liggen 1,8 m verspringend (21,0 en 22,8); daarom een verspringend net met stap 3,6 m
    rr = C["r"] - W
    north, south = C["vc"] + rr, C["vc"] - rr
    ln = [21.0 - 3.6 * i for i in range(5)]
    ls = [22.8 - 3.6 * i for i in range(5)]
    lun = [((u, north), (0, 1), 3.0, 13.6) for u in ln] + [((u, south), (0, -1), 3.0, 13.6) for u in ls]
    nn, ns = [22.8 - 3.6 * i for i in range(5)], [21.0 - 3.6 * i for i in range(5)]       # ribben beginnen tussen de kappen
    lines = [((a, north), (b, south)) for a in nn for b in ns if abs(a - b) < 5.5]
    lines += [((C["uc"], C["vc"]), q) for q in CHOIR_IN[1:5]]
    out.append(cv.Net("koor", C["u0"] + W, C["uc"], C["vc"], rr, 9.0, 14.1,
                      lun + apse(C["uc"], C["vc"], rr, 3.0, 13.6), lines, fixed_depth))
    # zuidkapel: vensters zuid op 7,6 en 12,6; noord een steekkap boven de doorgang naar het koor (9,3)
    rr = SC["r"] - W
    north, south = SC["vc"] + rr, SC["vc"] - rr
    lun = [((u, south), (0, -1), 2.9, 7.6) for u in (7.6, 12.6)] + [((9.3, north), (0, 1), 3.4, 6.9)]
    pairs = ((5.1, 7.0), (10.1, 7.0), (10.1, 12.2), (15.1, 12.2), (15.1, 17.4), (5.1, 12.2), (10.1, 17.4), (15.1, 7.0))
    lines = [((a, south), (b, north)) for a, b in pairs] + [((SC["uc"], SC["vc"]), q) for q in SC_IN[1:5]]
    out.append(cv.Net("zuidkapel", SC["u0"] + W, SC["uc"], SC["vc"], rr, 3.8, 7.9,
                      lun + apse(SC["uc"], SC["vc"], rr, 2.2, 7.35), lines, fixed_depth))
    return out


VAULTS = make_vaults()


PILLARS = [(N["u0"] + plan.BAY * i, v) for v in (N["cs"] + W / 2, N["cn"] - W / 2) for i in range(1, hc.BAYS)]
# zerken per gebied (u0, u1, v0, v1, kans ❓); vrij: achter de deur en de plek van het hoofdaltaar in het koor
SLAB_AREAS = [(U0, U1, N["cs"] + W, N["cn"] - W, 0.55), (U0, U1, N["vs"] + W, N["cs"], 0.4), (U0, U1, N["cn"], N["vn"] - W, 0.4),
              (C["u0"] + W, 21.0, C["vc"] - C["r"] + W, C["vc"] + C["r"] - W, 0.4),
              (*NC_IN, 0.35), (SC["u0"] + W, 16.0, SC["vc"] - SC["r"] + W, SC["vc"] + SC["r"] - W, 0.35)]
SLAB_FREE = [(plan.DOOR_U - 1.3, plan.DOOR_U + 1.3, N["vs"], N["vs"] + W + 1.2)]
SLABS = cf.layout(SLAB_AREAS, PILLARS, plan.PILLAR, SLAB_FREE)


def in_room(u, v):
    return any(a <= u <= b and c <= v <= d for a, b, c, d, _ in SLAB_AREAS)


class OnlyStone:
    """Vangt de vaste deur op: alleen de zandstenen drempel gaat door, hout en ijzer niet."""
    def __init__(self, g):
        self.g = g

    def hull(self, mat, pts):
        if mat == STONE:
            self.g.hull(mat, pts)

    def add(self, mat, bm, uv="box"):
        if mat == STONE:
            self.g.add(mat, bm, uv)
        else:
            bm.free()


class Nothing:
    """Maakt niets; alleen om de toevalsgetallen van een weggelaten stuk toch te gebruiken."""
    def hull(self, mat, pts):
        pass


class HollowOpenings(hc.Openings):
    def __init__(self):
        super().__init__()
        self.furnished = False
        rooms = [hc.bm_box(U0, U1, N["vs"] + W, N["cs"], F, TOP["aisle"]),
                 hc.bm_box(U0, U1, N["cn"], N["vn"] - W, F, TOP["aisle"]),
                 hc.bm_box(U0, U1, N["cs"] + W, N["cn"] - W, F, TOP["nave"]),
                 hc.bm_prism(CHOIR_IN, F, TOP["choir"]), hc.bm_prism(SC_IN, F, TOP["sc"]),
                 hc.bm_box(*NC_IN, F, TOP["nc"])]
        for bm in rooms:
            self._cutter(bm, KALK)
        for p, n, w, spring, d0, d1 in PASSAGES:
            self._cutter(hc.profile_prism(hc.wall_frame(p, n), hc.arch_profile(w, F, spring, "spits"), d0, d1), STEEN)
        # arcaden: onder Z_CAP de hele strook open (daar komen de pijlers), daarboven per travee een spitsboog
        for v, n in ((N["cs"], (0, -1)), (N["cn"], (0, 1))):
            lo, hi = sorted((v + n[1] * 0.1, v - n[1] * (W + 0.1)))
            self._cutter(hc.bm_box(U0 + 0.02, U1 - 0.02, lo, hi, F, Z_CAP), KALK)
            for i in range(hc.BAYS):
                a = U0 + 0.02 if i == 0 else N["u0"] + plan.BAY * i + plan.PILLAR
                b = U1 - 0.02 if i == hc.BAYS - 1 else N["u0"] + plan.BAY * (i + 1) - plan.PILLAR
                f = hc.wall_frame(((a + b) / 2, v), n)
                self._cutter(hc.profile_prism(f, hc.arch_profile(b - a, Z_CAP - 0.1, Z_CAP + 0.2, "spits"), 0.1, -W - 0.1), STEEN)

    def furnish(self, g):
        """Pijlers en vloeren (een keer, zodra de Group bekend is)."""
        self.furnished = True

        def octagon(u, v, r):
            k = r / math.cos(math.pi / 8)
            return [(u + k * math.cos(math.pi / 8 + a * math.pi / 4), v + k * math.sin(math.pi / 8 + a * math.pi / 4))
                    for a in range(8)]
        for v in (N["cs"] + W / 2, N["cn"] - W / 2):
            for i in range(1, hc.BAYS):
                u = N["u0"] + plan.BAY * i
                g.add(STEEN, hc.bm_prism(octagon(u, v, plan.PILLAR - 0.07), F - 0.1, Z_CAP - 0.2))
                g.add(STEEN, hc.bm_prism(octagon(u, v, plan.PILLAR), F - 0.1, F + 0.35))               # voet
                g.add(STEEN, hc.bm_prism(octagon(u, v, plan.PILLAR + 0.12), Z_CAP - 0.25, Z_CAP + 0.05))  # kapiteel
        for pts in cd.frame_pieces():                # stenen aanslag voor de deuren
            g.hull(STEEN, pts)
        ribs = cv.build(g, VAULTS, KALK, STEEN, hc.bm_hull, hc.bm_prism)
        # kraagstenen onder de ribben op de muren (bij de pijlers in de zijbeuken rust de kap op het kapiteel)
        spots = [(N["u0"] + plan.BAY * i, v, nv, z) for i in range(1, hc.BAYS) for v, nv, z in (
            (N["vs"] + W, 1, 3.8), (N["vn"] - W, -1, 3.8), (N["cs"] + W, 1, 10.5), (N["cn"] - W, -1, 10.5))]
        spots += [(10.3, NC_IN[2], 1, 3.8), (10.3, NC_IN[3], -1, 3.8)]
        for vt in VAULTS:
            if isinstance(vt, cv.Net):
                ends = {q for line in vt.lines for q in line if abs(abs(q[1] - vt.vc) - vt.r) < 1e-6 and q[0] < vt.uc}
                spots += [(u, v, 1 if v < vt.vc else -1, vt.zs) for u, v in sorted(ends)]
        for u, v, nv, z in spots:
            g.hull(STEEN, [(u + a, v + b * nv, z + c) for a, b, c in (
                (-0.2, -0.05, 0.12), (0.2, -0.05, 0.12), (-0.2, 0.26, 0.12), (0.2, 0.26, 0.12), (-0.2, 0.26, -0.05),
                (0.2, 0.26, -0.05), (-0.08, -0.05, -0.5), (0.08, -0.05, -0.5), (-0.2, -0.05, -0.05), (0.2, -0.05, -0.05))])
        print(f"[EW] gewelven: {len(VAULTS)} kappen, {ribs} ribben, {len(spots)} kraagstenen")
        z0, z1 = F - 0.08, F + 0.006
        g.add(PLAVUIS, hc.bm_box(U0 - 0.02, U1 + 0.02, N["vs"] + W - 0.02, N["vn"] - W + 0.02, z0, z1))
        for pl in (CHOIR_IN, SC_IN):
            g.add(PLAVUIS, hc.bm_prism(pl, z0, z1))
        g.add(PLAVUIS, hc.bm_box(*NC_IN, z0, z1))
        marks = cf.build(g, SLABS, z1, ZERK, TEKEN, hc.bm_prism)
        print(f"[EW] zerken: {marks} reliefdelen")
        for p, n, w, _, d0, d1 in PASSAGES:
            f = hc.wall_frame(p, n)
            g.hull(STEEN, [f(t, d, z) for t in (-w / 2, w / 2) for d in (d0, d1) for z in (z0, z1 - 0.005)])

    def window(self, g, p, n, w, sill, spring, kind="spits", depth=0.55, **kw):
        super().window(g, p, n, w, sill, spring, kind=kind, depth=depth, **kw)
        in_tower = T["u0"] - 0.01 <= p[0] <= T["u1"] + 0.01 and T["v0"] - 0.01 <= p[1] <= T["v1"] + 0.01
        if not in_tower:
            WINDOWS.append((p, n, w, spring, kind))
        if not in_tower:                              # achter het glas open tot in de kerk, iets smaller dan de nis buiten
            prof = hc.arch_profile(w - 0.04, sill + 0.02, spring, kind)
            self._cutter(hc.profile_prism(hc.wall_frame(p, n), prof, -depth + 0.01, -W - 0.15), KALK)

    def door(self, g, p, n, w, spring, kind="rond", depth=0.8):
        if not self.furnished:
            self.furnish(g)
        if kind != "spits":                           # westportaal in de toren blijft zoals het is
            return super().door(g, p, n, w, spring, kind=kind, depth=depth)
        out = super().door(OnlyStone(g), p, n, w, spring, kind=kind, depth=W + 0.15)
        f = hc.wall_frame(p, n)                       # de snijvorm loopt tot z = 0: de doorgang opvullen tot de vloer
        g.hull(STONE, [f(t, d, z) for t in (-w / 2, w / 2) for d in (-0.14, -W - 0.17) for z in (-0.3, F)])
        return out


def collision(old):
    """Nieuwe botsing: muren/pijlers/vloeren uit de proef + plafonds, daken, toren en de losse stukken van buiten."""
    def box(u0, u1, v0, v1, z0, z1):
        return [(u, v, z) for u in (u0, u1) for v in (v0, v1) for z in (z0, z1)]
    plan.shapes.clear()
    plan.build_shapes()
    out = [[(u, v, z) for u, v in pl for z in (z0, z1)] for _, pl, z0, z1 in plan.shapes]
    ridge = (N["cs"] + N["cn"]) / 2
    c0, c1 = C["vc"] - C["r"] + W, C["vc"] + C["r"] - W                                # westmuur van het koor
    out += [box(C["u0"], C["u0"] + W, c0, c0 + 0.7, hc.PLINTH, C["eave"]),
            box(C["u0"], C["u0"] + W, c1 - 0.7, c1, hc.PLINTH, C["eave"]),
            box(C["u0"], C["u0"] + W, c0 + 0.7, c1 - 0.7, 10.6, C["eave"])]
    out += [box(N["u0"], U0, N["cs"], N["cn"], N["aisle_eave"], N["eave"]),            # boven de west- en oostmuur
            box(U1, N["u1"], N["cs"], N["cn"], N["aisle_eave"], N["eave"]),
            box(N["u0"], N["u1"], N["vs"], N["cs"], TOP["aisle"], N["aisle_eave"]),    # plafonds
            box(N["u0"], N["u1"], N["cn"], N["vn"], TOP["aisle"], N["aisle_eave"]),
            [(u, v, z) for u in (N["u0"], N["u1"]) for v, z in ((N["cs"], TOP["nave"]), (N["cn"], TOP["nave"]),
                                                              (N["cs"], N["eave"]), (N["cn"], N["eave"]), (ridge, N["ridge"]))],
            [(u, v, z) for u, v in hc.apse_plan(C["u0"], C["uc"], C["vc"], C["r"]) for z in (TOP["choir"], C["eave"])],
            [(u, v, z) for u, v in hc.apse_plan(SC["u0"], SC["uc"], SC["vc"], SC["r"]) for z in (TOP["sc"], SC["eave"])],
            box(NC["u0"], NC["u1"], NC["v0"], NC["v1"], TOP["nc"], NC["eave"]),
            old[2]]                                                                   # toren, onveranderd
    return out + old[6:]


def patch():
    hc.NAME = NAME
    hc.Openings = HollowOpenings
    hw.MAT_RGB[KALK] = (0.82, 0.79, 0.72)
    hw.MAT_RGB[STEEN] = hw.MAT_RGB[STONE]
    hw.BEVEL.setdefault(KALK, 0.0)
    hw.BEVEL.setdefault(STEEN, 0.0)
    hw.MAT_RGB[PLAVUIS], hw.MAT_RGB[ZERK] = (0.36, 0.2, 0.14), (0.4, 0.4, 0.38)
    hw.BEVEL.setdefault(PLAVUIS, 0.0)
    hw.BEVEL.setdefault(ZERK, 0.0)
    hw.MAT_RGB[TEKEN] = (0.2, 0.19, 0.18)
    hw.BEVEL.setdefault(TEKEN, 0.0)
    plinth = hc.plinth_edge

    def plinth_edge(g, a, b, mat=STONE, gaps=(), ucx=True):
        """De plint van de zuidmuur van het koor loopt door de doorgang naar de zuidkapel: daar een opening."""
        (px, py), _, w = PASSAGES[3][:3]
        if not (abs(a[1] - py) < 1e-6 and abs(b[1] - py) < 1e-6 and abs(a[0] - C["u0"]) < 1e-6):
            return plinth(g, a, b, mat=mat, gaps=gaps, ucx=ucx)
        before = hc.RNG.getstate()
        plinth(Nothing(), a, b, mat=mat, gaps=gaps, ucx=False)          # zoals in de gewone kerk
        after = hc.RNG.getstate()
        hc.RNG.setstate(before)
        t = px - (a[0] + b[0]) / 2
        out = plinth(g, a, b, mat=mat, gaps=[*gaps, (t - w / 2 - 0.1, t + w / 2 + 0.1)], ucx=ucx)
        hc.RNG.setstate(after)
        return out
    hc.plinth_edge = plinth_edge
    original = hw.finish
    state = {"first": True}

    def finish(part, coll, weather, *args, **kw):
        if state["first"]:
            state["first"] = False
            if len(part.ucx) < 7 or len(part.ucx[2]) != 8:
                raise RuntimeError("botsing van hattem_church.py is veranderd: collision() nakijken")
            part.ucx[:] = collision(list(part.ucx))

        def inside(co, n, mat):                       # kalk binnen: geen mos of opspattend vuil
            return (0.0, 0.0, 0.0, 0.0) if mat in (KALK, STEEN, PLAVUIS, ZERK, TEKEN) else weather(co, n, mat)
        return original(part, coll, inside, *args, **kw)
    hw.finish = finish


# --- stralentest -----------------------------------------------------------------------------------------
ROOMS = {"schip": (-9.0, 1.2, 4.0), "schip hoog": (-9.0, 1.2, 13.0), "noordbeuk": (-12.0, 7.6, 4.0),
         "zuidbeuk": (-16.0, -5.2, 4.0), "koor": (14.0, -0.1, 6.0), "noordkapel": (11.0, 7.8, 4.0),
         "zuidkapel": (12.5, -8.5, 4.0)}


def ray_test(count=4000):
    """Vanuit elke ruimte: mist een straal alles (gat), verlaat hij de kerk, of raakt hij eerst een achterkant?"""
    dg = bpy.context.evaluated_depsgraph_get()
    verts, polys, mats = [], [], []
    for ob in bpy.data.collections[NAME].objects:
        if ob.type != "MESH" or ob.name.startswith("UCX_"):
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        base = len(verts)
        verts += [ob.matrix_world @ v.co for v in me.vertices]
        for p in me.polygons:
            polys.append([base + i for i in p.vertices])
            mats.append(me.materials[p.material_index].name if me.materials else "?")
        ev.to_mesh_clear()
    tree = BVHTree.FromPolygons(verts, polys)
    golden = math.pi * (3 - math.sqrt(5))
    total = 0
    for room, pos in ROOMS.items():
        bad = {"mis": [], "achterkant": []}
        for i in range(count):
            z = 1 - 2 * (i + 0.5) / count
            r = math.sqrt(1 - z * z)
            d = Vector((r * math.cos(golden * i), r * math.sin(golden * i), z))
            loc, normal, idx, _ = tree.ray_cast(Vector(pos), d)
            if loc is None:
                # door het open zuidportaal naar buiten mag
                if d.y < 0:
                    t = (N["vs"] - pos[1]) / d.y
                    u, h = pos[0] + d.x * t, pos[2] + d.z * t
                    if t > 0 and abs(u - plan.DOOR_U) < plan.DOOR_W / 2 + 0.2 and -0.1 < h < 5.2:
                        continue
                bad["mis"].append(tuple(round(c, 2) for c in d))
            elif normal.dot(d) > 0.001:
                bad["achterkant"].append((mats[idx], tuple(round(c, 1) for c in loc)))
        n = sum(len(v) for v in bad.values())
        total += n
        kinds = {}
        for m, _ in bad["achterkant"]:
            kinds[m] = kinds.get(m, 0) + 1
        print(f"[EW] stralen {room}: {len(bad['mis'])} mis, {len(bad['achterkant'])} achterkant {kinds or ''} van {count}"
              f"{' vb ' + str((bad['mis'] + [b[1] for b in bad['achterkant']])[:3]) if n else ''}")
    print(f"[EW] stralentest: {'goed' if total == 0 else 'NIET GOED (' + str(total) + ')'}")


def obstacle_test():
    """Ligt er iets in de deur, de doorgangen of de ruimtes? Kijkt naar botsing (UCX) en naar zichtbare hoekpunten."""
    def hull_planes(ob):
        pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
        mid = sum(pts, Vector()) / len(pts)
        out = []
        for f in ob.data.polygons:
            n = (pts[f.vertices[1]] - pts[f.vertices[0]]).cross(pts[f.vertices[2]] - pts[f.vertices[0]])
            if n.length > 1e-9:
                n.normalize()
                c = pts[f.vertices[0]]
                out.append((c, n if (mid - c).dot(n) < 0 else -n))
        return out
    objs = list(bpy.data.collections[NAME].objects)
    hulls = [(o.name, hull_planes(o)) for o in objs if o.type == "MESH" and o.name.startswith("UCX_")]
    doors = PASSAGES + [((plan.DOOR_U, N["vs"]), (0, -1), plan.DOOR_W, 0.0, 0.3, -W - 0.1)]
    labels = ["triomfboog", "zuidbeuk-kapel", "noordbeuk-kapel", "koor-zuidkapel", "zuidportaal"]
    total = 0
    for label, (pt, n, w, _, d0, d1) in zip(labels, doors):
        f = hc.wall_frame(pt, n)
        hit = set()
        for i in range(21):
            for t in (-0.35, 0.0, 0.35):
                for z in (F + 0.06, F + 0.15, F + 0.3, F + 0.6, F + 1.2, F + 1.75):
                    q = f(t, d0 + (d1 - d0) * i / 20, z)
                    hit |= {name for name, pl in hulls if all((q - c).dot(m) < -1e-4 for c, m in pl)}
        total += len(hit)
        print(f"[EW] obstakels botsing {label}: {sorted(hit) or 'geen'}")
        seen = []                                     # zichtbare hoekpunten in het midden van de doorgang, boven de vloer
        dg = bpy.context.evaluated_depsgraph_get()
        inv_n, inv_t, base = Vector((n[0], n[1], 0)), Vector((-n[1], n[0], 0)), Vector((pt[0], pt[1], 0))
        for ob in objs:
            if ob.type != "MESH" or ob.name.startswith("UCX_"):
                continue
            ev = ob.evaluated_get(dg)
            me = ev.to_mesh()
            for v in me.vertices:
                q = ob.matrix_world @ v.co
                t, d = (q - base).dot(inv_t), (q - base).dot(inv_n)
                if abs(t) < w / 2 - 0.12 and min(d0, d1) < d < max(d0, d1) and F + 0.05 < q.z < F + 1.9:
                    seen.append((ob.name, round(q.x, 2), round(q.y, 2), round(q.z, 2)))
            ev.to_mesh_clear()
        total += bool(seen)
        print(f"[EW] obstakels zichtbaar {label}: {len(seen)} punten {seen[:2] if seen else ''}")
    print(f"[EW] obstakeltest: {'goed' if total == 0 else 'NIET GOED'}")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--out" not in argv:
        raise SystemExit("geef --out <pad.blend>")
    target = Path(argv[argv.index("--out") + 1])
    if target.name == "Hattem_Kerk.blend":
        raise SystemExit("nooit over de echte kerk heen schrijven")
    patch()
    hc.build(target)
    cv.check_windows(VAULTS, WINDOWS, W, hc.arch_top)
    cv.check_steps(VAULTS)
    cf.check(SLABS, PILLARS, plan.PILLAR, in_room)
    cf.check(SLABS + [(*PILLARS[0], 2.0, 1.0)], PILLARS, plan.PILLAR, in_room)      # controle: moet NIET GOED zijn
    if "--test-oude-fout" in argv:                   # moet NIET GOED geven, anders werkt de traptest niet
        cv.check_steps(make_vaults(fixed_depth=1.5))
    ray_test()
    obstacle_test()
