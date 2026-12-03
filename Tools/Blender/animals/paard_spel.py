"""Paard voor het spel (roadmap 2.8, 2026-12-03). Bron: het paardmodel van de gebruiker (`export horse.blend`, Rigify,
buiten git; bron/licentie: vraag V15). Dit script bouwt er een spelversie van:

  - alleen de 63 vervormende botten (DEF-*) in een nieuw skelet, met een 'root' op de grond; botten zonder DEF-ouder
    krijgen de dichtstbijzijnde DEF-voorouder (via de ORG-keten) of anders het dichtstbijzijnde romp-/hoofdbot;
  - het lijf op het basisniveau (multires-detail volgt later als normal map), ogen erbij (gewicht 1 op DEF-eye.L/R);
  - deeltjeshaar weg (manen/staart volgen als haarkaarten);
  - geschaald naar echte maat: schofthoogte SCHOFT m (paard van 1535 ~1,45-1,55 m ❓);
  - opgeslagen als Art/Blender/Era1500/Animals/Paard_spel.blend en geëxporteerd als Art/Export/Era1500/Animals/SK_Paard.fbx.

Gebruik:  blender -b "<pad>/export horse.blend" -P Tools/Blender/animals/paard_spel.py
"""
import math
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
OUT_BLEND = ROOT / "Art/Blender/Era1500/Animals/Paard_spel.blend"
OUT_FBX = ROOT / "Art/Export/Era1500/Animals/SK_Paard.fbx"
SCHOFT = 1.50


def log(m):
    print(f"[EW] paard: {m}")


TEX_DIR = ROOT / "Art/Textures/Era1500/Animals/Paard"


def save_textures():
    """Ingepakte beelden (huid, ruwheid, oog) als PNG naast de export, voor Tools/Unreal/import_paard.py."""
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    names = {"horse albedo": "T_Paard_Huid", "roughness": "T_Paard_Ruwheid", "eye.jpg": "T_Paard_Oog"}
    for img in bpy.data.images:
        if img.name in names:
            img.filepath_raw = str(TEX_DIR / f"{names[img.name]}.png")
            img.file_format = "PNG"
            img.save()
    log(f"textures in {TEX_DIR}")


def main():
    save_textures()
    src_rig = bpy.data.objects["rig.001"]
    body = bpy.data.objects["horse M"]
    eyes = [bpy.data.objects["eye L"], bpy.data.objects["eye.R"]]

    # --- hoogte van de schoft (bovenkant van DEF-spine.005/006) in bronmaat -> schaal
    mw = src_rig.matrix_world
    bones = src_rig.data.bones
    withers = max((mw @ bones[n].head_local).z for n in ("DEF-spine.005", "DEF-spine.006"))
    ground = min((mw @ v.co).z for v in body.data.vertices)
    s = SCHOFT / (withers - ground)
    log(f"schoft in bron {withers - ground:.2f}, schaal {s:.3f}")

    # --- nieuw skelet met alleen DEF-botten
    defs = [b for b in bones if b.use_deform]
    def_names = {b.name for b in defs}

    def def_parent(b):
        p = b.parent
        while p:
            if p.name in def_names:
                return p.name
            base = p.name.split("-", 1)[-1]
            if f"DEF-{base}" in def_names and f"DEF-{base}" != b.name:
                return f"DEF-{base}"
            p = p.parent
        # dichtstbijzijnde romp-/hoofdbot
        cands = [n for n in def_names if n.startswith(("DEF-spine", "DEF-neck", "DEF-head")) and n != b.name]
        return min(cands, key=lambda n: (bones[n].head_local - b.head_local).length)

    arm_data = bpy.data.armatures.new("SK_Paard_skelet")
    arm = bpy.data.objects.new("Armature", arm_data)          # 'Armature' = Unreal maakt er geen extra bot van
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones
    root = eb.new("root")
    root.head, root.tail = Vector((0, 0, 0)), Vector((0, 0.3 / s, 0))
    src_mat = mw
    for b in defs:
        e = eb.new(b.name)
        e.head = src_mat @ b.head_local
        e.tail = src_mat @ b.tail_local
        e.roll = 0.0
        e.align_roll((src_mat.to_3x3() @ b.z_axis).normalized())
    parents = {}
    for b in defs:
        pn = def_parent(b) if b.parent is None or b.parent.name not in def_names else b.parent.name
        parents[b.name] = pn
        eb[b.name].parent = eb[pn] if pn else root
        if eb[b.name].parent and (eb[b.name].parent.tail - eb[b.name].head).length < 1e-4:
            eb[b.name].use_connect = True
    eb["DEF-spine.001"].parent = root
    bpy.ops.object.mode_set(mode="OBJECT")
    orphans = [n for n, p in parents.items() if p is None]
    log(f"{len(defs)} DEF-botten + root; zonder ouder (aan root): {orphans}")

    # --- lijf: haar weg, basisniveau, op het nieuwe skelet
    for m in list(body.modifiers):
        if m.type in ("PARTICLE_SYSTEM", "MULTIRES"):
            body.modifiers.remove(m)
    for o in eyes:
        mat = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mat
        grp = o.vertex_groups.new(name="DEF-eye.L" if "L" in o.name.split()[-1] or o.name.endswith(".L") else "DEF-eye.R")
        grp.add(range(len(o.data.vertices)), 1.0, "REPLACE")
    bpy.ops.object.select_all(action="DESELECT")
    body.parent = None
    for o in eyes + [body]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    # vormsleutels blokkeren join niet, maar wel transform_apply op een mesh met sleutels: eerst schalen via data
    bpy.ops.object.join()
    body.name = "SK_Paard"
    for v in body.data.vertices:
        v.co = body.matrix_world @ v.co
    if body.data.shape_keys:
        for kb in body.data.shape_keys.key_blocks:
            for i, p in enumerate(kb.data):
                p.co = body.matrix_world @ p.co
    body.matrix_world = body.matrix_world.Identity(4)
    for m in list(body.modifiers):
        if m.type == "ARMATURE":
            body.modifiers.remove(m)
    mod = body.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    body.parent = arm
    for g in list(body.vertex_groups):
        if not g.name.startswith("DEF-"):
            body.vertex_groups.remove(g)

    # --- bron weg, schalen naar echte maat
    for o in list(bpy.data.objects):
        if o not in (arm, body):
            bpy.data.objects.remove(o, do_unlink=True)
    arm.scale = (s, s, s)
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for v in body.data.vertices:
        v.co *= s
    if body.data.shape_keys:
        for kb in body.data.shape_keys.key_blocks:
            for p in kb.data:
                p.co *= s
    # transform_apply op het skelet gaf het kind (lijf) ook schaal s mee; de punten zijn al geschaald -> lijf op identiteit
    body.matrix_parent_inverse.identity()
    body.matrix_basis.identity()
    bpy.context.view_layer.update()
    dims = body.dimensions
    log(f"maat na schalen: {dims.x:.2f} x {dims.y:.2f} x {dims.z:.2f} m, {len(body.data.vertices)} punten")

    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    OUT_FBX.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.fbx(filepath=str(OUT_FBX), use_selection=True, object_types={"ARMATURE", "MESH"},
                             add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", apply_unit_scale=True,
                             armature_nodetype="NULL", primary_bone_axis="Y", secondary_bone_axis="X")
    log(f"klaar: {OUT_FBX}")


main()
