"""Lookdev-renders van rekwisieten (put, kuipen, kramen, manden) met vaste camera's en licht, voor voor/na-vergelijking.

Gebruik:  blender -b Art/Blender/Era1500/Props/Market_1535.blend --factory-startup -P Tools/Blender/lookdev_props.py
              -- --tag v2 [--out Saved/Lookdev/Props] [--assets SM_Markt_Waterput,SM_Prop_Kuip] [--samples 48]
          (zelfde voor Props_1535.blend; assets die niet in het bestand staan worden overgeslagen)
Uitvoer:  <out>/props_<tag>_<asset>_<camera>.png  (camera's: 'schuin' = hele asset van linksvoor, 'dicht' = detail)
Camera's volgen uit de omhullende van de collectie, dus v2 en v3 krijgen dezelfde kadrering zolang de maat gelijk blijft.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lookdev_bridges import texture_materials, setup_world, plane  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ["SM_Markt_Waterput", "SM_Prop_Kuip", "SM_Prop_Ton", "SM_Markt_Kraam_A", "SM_Markt_Kraam_C",
           "SM_Markt_Kraam_Open", "SM_Markt_Mand_Leeg", "SM_Markt_Mand_Groente", "SM_Markt_Haringvat"]


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

    def get(k, d):
        return a[a.index(k) + 1] if k in a else d
    return (get("--tag", "test"), Path(get("--out", str(ROOT / "Saved/Lookdev/Props"))),
            get("--assets", ",".join(DEFAULT)).split(","), int(get("--samples", "48")))


def bounds(coll):
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for ob in coll.all_objects:
        if ob.type != "MESH" or ob.name.startswith("UCX_"):
            continue
        for c in ob.bound_box:
            w = ob.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    return lo, hi


def cameras(lo, hi):
    c = (lo + hi) / 2
    size = max((hi - lo).length, 0.3)
    d = size * 1.55
    yaw, pitch = math.radians(-35), math.radians(22)
    loc = c + Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch))) * d
    det_t = Vector((c.x, c.y, lo.z + (hi.z - lo.z) * 0.62))
    yaw2, pitch2 = math.radians(20), math.radians(30)
    loc2 = det_t + Vector((math.sin(yaw2) * math.cos(pitch2), -math.cos(yaw2) * math.cos(pitch2), math.sin(pitch2))) * d * 0.55
    return [("schuin", loc, c, 35), ("dicht", loc2, det_t, 35)]


def main():
    tag, out, assets, samples = args()
    out.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    for lc in bpy.context.view_layer.layer_collection.children:
        lc.exclude = True
    texture_materials()
    setup_world(scene, samples)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    ground = plane("Grond", 0.0, 60, (0.20, 0.17, 0.13), 0.95)
    for asset in assets:
        coll = bpy.data.collections.get(asset)
        if coll is None:
            continue
        inst = bpy.data.objects.new(f"inst_{asset}", None)
        inst.instance_type = "COLLECTION"
        inst.instance_collection = coll
        scene.collection.objects.link(inst)
        lo, hi = bounds(coll)
        for cname, loc, target, lens in cameras(lo, hi):
            cam.location = loc
            cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
            cam.data.lens = lens
            scene.render.filepath = str(out / f"props_{tag}_{asset}_{cname}.png")
            bpy.ops.render.render(write_still=True)
            print(f"[EW] render -> {scene.render.filepath}")
        bpy.data.objects.remove(inst, do_unlink=True)
    bpy.data.objects.remove(ground, do_unlink=True)


if __name__ == "__main__":
    main()
