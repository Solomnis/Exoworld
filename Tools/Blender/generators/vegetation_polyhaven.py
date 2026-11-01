"""Zet de gedownloade Poly Haven-begroeiing (Tools/Terrain/download_vegetation.py) om naar pipeline-assets:
Art/Blender/Shared/Vegetation/Veg_PolyHaven.blend met één collectie per variant: SM_Veg_<Naam>_<NN>.

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/vegetation_polyhaven.py

- Elke losse mesh in een glTF-set (grasplukken, varens, stenen) wordt een eigen asset, draaipunt midden onderaan.
- Materiaalslot: MI_Veg_<Naam> (Unreal: Tools/Unreal/setup_vegetation.py maakt die instanties van M_EW_Foliage).
- Geen collision (begroeiing), behalve keien, stronken en stammen (convexe hull).
- Stukjes kleiner dan 4 cm (mosvlokjes) worden overgeslagen.
"""
import glob
import json
import os
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "Art/Vegetation/PolyHaven"
OUT = ROOT / "Art/Blender/Shared/Vegetation/Veg_PolyHaven.blend"
SOLID = {"rock_moss_set_01", "stone_01", "tree_stump_01", "tree_stump_02", "dead_tree_trunk", "root_cluster_01"}


def camel(aid):
    return "".join(p.capitalize() for p in aid.split("_"))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    made = []
    for f in sorted(glob.glob(str(SRC / "*" / "*.gltf"))):
        aid = Path(f).stem
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=f)
        new = [o for o in bpy.data.objects if o not in before]
        meshes = [o for o in new if o.type == "MESH"]
        # materiaal: één slot MI_Veg_<Naam>
        mat = bpy.data.materials.new(f"MI_Veg_{camel(aid)}")
        k = 0
        for ob in meshes:
            # transform toepassen (glTF-hiërarchie), daarna eigen mesh
            mw = ob.matrix_world.copy()
            ob.parent = None
            ob.matrix_world = mw
            me = ob.data.copy()
            me.transform(mw)
            ob.data = me
            ob.matrix_world.identity()
            xs = [v.co for v in me.vertices]
            if not xs:
                continue
            mn = Vector((min(v.x for v in xs), min(v.y for v in xs), min(v.z for v in xs)))
            mx = Vector((max(v.x for v in xs), max(v.y for v in xs), max(v.z for v in xs)))
            if max(mx - mn) < 0.04:
                continue
            off = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
            me.transform(__import__("mathutils").Matrix.Translation(-off))
            me.materials.clear()
            me.materials.append(mat)
            k += 1
            name = f"SM_Veg_{camel(aid)}_{k:02d}"
            coll = bpy.data.collections.new(name)
            scene.collection.children.link(coll)
            coll.instance_offset = (0, 0, 0)
            for c in list(ob.users_collection):
                c.objects.unlink(ob)
            coll.objects.link(ob)
            ob.name = f"{name}_mesh"
            if aid in SOLID:                          # eenvoudige convexe collision
                bm = bmesh.new()
                bm.from_mesh(me)
                hull = bmesh.ops.convex_hull(bm, input=bm.verts)
                for g in hull.get("geom_interior", []) + hull.get("geom_unused", []):
                    if isinstance(g, bmesh.types.BMVert) and g.is_valid:
                        bm.verts.remove(g)
                if len(bm.verts) > 200:              # vereenvoudigen tot <= 200 punten
                    step = len(bm.verts) // 200 + 1
                    keep = [v.co.copy() for i, v in enumerate(bm.verts) if i % step == 0]
                    bm.free()
                    bm = bmesh.new()
                    for p in keep:
                        bm.verts.new(p)
                    bmesh.ops.convex_hull(bm, input=bm.verts)
                cme = bpy.data.meshes.new(f"UCX_{name}_00")
                bm.to_mesh(cme)
                bm.free()
                cob = bpy.data.objects.new(cme.name, cme)
                cob.display_type = "WIRE"
                cob.hide_render = True
                coll.objects.link(cob)
            coll["ew_nanite"] = 1
            made.append((name, aid, [round(d, 2) for d in (mx - mn)]))
        for ob in new:                                 # lege ouders/overige objecten weg
            if ob.name in bpy.data.objects and ob.type != "MESH":
                bpy.data.objects.remove(ob)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    (OUT.parent / "Veg_PolyHaven_index.json").write_text(json.dumps(made, indent=0), encoding="utf-8")
    print(f"[EW] {len(made)} begroeiingsassets -> {OUT}")


main()
