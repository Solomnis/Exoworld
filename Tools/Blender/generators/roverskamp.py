"""Roverskamp beneden in karavaanland (roadmap 2.10, 2026-12-02). Eigen ontwerp ❓ volgens HUIZEN_RANGEN_KLEDING.md §2.4
(eenvoudige donkere tenten van geitenhaar, ~4 x 6 m, hoogste punt 2,2 m; aanname, niet historisch bewezen) en
conceptbeeld docs/design/karavaanland/concept/roverskamp_sdxl_1536.jpg (lage tent op palen, kleden, zakken; alleen vorm).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/roverskamp.py [-- --out <pad.blend>]

  SM_Tent_Zwart    6 x 4 m, nok 2,2 m op drie palen, dak schuin naar 1,1 m; achter- en zijwanden van doek tot de grond,
                   voorkant (-Y) open met een kleed op de grond. Oorsprong midden op de grond.
  SM_Kampvuur      kring van stenen met halfverbrand hout en vlammen (MI_Vlam; vuurlicht zet setup_karavaan_lights.py).
  SM_Paardenpaal   twee palen met een lijn ertussen (paarden vastbinden), 4 m.
  SM_Zakken        stapel zakken en een zadel.
Materialen: MI_K_Tentdoek (donker geitenhaar), MI_K_Hout, MI_K_Kalksteen, MI_K_Kleed (setup_karavaan_materials.py).
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import props_1535 as pr  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Roverskamp_1535.blend"
DOEK, HOUT, STEEN, KLEED = "MI_K_Tentdoek", "MI_K_Hout", "MI_K_Kalksteen", "MI_K_Kleed"
COLORS = {"MI_K_Leem": (0.62, 0.52, 0.40), "MI_K_Stro": (0.75, 0.62, 0.35), DOEK: (0.08, 0.07, 0.06), HOUT: (0.30, 0.23, 0.16), STEEN: (0.66, 0.6, 0.5), KLEED: (0.45, 0.15, 0.10),
          "MI_Vlam": (1.0, 0.55, 0.15), "MI_Linnen": (0.8, 0.75, 0.65)}


def box(x0, x1, y0, y1, z0, z1):
    return pr.bm_box(x0, x1, y0, y1, z0, z1)


def quad(pts, thick=0.04):
    """Dun vlak (doek) door vier punten, met dikte langs de normaal."""
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(v)
    bmesh.ops.solidify(bm, geom=[f], thickness=thick)
    return bm


def cyl(x, y, r, z0, z1, seg=8):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=z1 - z0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, (z0 + z1) / 2))
    return bm


def log_(x, y, z, length, r, yaw_deg, pitch_deg=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=r, radius2=r, depth=length)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                     matrix=Matrix.Rotation(math.radians(yaw_deg), 3, "Z") @ Matrix.Rotation(math.radians(90 - pitch_deg), 3, "Y"))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, z))
    return bm


def sag_panel(p00, p10, p11, p01, sag, nu=12, nv=4, thick=0.04):
    """Doekvlak tussen vier hoeken (rand p00-p10 hangt aan de nok), in het midden 'sag' m doorgezakt."""
    bm = bmesh.new()
    grid = []
    for j in range(nv + 1):
        row = []
        v = j / nv
        for i in range(nu + 1):
            u = i / nu
            a = [p00[k] + (p10[k] - p00[k]) * u for k in range(3)]
            b = [p01[k] + (p11[k] - p01[k]) * u for k in range(3)]
            q = [a[k] + (b[k] - a[k]) * v for k in range(3)]
            # tussen de palen (elke 1/2 van de lengte) en tussen nok en rand iets omlaag
            q[2] -= sag * abs(math.sin(math.pi * u * 2)) * math.sin(math.pi * v) + 0.5 * sag * math.sin(math.pi * v)
            # ook langs de nok hangt het doek door tussen de palen (2026-12-03, verfijnen "doorhangen nauwelijks zichtbaar";
            # zwarte tenten hebben een golvende daklijn)
            q[2] -= 0.8 * sag * abs(math.sin(math.pi * u * 2)) * (1.0 - 0.7 * v)
            row.append(bm.verts.new(q))
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new([grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]])
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=thick)
    return bm


def rope(p0, p1, r=0.01):
    """Touw van p0 naar p1 (dunne cilinder)."""
    bm = bmesh.new()
    d = [p1[k] - p0[k] for k in range(3)]
    length = math.sqrt(sum(c * c for c in d))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=r, radius2=r, depth=length)
    from mathutils import Vector
    rot = Vector((0, 0, 1)).rotation_difference(Vector(d).normalized()).to_matrix()
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=rot)
    bmesh.ops.translate(bm, verts=bm.verts, vec=[(p0[k] + p1[k]) / 2 for k in range(3)])
    return bm


def tent():
    a = pr.Asset("SM_Tent_Zwart")
    X, Y, RIDGE, EAVE = 3.0, 2.0, 2.65, 1.6     # speeltest 2026-12-03: erin kunnen staan (was 2,2 / 1,1)
    # dak: twee schuine vlakken van de nok (y 0) naar de rand (y +-2), iets doorhangend is later
    a.add(DOEK, sag_panel((-X, 0, RIDGE), (X, 0, RIDGE), (X, Y, EAVE), (-X, Y, EAVE), 0.22))
    a.add(DOEK, sag_panel((-X, 0, RIDGE), (X, 0, RIDGE), (X, -Y, EAVE + 0.45), (-X, -Y, EAVE + 0.45), 0.22))
    for cx in (-X, X):                                                                   # scheerlijnen met haringen
        for cy, cz in ((Y, EAVE), (-Y, EAVE + 0.45)):
            gx, gy = cx * 1.25, cy * 1.6
            a.add(HOUT, rope((cx, cy, cz), (gx, gy, 0.05)))
            a.add(HOUT, cyl(gx, gy, 0.025, -0.1, 0.12, 6))
    for gx in (-1.5, 1.5):
        a.add(HOUT, rope((gx, Y, EAVE), (gx, Y * 1.6, 0.05)))
        a.add(HOUT, cyl(gx, Y * 1.6, 0.025, -0.1, 0.12, 6))
    a.add(DOEK, quad([(-X, Y, 0.0), (X, Y, 0.0), (X, Y, EAVE), (-X, Y, EAVE)]))             # achterwand
    for sx in (-1, 1):                                                                   # zijwanden (driehoek + rechthoek)
        x = sx * X
        a.add(DOEK, quad([(x, -Y, 0.0), (x, Y, 0.0), (x, Y, EAVE), (x, -Y, EAVE + 0.45)]))
        a.add(DOEK, quad([(x, -Y, EAVE + 0.45), (x, Y, EAVE), (x, 0.0, RIDGE), (x, -0.01, RIDGE)]))
    for px in (-2.95, 0.0, 2.95):                                                        # palen onder de pieken van de nok
        a.add(HOUT, cyl(px, 0.0, 0.05, 0.0, RIDGE))
    for px in (-2.8, 2.8):                                                               # voorpalen (open voorkant)
        a.add(HOUT, cyl(px, -Y, 0.04, 0.0, EAVE + 0.45))
    a.add(KLEED, box(-2.4, 2.4, -1.6, 1.6, 0.0, 0.02))                                   # kleed op de grond
    a.add(KLEED, box(-2.2, -1.0, 1.0, 1.7, 0.02, 0.45))                                  # opgerolde dekens achterin
    # botsing: achter- en zijwanden, dak (grof), palen
    a.ucx(box(-X, X, Y - 0.05, Y + 0.05, 0.0, EAVE))
    a.ucx(box(-X - 0.05, -X + 0.05, -Y, Y, 0.0, EAVE))
    a.ucx(box(X - 0.05, X + 0.05, -Y, Y, 0.0, EAVE))
    a.ucx(box(-X, X, -1.0, 1.0, 2.35, RIDGE + 0.05))   # dak pas boven hoofdhoogte (speler 1,92 m)
    for px in (-2.95, 0.0, 2.95):
        a.ucx(box(px - 0.06, px + 0.06, -0.06, 0.06, 0.0, RIDGE))
    a.done()


def vuur():
    a = pr.Asset("SM_Kampvuur")
    for k in range(10):
        ang = 2 * math.pi * k / 10
        s = cyl(0.55 * math.cos(ang), 0.55 * math.sin(ang), 0.13 + 0.03 * (k % 3), 0.0, 0.16 + 0.05 * (k % 2), 6)
        a.add(STEEN, s)
    for k in range(5):
        a.add(HOUT, log_(0.0, 0.0, 0.12, 0.8, 0.05, k * 72, 12))
    a.add(STEEN, cyl(0.0, 0.0, 0.42, 0.0, 0.03, 12))                                     # as en zwarte grond
    # vlammen (2026-12-03, verfijnen "vuur heeft geen vlammen"): vijf tongen met MI_Vlam. M_EW_Vlam leest de hoogte uit
    # de UV (v = z van het draaiprofiel, 2,56-2,92 m); daarom eerst op die hoogte maken, dan schalen en omlaag schuiven.
    for dx, dy, sx, sz in ((0.0, 0.0, 2.6, 2.4), (0.14, 0.05, 1.7, 1.7), (-0.12, 0.09, 1.8, 1.9),
                           (0.03, -0.14, 1.6, 1.5), (-0.07, -0.08, 1.4, 1.3)):
        f = pr.lathe([(0.05, 2.56), (0.07, 2.62), (0.06, 2.70), (0.035, 2.80), (0.004, 2.92)], seg=8,
                     cap_bottom=False, cap_top=True)
        bmesh.ops.scale(f, vec=(sx, sx, sz), space=Matrix.Translation((0.0, 0.0, -2.56)), verts=list(f.verts))
        bmesh.ops.translate(f, verts=list(f.verts), vec=(dx, dy, 0.10 - 2.56))
        a.add("MI_Vlam", f, "keep")
    a.ucx(box(-0.7, 0.7, -0.7, 0.7, 0.0, 0.2))
    a.done(nanite=False)                                                                   # additieve vlam: geen Nanite


def paal():
    a = pr.Asset("SM_Paardenpaal")
    for x in (-2.0, 2.0):
        a.add(HOUT, cyl(x, 0.0, 0.07, 0.0, 1.3))
        a.ucx(box(x - 0.08, x + 0.08, -0.08, 0.08, 0.0, 1.3))
    a.add(HOUT, log_(0.0, 0.0, 1.15, 4.0, 0.015, 0, 0))                                  # lijn (touw)
    a.done()


def zakken():
    a = pr.Asset("SM_Zakken")
    for x, y, r, h in ((0.0, 0.0, 0.32, 0.55), (0.55, 0.1, 0.28, 0.5), (0.25, 0.45, 0.3, 0.5), (0.3, 0.2, 0.26, 1.0)):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r)
        bmesh.ops.scale(bm, vec=(1.0, 0.85, (h / 2) / r), verts=bm.verts)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, h / 2 if h < 0.9 else 0.75))
        a.add(KLEED if x > 0.4 else DOEK, bm)
    a.add(HOUT, box(-0.9, -0.3, -0.25, 0.25, 0.0, 0.35))                                 # zadel (grof)
    a.add(KLEED, box(-0.95, -0.25, -0.3, 0.3, 0.35, 0.42))
    a.ucx(box(-0.95, 0.85, -0.35, 0.8, 0.0, 0.6))
    a.done()


def uitkijk():
    """Uitkijkpost: lage ronde muur van opgestapelde stenen (binnen 2,2 m, 1 m hoog) met een paal en een doek als
    schaduw; opening aan de achterkant (+Y). Laag en van ver nauwelijks te zien (geen toren)."""
    a = pr.Asset("SM_Uitkijk_Stenen")
    n = 22
    for k in range(n):
        ang = 2 * math.pi * k / n
        if abs(math.sin(ang) - 1) < 0.08 or (math.sin(ang) > 0.95):
            continue                                                                     # opening achter
        for layer in range(3):
            r = 1.35 + 0.05 * ((k + layer) % 3)
            x, y = r * math.cos(ang + layer * 0.07), r * math.sin(ang + layer * 0.07)
            a.add(STEEN, box(x - 0.22, x + 0.22, y - 0.18, y + 0.18, layer * 0.33, layer * 0.33 + 0.34))
    a.add(HOUT, cyl(0.9, 0.9, 0.04, 0.0, 2.0))
    a.add(DOEK, quad([(-0.4, -0.6, 1.9), (0.9, 0.9, 2.0), (0.3, 1.2, 1.6), (-1.0, -0.2, 1.5)]))
    for k in range(8):
        ang = 2 * math.pi * (k + 0.5) / 8
        if math.sin(ang) > 0.8:
            continue
        x, y = 1.4 * math.cos(ang), 1.4 * math.sin(ang)
        a.ucx(box(x - 0.4, x + 0.4, y - 0.4, y + 0.4, 0.0, 1.0))
    a.done()


def weefgetouw():
    """SM_K_Weefgetouw (2026-12-03, Golnar weeft "nog zonder weefbank"): plat grondweefgetouw zoals rondtrekkende en
    dorpsvrouwen het gebruiken: twee boomstammen (boven/onder) aan vier paaltjes, kettingdraden ertussen, onderaan al een
    stuk geweven kleed, een schachtstok op twee steentjes en een kluwen. ~2,2 x 1,1 m, plat op de grond (oorsprong midden).
    Lengte langs X (Golnar zit/staat aan de -X-kant, bij het geweven stuk)."""
    a = pr.Asset("SM_K_Weefgetouw")
    L, W = 1.1, 0.55
    for x in (-L, L):
        a.add(HOUT, log_(x, 0.0, 0.07, 2 * W + 0.3, 0.04, 90, 0))                        # boom (dwars, langs Y)
        for y in (-W - 0.1, W + 0.1):
            a.add(HOUT, cyl(x + (-0.12 if x < 0 else 0.12), y, 0.025, 0.0, 0.22, 6))      # paaltje in de grond
    for k in range(23):                                                                  # kettingdraden
        y = -W + 0.05 + k * (2 * W - 0.1) / 22
        a.add("MI_Linnen", box(-L + 0.55, L - 0.03, y - 0.004, y + 0.004, 0.065, 0.073))   # ongeverfde wol
    a.add(KLEED, box(-L + 0.03, -L + 0.58, -W + 0.03, W - 0.03, 0.05, 0.075))             # al geweven stuk
    a.add(HOUT, log_(-L + 0.75, 0.0, 0.14, 2 * W + 0.1, 0.018, 90, 0))                    # schachtstok
    for y in (-W - 0.02, W + 0.02):
        a.add(STEEN, cyl(-L + 0.75, y, 0.06, 0.0, 0.12, 6))
    a.add(KLEED, cyl(-L - 0.25, W - 0.1, 0.07, 0.0, 0.11, 8))                             # kluwen garen
    a.ucx(box(-L - 0.15, L + 0.15, -W - 0.15, W + 0.15, 0.0, 0.15))
    a.done()


def slaapmat():
    """SM_K_Slaapmat (2026-12-03, serai "nog geen bedden"): vilten mat met een kleed erop, opgerolde deken en een
    kussen aan het hoofdeinde (+X). ~1,9 x 0,8 m, lengte langs X, oorsprong midden op de grond."""
    a = pr.Asset("SM_K_Slaapmat")
    a.add("MI_Linnen", box(-0.95, 0.95, -0.42, 0.42, 0.0, 0.03))                          # vilt
    a.add(KLEED, box(-0.9, 0.75, -0.36, 0.36, 0.03, 0.045))                              # kleed
    a.add(KLEED, log_(-0.72, 0.0, 0.12, 0.72, 0.1, 90, 0))                               # opgerolde deken (voeteneind)
    a.add("MI_Linnen", box(0.6, 0.9, -0.25, 0.25, 0.03, 0.13))                           # kussen
    a.done()


def voerbak():
    """SM_K_Voerbak (2026-12-03, Hovsep/Kamran voeren "zonder stal"): lemen voerbak op een stenen voet, 2 m lang (X),
    met hooi erin en een paal met ring om dieren vast te binden. Oorsprong midden op de grond."""
    a = pr.Asset("SM_K_Voerbak")
    a.add(STEEN, box(-1.0, 1.0, -0.3, 0.3, 0.0, 0.25))                                  # voet
    a.add("MI_K_Leem", box(-1.0, 1.0, -0.3, -0.22, 0.25, 0.6))                           # wanden
    a.add("MI_K_Leem", box(-1.0, 1.0, 0.22, 0.3, 0.25, 0.6))
    a.add("MI_K_Leem", box(-1.0, -0.92, -0.22, 0.22, 0.25, 0.6))
    a.add("MI_K_Leem", box(0.92, 1.0, -0.22, 0.22, 0.25, 0.6))
    a.add("MI_K_Stro", box(-0.92, 0.92, -0.22, 0.22, 0.25, 0.52))                        # hooi
    a.add(HOUT, cyl(1.25, 0.0, 0.05, 0.0, 1.2, 7))                                       # paal
    a.add(STEEN, cyl(1.25, -0.06, 0.03, 0.95, 1.0, 6))                                   # ijzeren ring (benadering)
    a.ucx(box(-1.0, 1.0, -0.3, 0.3, 0.0, 0.6))
    a.ucx(box(1.19, 1.31, -0.06, 0.06, 0.0, 1.2))
    a.done()


def gordijn(naam, mat):
    """SM_K_Gordijn_* (serai v06, 2026-12-03): doek in de kamerboog van de serai, in kamer-coördinaten
    (karavanserai.py SM_Serai_Kamer: boog 3 m breed in de voorwand x -2,5..-1,9, platform 0,6 m): stok over de hele
    breedte op 2,75 m, doek van y -1,5 tot 0,2 opzij getrokken, met plooien, onderaan iets uitwaaiend."""
    a = pr.Asset(naam)
    x = -1.82
    a.add(HOUT, log_(x, 0.0, 2.78, 3.2, 0.02, 90, 0))                                    # stok
    bm = bmesh.new()
    nu, nv = 22, 10
    grid = []
    for j in range(nv + 1):
        v = j / nv
        z = 2.74 - v * 2.06                                                              # van 2,74 tot 0,68 m
        row = []
        for i in range(nu + 1):
            u = i / nu
            y = -1.5 + u * 1.7 + (0.08 * v * (u - 0.5))
            plooi = 0.07 * math.sin(u * math.pi * 9) * (0.7 + 0.3 * v)
            row.append(bm.verts.new((x + plooi + 0.03 * v, y, z)))
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new([grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]])
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.01)
    a.add(mat, bm)
    a.done()


def luifel():
    """SM_K_Luifel (serai v07, 2026-12-03): zonnescherm van een handelaar bij de poort: 3,2 x 2,6 m doek op vier
    palen (voor 2,1 m, achter 2,6 m), doorhangend, met scheerlijnen naar voren. Oorsprong midden op de grond, voorkant -Y."""
    a = pr.Asset("SM_K_Luifel")
    X, Y = 1.6, 1.3
    for x in (-X, X):
        for y, h in ((-Y, 2.1), (Y, 2.6)):
            a.add(HOUT, cyl(x, y, 0.045, 0.0, h + 0.05, 7))
            a.ucx(box(x - 0.06, x + 0.06, y - 0.06, y + 0.06, 0.0, h))
    a.add("MI_Linnen", sag_panel((-X, Y, 2.6), (X, Y, 2.6), (X, -Y, 2.1), (-X, -Y, 2.1), 0.12, nu=10, nv=6, thick=0.02))
    for x in (-X, X):
        a.add(HOUT, rope((x, -Y, 2.1), (x * 1.25, -Y - 1.1, 0.05)))
        a.add(HOUT, cyl(x * 1.25, -Y - 1.1, 0.025, -0.1, 0.12, 6))
    a.done()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else OUT
    pr.reset_scene()
    for name, rgb in COLORS.items():
        pr.hc.MATS[name] = pr.material(name, rgb)
    tent()
    vuur()
    paal()
    zakken()
    uitkijk()
    weefgetouw()
    slaapmat()
    voerbak()
    gordijn("SM_K_Gordijn_Rood", KLEED)
    gordijn("SM_K_Gordijn_Licht", "MI_Linnen")
    luifel()
    bpy.context.view_layer.update()
    for c in ("SM_Tent_Zwart", "SM_Kampvuur", "SM_Paardenpaal", "SM_Zakken", "SM_Uitkijk_Stenen"):
        objs = [o for o in bpy.data.collections[c].objects if o.type == "MESH" and not o.name.startswith("UCX_")]
        pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
        lo = [min(p[i] for p in pts) for i in range(3)]
        hi = [max(p[i] for p in pts) for i in range(3)]
        tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
        print(f"[EW] roverskamp: {c} {hi[0]-lo[0]:.2f} x {hi[1]-lo[1]:.2f} x {hi[2]-lo[2]:.2f} m, {tris} driehoeken")
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print(f"[EW] roverskamp: opgeslagen {out}")


if __name__ == "__main__":
    main()
