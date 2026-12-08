"""Basismodel (Sketchfab/Fab, glb/gltf/fbx/obj) in een eigen .blend zetten om om te bouwen (2026-12-08).

  blender -b --factory-startup -P Tools/Blender/basis_import.py -- <model> [--hoogte 2.4] [--naam Klok]

- Leest bron.json naast het model (van Tools/Scripts/sketchfab.py) en zet bron, maker en licentie als eigenschappen op
  de collectie "Basis", zodat de herkomst in de .blend blijft.
- Zet de onderkant op z 0, het midden op x/y 0; met --hoogte schaalt hij naar die hoogte in meters (scans zijn vaak
  in cm of willekeurig).
- Schrijft Art/Blender/Basis/<naam>.blend (niet in git) en meldt maten, driehoeken en materialen.
Het resultaat is een BASIS: de eigen asset komt uit een generator in Tools/Blender die deze .blend leest of natekent
(docs/werkwijze/MODELLEN_ALS_BASIS.md).
"""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not argv:
    sys.exit(__doc__)
src = Path(argv[0]).resolve()
hoogte = float(argv[argv.index("--hoogte") + 1]) if "--hoogte" in argv else None
naam = argv[argv.index("--naam") + 1] if "--naam" in argv else src.parent.name

bpy.ops.wm.read_factory_settings(use_empty=True)
ext = src.suffix.lower()
if ext in (".glb", ".gltf"):
    bpy.ops.import_scene.gltf(filepath=str(src))
elif ext == ".fbx":
    bpy.ops.import_scene.fbx(filepath=str(src))
elif ext == ".obj":
    bpy.ops.wm.obj_import(filepath=str(src))
else:
    sys.exit(f"onbekend formaat {ext}")

meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
if not meshes:
    sys.exit("geen meshes in het model")
col = bpy.data.collections.new("Basis")
bpy.context.scene.collection.children.link(col)
for o in bpy.context.scene.objects:
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)

bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)])
hi = Vector([max(p[i] for p in pts) for i in range(3)])
s = hoogte / (hi.z - lo.z) if hoogte and hi.z > lo.z else 1.0
root = bpy.data.objects.new("Basis_Wortel", None)
col.objects.link(root)
for o in bpy.context.scene.objects:
    if o is not root and o.parent is None:
        o.parent = root
root.location = (-(lo.x + hi.x) / 2 * s, -(lo.y + hi.y) / 2 * s, -lo.z * s)
root.scale = (s, s, s)
bpy.context.view_layer.update()

bron = src.parent / "bron.json"
info = json.loads(bron.read_text(encoding="utf-8")) if bron.exists() else {"bron": "onbekend (geen bron.json)"}
for k, v in info.items():
    col[k] = str(v)
col["bestand"] = str(src)

size = (hi - lo) * s
tris = sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons)
mats = sorted({m.name for o in meshes for m in o.data.materials if m})
out = ROOT / "Art/Blender/Basis" / f"{naam}.blend"
out.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
print(f"[EW] basis {naam}: {size.x:.2f} x {size.y:.2f} x {size.z:.2f} m (schaal {s:.4f}), {len(meshes)} meshes, "
      f"{tris} driehoeken, {len(mats)} materialen; licentie {info.get('licentie', '?')} van {info.get('maker', '?')} -> {out}")
