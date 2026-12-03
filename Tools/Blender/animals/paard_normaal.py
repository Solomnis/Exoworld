"""Normal map voor het paard (tien versies, v03, 2026-12-03): het fijne spier- en huiddetail van de multires-laag van
het bronmodel ("horse M", 2 niveaus) wordt gebakken naar het basisniveau dat paard_spel.py gebruikt.

Gebruik:  blender -b "<pad>/export horse.blend" -P Tools/Blender/animals/paard_normaal.py
Uit: Art/Textures/Era1500/Animals/Paard/T_Paard_Normaal.png (2048, raaklijnruimte, OpenGL/Blender -> Unreal keert groen om)
"""
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Textures/Era1500/Animals/Paard/T_Paard_Normaal.png"


def main():
    # Blender 5 heeft geen "bake from multires" meer: hoog (multires toegepast) -> laag (basis), selected-to-active
    body = bpy.data.objects["horse M"]
    for m in list(body.modifiers):
        if m.type in ("ARMATURE", "PARTICLE_SYSTEM"):
            body.modifiers.remove(m)
    if body.data.shape_keys:
        body.shape_key_clear()
    hoog = body.copy()
    hoog.data = body.data.copy()
    bpy.context.scene.collection.objects.link(hoog)
    bpy.context.view_layer.objects.active = hoog
    mr = [m for m in hoog.modifiers if m.type == "MULTIRES"][0]
    mr.levels = mr.total_levels
    bpy.ops.object.select_all(action="DESELECT")
    hoog.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mr.name)
    laag = body
    for m in list(laag.modifiers):
        if m.type == "MULTIRES":
            laag.modifiers.remove(m)
    img = bpy.data.images.new("T_Paard_Normaal", 2048, 2048, alpha=False, float_buffer=False)
    img.generated_color = (0.5, 0.5, 1.0, 1.0)
    for mat in laag.data.materials:
        if not mat or not mat.use_nodes:
            continue
        n = mat.node_tree.nodes.new("ShaderNodeTexImage")
        n.image = img
        mat.node_tree.nodes.active = n
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 1
    sc.cycles.device = "CPU"
    bpy.ops.object.select_all(action="DESELECT")
    hoog.select_set(True)
    laag.select_set(True)
    bpy.context.view_layer.objects.active = laag
    bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", use_selected_to_active=True, cage_extrusion=0.06,
                        max_ray_distance=0.2, margin=8)
    # v10: vlekken bij de oogkassen (hoog en laag verschillen daar sterk) -> neutrale normaal. Een echte normaal heeft
    # nooit tegelijk R en G heel hoog (geel); die pixels worden (0,5; 0,5; 1).
    import numpy as np
    px = np.array(img.pixels[:], dtype=np.float32).reshape(-1, 4)
    vlek = ((px[:, 0] > 0.72) & (px[:, 1] > 0.72)) | (px[:, 2] < 0.62)       # geel, of te weinig blauw (olijf)
    px[vlek, 0:3] = (0.5, 0.5, 1.0)
    img.pixels = px.ravel().tolist()
    print(f"[EW] paard-normaal: {int(vlek.sum())} vlekpixels geneutraliseerd")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.filepath_raw = str(OUT)
    img.file_format = "PNG"
    img.save()
    print(f"[EW] paard-normaal: klaar {OUT}")


main()
