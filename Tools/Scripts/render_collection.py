"""Snelle Workbench-render van één collectie uit een .blend (vorm controleren zonder Unreal-ronde).
Gebruik: blender -b <bestand.blend> --factory-startup -P Tools/Scripts/render_collection.py -- <CollectieNaam> <uit.png>
UCX_-botsingsvormen worden verborgen. Camera op (1,1; -1,1; 0,9) gericht op (0; 0; 0,1): voor kleine rekwisieten."""
import bpy, sys, math
from mathutils import Vector
name, out = sys.argv[sys.argv.index("--")+1:][:2]
sc = bpy.context.scene
for c in bpy.data.collections:
    c.hide_render = c.name != name
    for o in c.objects:
        o.hide_render = c.name != name or o.name.startswith("UCX_")
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (1.1, -1.1, 0.9); cam.rotation_euler = (Vector((0, 0, 0.1)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 40
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun); sun.rotation_euler = (0.8, 0.2, 0.6)
sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.color_type = "MATERIAL"; sc.display.shading.light = "STUDIO"
sc.render.resolution_x, sc.render.resolution_y = 900, 600
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
