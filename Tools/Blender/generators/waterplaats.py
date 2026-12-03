"""Waterplaats in karavaanland (roadmap 2.5, 2026-12-02). Eigen ontwerp ❓ volgens HUIZEN_RANGEN_KLEDING.md §2.1/2.5
(half verdiept reservoir met lichte baksteenkap, trap, overloop; geen windtorens) en conceptbeeld
docs/design/karavaanland/concept/waterplaats_sdxl_1535.jpg (ronde gepleisterde kom met trap; alleen vorm).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/waterplaats.py [-- --out <pad.blend>]

  SM_Reservoir  rond, binnen 8 m, 2,5 m diep. Oorsprong midden op maaiveld (z 0); ingang met spitsboog aan de westkant
                (-X), trap naar het water (oost), lage koepel met een rond gat bovenin, overloop aan de oostkant.
                Het land moet hier een kuil hebben (karavaan_gebied1.PITS).
  SM_Waterhut   3,2 x 3,6 m, hut van de waterbeheerder: leem, deur west, smalle raamspleet, plat dak op ronde balken.
  SM_Goot_2m    stenen goot van 2 m langs X, met een strook water.
Materialen: MI_K_Leem, MI_K_Baksteen, MI_K_Kalksteen, MI_K_Hout, MI_K_Water (setup_karavaan_materials.py).
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import props_1535 as pr  # noqa: E402
from karavanserai import cut, arch_cutter  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Waterplaats_1535.blend"
LEEM, BAK, STEEN, HOUT, WATER = "MI_K_Leem", "MI_K_Baksteen", "MI_K_Kalksteen", "MI_K_Hout", "MI_K_Water"
COLORS = {LEEM: (0.62, 0.52, 0.40), BAK: (0.55, 0.32, 0.22), STEEN: (0.66, 0.6, 0.5), HOUT: (0.30, 0.23, 0.16),
          WATER: (0.25, 0.32, 0.28)}
R_IN, R_OUT = 4.0, 4.6
BOTTOM, WATER_Z, RIM = -2.5, -1.7, 2.0


def box(x0, x1, y0, y1, z0, z1):
    return pr.bm_box(x0, x1, y0, y1, z0, z1)


def cyl_z(cx, cy, r, z0, z1, seg=32):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=z1 - z0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(cx, cy, (z0 + z1) / 2))
    return bm


def dome(r, cz, flat, seg=32):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=16, radius=r)
    bmesh.ops.scale(bm, vec=(1, 1, flat), verts=bm.verts)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, cz))
    return bm


def reservoir():
    a = pr.Asset("SM_Reservoir")
    ring = cut(cyl_z(0, 0, R_OUT, BOTTOM, RIM), cyl_z(0, 0, R_IN, BOTTOM - 0.1, RIM + 0.1))
    ring = cut(ring, arch_cutter(1.3, 0.0, 1.3, -R_OUT - 0.5, -R_IN + 0.3, 0.0))          # ingang west
    ring = cut(ring, box(R_IN - 0.1, R_OUT + 0.1, -0.12, 0.12, 0.05, 0.3))                  # overloopgat oost
    a.add(LEEM, ring)
    kap = cut(dome(R_OUT, RIM, 0.45), dome(R_OUT - 0.3, RIM, 0.40))
    kap = cut(kap, box(-6, 6, -6, 6, -5, RIM))
    kap = cut(kap, cyl_z(0, 0, 0.55, RIM, RIM + 3))                                        # licht en lucht bovenin
    a.add(BAK, kap)
    a.add(STEEN, cyl_z(0, 0, R_IN, BOTTOM, BOTTOM + 0.1))                                  # bodem
    a.add(WATER, cyl_z(0, 0, R_IN - 0.02, WATER_Z - 0.02, WATER_Z, 32))                    # water (plat vlak)
    # trap: van de ingang (x -4, z 0) oostwaarts omlaag tot onder water; treden 0,25 hoog en 0,3 diep, 1,2 breed
    n = 9
    for i in range(n):
        x0 = -R_IN - 0.1 + i * 0.3
        top = -0.25 * i
        a.add(STEEN, box(x0, x0 + 0.3, -0.6, 0.6, BOTTOM, top))
    a.add(STEEN, box(-R_IN - 0.6, -R_IN, -0.65, 0.65, -0.05, 0.0))                       # drempel in de muur
    # stenen kraag rond de voet (2026-12-03, verfijnen): dekt de rand van de kuil in de hoogtekaart (1 m raster)
    kraag = cut(cyl_z(0, 0, R_OUT + 0.9, -0.35, 0.12), cyl_z(0, 0, R_OUT - 0.05, -0.5, 0.3))
    kraag = cut(kraag, box(-R_OUT - 1.0, -R_OUT + 0.6, -0.7, 0.7, -0.4, 0.3))         # open bij de ingang
    a.add(STEEN, kraag)
    # overloop: stenen tuit aan de oostkant op maaiveld
    a.add(STEEN, box(R_OUT - 0.05, R_OUT + 0.6, -0.15, 0.15, 0.0, 0.1))
    # botsing: ring in 16 stukken met een gat bij de ingang, trap als helling in stappen, kap grof
    for k in range(16):
        ang = 2 * math.pi * (k + 0.5) / 16
        if math.cos(ang) < -0.95:                     # twee stukken bij de ingang: hieronder smaller
            continue
        cx, cy = (R_IN + R_OUT) / 2 * math.cos(ang), (R_IN + R_OUT) / 2 * math.sin(ang)
        seg = box(-0.3, 0.3, -0.95, 0.95, BOTTOM, RIM)
        bmesh.ops.rotate(seg, verts=seg.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, "Z"))
        bmesh.ops.translate(seg, verts=seg.verts, vec=(cx, cy, 0))
        a.ucx(seg)
    for sy in (-1, 1):                                # muur naast de deur en boven de deur
        a.ucx(box(-R_OUT, -R_IN + 0.1, min(sy * 0.65, sy * 1.75), max(sy * 0.65, sy * 1.75), BOTTOM, RIM))
    a.ucx(box(-R_OUT, -R_IN + 0.1, -0.65, 0.65, 1.75, RIM))
    for i in range(n):
        x0 = -R_IN - 0.1 + i * 0.3
        a.ucx(box(x0, x0 + 0.3, -0.6, 0.6, BOTTOM, -0.25 * i))
    a.ucx(cyl_z(0, 0, R_IN, BOTTOM, BOTTOM + 0.1, 12))
    a.ucx(box(-R_OUT, R_OUT, -R_OUT, R_OUT, RIM, RIM + R_OUT * 0.45))
    a.done()


def hut():
    a = pr.Asset("SM_Waterhut")
    x0, x1, y0, y1, h, t = -1.6, 1.6, -1.8, 1.8, 2.4, 0.4
    walls = cut(box(x0, x1, y0, y1, 0, h), box(x0 + t, x1 - t, y0 + t, y1 - t, -0.1, h + 0.1))
    walls = cut(walls, box(x0 - 0.1, x0 + t + 0.1, -0.45, 0.45, 0.0, 2.05))                 # deur west (2,05: speeltest 2026-12-03)
    walls = cut(walls, box(-0.25, 0.25, y1 - t - 0.1, y1 + 0.1, 1.4, 1.75))                 # raamspleet noord
    a.add(LEEM, walls)
    a.add(LEEM, box(x0 - 0.1, x1 + 0.1, y0 - 0.1, y1 + 0.1, h + 0.12, h + 0.32))            # dak (leem op balken)
    for k in range(6):                                                                     # ronde balken, steken uit
        y = y0 + 0.3 + k * (y1 - y0 - 0.6) / 5
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.07, radius2=0.07, depth=x1 - x0 + 0.6)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                         matrix=Matrix.Rotation(math.pi / 2, 3, "Y"))
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, y, h + 0.06))
        a.add(HOUT, bm)
    a.add(HOUT, box(x0 - 0.02, x0 + 0.06, -0.5, 0.5, 2.05, 2.15))                         # latei
    # 2026-12-03 (verfijnen, hut kaal): houten deur half open, stenen drempel, twee waterkruiken bij de deur
    a.add(HOUT, box(x0 + 0.05, x0 + 0.1, 0.42, 1.28, 0.05, 2.02))                         # deur, open naar binnen
    a.add(STEEN, box(x0 - 0.25, x0 + t, -0.5, 0.5, 0.0, 0.06))                            # drempel
    for ky in (-0.95, -1.35):
        kr = bmesh.new()
        bmesh.ops.create_uvsphere(kr, u_segments=12, v_segments=8, radius=0.2)
        bmesh.ops.scale(kr, vec=(1.0, 1.0, 1.35), verts=kr.verts)
        bmesh.ops.translate(kr, verts=kr.verts, vec=(x0 - 0.35, ky, 0.27))
        a.add(LEEM, kr)
        a.add(LEEM, cyl_z(x0 - 0.35, ky, 0.07, 0.5, 0.6, 8))                            # hals
    a.ucx(box(x0 - 0.6, x0 - 0.1, -1.6, -0.7, 0.0, 0.6))
    a.add(STEEN, box(x0 + t, x1 - t, y0 + t, y1 - t, 0.0, 0.03))
    a.ucx(box(x0, x1, y0, y0 + t, 0, h + 0.32))
    a.ucx(box(x0, x1, y1 - t, y1, 0, h + 0.32))
    a.ucx(box(x1 - t, x1, y0 + t, y1 - t, 0, h + 0.32))
    a.ucx(box(x0, x0 + t, y0 + t, -0.45, 0, h + 0.32))
    a.ucx(box(x0, x0 + t, 0.45, y1 - t, 0, h + 0.32))
    a.ucx(box(x0, x1, y0, y1, h, h + 0.32))
    a.done()


def goot():
    a = pr.Asset("SM_Goot_2m")
    g = cut(box(0, 2.0, -0.3, 0.3, -0.15, 0.15), box(-0.1, 2.1, -0.15, 0.15, -0.02, 0.3))
    a.add(STEEN, g)
    a.add(WATER, box(0, 2.0, -0.15, 0.15, -0.02, 0.06))
    a.ucx(box(0, 2.0, -0.3, 0.3, -0.15, 0.06))
    a.done()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else OUT
    pr.reset_scene()
    for name, rgb in COLORS.items():
        pr.hc.MATS[name] = pr.material(name, rgb)
    reservoir()
    hut()
    goot()
    bpy.context.view_layer.update()
    for c in ("SM_Reservoir", "SM_Waterhut", "SM_Goot_2m"):
        objs = [o for o in bpy.data.collections[c].objects if o.type == "MESH" and not o.name.startswith("UCX_")]
        pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
        lo = [min(p[i] for p in pts) for i in range(3)]
        hi = [max(p[i] for p in pts) for i in range(3)]
        tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
        print(f"[EW] waterplaats: {c} {hi[0]-lo[0]:.2f} x {hi[1]-lo[1]:.2f} x {hi[2]-lo[2]:.2f} m, "
              f"z {lo[2]:.2f}..{hi[2]:.2f}, {tris} driehoeken")
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print(f"[EW] waterplaats: opgeslagen {out}")


if __name__ == "__main__":
    main()
