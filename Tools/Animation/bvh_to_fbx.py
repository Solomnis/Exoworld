"""Blender: Kimodo-BVH (SOMA-skelet, somaskel77, cm, standaard-T-pose) -> FBX met skelet, een eenvoudig blokjeslichaam
en de animatie, voor setup_kimodo_retarget.py in Unreal.

Unreal maakt een skelet alleen uit een skeletmesh; daarom krijgt elk bot (behalve vingers, ogen en kaak) een blokje dat
voor 100 % aan dat bot hangt. Dat lichaam wordt nooit in het spel getoond: het dient alleen als bron voor de retargeter.

Gebruik:
  blender -b --factory-startup -P Tools/Animation/bvh_to_fbx.py -- <in.bvh of map> [<uit-map>]
Zonder uit-map komt de FBX naast de BVH. Een map: alle .bvh daarin (ook submappen).
"""
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SRC = Path(argv[0])
DST = Path(argv[1]) if len(argv) > 1 else None
SKIP = ("Eye", "Jaw", "HeadEnd", "Thumb", "Index", "Middle", "Ring", "Pinky")


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def proxy_mesh(arm):
    """Blokje per bot (dikte naar botlengte), met een vertexgroep per bot; één mesh, armature-modifier."""
    me = bpy.data.meshes.new("SOMA_Proxy")
    obj = bpy.data.objects.new("SOMA_Proxy", me)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    groups = {}
    for b in arm.data.bones:
        if any(s in b.name for s in SKIP) or b.name == "Root":
            continue
        head, tail = arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local
        length = (tail - head).length
        if length < 0.01:
            continue
        r = max(min(length * 0.18, 6.0), 1.5)          # scène in cm
        axis = (tail - head).normalized()
        side = axis.orthogonal().normalized() * r
        up = axis.cross(side).normalized() * r
        start = len(bm.verts)
        for t in (head, tail):
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                bm.verts.new(t + side * sx + up * sy)
        bm.verts.ensure_lookup_table()
        v = bm.verts
        idx = [start + i for i in range(8)]
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            bm.faces.new([v[idx[i]] for i in f])
        groups[b.name] = idx
    bm.to_mesh(me)
    bm.free()
    for name, idx in groups.items():
        vg = obj.vertex_groups.new(name=name)
        vg.add(idx, 1.0, "REPLACE")
    obj.parent = arm
    mod = obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    return obj


def convert(bvh, out):
    clear()
    # Scène in centimeters (1 Blender-eenheid = 1 cm), BVH op ware grootte, export zonder schaal: anders kreeg elk bot
    # in Unreal schaal 100 (meters -> cm) en sloeg de retargeter op hol (heup op -78 m, test 2026-11-23).
    us = bpy.context.scene.unit_settings
    us.system, us.scale_length, us.length_unit = "METRIC", 0.01, "CENTIMETERS"
    bpy.ops.import_anim.bvh(filepath=str(bvh), global_scale=1.0, axis_forward="-Z", axis_up="Y",
                            rotate_mode="NATIVE", update_scene_fps=True, update_scene_duration=True)
    arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    arm.name = "SOMA"
    arm.data.name = "SOMA"
    act = arm.animation_data.action if arm.animation_data else None
    if act:   # scène = precies de animatie (de lege scène staat op 1-250)
        bpy.context.scene.frame_start, bpy.context.scene.frame_end = (int(round(v)) for v in act.frame_range)
    # T-pose-beeld vóór de animatie (2026-11-26): Unreal neemt het eerste beeld als referentiehouding; lag of bukte de
    # NPC daar al, dan zag de retarget geen verschil en stond alles rechtop (slaaplus). setup_kimodo_retarget.py haalt
    # dit beeld na de retarget weer weg (markeerbestand <naam>.tpose naast de FBX).
    if act:
        sc = bpy.context.scene
        if sc.frame_start < 1:
            for fc in act.fcurves:
                for kp in fc.keyframe_points:
                    kp.co.x += 1
                    kp.handle_left.x += 1
                    kp.handle_right.x += 1
            sc.frame_end += 1
            sc.frame_start += 1
        t0 = sc.frame_start - 1
        for pb in arm.pose.bones:
            pb.location = (0.0, 0.0, 0.0)
            pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
            pb.rotation_euler = (0.0, 0.0, 0.0)
            pb.scale = (1.0, 1.0, 1.0)
            pb.keyframe_insert("location", frame=t0)
            pb.keyframe_insert("rotation_quaternion" if pb.rotation_mode == "QUATERNION" else "rotation_euler", frame=t0)
        sc.frame_start = t0
    bpy.context.scene.frame_set(bpy.context.scene.frame_start)
    mesh = proxy_mesh(arm)
    if arm.animation_data and arm.animation_data.action:
        arm.animation_data.action.name = bvh.stem
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    mesh.select_set(True)
    bpy.context.view_layer.objects.active = arm
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=str(out), use_selection=True, object_types={"ARMATURE", "MESH"},
                             apply_scale_options="FBX_SCALE_UNITS", add_leaf_bones=False, primary_bone_axis="Y",
                             # mesh in de rusthouding (T-pose), niet vervormd naar beeld 0: Unreal nam beeld 0 als
                             # referentiehouding, zodat liggen/bukken op beeld 0 na de retarget rechtop stond (2026-11-26)
                             use_mesh_modifiers=False,
                             secondary_bone_axis="X", bake_anim=True, bake_anim_use_all_actions=False,
                             bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True,
                             bake_anim_simplify_factor=0.0, axis_forward="-Z", axis_up="Y")
    out.with_suffix(".tpose").write_text("eerste beeld = T-pose (bvh_to_fbx.py), na de retarget weghalen")
    f = bpy.context.scene
    print(f"[EW] bvh_to_fbx: {bvh.name} -> {out} ({f.frame_end - f.frame_start + 1} beelden, {f.render.fps} fps, "
          f"{len(arm.data.bones)} botten)")


if __name__ == "__main__":       # preview_motion.py leest dit bestand als bibliotheek
    files = sorted(SRC.rglob("*.bvh")) if SRC.is_dir() else [SRC]
    for bvh in files:
        convert(bvh, (DST / f"{bvh.stem}.fbx") if DST else bvh.with_suffix(".fbx"))
