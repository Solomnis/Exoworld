"""Lookdev-renders van de watermolen (vaste camera's en licht, voor voor/na-vergelijking bij v3).

Gebruik:  blender -b Art/Blender/Era1500/Architecture/Hattem_Watermolen.blend --factory-startup -P Tools/Blender/lookdev_mill.py
              -- --tag v1 [--out Saved/Lookdev/Molen] [--samples 48] [--views overzicht,rad,goot,erf,oost]
Uitvoer:  <out>/<tag>_molen_<camera>.png  (vergelijken: python Tools/Scripts/lookdev_compare.py <out> v1 v3)
Lokaal (zie hattem_watermill.py): X = oost (goot komt van -X), Y = noord (rad aan +Y), Z = omhoog, draaipunt = midden.
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lookdev_bridges import texture_materials, setup_world, plane  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ASSET = "SM_Watermolen_Molecaten"
# (naam, positie, doel, lens): overzicht van noordoost, rad van dichtbij, goot, erf (zuid, deur), oostgevel met hijsbalk
CAMERAS = [
    ("overzicht", (21.0, 23.0, 6.5), (-2.0, 2.0, 3.0), 28),
    ("rad", (7.5, 12.5, 1.7), (1.0, 4.6, 2.4), 26),
    ("goot", (-13.0, 13.0, 3.2), (-5.0, 4.6, 4.6), 26),
    ("erf", (-4.0, -14.0, 1.7), (-0.5, -3.25, 2.6), 26),
    ("oost", (16.0, -7.0, 3.5), (4.5, 0.0, 4.2), 28),
]


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

    def get(k, d):
        return a[a.index(k) + 1] if k in a else d
    views = get("--views", "")
    return (get("--tag", "test"), Path(get("--out", str(ROOT / "Saved/Lookdev/Molen"))), int(get("--samples", "48")),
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
    inst = bpy.data.objects.new("inst_molen", None)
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
        scene.render.filepath = str(out / f"{tag}_molen_{cname}.png")
        bpy.ops.render.render(write_still=True)
        print(f"[EW] render -> {scene.render.filepath}")


if __name__ == "__main__":
    main()
