"""Genereert Art/Blender/Shared/Debug/ScaleRefs.blend: schaalreferenties voor testkaarten.

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/scale_refs.py

Maten (1535):
  * SM_ScaleRef_Cube100     kubus van 1 m
  * SM_ScaleRef_Door1500    muurdeel 2,40 x 2,60 m, anderhalfsteens (33 cm), deuropening 0,85 x 1,85 m
  * SM_ScaleRef_Person170   staand persoon van 1,70 m (gemiddelde man rond 1535: ca. 1,67-1,70 m)
UV's zijn wereld-geprojecteerd: 1 UV-eenheid = 1 m, zodat een rastermateriaal de maat toont.
"""

from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art" / "Blender" / "Shared" / "Debug" / "ScaleRefs.blend"


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    s.unit_settings.scale_length = 1.0
    s.unit_settings.length_unit = "CENTIMETERS"


def material(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1.0)
    return m


def box_uv(bm, scale=1.0):
    """Kubusprojectie in wereldmaat, per vlak langs de dominante normaalas."""
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        u_i, v_i = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[ax]
        for loop in f.loops:
            co = loop.vert.co
            loop[uv].uv = (co[u_i] * scale, co[v_i] * scale)


def mesh_object(name, coll, build, mat=None):
    bm = bmesh.new()
    build(bm)
    bm.normal_update()
    box_uv(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if mat:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def box(size, center):
    def build(bm):
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.transform(bm, verts=bm.verts,
                            matrix=Matrix.Translation(center) @ Matrix.Diagonal((*size, 1.0)))
    return build


def asset(name, offset):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    c.instance_offset = offset
    return c


def collision_box(asset_coll, idx, size, center):
    ob = mesh_object(f"UCX_{asset_coll.name}_{idx:02d}", asset_coll, box(size, center))
    ob.display_type = "WIRE"
    ob.hide_render = True
    return ob


def build():
    reset_scene()
    m_neutral = material("M_Debug_Neutral", (0.5, 0.5, 0.5))
    m_brick = material("M_Debug_Brick", (0.45, 0.2, 0.15))
    m_wood = material("M_Debug_Wood", (0.35, 0.24, 0.14))

    # Kubus van 1 m, draaipunt onderaan in het midden.
    o = Vector((0, 0, 0))
    c = asset("SM_ScaleRef_Cube100", o)
    mesh_object("Cube", c, box((1, 1, 1), o + Vector((0, 0, 0.5))), m_neutral)
    collision_box(c, 0, (1, 1, 1), o + Vector((0, 0, 0.5)))

    # Muur met deuropening: twee penanten en een houten latei.
    o = Vector((3, 0, 0))
    c = asset("SM_ScaleRef_Door1500", o)
    wall_w, wall_h, thick = 2.40, 2.60, 0.33
    door_w, door_h = 0.85, 1.85
    pier_w = (wall_w - door_w) / 2
    for side, nm in ((-1, "PierL"), (1, "PierR")):
        x = side * (door_w + pier_w) / 2
        ctr = o + Vector((x, 0, wall_h / 2))
        mesh_object(nm, c, box((pier_w, thick, wall_h), ctr), m_brick)
        collision_box(c, 0 if side < 0 else 1, (pier_w, thick, wall_h), ctr)
    ctr = o + Vector((0, 0, door_h + (wall_h - door_h) / 2))
    mesh_object("Lintel", c, box((door_w, thick, wall_h - door_h), ctr), m_wood)
    collision_box(c, 2, (door_w, thick, wall_h - door_h), ctr)

    # Persoon van 1,70 m: romp + hoofd, met socket op ooghoogte.
    o = Vector((6, 0, 0))
    c = asset("SM_ScaleRef_Person170", o)
    body_h, head_r = 1.46, 0.12

    def body(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=24, radius1=0.17, radius2=0.20, depth=body_h)
        bmesh.ops.translate(bm, verts=bm.verts, vec=o + Vector((0, 0, body_h / 2)))

    def head(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=head_r)
        bmesh.ops.translate(bm, verts=bm.verts, vec=o + Vector((0, 0, 1.70 - head_r)))

    mesh_object("Body", c, body, m_neutral)
    mesh_object("Head", c, head, m_neutral)
    collision_box(c, 0, (0.44, 0.44, 1.70), o + Vector((0, 0, 0.85)))
    eye = bpy.data.objects.new("SOCKET_EyeLevel", None)
    eye.location = o + Vector((0, 0.1, 1.58))
    eye.empty_display_size = 0.05
    c.objects.link(eye)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    print(f"Opgeslagen: {OUT}")


if __name__ == "__main__":
    build()
