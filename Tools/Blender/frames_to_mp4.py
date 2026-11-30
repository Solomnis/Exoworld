"""Maakt een mp4 van losse beelden (bv. MovieFrame*.png van r.DumpingMovie), zonder ffmpeg te installeren.

  blender -b -P Tools/Blender/frames_to_mp4.py -- <map> <voorvoegsel> <eerste> <aantal> <uit.mp4> [fps=30]
Opnemen in het spel met een vast tempo: start met -benchmark -fps=30 en gebruik r.DumpingMovie <aantal beelden>.
"""
import sys
from pathlib import Path

import bpy

args = sys.argv[sys.argv.index("--") + 1:]
folder, prefix, first, count, out = Path(args[0]).resolve(), args[1], int(args[2]), int(args[3]), Path(args[4]).resolve()
fps = int(args[5]) if len(args) > 5 else 30
files = [folder / f"{prefix}{i:05d}.png" for i in range(first, first + count)]
missing = [f.name for f in files if not f.exists()]
if missing:
    sys.exit(f"ontbrekende beelden: {missing[:5]} ({len(missing)})")

img = bpy.data.images.load(str(files[0]))
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = img.size[0] // 2 * 2, img.size[1] // 2 * 2
sc.render.resolution_percentage = 100
sc.render.fps = fps
sc.frame_start, sc.frame_end = 1, count
sc.view_settings.view_transform = "Standard"   # kleuren niet nog eens bewerken (geen AgX)
ed = sc.sequence_editor_create()
strips = ed.strips if hasattr(ed, "strips") else ed.sequences
strip = strips.new_image("beelden", str(files[0]), 1, 1)
for f in files[1:]:
    strip.elements.append(f.name)
if hasattr(strip, "frame_final_duration"):
    strip.frame_final_duration = count
ims = sc.render.image_settings
if hasattr(ims, "media_type"):
    ims.media_type = "VIDEO"
ims.file_format = "FFMPEG"
sc.render.ffmpeg.format = "MPEG4"
sc.render.ffmpeg.codec = "H264"
sc.render.ffmpeg.constant_rate_factor = "HIGH"
out.parent.mkdir(parents=True, exist_ok=True)
sc.render.filepath = str(out)
sc.render.use_file_extension = False
bpy.ops.render.render(animation=True)
print(f"klaar: {out} ({out.stat().st_size / 1e6:.1f} MB, {count / fps:.1f} s)")
