"""Genereert Art/Blender/Shared/Debug/BlockoutKit.blend: eenheidsvormen voor blokmodellen (greyboxing).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/blockout_kit.py

Alle vormen zijn 1 x 1 x 1 m met het draaipunt onderaan in het midden, zodat ze in Unreal met een
niet-uniforme schaal (alleen draaien om Z) elke maat krijgen:
  * SM_Blockout_Box     doos
  * SM_Blockout_Gable   zadeldak: nok langs X op hoogte 1, goten op Y = +-0,5 (topgevels aan de X-kanten)
  * SM_Blockout_Tower   cilinder (24 zijden), straal 0,5
  * SM_Blockout_Cone    kegel (torendak), straal 0,5
UV's zijn wereld-geprojecteerd (1 UV = 1 m) voor het rastermateriaal.
"""

from pathlib import Path
import math
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scale_refs import reset_scene, material, mesh_object, asset, box  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art" / "Blender" / "Shared" / "Debug" / "BlockoutKit.blend"


def gable(bm):
    v = [bm.verts.new(p) for p in ((-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0),
                                   (-0.5, 0, 1), (0.5, 0, 1))]
    for f in ((0, 3, 2, 1), (0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)):
        bm.faces.new([v[i] for i in f])


def cylinder(bm, cone=False):
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24,
                          radius1=0.5, radius2=0.0 if cone else 0.5, depth=1.0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((0, 0, 0.5)))


def kit_asset(name, x, build_fn, mat):
    o = Vector((x, 0, 0))
    c = asset(name, o)

    def placed(bm):
        build_fn(bm)
        bmesh.ops.translate(bm, verts=bm.verts, vec=o)
    mesh_object("Mesh", c, placed, mat)
    col = mesh_object(f"UCX_{name}_00", c, placed)
    col.display_type = "WIRE"
    col.hide_render = True


def build():
    reset_scene()
    m_brick = material("M_Debug_Brick", (0.45, 0.2, 0.15))
    m_wood = material("M_Debug_Wood", (0.35, 0.24, 0.14))
    m_neutral = material("M_Debug_Neutral", (0.5, 0.5, 0.5))
    kit_asset("SM_Blockout_Box", 0, box((1, 1, 1), Vector((0, 0, 0.5))), m_neutral)
    kit_asset("SM_Blockout_Gable", 3, gable, m_wood)
    kit_asset("SM_Blockout_Tower", 6, cylinder, m_brick)
    kit_asset("SM_Blockout_Cone", 9, lambda bm: cylinder(bm, cone=True), m_wood)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
    print(f"[EW] opgeslagen: {OUT}")


build()
