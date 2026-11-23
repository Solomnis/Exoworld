"""Blender: voorbeeldstrip van een Kimodo-beweging (BVH) om varianten te vergelijken zonder het spel te starten.

Rendert N beelden verdeeld over de beweging, van opzij (rechterkant) en van voren, met het blokjeslichaam uit
bvh_to_fbx.py en een balk op 0,95 m (hoogte van de zaagbok) als maatstaf. Uitvoer: <bvh>_strip.png (2 rijen x N).

Gebruik:  blender -b --factory-startup -P Tools/Animation/preview_motion.py -- <bestand.bvh of map> [N=8]
"""
import math
import runpy
import sys
from pathlib import Path

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SRC = Path(argv[0])
N = int(argv[1]) if len(argv) > 1 else 8
LIB = runpy.run_path(str(Path(__file__).with_name("bvh_to_fbx.py")), run_name="lib")   # convert() niet aanroepen


def setup_scene(bvh):
    LIB["clear"]()
    us = bpy.context.scene.unit_settings
    us.system, us.scale_length, us.length_unit = "METRIC", 0.01, "CENTIMETERS"
    bpy.ops.import_anim.bvh(filepath=str(bvh), global_scale=1.0, axis_forward="-Z", axis_up="Y", rotate_mode="NATIVE",
                            update_scene_fps=True, update_scene_duration=True)
    arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    act = arm.animation_data.action
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = (int(round(v)) for v in act.frame_range)
    sc.frame_set(sc.frame_start)
    mesh = LIB["proxy_mesh"](arm)
    mat = bpy.data.materials.new("lijf")
    mat.diffuse_color = (0.85, 0.55, 0.3, 1)
    mesh.data.materials.append(mat)
    bpy.ops.mesh.primitive_cube_add(size=1)
    beam = bpy.context.active_object
    beam.scale = (320, 20, 10)
    beam.location = (0, -55, 90)                         # zaagbok: balk langs X, 55 cm voor de voeten (-Y = voren)
    bm = bpy.data.materials.new("balk")
    bm.diffuse_color = (0.35, 0.3, 0.25, 1)
    beam.data.materials.append(bm)
    bpy.ops.mesh.primitive_plane_add(size=600)
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "MATERIAL"
    sc.render.resolution_x, sc.render.resolution_y = 360, 480
    sc.world = bpy.data.worlds.new("w")
    sc.world.color = (0.9, 0.9, 0.92)
    return arm


def camera(name, loc, target):
    cam = bpy.data.cameras.new(name)
    cam.lens = 50
    ob = bpy.data.objects.new(name, cam)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


def render_strip(bvh):
    arm = setup_scene(bvh)
    sc = bpy.context.scene
    hips = arm.pose.bones["Hips"]
    side = camera("opzij", (420, -40, 120), (0, -30, 100))
    front = camera("voren", (0, -480, 140), (0, 0, 100))
    frames = [sc.frame_start + round(i * (sc.frame_end - sc.frame_start) / max(N - 1, 1)) for i in range(N)]
    tiles = []
    for row, cam in enumerate((side, front)):
        sc.camera = cam
        for i, f in enumerate(frames):
            sc.frame_set(f)
            out = bvh.parent / f"_tile_{bvh.stem}_{row}_{i}.png"
            sc.render.filepath = str(out)
            bpy.ops.render.render(write_still=True)
            tiles.append((row, i, out))
    # samenvoegen tot één beeld (Blender-afbeeldingen, geen externe bibliotheek)
    W, H = sc.render.resolution_x, sc.render.resolution_y
    strip = bpy.data.images.new("strip", W * N, H * 2)
    px = [0.0] * (W * N * H * 2 * 4)
    for row, i, path in tiles:
        img = bpy.data.images.load(str(path))
        src = list(img.pixels)
        for y in range(H):
            dst_y = (1 - row) * H + y                      # rij 0 (opzij) bovenaan
            s0 = y * W * 4
            d0 = (dst_y * W * N + i * W) * 4
            px[d0:d0 + W * 4] = src[s0:s0 + W * 4]
        bpy.data.images.remove(img)
        path.unlink()
    strip.pixels = px
    out = bvh.with_name(f"{bvh.stem}_strip.png")
    strip.filepath_raw = str(out)
    strip.file_format = "PNG"
    strip.save()
    print(f"[EW] preview: {out} (beelden {frames})")


files = sorted(SRC.rglob("*.bvh")) if SRC.is_dir() else [SRC]
for b in files:
    render_strip(b.resolve())
