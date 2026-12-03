"""Dorpshuizen in karavaanland (roadmap 2.4, 2026-12-02). Eigen ontwerp ❓ volgens HUIZEN_RANGEN_KLEDING.md §2.2/2.3
(dorpstype: onder dieren en opslag, boven wonen, platte daken met rol; het dak van het ene huis is de hof van het volgende)
en conceptbeeld docs/design/karavaanland/concept/dorpshuis_sdxl_1535.jpg (alleen vorm). Geen glas: kleine open ramen.

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/dorpshuis.py [-- --out <pad.blend>]

  SM_Dorpshuis_A  6 x 5 m, twee lagen. Oorsprong midden op de grond; voorkant -Y (deur stal/opslag). Boven achteraan een
                  woonkamer (deur naar het dakterras), voor het terras met een lage rand; buitentrap aan de +X-kant.
  SM_Dorpshuis_B  5 x 4,5 m, één laag (arm): deur en raampje voor, plat dak met rand.
Materialen: MI_K_Leem, MI_K_Hout (setup_karavaan_materials.py).
"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import props_1535 as pr  # noqa: E402
from karavanserai import cut  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Dorpshuis_1535.blend"
LEEM, HOUT, STEEN, STRO, KLEED = "MI_K_Leem", "MI_K_Hout", "MI_K_Kalksteen", "MI_K_Stro", "MI_K_Kleed"
COLORS = {LEEM: (0.62, 0.52, 0.40), HOUT: (0.30, 0.23, 0.16), STEEN: (0.66, 0.6, 0.5), STRO: (0.75, 0.62, 0.35), KLEED: (0.45, 0.15, 0.10)}
T = 0.5                                              # muurdikte


def box(x0, x1, y0, y1, z0, z1):
    return pr.bm_box(x0, x1, y0, y1, z0, z1)


def wedge(x0, x1, y_low, y_high, h):
    """Wig (helling) van hoogte 0 bij y_low naar h bij y_high, over x0..x1 (botsvorm voor een trap)."""
    import bmesh
    bm = bmesh.new()
    v = [bm.verts.new(c) for c in ((x0, y_low, 0), (x1, y_low, 0), (x1, y_high, 0), (x0, y_high, 0),
                                   (x0, y_high, h), (x1, y_high, h))]
    for f in ((0, 1, 2, 3), (0, 3, 4), (1, 5, 2), (3, 2, 5, 4), (0, 4, 5, 1)):
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def door_leaf(a, hx, hy, z0, dw, dh):
    """Houten deur (2026-12-03, verfijnen "geen deuren"): verticale planken met twee dwarslatten en een schoor, scharnier
    aan de linkerkant van de opening; staat naar binnen open (langs de zijmuur, +Y), zodat je er gewoon langs loopt."""
    n = 5
    pw = (dw - 0.04) / n
    for k in range(n):
        y = hy + 0.02 + k * pw
        a.add(HOUT, box(hx + 0.01, hx + 0.045, y, y + pw - 0.008, z0 + 0.03, z0 + dh - 0.03 - 0.02 * (k % 2)))
    for zb in (0.25, dh - 0.35):                                                      # dwarslatten aan de muurkant
        a.add(HOUT, box(hx + 0.045, hx + 0.075, hy + 0.06, hy + dw - 0.06, z0 + zb, z0 + zb + 0.11))
    a.ucx(box(hx, hx + 0.08, hy, hy + dw - 0.02, z0, z0 + dh - 0.03))


def room(a, x0, x1, y0, y1, z0, z1, door=None, windows=()):
    """Holle kamer met dikke leemmuren. door = (xc, w, h) in de voorkant (-Y); windows = [(muur, c, zc)] 0,35 x 0,35."""
    w = cut(box(x0, x1, y0, y1, z0, z1), box(x0 + T, x1 - T, y0 + T, y1 - T, z0 - 0.1, z1 + 0.1))
    if door:
        xc, dw, dh = door
        w = cut(w, box(xc - dw / 2, xc + dw / 2, y0 - 0.1, y0 + T + 0.1, z0, z0 + dh))
    for wall, c, zc in windows:
        if wall in ("-y", "+y"):
            yy = y0 if wall == "-y" else y1 - T
            w = cut(w, box(c - 0.18, c + 0.18, yy - 0.1, yy + T + 0.1, zc - 0.18, zc + 0.18))
        else:
            xx = x0 if wall == "-x" else x1 - T
            w = cut(w, box(xx - 0.1, xx + T + 0.1, c - 0.18, c + 0.18, zc - 0.18, zc + 0.18))
    a.add(LEEM, w)
    a.add(LEEM, box(x0 + T, x1 - T, y0 + T, y1 - T, z0, z0 + 0.04))                    # aangestampte vloer
    if door:                                                                          # houten latei boven de deur
        xc, dw, dh = door
        a.add(HOUT, box(xc - dw / 2 - 0.15, xc + dw / 2 + 0.15, y0 - 0.02, y0 + 0.12, z0 + dh, z0 + dh + 0.12))
        door_leaf(a, xc - dw / 2, y0 + T, z0, dw, dh)
    # botsing: muren (voorkant in stukken naast en boven de deur)
    a.ucx(box(x0, x1, y1 - T, y1, z0, z1))
    a.ucx(box(x0, x0 + T, y0 + T, y1 - T, z0, z1))
    a.ucx(box(x1 - T, x1, y0 + T, y1 - T, z0, z1))
    if door:
        xc, dw, dh = door
        a.ucx(box(x0, xc - dw / 2, y0, y0 + T, z0, z1))
        a.ucx(box(xc + dw / 2, x1, y0, y0 + T, z0, z1))
        a.ucx(box(xc - dw / 2, xc + dw / 2, y0, y0 + T, z0 + dh, z1))
    else:
        a.ucx(box(x0, x1, y0, y0 + T, z0, z1))


def roof(a, x0, x1, y0, y1, z, parapet=0.35, gap=None, beams=True):
    """Plat leemdak op balken (uiteinden steken uit aan de voorkant) met een lage rand; gap = (x0, x1) open in de rand
    aan de +X-kant voor een trap, als (y0, y1)."""
    a.add(LEEM, box(x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, z, z + 0.25))
    a.ucx(box(x0, x1, y0, y1, z, z + 0.25))
    if beams:
        n = int((x1 - x0) / 0.6)
        for k in range(n):
            x = x0 + 0.3 + k * (x1 - x0 - 0.6) / max(1, n - 1)
            a.add(HOUT, box(x - 0.06, x + 0.06, y0 - 0.3, y0 + 0.2, z - 0.06, z + 0.06))
    if parapet:
        top = z + 0.25 + parapet
        rim = [(x0, x1, y0, y0 + 0.2), (x0, x1, y1 - 0.2, y1), (x0, x0 + 0.2, y0, y1)]
        if gap:
            g0, g1 = gap
            rim += [(x1 - 0.2, x1, y0, g0), (x1 - 0.2, x1, g1, y1)]
        else:
            rim.append((x1 - 0.2, x1, y0, y1))
        for rx0, rx1, ry0, ry1 in rim:
            if rx1 - rx0 > 0.01 and ry1 - ry0 > 0.01:
                a.add(LEEM, box(rx0, rx1, ry0, ry1, z + 0.25, top))
                a.ucx(box(rx0, rx1, ry0, ry1, z + 0.25, top))


def jar(a, x, y, z=0.0, r=0.17):
    """Voorraadkruik (bolle pot met hals)."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=7, radius=r)
    bmesh.ops.scale(bm, vec=(1.0, 1.0, 1.3), verts=bm.verts)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, z + r * 1.3))
    a.add(LEEM, bm)
    a.add(LEEM, box(x - r * 0.35, x + r * 0.35, y - r * 0.35, y + r * 0.35, z + r * 2.4, z + r * 2.75))


def mound(cx, cy, rx, ry, h, z0=0.0, seed=1):
    """Hooihoop (2026-12-03, verfijnen "hooi blokkerig"): afgeplatte halve bol met een hobbelige rand en top."""
    import math
    import random

    import bmesh
    rnd = random.Random(seed)
    bm = bmesh.new()
    rings, seg = 5, 14
    jit = [1.0 + rnd.uniform(-0.12, 0.12) for _ in range(seg)]
    verts = []
    for i in range(rings):
        t = i / rings                                                                   # 0 = rand, 1 = top
        r = math.cos(t * math.pi / 2) ** 0.7
        z = z0 + h * math.sin(t * math.pi / 2) * (1.0 + rnd.uniform(-0.05, 0.05))
        ring = []
        for k in range(seg):
            ang = 2 * math.pi * k / seg
            j = jit[k] * (1.0 + rnd.uniform(-0.06, 0.06))
            ring.append(bm.verts.new((cx + rx * r * j * math.cos(ang), cy + ry * r * j * math.sin(ang), z)))
        verts.append(ring)
    top = bm.verts.new((cx + rnd.uniform(-0.05, 0.05) * rx, cy + rnd.uniform(-0.05, 0.05) * ry, z0 + h))
    for i in range(rings - 1):
        for k in range(seg):
            bm.faces.new((verts[i][k], verts[i][(k + 1) % seg], verts[i + 1][(k + 1) % seg], verts[i + 1][k]))
    for k in range(seg):
        bm.faces.new((verts[-1][k], verts[-1][(k + 1) % seg], top))
    bm.faces.new(list(reversed(verts[0])))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def stal(a, x0, x1, y0, y1):
    """Benedenverdieping: voerbak langs de achtermuur, hooi in de hoek, zakken (2026-12-03, verfijnen: binnen leeg)."""
    a.add(HOUT, box(x0 + 0.6, x0 + 2.4, y1 - 0.95, y1 - 0.55, 0.0, 0.55))           # voerbak
    a.add(LEEM, box(x0 + 0.7, x0 + 2.3, y1 - 0.9, y1 - 0.6, 0.45, 0.5))
    a.add(STRO, mound(x1 - 1.0, y1 - 1.0, 0.55, 0.5, 0.75, seed=3))                # hooihoop in de hoek
    a.add(STRO, mound(x1 - 1.35, y1 - 1.55, 0.35, 0.25, 0.3, seed=7))              # wat losgetrokken hooi ervoor
    a.add(STRO, mound(x0 + 1.5, y1 - 0.75, 0.75, 0.13, 0.12, z0=0.48, seed=11))     # hooi in de voerbak
    for k, (x, y) in enumerate(((x1 - 0.9, y0 + 0.9), (x1 - 1.4, y0 + 0.85))):
        jar(a, x, y, 0.0, 0.2 - 0.03 * k)
    a.ucx(box(x0 + 0.6, x0 + 2.4, y1 - 0.95, y1 - 0.55, 0.0, 0.55))
    a.ucx(box(x1 - 1.6, x1 - 0.6, y1 - 1.6, y1 - 0.6, 0.0, 0.7))


def woonkamer(a, x0, x1, y0, y1, z):
    """Wonen: slaapmat met opgerolde dekens, kist, kruiken (2026-12-03)."""
    a.add(KLEED, box(x0 + 0.3, x0 + 2.2, y1 - 1.3, y1 - 0.5, z, z + 0.06))          # slaapmat
    a.add(HOUT, box(x0 + 0.3, x0 + 0.8, y1 - 1.25, y1 - 0.55, z + 0.06, z + 0.3))   # opgerolde dekens
    a.add(HOUT, box(x1 - 1.0, x1 - 0.35, y1 - 0.9, y1 - 0.5, z, z + 0.45))          # kist
    a.ucx(box(x1 - 1.0, x1 - 0.35, y1 - 0.9, y1 - 0.5, z, z + 0.45))
    jar(a, x1 - 0.55, y0 + 0.75, z, 0.16)
    jar(a, x1 - 0.95, y0 + 0.7, z, 0.13)


def huis_a():
    a = pr.Asset("SM_Dorpshuis_A")
    room(a, -3.0, 3.0, -2.5, 2.5, 0.0, 2.4, door=(-1.2, 1.2, 2.05), windows=[("-y", 1.6, 1.6)])
    roof(a, -3.0, 3.0, -2.5, 2.5, 2.4, gap=(-2.5, -1.4))
    z = 2.65                                                                          # bovenkant dak = terras
    room(a, -3.0, 1.0, -0.2, 2.5, z, z + 2.3, door=(-0.4, 0.9, 2.05), windows=[("-y", 0.5, z + 1.5), ("-x", 1.2, z + 1.5)])
    stal(a, -2.5, 2.5, -2.0, 2.0)
    woonkamer(a, -2.5, 0.5, 0.3, 2.0, z)
    roof(a, -3.0, 1.0, -0.2, 2.5, z + 2.3, parapet=0.25)
    # buitentrap aan de +X-kant: van voor (y -2,5) omhoog naar het terras (opening in de rand bij y -2,5..-1,4)
    n = 10
    rise, run = z / n, 0.42                # 32 graden (was 0,3 = 41 graden: speler klom in klimhouding)
    for i in range(n):
        ya = 1.6 - i * run - run          # laag achteraan (y 0,4), hoog voor; bovenste treden naast de opening in de rand
        top = (i + 1) * rise
        a.add(LEEM, box(3.0, 3.9, ya, ya + run, 0.0, top))
    # botsing: één schuine helling (41 graden, onder de loopgrens van 44,8) i.p.v. losse treden; met treden als
    # botsing klom de speler ze op als randjes (klimhouding, test 2026-12-02)
    a.ucx(wedge(3.0, 3.9, 1.6, 1.6 - n * run, z))
    a.ucx(box(3.0, 3.9, 1.6 - n * run, 1.6 - n * run + run, 0.0, z))       # bovenste trede vlak (stap naar het terras)
    a.done()


def huis_b():
    a = pr.Asset("SM_Dorpshuis_B")
    room(a, -2.5, 2.5, -2.25, 2.25, 0.0, 2.4, door=(-0.9, 1.0, 2.05), windows=[("-y", 1.2, 1.5), ("+x", 0.0, 1.5)])
    woonkamer(a, -2.0, 2.0, -1.75, 1.75, 0.04)                                      # arm: wonen en voorraad in één kamer
    roof(a, -2.5, 2.5, -2.25, 2.25, 2.4)
    a.done()


def trap_steeg():
    """Trap in een steegje naar het volgende terras (dorp v2): 1,4 m breed, klimt naar Blender +Y (helling op), van
    y -4 (z 0) tot y 0 (z 2,65). Oorsprong boven aan de voet van de keermuur."""
    a = pr.Asset("SM_Trap_Steeg")
    n, h, run = 10, 2.65, 0.4
    for i in range(n):
        y0 = -4.0 + i * run
        a.add(STEEN, box(-0.7, 0.7, y0, y0 + run, 0.0, (i + 1) * h / n))
    a.add(STEEN, box(-0.85, -0.7, -4.0, 0.0, 0.0, h + 0.15))                       # lage zijmuurtjes
    a.add(STEEN, box(0.7, 0.85, -4.0, 0.0, 0.0, h + 0.15))
    a.ucx(wedge(-0.7, 0.7, -4.0, 0.0, h))
    a.ucx(box(-0.85, -0.7, -4.0, 0.0, 0.0, h + 0.15))
    a.ucx(box(0.7, 0.85, -4.0, 0.0, 0.0, h + 0.15))
    a.done()


def keermuur():
    """Keermuur van 4 m langs een terrasrand (dorp v2): x -2..2, y -0,8..0,2 (dikke muur, dekt de schuine rand in de
    hoogtekaart), z 0..2,65 + kleine kap. Voorkant (Blender -Y) naar het lagere terras."""
    a = pr.Asset("SM_Keermuur_4m")
    a.add(STEEN, box(-2.0, 2.0, -0.8, 0.2, 0.0, 2.65))
    a.add(STEEN, box(-2.0, 2.0, -0.85, 0.25, 2.65, 2.72))
    a.ucx(box(-2.0, 2.0, -0.8, 0.2, 0.0, 2.72))
    a.done()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else OUT
    pr.reset_scene()
    for name, rgb in COLORS.items():
        pr.hc.MATS[name] = pr.material(name, rgb)
    huis_a()
    huis_b()
    trap_steeg()
    keermuur()
    bpy.context.view_layer.update()
    for c in ("SM_Dorpshuis_A", "SM_Dorpshuis_B", "SM_Trap_Steeg", "SM_Keermuur_4m"):
        objs = [o for o in bpy.data.collections[c].objects if o.type == "MESH" and not o.name.startswith("UCX_")]
        pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
        lo = [min(p[i] for p in pts) for i in range(3)]
        hi = [max(p[i] for p in pts) for i in range(3)]
        tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
        print(f"[EW] dorpshuis: {c} {hi[0]-lo[0]:.2f} x {hi[1]-lo[1]:.2f} x {hi[2]-lo[2]:.2f} m, {tris} driehoeken")
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print(f"[EW] dorpshuis: opgeslagen {out}")


if __name__ == "__main__":
    main()
