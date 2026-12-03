"""Rotsgraf in de kloof (roadmap 2.10, PLAN_GEBIED1: ~6 m hoog in de wand, eenvoudige uitgehakte gevel met richel),
2026-12-03. Eigen ontwerp ❓; vorm uit conceptbeeld docs/design/karavaanland/concept/rotsgraf_sdxl_1535.jpg (eenvoudige
omlijste deuropening in de rots). Geen bekend graf nagemaakt, geen beelden of opschriften.

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/kloof.py [-- --out <pad.blend>]

  SM_Rotsgraf  rotsblok (5 m breed, 2,8 m diep in de wand, van 5 m onder tot 3,5 m boven de richel). Oorsprong midden op
               de richel aan de gevel; gevel kijkt naar Blender -Y, de rots loopt naar +Y de wand in. Uitgehakt paneel
               met omlijsting, deur (1 x 1,7 m), grafkamer (2 x 2 m, 1,9 m hoog) met stenen bank, richel van 1 m.
Materiaal: MI_K_Rots (marble_cliff_01, zoals de kloofwand; setup_karavaan_materials.py).
"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import props_1535 as pr  # noqa: E402
from karavanserai import cut  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Kloof_1535.blend"
STEEN = "MI_K_Rots"                                     # zelfde rotstextuur als de kloofwand (2026-12-03)
COLORS = {STEEN: (0.72, 0.62, 0.56)}


def box(x0, x1, y0, y1, z0, z1):
    return pr.bm_box(x0, x1, y0, y1, z0, z1)


def graf():
    a = pr.Asset("SM_Rotsgraf")
    # 2,8 m diep en tot 3,5 m boven de richel (was 3 m / 5 m): de kloofwand is daar dun, de achterkant stak uit (2026-12-03)
    rock = box(-2.5, 2.5, 0.0, 2.8, -5.0, 3.5)
    rock = cut(rock, box(-1.3, 1.3, -0.1, 0.15, 0.0, 3.0))                              # uitgehakt paneel
    rock = cut(rock, box(-0.5, 0.5, -0.2, 0.6, 0.0, 1.7))                               # deur
    rock = cut(rock, box(-1.0, 1.0, 0.55, 2.6, 0.0, 1.9))                               # grafkamer
    a.add(STEEN, rock)
    # onregelmatige rotsbrokken rond de gevel (2026-12-03, verfijnen): breken de rechthoekige rand; vast zaad
    import math
    import random
    import bmesh
    from mathutils import Matrix
    rnd = random.Random(1535)
    spots = ([(-2.6, z) for z in (-4.0, -2.0, 0.0, 2.0)] + [(2.6, z) for z in (-3.5, -1.5, 0.5, 2.5)]
             + [(x, 3.6) for x in (-1.8, 0.0, 1.8)] + [(x, -5.0) for x in (-1.5, 1.5)])
    for x, z in spots:
        w, d, h = rnd.uniform(1.2, 2.2), rnd.uniform(1.0, 2.0), rnd.uniform(1.2, 2.4)
        bm = box(-w / 2, w / 2, 0.0, d, -h / 2, h / 2)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, d / 2, 0),
                         matrix=Matrix.Rotation(math.radians(rnd.uniform(-25, 25)), 3, "X") @
                         Matrix.Rotation(math.radians(rnd.uniform(-30, 30)), 3, "Y") @
                         Matrix.Rotation(math.radians(rnd.uniform(-20, 20)), 3, "Z"))
        bmesh.ops.translate(bm, verts=bm.verts, vec=(x, rnd.uniform(0.0, 0.5), z))
        a.add(STEEN, bm)
    for x0, x1, z0, z1 in ((-0.75, -0.6, 0.0, 2.0), (0.6, 0.75, 0.0, 2.0), (-0.75, 0.75, 1.85, 2.0)):
        a.add(STEEN, box(x0, x1, 0.15, 0.25, z0, z1))                                   # omlijsting om de deur
    a.add(STEEN, box(-1.3, 1.3, 0.1, 0.2, 2.55, 2.75))                                  # lijst boven
    a.add(STEEN, box(-1.8, 1.8, -1.0, 0.0, -0.3, 0.0))                                  # richel
    a.add(STEEN, box(-0.9, 0.9, 1.95, 2.55, 0.0, 0.55))                                 # bank in de kamer
    # botsing: rots rond de kamer (open deur), richel, bank
    a.ucx(box(-2.5, -0.5, 0.15, 2.8, -5.0, 3.5))
    a.ucx(box(0.5, 2.5, 0.15, 2.8, -5.0, 3.5))
    a.ucx(box(-0.5, 0.5, 0.15, 2.8, 1.7, 3.5))
    a.ucx(box(-0.5, 0.5, 2.6, 2.8, 0.0, 1.7))
    a.ucx(box(-2.5, 2.5, 0.0, 2.8, -5.0, 0.0))
    a.ucx(box(-1.8, 1.8, -1.0, 0.0, -0.3, 0.0))
    a.ucx(box(-0.9, 0.9, 1.95, 2.55, 0.0, 0.55))
    a.done()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else OUT
    pr.reset_scene()
    for name, rgb in COLORS.items():
        pr.hc.MATS[name] = pr.material(name, rgb)
    graf()
    bpy.context.view_layer.update()
    objs = [o for o in bpy.data.collections["SM_Rotsgraf"].objects if o.type == "MESH" and not o.name.startswith("UCX_")]
    tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
    print(f"[EW] kloof: SM_Rotsgraf {tris} driehoeken")
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print(f"[EW] kloof: opgeslagen {out}")


if __name__ == "__main__":
    main()
