"""Lookdev-renders van de kerk (vaste camera's en licht, voor voor/na-vergelijking bij v3).

Gebruik:  blender -b Art/Blender/Era1500/Architecture/Hattem_Kerk.blend --factory-startup -P Tools/Blender/lookdev_church.py
              -- --tag v1 [--out Saved/Lookdev/Kerk] [--samples 48] [--views zw,noord,toren,koor,portaal]
Uitvoer:  <out>/<tag>_kerk_<camera>.png  (vergelijken: python Tools/Scripts/lookdev_compare.py <out> v1 v3)
Lokaal (zie hattem_church.py): X = oost langs de kerkas, Y = noord, Z = omhoog, draaipunt = midden van de BAG-rechthoek.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lookdev_bridges import texture_materials, setup_world, plane  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ASSET = "SM_Kerk_Hattem"
# (naam, positie, doel, lens): overzicht van zuidwest, noordkant, toren van dichtbij, koor, zuidportaal op ooghoogte
CAMERAS = [
    ("zw", (-62.0, -48.0, 14.0), (-6.0, 0.0, 10.0), 30),
    ("noord", (2.0, 52.0, 6.0), (0.0, 2.0, 10.0), 26),
    ("toren", (-58.0, -16.0, 1.7), (-25.3, 1.75, 14.0), 26),
    ("koor", (40.0, -22.0, 2.5), (20.0, -1.0, 8.5), 26),
    ("portaal", (-6.5, -16.5, 1.7), (-6.5, -8.0, 3.2), 24),
]


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

    def get(k, d):
        return a[a.index(k) + 1] if k in a else d
    views = get("--views", "")
    return (get("--tag", "test"), Path(get("--out", str(ROOT / "Saved/Lookdev/Kerk"))), int(get("--samples", "48")),
            views.split(",") if views else None)


def main():
    tag, out, samples, views = args()
    out.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    for lc in bpy.context.view_layer.layer_collection.children:
        lc.exclude = True
    texture_materials()
    setup_world(scene, samples)
    scene.render.resolution_x, scene.render.resolution_y = 1600, 900
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    plane("Grond", 0.0, 400, (0.20, 0.17, 0.13), 0.95)
    inst = bpy.data.objects.new("inst_kerk", None)
    inst.instance_type = "COLLECTION"
    inst.instance_collection = bpy.data.collections[ASSET]
    scene.collection.objects.link(inst)
    for cname, loc, target, lens in CAMERAS:
        if views and cname not in views:
            continue
        cam.location = loc
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        cam.data.clip_end = 1000
        scene.render.filepath = str(out / f"{tag}_kerk_{cname}.png")
        bpy.ops.render.render(write_still=True)
        print(f"[EW] render -> {scene.render.filepath}")


if __name__ == "__main__":
    main()
