"""Bouwset (kit) voor de huizen van Hattem (1535): kozijnen met glas-in-lood, luiken en deuren, elk één keer heel
gedetailleerd gemaakt en als eigen asset (`SM_Kit_*`) geëxporteerd; in Unreal staan ze als instanties op de huizen
(AEWModularBuilding). Zie docs/DECISIONS.md (2026-11-18, huizen half-modulair).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/kit_houses_1535.py [-- --out pad.blend]
Uitvoer:  Art/Blender/Era1500/Architecture/Kit/Kit_Huizen_1535.blend (één collectie per onderdeel, draaipunt = ankerpunt)

Ankerpunten en assen (zelfde stelsel als window()/door() in hattem_houses.py: het gevelframe):
  x = uit de gevel (x = 0 is het gevelvlak), y = langs de gevel, z = omhoog.
  Kozijn_*: midden onderaan de buitenmaat van het kozijn; hout van x = -0,02 tot 0,15, glas op x = 0,045.
  Luik_*:   midden van het luik; planken x = 0..0,03 (voorkant +x, hengsels), klampen erachter (x < 0); hengsels links (-y).
  Deur_*:   midden onderaan de dagmaat (z = 0 = bovenkant drempel - 3 cm); _L = hengsels links (-y), _R gespiegeld.
De maten in KIT zijn ook de 'snap'-maten voor hattem_houses.py (pick_window/pick_door): een huis kiest het grootste
onderdeel van de juiste soort dat in de ruimte past.

Detail (hoog realisme, gebruiker 2026-11-18): kozijnen met gefaseerde (afgeschuinde) kanten, sponning voor het glas,
middenstijl/kalf, toognagels in de verbindingen, ijzeren duimen voor de luiken; glas-in-lood met losse ruitjes
(ruiten op de punt, 9,5 x 13,5 cm) die elk een fractie scheef staan (oud, ongelijk glas: de weerspiegeling breekt),
loodstrips als geometrie en ijzeren brugstaven aan de binnenkant. Luiken van losse planken met kieren, klampen en
smeedijzeren hengsels met spijkers. Deuren met gefaseerd kozijn, planken met V-naden, hengsels met gespleten einden,
rijen spijkerkoppen, ring en sleutelschild, uitgesleten natuurstenen drempel.
Glas: MI_GlasInLood, maar alle UV's op één punt midden in een ruit (0,0636; 0): het procedurele lood van het materiaal
valt weg (het lood is hier echte geometrie); de kaarsgloed 's nachts blijft werken. Lood: MI_Lood (dof blauwgrijs,
wit uitgeslagen; Tools/Textures/gen_materials_1535.py Lood).
Hout: MI_Eikenbalk (nerf langs V, U binnen één strook van 0,25 m). Steen: MI_Zandsteen. Verwering: vertexkleur
'Verwering' (vuil onderaan, wat mos op liggende vlakken, ouderdom 0,55) voor M_EW_Surface.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from organic_1535 import hewn, nail  # noqa: E402
from scale_refs import reset_scene, material, box_uv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Kit/Kit_Huizen_1535.blend"
BEAM, GLASS, IRON, STONE = "MI_Eikenbalk", "MI_GlasInLood", "MI_IJzer", "MI_Zandsteen"
BRICKS = ("MI_Baksteen_Klein", "MI_Baksteen_Groot")
LEAD = "MI_Lood"
DECAL_REGEN = "MI_Decal_Regen"     # mesh-decal (Tools/Unreal/setup_decals.py, texture Tools/Textures/make_decals.py)
DECAL_ROET = "MI_Decal_Roet"       # decals v2 (2026-11-19): roet boven deuren (A/B licht, C/D zwaar)
DECAL_HERSTEL = "MI_Decal_Herstel" # decals v2: herstelplek in baksteen (vlek in de bovenste HERSTEL_H van de cel)
DECAL_MODDER = "MI_Decal_Modder"   # set dressing (2026-11-19): vertrapte modder voor de deur (grondvlak)
SCHORS, KOPS = "MI_Schors", "MI_Kopshout"   # brandhout (2026-11-20): eikenschors, kopse kanten (Tools/Textures/gen_kopshout.py)
KOPS_DISC, KOPS_CELL = 0.2, 0.5             # m: straal van een schijf in de atlas, maat van een cel (blad 1 m, 2 x 2)
DECAL_CELLS = 4                    # varianten naast elkaar in de atlas
REGEN_CELLS = 8                    # regenstrepen v2 (2026-11-20): 8 varianten A..H (make_decals.py REGEN_KINDS)
VC = "Verwering"
AGE = 0.55
GLASS_UV = (0.0636, 0.0)          # midden van een ruit in het procedurele loodpatroon van M_EW_GlasInLood
STRIP = 0.25
F, D = 0.12, 0.15                 # kozijnhout: breedte, diepte (als window() in hattem_houses.py)
MULL = 0.09                       # middenstijl/kalf
GX = 0.045                        # glasvlak
DIA_W, DIA_H = 0.095, 0.135       # ruitjes

# --- catalogus (ook gebruikt door hattem_houses.py) ------------------------------------------------------------------
# Basismaten: gekozen uit alle gevraagde maten van de stad (2026-11-18, EW_KIT_LOG=1 hattem_houses.py --kit -): met
# hoogstens 15 % rek of krimp per richting (STRETCH) past op elke vraag een onderdeel (op 23 van 2223 kruiskozijnen na,
# die maakt het huis zelf). Het huis plaatst het onderdeel met schaal (1, sy, sz): 12 cm hout wordt 10-14 cm, een ruitje
# 8-11 cm breed; niet te zien. De luiken krijgen dezelfde schaal (ze passen dan precies in het licht).
STRETCH = 1.15
_WIN_SIZES = {
    "kruis": [(0.65, 1.6), (0.75, 1.0), (0.75, 1.45), (0.85, 1.1), (0.85, 1.65), (0.9, 0.85), (1.0, 1.3), (1.1, 1.6),
              (1.2, 1.15), (1.45, 1.7)],
    "klooster": [(0.7, 1.15), (0.7, 1.4), (0.75, 1.6), (0.95, 1.6), (1.0, 1.0), (1.0, 1.3), (1.15, 0.9), (1.15, 1.6),
                 (1.5, 1.3), (1.5, 1.7)],
    "tweelicht": [(0.7, 0.85), (0.8, 1.05), (0.8, 1.35), (0.85, 0.85), (0.95, 0.95), (1.0, 1.3), (1.05, 1.1), (1.05, 1.3),
                  (1.3, 0.85)],
    "enkel": [(0.5, 0.65), (0.65, 0.65), (0.65, 0.85), (0.8, 0.65), (0.8, 0.8)],
}
WINDOWS = {f"Kozijn_{st.capitalize()}_{round(w * 100)}x{round(h * 100)}": (st, w, h)       # naam -> (stijl, b, h)
           for st, sizes in _WIN_SIZES.items() for w, h in sizes}
DOORS = {     # basisnaam -> (soort, breedte, hoogte); elk in _L en _R
    "Deur_Plank_90x200": ("plank", 0.90, 2.00),
    "Deur_Bovenlicht_105x205": ("bovenlicht", 1.05, 2.05),
    "Deur_Bovenlicht_140x235": ("bovenlicht", 1.40, 2.35),
    "Deur_Onder_90x200": ("onderdeur", 0.90, 2.00),
    # één vleugel van een dubbele staldeur (pakhuis), 2026-11-27 (feedback 13 "ik wil ook deze deuren open kunnen doen"):
    # hattem_houses.py zet er twee neer (links _L, rechts _R, scharnier aan de buitenkant); het kozijn zonder middenstijl
    # blijft in het huismodel. Alleen het _Blad wordt gebruikt.
    "Deur_StalHelft_100x250": ("stalhelft", 1.00, 2.50),
}


def lights(style, w, h):
    """Lichten van een kozijn (zelfde regels als window() in hattem_houses.py): [(y0, y1, z0, z1, onder)]."""
    mull = style in ("kruis", "tweelicht") and w > 0.7
    trans = style in ("kruis", "klooster") and h > 0.9
    zt = h * 0.6 if trans else F
    ys = [(-w / 2 + F, -MULL / 2), (MULL / 2, w / 2 - F)] if mull else [(-w / 2 + F, w / 2 - F)]
    out = [(a, b, (zt + MULL / 2) if trans else F, h - F, False) for a, b in ys]
    if trans:
        out += [(a, b, F, zt - MULL / 2, True) for a, b in ys]
    return out


def luik_name(win):
    return win.replace("Kozijn_", "Luik_")


def luik_halves(win):
    """Een breed luik (licht > 0,6 m, geen middenstijl) is tweedelig: twee helften (Luik_*_Half) die elk naar hun eigen
    kant openklappen, anders hangt het open luik half voor de deur of het buurvenster (zoals window() in hattem_houses)."""
    size = luik_size(win)
    style, w, h = WINDOWS[win]
    mull = style in ("kruis", "tweelicht") and w > 0.7
    return bool(size) and not mull and size[0] > 0.6


def luik_size(win):
    """Maat van het luik voor de onderlichten van dit kozijn (of None)."""
    style, w, h = WINDOWS[win]
    low = [l for l in lights(style, w, h) if l[4]]
    if not low:
        return None
    y0, y1, z0, z1, _ = low[0]
    return (y1 - y0 - 0.01, z1 - z0 - 0.01)


def _pick(table, kind, w, h):
    """(naam, sy, sz) van het onderdeel dat met de minste rek op w x h past (hoogstens STRETCH), of None."""
    best, cost = None, math.log(STRETCH) + 1e-6
    for name, (k, kw, kh) in table.items():
        if k != kind:
            continue
        c = max(abs(math.log(w / kw)), abs(math.log(h / kh)))
        if c <= cost:
            best, cost = (name, w / kw, h / kh), c
    return best


def pick_window(style, w, h):
    """Kozijn voor een venster van w x h (of None: dan maakt het huis zelf een kozijn)."""
    return _pick(WINDOWS, style, w, h)


def pick_door(kind, w, h):
    return _pick(DOORS, kind, w, h)


# --- geometrie-hulpen --------------------------------------------------------------------------------------------------
class Kit:
    """Geometrie per materiaal voor één onderdeel."""
    def __init__(self, seed):
        self.bms = {}
        self.rng = random.Random(seed)

    def bm(self, mat):
        if mat not in self.bms:
            self.bms[mat] = bmesh.new()
        return self.bms[mat]

    def add(self, mat, src, uv=None, recalc=True):
        if recalc:                                  # open stukken (los gezet per materiaal) houden hun eigen richting
            bmesh.ops.recalc_face_normals(src, faces=src.faces)
        if uv == "box":
            src.normal_update()
            box_uv(src)
        me = bpy.data.meshes.new("tmp")
        src.to_mesh(me)
        src.free()
        self.bm(mat).from_mesh(me)
        bpy.data.meshes.remove(me)

    def hull(self, mat, pts):
        bm = bmesh.new()
        for q in pts:
            bm.verts.new(q)
        res = bmesh.ops.convex_hull(bm, input=bm.verts)
        loose = [v for v in res.get("geom_interior", []) if isinstance(v, bmesh.types.BMVert)]
        if loose:
            bmesh.ops.delete(bm, geom=loose, context="VERTS")
        self.add(mat, bm, uv="box")

    def box(self, mat, x0, x1, y0, y1, z0, z1):
        self.hull(mat, [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])

    def plank(self, a, b, w, d, up, wob=0.35):
        self.add(BEAM, hewn(self.rng, a, b, w, d, up=up, wob=wob, step=0.25))

    def nailhead(self, p, n, size=0.011):
        self.add(IRON, nail(self.rng, p, n=n, size=size))

    def peg(self, x0, x1, y, z, r=0.011, axis="X"):
        """Toognagel (houten pen) langs x (of langs y met axis='Y': dan zijn x0/x1 de y-grenzen en y de x-plek)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=r, radius2=r * 0.92, depth=x1 - x0)
        if axis == "X":
            M = Matrix.Translation(((x0 + x1) / 2, y, z)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
        else:
            M = Matrix.Translation((y, (x0 + x1) / 2, z)) @ Matrix.Rotation(math.pi / 2, 4, "X")
        bmesh.ops.transform(bm, verts=bm.verts, matrix=M)
        self.add(BEAM, bm, uv="box")

    def prism_xz(self, mat, poly, y0, y1):
        """Veelhoek in het XZ-vlak (mag hol zijn), uitgerekt van y0 tot y1."""
        bm = bmesh.new()
        a = [bm.verts.new((x, y0, z)) for x, z in poly]
        b = [bm.verts.new((x, y1, z)) for x, z in poly]
        bm.faces.new(a)
        bm.faces.new(list(reversed(b)))
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            bm.faces.new((a[i], b[i], b[j], a[j]))
        self.add(mat, bm, uv="box")

    def strip(self, mat, pts, w, t, x0=0.0):
        """Plat smeedijzer langs een lijn [(y, z)] op de gevel: w breed (in het vlak), t dik (x0 .. x0 + t)."""
        for (ya, za), (yb, zb) in zip(pts, pts[1:]):
            ln = math.hypot(yb - ya, zb - za) or 1.0
            ny, nz = -(zb - za) / ln * w / 2, (yb - ya) / ln * w / 2
            self.hull(mat, [(x, y + sg * ny, z + sg * nz) for x in (x0, x0 + t) for (y, z) in ((ya, za), (yb, zb))
                            for sg in (-1, 1)])


def frame_loft(k, y0, y1, z0, z1, profile, sides=(0, 1, 2, 3)):
    """Kozijnring met verstekhoeken rond de dagmaat (y0..y1, z0..z1). profile: gesloten lijst (u, x), u = afstand naar
    buiten vanaf de dagkant. Nerf van elke zijde langs de zijde (V), elke profielfacet in een eigen strook (U)."""
    corners = [((y0, z0), (-1, -1)), ((y1, z0), (1, -1)), ((y1, z1), (1, 1)), ((y0, z1), (-1, 1))]
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.verify()
    V = [[bm.verts.new((x, c[0] + s[0] * u, c[1] + s[1] * u)) for (c, s) in corners] for (u, x) in profile]
    n = len(profile)
    for side in sides:
        c0, c1 = side, (side + 1) % 4
        along = 1 if side in (0, 2) else 2                      # y voor onder/boven, z voor de stijlen
        for j in range(n):
            j1 = (j + 1) % n
            f = bm.faces.new((V[j][c0], V[j][c1], V[j1][c1], V[j1][c0]))
            seg = math.hypot(profile[j1][0] - profile[j][0], profile[j1][1] - profile[j][1])
            u0 = k.rng.randrange(8) * STRIP + k.rng.uniform(0.0, max(0.0, STRIP - seg - 0.005))
            for loop, du in zip(f.loops, (0.0, 0.0, seg, seg)):
                loop[uvl].uv = (u0 + du, loop.vert.co[along])
    if len(sides) < 4:                                          # U-vorm (deur): open einden dichtmaken
        for side in range(4):
            if side not in sides and (side - 1) % 4 in sides:
                bm.faces.new([V[j][side] for j in range(n)])
            if side not in sides and (side + 1) % 4 in sides:
                bm.faces.new([V[j][(side + 1) % 4] for j in reversed(range(n))])
    k.add(BEAM, bm)


def bar(k, axis, c, a, b, half, prof):
    """Middenstijl (axis 'z', c = y) of kalf (axis 'y', c = z): prisma met profiel prof [(dwars, x)] van a tot b."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.verify()

    def P(t, s, x):
        return (x, c + s, t) if axis == "z" else (x, t, c + s)
    A = [bm.verts.new(P(a, s, x)) for s, x in prof]
    B = [bm.verts.new(P(b, s, x)) for s, x in prof]
    n = len(prof)
    for j in range(n):
        j1 = (j + 1) % n
        f = bm.faces.new((A[j], A[j1], B[j1], B[j]))
        seg = math.hypot(prof[j1][0] - prof[j][0], prof[j1][1] - prof[j][1])
        u0 = k.rng.randrange(8) * STRIP
        for loop, (du, t) in zip(f.loops, ((0, a), (seg, a), (seg, b), (0, b))):
            loop[uvl].uv = (u0 + du, t)
    bm.faces.new(list(reversed(A)))
    bm.faces.new(B)
    k.add(BEAM, bm)


# kozijnprofiel (u, x): sponning achter (glas), grote fase aan de dagkant voor, kleine fase buiten
WIN_PROFILE = [(0.02, -0.02), (F, -0.02), (F, D - 0.012), (F - 0.012, D), (0.026, D), (0.0, D - 0.026), (0.0, 0.062),
               (0.02, 0.062)]
MULL_PROFILE = [(-0.025, -0.02), (0.025, -0.02), (0.025, 0.062), (0.045, 0.062), (0.045, D - 0.04), (0.02, D - 0.02),
                (-0.02, D - 0.02), (-0.045, D - 0.04), (-0.045, 0.062), (-0.025, 0.062)]
DOOR_FW, DOOR_FD = 0.15, 0.18
DOOR_PROFILE = [(0.0, -0.02), (DOOR_FW, -0.02), (DOOR_FW, DOOR_FD - 0.014), (DOOR_FW - 0.014, DOOR_FD),
                (0.03, DOOR_FD), (0.0, DOOR_FD - 0.03)]


def clip_poly(poly, y0, y1, z0, z1):
    """Sutherland-Hodgman: veelhoek [(y, z)] binnen de rechthoek."""
    def clip(pts, inside, inter):
        out = []
        for i in range(len(pts)):
            a, b = pts[i - 1], pts[i]
            ia, ib = inside(a), inside(b)
            if ib:
                if not ia:
                    out.append(inter(a, b))
                out.append(b)
            elif ia:
                out.append(inter(a, b))
        return out

    def lerp_y(yv):
        return lambda a, b: (yv, a[1] + (b[1] - a[1]) * (yv - a[0]) / (b[0] - a[0]))

    def lerp_z(zv):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (zv - a[1]) / (b[1] - a[1]), zv)
    for inside, inter in ((lambda p: p[0] >= y0, lerp_y(y0)), (lambda p: p[0] <= y1, lerp_y(y1)),
                          (lambda p: p[1] >= z0, lerp_z(z0)), (lambda p: p[1] <= z1, lerp_z(z1))):
        poly = clip(poly, inside, inter)
        if not poly:
            return []
    return poly


def clip_seg(p, q, y0, y1, z0, z1):
    """Liang-Barsky: lijnstuk p-q binnen de rechthoek (of None)."""
    t0, t1 = 0.0, 1.0
    dy, dz = q[0] - p[0], q[1] - p[1]
    for pp, qq in ((-dy, p[0] - y0), (dy, y1 - p[0]), (-dz, p[1] - z0), (dz, z1 - p[1])):
        if abs(pp) < 1e-12:
            if qq < 0:
                return None
            continue
        r = qq / pp
        if pp < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
    if t0 >= t1 - 1e-6:
        return None
    return (p[0] + dy * t0, p[1] + dz * t0), (p[0] + dy * t1, p[1] + dz * t1)


def leaded_glass(k, y0, y1, z0, z1, x=GX, bars=True):
    """Glas-in-lood in een licht (dagmaat y0..y1 x z0..z1; het paneel loopt 1,5 cm in de sponning): losse ruitjes, elk
    een fractie scheef, loodstrips (geometrie) aan de buitenkant, lood langs de rand, brugstaven binnen."""
    e = 0.015
    Y0, Y1, Z0, Z1 = y0 - e, y1 + e, z0 - e, z1 + e
    a, b = DIA_W, DIA_H
    yc, zc = (y0 + y1) / 2, (z0 + z1) / 2                       # het patroon staat symmetrisch in het licht

    def YZ(s, t):
        return (yc + a * (s + t) / 2, zc + b * (s - t) / 2)
    span = int(max(Y1 - Y0, Z1 - Z0) / min(a, b)) + 3
    glass = bmesh.new()
    uvl = glass.loops.layers.uv.verify()
    rng = k.rng
    for m in range(-span, span):
        for n in range(-span, span):
            poly = clip_poly([YZ(m, n), YZ(m + 1, n), YZ(m + 1, n + 1), YZ(m, n + 1)], Y0, Y1, Z0, Z1)
            if len(poly) < 3:
                continue
            area = 0.5 * abs(sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly))))
            if area < 2e-5:
                continue
            cy = sum(p[0] for p in poly) / len(poly)
            cz = sum(p[1] for p in poly) / len(poly)
            ty, tz = rng.uniform(-0.022, 0.022), rng.uniform(-0.022, 0.022)     # tot ~1,2 graad scheef (oud, ongelijk glas)
            dx = rng.uniform(-0.0008, 0.0008)
            for side, xs in ((1, 0.0015), (-1, -0.0015)):
                vs = [glass.verts.new((x + xs + dx + ty * (p[0] - cy) + tz * (p[1] - cz), p[0], p[1])) for p in poly]
                f = glass.faces.new(vs if side > 0 else list(reversed(vs)))
                for loop in f.loops:
                    loop[uvl].uv = GLASS_UV
    glass.normal_update()
    for f in glass.faces:                                       # voorkant naar buiten (+x)
        want = 1 if f.calc_center_median().x > x else -1
        if f.normal.x * want < 0:
            f.normal_flip()
    me = bpy.data.meshes.new("tmp")
    glass.to_mesh(me)
    glass.free()
    k.bm(GLASS).from_mesh(me)
    bpy.data.meshes.remove(me)
    # loodstrips: lijnen s = m en t = n, geknipt op het paneel; trapeziumprofiel 7 -> 4 mm, 3 mm voor het glas
    lines = []
    for m in range(-span, span + 1):
        lines.append((YZ(m, -span), YZ(m, span)))
        lines.append((YZ(-span, m), YZ(span, m)))
    for p, q in lines:
        seg = clip_seg(p, q, Y0, Y1, Z0, Z1)
        if seg is None:
            continue
        (py, pz), (qy, qz) = seg
        ln = math.hypot(qy - py, qz - pz)
        if ln < 0.004:
            continue
        ny, nz = -(qz - pz) / ln, (qy - py) / ln
        pts = []
        for (cy, cz) in ((py, pz), (qy, qz)):
            for hw_, xx in ((0.0035, x - 0.003), (0.0035, x + 0.0015), (0.002, x + 0.0032)):
                for s in (-1, 1):
                    pts.append((xx, cy + s * hw_ * ny, cz + s * hw_ * nz))
        k.hull(LEAD, pts)
    for yy0, yy1, zz0, zz1 in ((Y0, Y1, Z0, Z0 + 0.012), (Y0, Y1, Z1 - 0.012, Z1), (Y0, Y0 + 0.012, Z0, Z1),
                               (Y1 - 0.012, Y1, Z0, Z1)):
        k.box(LEAD, x - 0.004, x + 0.003, yy0, yy1, zz0, zz1)
    if bars:                                                    # brugstaven (binnen), ~ om de 30 cm
        nb = max(1, int((z1 - z0) / 0.3))
        for i in range(nb):
            zz = z0 + (z1 - z0) * (i + 1) / (nb + 1)
            k.box(IRON, x - 0.014, x - 0.007, Y0 - 0.01, Y1 + 0.01, zz - 0.006, zz + 0.006)


def weather(co, n, mat, dirt_h=0.35):
    """Verwering per hoekpunt van een onderdeel (lokaal): vuil onderaan, wat mos op liggende vlakken."""
    z = co.z
    r = max(0.0, 1.0 - z / dirt_h) * 0.8 if dirt_h > 0 else 0.0
    g = 0.25 if (n.z > 0.6 and mat in (BEAM, STONE)) else 0.04
    if mat in (GLASS, LEAD):
        r, g = r * 0.3, 0.0
    return (min(1.0, max(0.0, r)), g, 0.0, AGE)


def to_collection(k, name, dirt_h=0.35, mirror=False):
    coll = bpy.data.collections.new(f"SM_Kit_{name}")
    bpy.context.scene.collection.children.link(coll)
    coll.instance_offset = (0, 0, 0)
    tris = 0
    for mat, bm in k.bms.items():
        if mirror:
            bmesh.ops.scale(bm, vec=(1, -1, 1), verts=bm.verts)
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.normal_update()
        lay = bm.loops.layers.float_color.new(VC)
        for f in bm.faces:
            for loop in f.loops:
                loop[lay] = weather(loop.vert.co, f.normal, mat, dirt_h)
        me = bpy.data.meshes.new(f"{coll.name}_{mat}")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(MATS[mat])
        smooth = mat not in (GLASS,)
        for p in me.polygons:
            p.use_smooth = smooth
        me.color_attributes.active_color = me.color_attributes[VC]
        me.color_attributes.render_color_index = me.color_attributes.find(VC)
        ob = bpy.data.objects.new(me.name, me)
        coll.objects.link(ob)
        width = {BEAM: 0.004, STONE: 0.008}.get(mat, 0.0)
        if width:
            m = ob.modifiers.new("Bevel", "BEVEL")
            m.width, m.segments, m.limit_method = width, 2, "ANGLE"
            m.angle_limit = math.radians(30)
            m.use_clamp_overlap = True
        if mat != GLASS:
            wn = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
            wn.keep_sharp, wn.weight, wn.mode = True, 50, "FACE_AREA"
        tris += sum(len(p.vertices) - 2 for p in me.polygons)
    return coll, tris


# --- onderdelen ---------------------------------------------------------------------------------------------------------
def build_window(name, style, w, h, seed):
    k = Kit(seed)
    y0, y1 = -w / 2 + F, w / 2 - F
    frame_loft(k, y0, y1, F, h - F, WIN_PROFILE)
    mull = style in ("kruis", "tweelicht") and w > 0.7
    trans = style in ("kruis", "klooster") and h > 0.9
    zt = h * 0.6
    if mull:
        bar(k, "z", 0.0, F - 0.01, h - F + 0.01, MULL / 2, MULL_PROFILE)
    if trans:
        segs = [(y0 - 0.01, -MULL / 2 + 0.002), (MULL / 2 - 0.002, y1 + 0.01)] if mull else [(y0 - 0.01, y1 + 0.01)]
        for a, b in segs:
            bar(k, "y", zt, a, b, MULL / 2, MULL_PROFILE)
    for (ly0, ly1, lz0, lz1, low) in lights(style, w, h):
        leaded_glass(k, ly0, ly1, lz0, lz1)
        if low:                                                 # duimen voor het luik (ook als het luik er niet hangt)
            hy = ly0 - 0.035 if ly1 <= 0.0 or not mull else ly1 + 0.035
            if not mull:
                hy = ly0 - 0.035
            for zz in (lz0 + 0.1, lz1 - 0.1):
                k.box(IRON, D - 0.004, D + 0.004, hy - 0.025, hy + 0.025, zz - 0.02, zz + 0.02)
                k.hull(IRON, [(D + 0.004, hy + sy * 0.008, zz + sz * 0.008) for sy in (-1, 1) for sz in (-1, 1)] +
                       [(D + 0.04, hy + sy * 0.006, zz + sz * 0.006) for sy in (-1, 1) for sz in (-1, 1)])
    # toognagels: twee per hoekverbinding, één per verbinding van middenstijl/kalf
    u = F * 0.55
    for yy in (y0 - u, y1 + u):
        for zz in (F - u, h - F + u):
            for dz in (-0.025, 0.025):
                k.peg(D - 0.006, D + 0.002, yy, zz + dz)
    if mull:
        for zz in (F - u, h - F + u):
            k.peg(D - 0.028, D - 0.018, 0.0, zz)
    if trans:
        for yy in (y0 - u, y1 + u):
            k.peg(D - 0.006, D + 0.002, yy, zt)
    return to_collection(k, name, dirt_h=0.12)


def build_luik(name, lw, lh, seed):
    """Luik: verticale planken met kieren (x = 0..0,03, voorkant +x), twee klampen achter, hengsels voor (links)."""
    k = Kit(seed)
    n = max(2, int(round(lw / 0.2)))
    edges = [-lw / 2] + [-lw / 2 + lw * (i + k.rng.uniform(-0.12, 0.12)) / n for i in range(1, n)] + [lw / 2]
    for a, b in zip(edges, edges[1:]):
        yc = (a + b) / 2
        k.plank((0.015, yc, -lh / 2), (0.015, yc, lh / 2 - k.rng.uniform(0.0, 0.006)), (b - a) - 0.004, 0.03, (1, 0, 0))
    zs = (-lh / 2 + 0.1, lh / 2 - 0.1)
    for zz in zs:                                               # klampen
        k.plank((-0.011, -lw / 2 + 0.025, zz), (-0.011, lw / 2 - 0.025, zz), 0.075, 0.022, (1, 0, 0), wob=0.25)
    for zz in zs:                                               # hengsels met gespleten einde en spijkers
        L = lw * 0.72
        k.box(IRON, 0.03, 0.035, -lw / 2 - 0.01, -lw / 2 + L, zz - 0.016, zz + 0.016)
        tip = -lw / 2 + L
        for dz in (-0.03, 0.03):
            k.hull(IRON, [(x, tip - 0.01, zz) for x in (0.03, 0.035)] + [(x, tip + 0.05, zz + dz) for x in (0.03, 0.035)] +
                   [(x, tip + 0.03, zz + dz * 0.5) for x in (0.03, 0.035)])
        for i in range(4):
            k.nailhead((0.036, -lw / 2 + 0.04 + (L - 0.08) * i / 3, zz), (1, 0, 0), size=0.008)
    k.box(IRON, 0.03, 0.036, lw / 2 - 0.05, lw / 2 - 0.035, -0.06, 0.02)          # haakoog
    return to_collection(k, name, dirt_h=0.0)


def door_leaf(k, ya, yb, za, zb, hinge_left=True, nails=True):
    """Deurblad: achterplank (donker in de naden), planken met V-naden, hengsels, spijkerrijen."""
    k.box(BEAM, 0.02, 0.05, ya, yb, za, zb)
    n = max(3, int(round((yb - ya) / 0.2)))
    edges = [ya] + [ya + (yb - ya) * (i + k.rng.uniform(-0.15, 0.15)) / n for i in range(1, n)] + [yb]
    for a, b in zip(edges, edges[1:]):
        yc = (a + b) / 2
        k.plank((0.0675, yc, za), (0.0675, yc, zb - k.rng.uniform(0.0, 0.008)), (b - a) - 0.008, 0.035, (1, 0, 0), wob=0.25)
    face = 0.087
    hz = [za + 0.22, zb - 0.26] + ([za + (zb - za) * 0.5] if zb - za > 1.6 else [])
    for zz in hz:
        L = (yb - ya) * 0.78
        y0, y1 = (ya - 0.02, ya + L) if hinge_left else (yb - L, yb + 0.02)
        k.box(IRON, face - 0.002, face + 0.006, y0, y1, zz - 0.022, zz + 0.022)
        tip, sgn = (y1, 1) if hinge_left else (y0, -1)
        for dz in (-0.045, 0.045):                                                 # gespleten (lelie)einde
            k.hull(IRON, [(x, tip - sgn * 0.015, zz) for x in (face - 0.002, face + 0.006)] +
                   [(x, tip + sgn * 0.07, zz + dz) for x in (face - 0.002, face + 0.006)] +
                   [(x, tip + sgn * 0.04, zz + dz * 0.55) for x in (face - 0.002, face + 0.006)])
        for i in range(5):
            k.nailhead((face + 0.007, y0 + 0.05 + (y1 - y0 - 0.1) * i / 4, zz), (1, 0, 0), size=0.009)
    if nails:                                                                       # rijen spijkerkoppen (klampen achter)
        for zz in (za + 0.12, zb - 0.12):
            y = ya + 0.06
            while y < yb - 0.05:
                k.nailhead((face, y + k.rng.uniform(-0.006, 0.006), zz + k.rng.uniform(-0.006, 0.006)), (1, 0, 0), size=0.008)
                y += 0.11


def handle(k, yh, zh, face=0.087):
    k.box(IRON, face - 0.002, face + 0.004, yh - 0.035, yh + 0.035, zh - 0.06, zh + 0.06)       # plaat
    ring = []
    for i in range(14):                                         # ring (hangend)
        a = 2 * math.pi * i / 14
        ring.append((yh + 0.045 * math.sin(a), zh - 0.05 - 0.045 * math.cos(a)))
    for (ya, za), (yb, zb) in zip(ring, ring[1:] + ring[:1]):
        k.hull(IRON, [(x, y + dy, z + dz) for x in (face + 0.006, face + 0.016) for y, z in ((ya, za), (yb, zb))
                      for dy, dz in ((0.004, 0.0), (-0.004, 0.0), (0.0, 0.004))])
    k.box(IRON, face - 0.002, face + 0.003, yh - 0.022, yh + 0.022, zh - 0.25, zh - 0.15)       # sleutelschild
    k.box(BEAM, face + 0.003, face + 0.0035, yh - 0.004, yh + 0.004, zh - 0.225, zh - 0.185)   # (sleutelgat: donker hout)


def build_door(name, kind, w, h, seed, mirror, part="all"):
    """part: "all" = kozijn + blad (dichte deur); "kozijn" = kozijn, drempel en vast bovenlicht; "blad" = alleen het
    deurblad met klink (2026-11-27, feedback 16: een open deur draaide met kozijn en al naar binnen, de kale opening
    liet langs de deur door de muur kijken -> bij open deuren blijft het kozijn staan en draait alleen het blad)."""
    k = Kit(seed)
    fr, lf = part in ("all", "kozijn"), part in ("all", "blad")
    if fr:
        frame_loft(k, -w / 2, w / 2, -0.3, h, DOOR_PROFILE, sides=(1, 2, 3))
    me_cut = None  # noqa: F841  (stijlen lopen 30 cm onder de drempel door: verankerd, niet zichtbaar)
    # drempel van zandsteen, in het midden uitgesleten
    yA, yB = -w / 2 - DOOR_FW - 0.04, w / 2 + DOOR_FW + 0.04
    cols = [yA, -w / 4, 0.0, w / 4, yB]
    for a, b in zip(cols, cols[1:]) if fr else []:
        def top(y):
            return 0.03 - 0.018 * max(0.0, 1.0 - (2 * y / w) ** 2)
        k.hull(STONE, [(x, y, z) for y in (a, b) for x in (-0.05, DOOR_FD + 0.08) for z in (-0.07, top(y) if x < DOOR_FD else top(y) - 0.006)])
    yh = w / 2 - 0.12                                                               # klink aan de slotkant (+y)
    if kind == "bovenlicht":
        zt = h - 0.5
        if lf:
            door_leaf(k, -w / 2, w / 2, 0.03, zt)
            handle(k, yh, 1.0)
        if fr:
            bar(k, "y", zt + 0.05, -w / 2 - 0.01, w / 2 + 0.01, 0.05, [(-0.05, -0.02), (0.05, -0.02), (0.05, DOOR_FD - 0.04),
                                                                          (0.03, DOOR_FD - 0.02), (-0.03, DOOR_FD - 0.02),
                                                                          (-0.05, DOOR_FD - 0.04)])
            if w > 0.9:
                bar(k, "z", 0.0, zt + 0.1, h + 0.01, MULL / 2, MULL_PROFILE)
                leaded_glass(k, -w / 2, -MULL / 2, zt + 0.1, h)
                leaded_glass(k, MULL / 2, w / 2, zt + 0.1, h)
            else:
                leaded_glass(k, -w / 2, w / 2, zt + 0.1, h)
    elif kind == "onderdeur":
        zm = 1.05
        if lf:
            door_leaf(k, -w / 2, w / 2, 0.03, zm - 0.01)
            door_leaf(k, -w / 2, w / 2, zm + 0.01, h, nails=False)
            k.plank((0.12, -w / 2, zm - 0.015), (0.12, w / 2, zm - 0.015), 0.1, 0.04, (0, 0, 1), wob=0.2)   # plankje op de onderdeur
            handle(k, yh, zm - 0.2)
            handle(k, yh, zm + 0.3)
    elif kind == "stalhelft":
        if lf:
            door_leaf(k, -w / 2, w / 2, 0.03, h)
            # Z-schoor: van onder aan de scharnierkant schuin omhoog naar de slotkant
            k.plank((0.105, -w / 2 + 0.1, 0.3), (0.105, w / 2 - 0.1, h - 0.35), 0.12, 0.03, (1, 0, 0), wob=0.2)
            handle(k, w / 2 - 0.1, 1.05)
    else:
        if lf:
            door_leaf(k, -w / 2, w / 2, 0.03, h)
            handle(k, yh, 1.0)
    return to_collection(k, name, dirt_h=0.5, mirror=mirror)


# --- ronde 2 (2026-11-19): muurankers, korbelen, balkkoppen, schoorsteenkoppen, luifels -----------------------------------
# Ankerpunten (gevelframe: x uit de gevel, y langs, z omhoog):
#   Anker_*:            midden van het anker op het gevelvlak (x = 0).
#   Korbeel:            bovenhoek tegen de stijl (x = 0, z = 0 = onderkant van de uitkragende balklaag), 0,42 x 0,75 m,
#                       schaal (dj + 0,02) / 0,42 in x.
#   Balkkop:            kop van een moerbalk: x = -0,1 (in de muur) .. 0,4, onderkant z = 0; schaal in x naar de lengte.
#   Schoorsteenkop_*:   midden van de schacht, z = 0 = begin van de uitkraging; schacht 0,6 x 0,6 m (schaal x/y).
#   Luifel_Schoor:      tegen de gevel (x = 0) op de hoogte z = 0 = bovenkant van de luifel bij de muur.
#   Luifel_Plank:       één dakplank van de luifel (0,2 m breed), zelfde nulpunt.
KOR_D, KOR_H, KOR_W = 0.42, 0.75, 0.16
BK_L = 0.5
SCH = 0.3                  # halve maat van de schacht waarop de schoorsteenkop gemaakt is


def build_anchor(name, kind, seed):
    k = Kit(seed)
    rng = k.rng
    h = 0.56
    if kind == "Lelie":                                       # staaf met lelie-einden
        k.strip(IRON, [(rng.uniform(-0.004, 0.004), z) for z in (-h / 2 + 0.06, -0.1, 0.0, 0.1, h / 2 - 0.06)], 0.032, 0.014)
        for sz in (-1, 1):
            zt = sz * (h / 2 - 0.06)
            k.strip(IRON, [(0.0, zt), (0.0, zt + sz * 0.07)], 0.02, 0.013)                    # middenblad
            for sy in (-1, 1):                                                                  # krullen
                pts = [(sy * (0.012 + 0.045 * math.sin(a)), zt + sz * (0.045 * (1 - math.cos(a)) - 0.005))
                       for a in [i * math.pi / 8 for i in range(9)]]
                k.strip(IRON, pts, 0.014, 0.012)
    elif kind == "S":                                         # S-anker
        pts = [(0.07 * math.sin(a), -h / 2 + h * (a / (2 * math.pi))) for a in [i * 2 * math.pi / 24 for i in range(25)]]
        k.strip(IRON, pts, 0.03, 0.014)
    else:                                                     # rechte staaf met gespleten, omgekrulde einden
        k.strip(IRON, [(0.0, -h / 2 + 0.05), (0.002, 0.0), (0.0, h / 2 - 0.05)], 0.034, 0.014)
        for sz in (-1, 1):
            for sy in (-1, 1):
                pts = [(sy * 0.035 * (1 - math.cos(a)), sz * (h / 2 - 0.05 + 0.035 * math.sin(a))) for a in
                       [i * math.pi / 10 for i in range(11)]]
                k.strip(IRON, pts, 0.014, 0.012)
    k.box(IRON, 0.0, 0.012, -0.045, 0.045, -0.05, 0.05)                                         # plaat
    k.hull(IRON, [(x, 0.018 * math.cos(a), 0.018 * math.sin(a)) for x in (0.012, 0.03)       # boutkop / spieijzer
                  for a in [i * math.pi / 3 for i in range(6)]])
    return to_collection(k, name, dirt_h=0.0)


def build_korbeel(seed):
    """Korbeel onder een uitkraging: karnisvormige onderkant, toognagels in stijl en balk."""
    k = Kit(seed)
    prof = [(0.0, 0.0), (KOR_D, 0.0), (KOR_D, -0.16)]
    for i in range(1, 15):                                   # karnis (S-bocht) van de voorkant naar de stijl
        t = i / 14
        x = KOR_D - 0.05 - (KOR_D - 0.13) * t
        z = -0.16 - (KOR_H - 0.28) * (0.5 - 0.5 * math.cos(math.pi * t)) - 0.04 * math.sin(2 * math.pi * t)
        prof.append((x, z))
    prof += [(0.08, -KOR_H + 0.06), (0.04, -KOR_H), (0.0, -KOR_H)]
    k.prism_xz(BEAM, list(reversed(prof)), -KOR_W / 2, KOR_W / 2)
    for (x, z) in ((0.06, -KOR_H + 0.12), (0.06, -0.08), (KOR_D - 0.08, -0.07)):
        k.peg(-KOR_W / 2 - 0.004, KOR_W / 2 + 0.004, x, z, axis="Y")
    return to_collection(k, "Korbeel", dirt_h=0.0)


def build_balkkop(seed):
    """Kop van een moerbalk: onderkant met een kwartrond afgerond, randen gefaseerd, een toognagel."""
    k = Kit(seed)
    w, h = 0.14, 0.18
    prof = [(-0.1, 0.0), (BK_L - 0.1 - 0.08, 0.0)]
    for i in range(1, 7):                                    # kwartrond onder de kop
        a = math.pi / 2 * i / 6
        prof.append((BK_L - 0.1 - 0.08 + 0.08 * math.sin(a), 0.08 - 0.08 * math.cos(a)))
    prof += [(BK_L - 0.1, h - 0.015), (BK_L - 0.1 - 0.015, h), (-0.1, h)]
    k.prism_xz(BEAM, list(reversed(prof)), -w / 2, w / 2)
    k.peg(-w / 2 - 0.004, w / 2 + 0.004, 0.06, h / 2, axis="Y")
    return to_collection(k, "Balkkop", dirt_h=0.0)


def build_chimney_cap(name, brick, hood, seed):
    """Schoorsteenkop: drie uitkragende rollagen, twee lagen recht, zandstenen afdekplaat; met kapje (hood) twee
    gemetselde pijlertjes en een zandstenen plaat. Voegen en diepte komen uit de 3D-baksteen (M_EW_Surface)."""
    k = Kit(seed)
    s = SCH
    z = 0.0
    for out, hh in ((0.03, 0.07), (0.065, 0.07), (0.03, 0.07), (0.0, 0.075), (0.0, 0.075)):
        e = s + out
        k.box(brick, -e, e, -e, e, z, z + hh)
        z += hh
    top = z
    k.box(IRON, -s + 0.11, s - 0.11, -s + 0.11, s - 0.11, top - 0.25, top + 0.002)    # rookgat (roet, donker)
    if hood:
        for sx in (-1, 1):
            k.box(brick, sx * (s - 0.12) - 0.06, sx * (s - 0.12) + 0.06, -s + 0.02, s - 0.02, top, top + 0.3)
        k.hull(STONE, [(x, y, zz) for x in (-s - 0.06, s + 0.06) for y in (-s - 0.06, s + 0.06)
                       for zz in (top + 0.3, top + 0.37)] + [(0.0, 0.0, top + 0.41)])
    else:
        k.hull(STONE, [(x, y, zz) for x in (-s - 0.05, s + 0.05) for y in (-s - 0.05, s + 0.05) for zz in (top, top + 0.05)]
               + [(x, y, top + 0.07) for x in (-s + 0.12, s - 0.12) for y in (-s + 0.12, s - 0.12)])
        k.box(IRON, -s + 0.11, s - 0.11, -s + 0.11, s - 0.11, top + 0.05, top + 0.075)
    return to_collection(k, name, dirt_h=0.0)


def build_luifel_schoor(seed):
    """Schoor van een luifel: muurstijl, licht gebogen schoor (met toognagels) naar de voorste regel."""
    k = Kit(seed)
    k.plank((0.03, 0.0, -0.85), (0.03, 0.0, 0.0), 0.1, 0.06, (1, 0, 0), wob=0.4)             # muurstijl
    pts = [(0.03 + 0.8 * t, -0.72 + 0.34 * t + 0.05 * math.sin(math.pi * t)) for t in [i / 8 for i in range(9)]]
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        k.hull(BEAM, [(x, y, z + dz) for x, z in ((xa, za), (xb, zb)) for y in (-0.035, 0.035) for dz in (-0.04, 0.04)])
    k.peg(-0.04, 0.04, 0.06, -0.7, axis="Y")
    k.peg(-0.04, 0.04, 0.78, -0.4, axis="Y")
    k.hull(IRON, [(x, y, z) for x in (0.06, 0.07) for y in (-0.03, 0.03) for z in (-0.06, 0.02)])
    return to_collection(k, "Luifel_Schoor", dirt_h=0.0)


def build_luifel_plank(seed):
    """Eén dakplank van een luifel: van de muur (z = 0) schuin naar voren (0,95 m, 0,36 m lager), met spijkers."""
    k = Kit(seed)
    a, b = Vector((0.0, 0.0, 0.03)), Vector((0.95, 0.0, -0.33))
    k.add(BEAM, hewn(k.rng, a, b, 0.196, 0.03, up=(0, 0, 1), wob=0.6))
    t = (b - a).normalized()
    up = Vector((-t.z, 0.0, t.x))
    for f in (0.42, 0.9):
        q = a + (b - a) * f + up * 0.016
        for y in (-0.05, 0.05):
            k.nailhead(q + Vector((0.0, y, 0.0)), tuple(up), size=0.008)
    return to_collection(k, "Luifel_Plank", dirt_h=0.0)


def build_decal(name, mat, cell, cells=DECAL_CELLS):
    """Mesh-decal (decals v1, 2026-11-19): plat vlak in het gevelvlak (x = 0, normaal +x), 1 x 1 m, nulpunt boven in het
    midden (y -0,5..0,5, z -1..0); de plaatsing schaalt y (breedte) en z (lengte) en zet het 1,5 cm voor de gevel.
    UV: cel 'cell' van de atlas (bovenkant van het vlak = bovenkant van de texture). Geen Nanite (decal-materiaal)."""
    me = bpy.data.meshes.new(f"SM_Kit_{name}_{mat}")
    u0, u1 = cell / cells, (cell + 1) / cells
    me.from_pydata([(0.0, -0.5, -1.0), (0.0, 0.5, -1.0), (0.0, 0.5, 0.0), (0.0, -0.5, 0.0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for li, (uu, vv) in enumerate(((u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0))):
        uv.data[li].uv = (uu, vv)
    me.materials.append(MATS[mat])
    me.update()
    coll = bpy.data.collections.new(f"SM_Kit_{name}")
    bpy.context.scene.collection.children.link(coll)
    coll["ew_nanite"] = False
    ob = bpy.data.objects.new(me.name, me)
    coll.objects.link(ob)
    if me.polygons[0].normal.x < 0:
        me.flip_normals()
    return coll, 2


def build_ground_decal(name, mat, cell):
    """Grondvlak (set dressing, 2026-11-19): plat vlak z = 0 (normaal +z), 1 x 1 m, nulpunt in het midden; de plaatsing
    schaalt x/y en zet het op de grond (setup_hattem_deco.py, lijntest). Materiaal Modulate met 'NaarCamera' (setup_decals)."""
    me = bpy.data.meshes.new(f"SM_Kit_{name}_{mat}")
    u0, u1 = cell / DECAL_CELLS, (cell + 1) / DECAL_CELLS
    me.from_pydata([(-0.5, -0.5, 0.0), (0.5, -0.5, 0.0), (0.5, 0.5, 0.0), (-0.5, 0.5, 0.0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for li, (uu, vv) in enumerate(((u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0))):
        uv.data[li].uv = (uu, vv)
    me.materials.append(MATS[mat])
    me.update()
    coll = bpy.data.collections.new(f"SM_Kit_{name}")
    bpy.context.scene.collection.children.link(coll)
    coll["ew_nanite"] = False
    ob = bpy.data.objects.new(me.name, me)
    coll.objects.link(ob)
    if me.polygons[0].normal.z < 0:
        me.flip_normals()
    return coll, 2


def log_block(k, sec, bark, xa, xb, cell):
    """Eén blok brandhout langs X. sec: [(y, z)] tegen de klok in, hart van de stam op (0, 0) (al verschoven: zie
    build_brandhout); bark[i]: zijde sec[i] -> sec[i+1] is schors (anders splijtvlak). xa/xb(y, z): x van de twee kopse
    kanten (schuin gezaagd/gehakt). cell: (cu, cv, s): UV-midden van de atlascel en schaal (hart -> midden, straal -> DISC)."""
    n = len(sec)
    pith_y, pith_z, cu, cv, sc = cell
    groups = {SCHORS: bmesh.new(), BEAM: bmesh.new(), KOPS: bmesh.new()}
    for i in range(n):
        (y0, z0), (y1, z1) = sec[i], sec[(i + 1) % n]
        bm = groups[SCHORS if bark[i] else BEAM]
        vs = [bm.verts.new((xa(y0, z0), y0, z0)), bm.verts.new((xa(y1, z1), y1, z1)),
              bm.verts.new((xb(y1, z1), y1, z1)), bm.verts.new((xb(y0, z0), y0, z0))]
        bm.faces.new(vs)                                     # volgorde geeft de normaal naar buiten (sec tegen de klok in)
    bm = groups[KOPS]
    uv = bm.loops.layers.uv.verify()
    for fx, order in ((xb, sec), (xa, list(reversed(sec)))):
        f = bm.faces.new([bm.verts.new((fx(y, z), y, z)) for y, z in order])
        for loop in f.loops:
            co = loop.vert.co
            loop[uv].uv = (cu + (co.y - pith_y) * sc, cv + (co.z - pith_z) * sc)
    for mat, bm in groups.items():
        if bm.faces:
            k.add(mat, bm, uv=None if mat == KOPS else "box", recalc=False)
        else:
            bm.free()


def build_brandhout(name, width, rows, seed):
    """Houtstapel tegen de gevel (set dressing, 2026-11-19; v2 2026-11-20): gekloofde blokken (kwart, half, rond) liggend
    langs X met de kopse kanten naar de straat, op twee onderleggers, tussen twee staken. v2: schors (MI_Schors) op de
    bolle kant, splijtvlakken eiken, kopse kanten met jaarringen (MI_Kopshout, hart van het blok op het hart van een
    schijf in de atlas), ronde kant uit 8-14 facetten met ruwe schors, schuin gehakte uiteinden.
    Nulpunt: midden tegen de muur (x = 0), op de grond; x 0 .. ~0,43, y -width/2 .. width/2, hoogte ~0,06 + rows x 0,14."""
    k = Kit(seed)
    rng = k.rng
    for x in (0.08, 0.34):                                                     # onderleggers
        k.plank((x, -width / 2, 0.035), (x, width / 2, 0.035), 0.07, 0.06, up=(0, 0, 1))
    z = 0.065
    for r in range(rows):
        y = -width / 2 + 0.01
        while y < width / 2 - 0.09:
            rad = rng.uniform(0.05, 0.08)
            a0 = rng.uniform(0, 2 * math.pi)
            kind = rng.random()

            def arc(r0, t0, t1, segs):
                return [(r0 * (1 + rng.uniform(-0.035, 0.035)) * math.cos(t0 + (t1 - t0) * i / segs),
                         r0 * (1 + rng.uniform(-0.035, 0.035)) * math.sin(t0 + (t1 - t0) * i / segs)) for i in range(segs + 1)]
            if kind < 0.4:                                                     # kwart: wig, schors op de boog
                R = 1.5 * rad
                pts = arc(R, a0, a0 + math.pi / 2, 7)
                sec = [(0.0, 0.0)] + pts
                bark = [False] + [True] * 7 + [False]
            elif kind < 0.75:                                                  # half: boog + splijtvlak door het hart
                R = 1.2 * rad
                sec = arc(R, a0, a0 + math.pi, 10)
                bark = [True] * 10 + [False]
            else:                                                              # rond
                R = rad
                sec = arc(R, a0, a0 + 2 * math.pi, 14)[:-1]
                bark = [True] * 14
            ys = [q[0] for q in sec]
            zs = [q[1] for q in sec]
            dy, dz = y - min(ys), z - min(zs) + rng.uniform(-0.01, 0.0)
            if dy + max(ys) > width / 2:
                break
            sec = [(yy + dy, zz + dz) for yy, zz in sec]
            x0, x1 = rng.uniform(0.0, 0.03), rng.uniform(0.36, 0.43)
            ta, tb = (rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12)), (rng.uniform(-0.18, 0.18), rng.uniform(-0.18, 0.18))
            c = rng.randrange(4)
            cell = (dy, dz, (c % 2 + 0.5) * KOPS_CELL, (c // 2 + 0.5) * KOPS_CELL, KOPS_DISC / R)
            log_block(k, sec, bark,
                      lambda yy, zz, ta=ta, dy=dy, dz=dz, x0=x0: x0 + ta[0] * (yy - dy) + ta[1] * (zz - dz),
                      lambda yy, zz, tb=tb, dy=dy, dz=dz, x1=x1: x1 + tb[0] * (yy - dy) + tb[1] * (zz - dz), cell)
            y = dy + max(ys) + rng.uniform(0.003, 0.012)
        z = z + 0.135 + rng.uniform(-0.01, 0.01)
    hgt = z + 0.08
    for s in (-1, 1):                                                          # staken aan de zijkanten
        yy = s * (width / 2 + 0.035)
        for x in (0.06, 0.36):
            k.plank((x, yy, -0.05), (x, yy, hgt), 0.05, 0.05, up=(1, 0, 0))
    return to_collection(k, name, dirt_h=0.25)


def torus_bm(center, R, r, axis_x=True, seg=14, sides=6):
    """Ring (torus) rond de X-as (axis_x) of de Y-as, midden 'center'."""
    bm = bmesh.new()
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ring = []
        for j in range(sides):
            b = 2 * math.pi * j / sides
            rr = R + r * math.cos(b)
            u, v, w = rr * math.cos(a), rr * math.sin(a), r * math.sin(b)
            # vlak van de ring: (y, z) als de as X is, anders (x, z); w langs de as
            p = (w, u, v) if axis_x else (u, w, v)
            ring.append(bm.verts.new((center[0] + p[0], center[1] + p[1], center[2] + p[2])))
        rings.append(ring)
    for i in range(seg):
        for j in range(sides):
            bm.faces.new((rings[i][j], rings[(i + 1) % seg][j], rings[(i + 1) % seg][(j + 1) % sides], rings[i][(j + 1) % sides]))
    return bm


def build_paal_ring(seed):
    """Paal met ijzeren ring om een paard vast te zetten (herberg, stap 7b 2026-11-20): gehakte eiken paal van 1,15 m
    met afgeschuinde kop, een ijzeren oog met ring aan de straatkant (+X). Nulpunt op de grond, midden van de paal."""
    k = Kit(seed)
    k.plank((0.0, 0.0, -0.05), (0.0, 0.0, 1.12), 0.15, 0.15, up=(1, 0, 0), wob=0.5)
    k.hull(BEAM, [(x, y, 1.12) for x in (-0.07, 0.07) for y in (-0.07, 0.07)] + [(x, y, 1.19) for x in (-0.03, 0.03) for y in (-0.03, 0.03)])
    k.hull(IRON, [(x, y, z) for x in (0.07, 0.085) for y in (-0.04, 0.04) for z in (0.93, 1.01)])     # plaat
    k.add(IRON, torus_bm((0.105, 0.0, 0.97), 0.022, 0.006, axis_x=False, seg=10, sides=5))           # oog
    k.add(IRON, torus_bm((0.125, 0.0, 0.90), 0.05, 0.008, axis_x=False, seg=16, sides=6))             # ring (hangt)
    k.nailhead((0.085, 0.025, 0.995), (1, 0, 0)); k.nailhead((0.085, -0.025, 0.945), (1, 0, 0))
    return to_collection(k, "Paal_Ring", dirt_h=0.3)


def build_drinkbak(seed):
    """Drinkbak voor paarden (herberg, stap 7b): bak van dikke eiken planken (1,6 x 0,5 x 0,45 m) op twee klossen, met
    donker water (MI_Lood, dof blauwgrijs) 8 cm onder de rand. Lengte langs Y, nulpunt op de grond in het midden."""
    k = Kit(seed)
    L, D, H, t = 1.6, 0.5, 0.45, 0.05
    for y in (-L / 2 + 0.25, L / 2 - 0.25):                                    # klossen
        k.plank((-D / 2 - 0.03, y, 0.06), (D / 2 + 0.03, y, 0.06), 0.12, 0.12, up=(0, 0, 1))
    z0 = 0.12
    k.plank((0.0, -L / 2, z0 + t / 2), (0.0, L / 2, z0 + t / 2), D, t, up=(0, 0, 1))                  # bodem
    for sx in (-1, 1):                                                         # zijplanken (twee hoog)
        for zz in (z0 + t + 0.08, z0 + t + 0.235):
            k.plank((sx * (D / 2 - t / 2), -L / 2, zz), (sx * (D / 2 - t / 2), L / 2, zz), 0.16, t, up=(sx, 0, 0), wob=0.6)
    for sy in (-1, 1):                                                         # kopschotten
        k.plank((-D / 2 + t, sy * (L / 2 - t / 2), z0 + t + 0.155), (D / 2 - t, sy * (L / 2 - t / 2), z0 + t + 0.155),
                0.31, t, up=(0, sy, 0), wob=0.4)
    for sy in (-1, 1):                                                         # ijzeren banden om de kop
        k.box(IRON, -D / 2 - 0.006, D / 2 + 0.006, sy * (L / 2 - 0.12) - 0.02, sy * (L / 2 - 0.12) + 0.02, z0, z0 + 0.36)
    wz = z0 + t + 0.31 - 0.08
    k.box(LEAD, -D / 2 + t + 0.002, D / 2 - t - 0.002, -L / 2 + t + 0.002, L / 2 - t - 0.002, wz - 0.01, wz)
    return to_collection(k, "Drinkbak", dirt_h=0.3)


MATS = {}


def build(out=OUT):
    reset_scene()
    for nm, rgb in ((BEAM, (0.28, 0.21, 0.15)), (GLASS, (0.05, 0.07, 0.06)), (IRON, (0.1, 0.1, 0.11)),
                    (STONE, (0.62, 0.55, 0.42)), (LEAD, (0.11, 0.115, 0.12)),
                    (BRICKS[0], (0.45, 0.2, 0.15)), (BRICKS[1], (0.42, 0.19, 0.14)), (DECAL_REGEN, (0.12, 0.1, 0.08)),
                    (DECAL_ROET, (0.03, 0.03, 0.03)), (DECAL_HERSTEL, (0.5, 0.25, 0.2)),
                    (DECAL_MODDER, (0.1, 0.08, 0.05)), (SCHORS, (0.1, 0.08, 0.05)), (KOPS, (0.6, 0.45, 0.3))):
        MATS[nm] = material(nm, rgb)
    parts = []
    for i, kind in enumerate(("Lelie", "S", "Staaf")):
        parts.append(build_anchor(f"Anker_{kind}", kind, 400 + i))
    parts.append(build_korbeel(410))
    parts.append(build_balkkop(411))
    for i, brick in enumerate(BRICKS):
        for hood in (False, True):
            nm = "Schoorsteenkop_" + brick.split("_")[-1] + ("_Kap" if hood else "_Plaat")
            parts.append(build_chimney_cap(nm, brick, hood, 420 + 2 * i + int(hood)))
    parts.append(build_luifel_schoor(430))
    parts.append(build_luifel_plank(431))
    for i in range(REGEN_CELLS):
        parts.append(build_decal(f"Decal_Regen_{'ABCDEFGH'[i]}", DECAL_REGEN, i, REGEN_CELLS))
    for i in range(DECAL_CELLS):
        parts.append(build_decal(f"Decal_Roet_{'ABCD'[i]}", DECAL_ROET, i))
        parts.append(build_decal(f"Decal_Herstel_{'ABCD'[i]}", DECAL_HERSTEL, i))
        parts.append(build_ground_decal(f"Decal_Modder_{'ABCD'[i]}", DECAL_MODDER, i))
    parts.append(build_brandhout("Brandhout_A", 1.3, 6, 440))           # set dressing: houtstapels tegen de gevel
    parts.append(build_brandhout("Brandhout_B", 0.9, 4, 441))
    parts.append(build_paal_ring(450))                                  # herberg (stap 7b): paal met ring, drinkbak
    parts.append(build_drinkbak(451))
    report = [(c.name, t) for c, t in parts]
    for i, (name, (style, w, h)) in enumerate(WINDOWS.items()):
        coll, tris = build_window(name, style, w, h, 100 + i)
        report.append((coll.name, tris))
        size = luik_size(name)
        if size and luik_halves(name):
            coll, tris = build_luik(luik_name(name) + "_Half", (size[0] - 0.004) / 2, size[1], 200 + i)
            report.append((coll.name, tris))
        elif size:
            coll, tris = build_luik(luik_name(name), size[0], size[1], 200 + i)
            report.append((coll.name, tris))
    for i, (name, (kind, w, h)) in enumerate(DOORS.items()):
        for hand, mirror in (("L", False), ("R", True)):
            coll, tris = build_door(f"{name}_{hand}", kind, w, h, 300 + i, mirror)
            report.append((coll.name, tris))
            for part, suffix in (("kozijn", "Kozijn"), ("blad", "Blad")):                  # open deuren (feedback 16)
                coll, tris = build_door(f"{name}_{hand}_{suffix}", kind, w, h, 300 + i, mirror, part)
                report.append((coll.name, tris))
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    for n, t in report:
        print(f"[EW]   {n}: {t} driehoeken (zonder afschuining)")
    print(f"[EW] bouwset huizen -> {out} ({len(report)} onderdelen)")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build(Path(argv[argv.index("--out") + 1]) if "--out" in argv else OUT)
