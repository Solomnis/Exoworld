"""Lookdev van de bouwset huizen (kit_houses_1535.py): onderdelen dichtbij, op een stuk vakwerkgevel, met de echte
texturen en de vaste belichting van lookdev_houses.py.

Gebruik:  blender -b Art/Blender/Era1500/Architecture/Kit/Kit_Huizen_1535.blend --factory-startup -P Tools/Blender/lookdev_kit.py
              -- [--out Saved/Lookdev/Kit] [--tag v1] [--samples 64] [--cpu]
Uitvoer:  <out>/<tag>_kit_<shot>.png en een contactvel <out>/<tag>_kit_vel.jpg
"""
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "generators"))
import lookdev_houses as lh  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]

# (onderdeel, plek y, z, draaiing z in graden) op een wand in het vlak x = 0 (voorkant +x)
LAYOUT = [("SM_Kit_Kozijn_Kruis_120x160", -2.6, 0.9, 0), ("SM_Kit_Deur_Bovenlicht_105x235_L", -0.6, 0.0, 0),
          ("SM_Kit_Deur_Onder_95x205_R", 1.2, 0.0, 0), ("SM_Kit_Kozijn_Klooster_80x130", 2.9, 0.9, 0),
          ("SM_Kit_Kozijn_Tweelicht_100x90", -2.6, 3.4, 0), ("SM_Kit_Kozijn_Enkel_70x80", 1.2, 3.4, 0)]
# luiken: dicht in het linker onderlicht van het kruiskozijn, open naast het kloosterkozijn
SHOTS = {
    "overzicht": ((8.5, 0.0, 2.3), (0.0, 0.0, 1.9), 30),
    "kruis": ((1.6, -2.6, 1.7), (0.0, -2.6, 1.6), 40),
    "deur": ((1.9, -0.6, 1.4), (0.0, -0.6, 1.3), 36),
    "glas": ((0.55, -2.35, 2.2), (0.0, -2.75, 2.15), 50),
    "schuin": ((2.2, 3.9, 1.5), (0.0, 2.2, 1.4), 32),
    "onderdeur": ((1.6, 2.0, 1.1), (0.0, 1.2, 1.0), 36),
}


def inst(coll_name, M, sc):
    e = bpy.data.objects.new(f"i_{coll_name}", None)
    e.instance_type = "COLLECTION"
    e.instance_collection = bpy.data.collections[coll_name]
    e.matrix_world = M
    sc.collection.objects.link(e)
    return e


def wall(sc):
    """Stuk vakwerk: gekalkte vulling, eiken stijlen en regels (eenvoudig, alleen als achtergrond)."""
    import bmesh
    mats = {m.name: m for m in bpy.data.materials}
    for nm, rgb in (("MI_Kalk", (0.8, 0.77, 0.68)), ("MI_Eikenbalk", (0.28, 0.21, 0.15))):
        if nm not in mats:
            m = bpy.data.materials.new(nm)
            m.diffuse_color = (*rgb, 1)
            mats[nm] = m

    def box(mat, x0, x1, y0, y1, z0, z1):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @
                            Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
        uv = bm.loops.layers.uv.verify()
        for f in bm.faces:
            ax = max(range(3), key=lambda i: abs(f.normal[i]))
            ui, vi = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[ax]
            for lp in f.loops:
                lp[uv].uv = (lp.vert.co[ui], lp.vert.co[vi])
        me = bpy.data.meshes.new("wand")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mats[mat])
        ob = bpy.data.objects.new("wand", me)
        sc.collection.objects.link(ob)
    box("MI_Kalk", -0.3, -0.03, -4.0, 4.0, 0.0, 5.0)
    for y in (-3.45, -1.75, 0.25, 2.05, 3.65):
        box("MI_Eikenbalk", -0.04, 0.12, y - 0.1, y + 0.1, 0.0, 5.0)
    for z0, z1 in ((0.66, 0.84), (2.7, 2.9), (4.8, 5.0)):
        box("MI_Eikenbalk", -0.04, 0.12, -4.0, 4.0, z0, z1)


def main():
    out = Path(lh.arg("--out", str(ROOT / "Saved/Lookdev/Kit"))).resolve()
    tag = lh.arg("--tag", "v1")
    out.mkdir(parents=True, exist_ok=True)
    sc, cam = lh.setup_scene(int(lh.arg("--samples", "64")), (1280, 860), lh.flag("--cpu"))
    for lc in bpy.context.view_layer.layer_collection.children:
        lc.exclude = True
    wall(sc)
    for m in bpy.data.materials:
        if m.name.startswith("MI_"):
            lh.build_material(m)
    for name, y, z, rz in LAYOUT:
        inst(name, Matrix.Translation((0.0, y, z)) @ Matrix.Rotation(rz, 4, "Z"), sc)
    # luiken: dicht links-onder in het kruiskozijn (licht: y -0,48..-0,045, z 0,12..0,915), open naast het kloosterkozijn
    import kit_houses_1535 as kit  # noqa: E402
    low = [l for l in kit.lights("kruis", 1.2, 1.6) if l[4]]
    for i, (y0, y1, z0, z1, _) in enumerate(low):
        R = Matrix.Rotation(3.14159265, 4, "X") if i == 1 else Matrix.Identity(4)
        inst("SM_Kit_Luik_Kruis_120x160", Matrix.Translation((0.075, -2.6 + (y0 + y1) / 2, 0.9 + (z0 + z1) / 2)) @ R, sc)
    (y0, y1, z0, z1, _), = [l for l in kit.lights("klooster", 0.8, 1.3) if l[4]]
    lw = y1 - y0 - 0.01
    inst("SM_Kit_Luik_Klooster_80x130", Matrix.Translation((0.155, 2.9 - 0.4 - lw / 2 - 0.02, 0.9 + (z0 + z1) / 2)) @
         Matrix.Rotation(3.14159265, 4, "Z"), sc)
    files = []
    for name, (pos, tgt, lens) in SHOTS.items():
        lh.look(cam, Vector(pos), Vector(tgt), lens)
        sc.render.filepath = str(out / f"{tag}_kit_{name}.png")
        bpy.ops.render.render(write_still=True)
        files.append(sc.render.filepath)
        print(f"[EW] render -> {sc.render.filepath}")
    subprocess.run(["magick", "montage", *files, "-tile", "3x", "-geometry", "640x430+4+4", "-background", "#202020",
                    str(out / f"{tag}_kit_vel.jpg")], check=False)


if __name__ == "__main__":
    main()
