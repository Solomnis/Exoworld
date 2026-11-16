"""Lookdev-renders van bruggen en beschoeiing (vaste camera's en licht, voor voor/na-vergelijking bij v3).

Gebruik:  blender -b Art/Blender/Era1500/Architecture/Hattem_Bruggen.blend --factory-startup -P Tools/Blender/lookdev_bridges.py
              -- --tag v2 [--out Saved/Lookdev] [--assets SM_Brug_Dorppoort,SM_Beschoeiing_4m] [--samples 48]
Uitvoer:  <out>/bruggen_<tag>_<asset>_<camera>.png  (vergelijken: python Tools/Scripts/lookdev_compare.py <out> v2 v3)
Materialen: de effen kleuren uit de generator plus een eenvoudige nerf/ruis, zodat vorm en plankenpatroon leesbaar zijn.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "Art/Terrain/Hattem_1535/bridges.json"
DEFAULT = ["SM_Brug_Dorppoort", "SM_Brug_Dijkpoort", "SM_Sluis_Dijkpoort", "SM_Beschoeiing_4m"]


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

    def get(k, d):
        return a[a.index(k) + 1] if k in a else d
    return (get("--tag", "test"), Path(get("--out", str(ROOT / "Saved/Lookdev"))),
            get("--assets", ",".join(DEFAULT)).split(","), int(get("--samples", "48")))


def texture_materials():
    """Voegt aan elk effen materiaal een lichte ruis toe (hout: langgerekt = nerf), alleen voor de render."""
    for m in list(bpy.data.materials):
        base = tuple(m.diffuse_color)                    # generatoren zetten alleen diffuse_color (scale_refs.material)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None:
            continue
        wood = "Eiken" in m.name
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0, 1.0, 14.0) if wood else (4.0, 4.0, 4.0)
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 6.0 if wood else 12.0
        nz.inputs["Detail"].default_value = 8.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = tuple(c * 0.72 for c in base[:3]) + (1,)
        ramp.color_ramp.elements[1].color = tuple(min(1.0, c * 1.18) for c in base[:3]) + (1,)
        nt.links.new(tc.outputs["UV" if wood else "Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.85


def setup_world(scene, samples):
    sun = bpy.data.lights.new("Zon", "SUN")
    sun.energy = 4.0
    sun.angle = math.radians(1.5)
    so = bpy.data.objects.new("Zon", sun)
    so.rotation_euler = (math.radians(52), 0, math.radians(-38))
    scene.collection.objects.link(so)
    world = bpy.data.worlds.new("Lucht")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.55, 0.65, 0.85, 1)
    bg.inputs["Strength"].default_value = 0.9
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.device = "CPU"
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    vts = [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items]
    scene.view_settings.view_transform = "AgX" if "AgX" in vts else "Filmic"


def plane(name, z, size, rgb, rough):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    ob = bpy.context.active_object
    ob.name = name
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgb + (1,)
    b.inputs["Roughness"].default_value = rough
    ob.data.materials.append(m)
    return ob


def cameras(asset, info):
    """(naam, positie, doel, lens) per asset; lokaal X = over het water, Y = dwars, Z = omhoog (zie hattem_bridges.py)."""
    if asset.startswith("SM_Beschoeiing"):
        return [("water", (1.2, 4.2, 0.5), (0.0, 0.0, 0.0), 30), ("schuin", (-3.2, 3.0, 1.6), (0.3, 0.0, 0.2), 28)]
    L = info.get("length", 20.0)
    if info.get("kind") == "sluis":
        return [("dek", (-L / 2 + 2.5, -5.5, 2.6), (2.0, 0.0, 0.4), 22), ("gevel", (2.0, -16.0, -0.4), (0.0, 0.0, -1.0), 28)]
    return [("dek", (-L / 2 - 1.5, -0.6, 1.75), (0.0, 0.2, 0.2), 24),
            ("zij", (L * 0.15, -9.0 - L * 0.35, 0.2), (0.0, 0.0, -0.4), 28),
            ("onder", (L * 0.1, -4.0, info.get("level", -0.75) + 0.4), (L * 0.05, 0.0, -0.3), 20)]


def main():
    tag, out, assets, samples = args()
    out.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    info = {b["asset"]: b for b in json.loads(DATA.read_text(encoding="utf-8"))["bridges"]}
    for lc in bpy.context.view_layer.layer_collection.children:
        lc.exclude = True
    texture_materials()
    setup_world(scene, samples)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    for asset in assets:
        if asset not in bpy.data.collections:
            print(f"[EW] ontbreekt: {asset}")
            continue
        inf = info.get(asset, {})
        level = inf.get("level", inf.get("level_down", 0.0)) if not asset.startswith("SM_Beschoeiing") else 0.0
        inst = bpy.data.objects.new(f"inst_{asset}", None)
        inst.instance_type = "COLLECTION"
        inst.instance_collection = bpy.data.collections[asset]
        scene.collection.objects.link(inst)
        water = plane("Water", level, 120, (0.05, 0.07, 0.06), 0.08)
        bed = plane("Bodem", level - 1.6, 120, (0.16, 0.13, 0.09), 0.9)
        for cname, loc, target, lens in cameras(asset, inf):
            cam.location = loc
            cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
            cam.data.lens = lens
            scene.render.filepath = str(out / f"bruggen_{tag}_{asset}_{cname}.png")
            bpy.ops.render.render(write_still=True)
            print(f"[EW] render -> {scene.render.filepath}")
        for ob in (inst, water, bed):
            bpy.data.objects.remove(ob, do_unlink=True)


if __name__ == "__main__":
    main()
