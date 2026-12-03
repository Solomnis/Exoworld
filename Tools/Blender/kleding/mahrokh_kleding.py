"""Kleding voor Mahrokh (tien versies, 2026-12-03). Bouwt op het MetaHuman-lichaam (f_med_nrw_body, uit
Tools/Unreal/mahrokh_basis.py) kleding die met hetzelfde skelet (metahuman_base_skel) meebeweegt.

  blender -b --factory-startup -P Tools/Blender/kleding/mahrokh_kleding.py

v02: mantel = (1) bovenstuk: een schil van het lichaam zelf (romp en armen tot de pols), 1,2 cm naar buiten, zodat de
huidgewichten al kloppen; (2) rok: ringen van de taille tot net boven de enkel, wijder naar onderen. Rokgewichten: vooral
het bekken, hoogstens 55 % de benen (anders splijt de rok bij het lopen in twee pijpen).
Uitvoer: Art/Export/Kleding/SK_Mahrokh_Mantel.fbx (getallen in cm, geen schaal; Unreal importeert met 1) en
Art/Blender/Kleding/Mahrokh.blend. Lichaam: voorkant -Y, links +X, A-houding.
"""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

REPO = Path(__file__).resolve().parents[3]
BODY = REPO / "Art/Export/Kleding/f_med_nrw_body.fbx"
OUT = REPO / "Art/Export/Kleding"
BLEND = REPO / "Art/Blender/Kleding/Mahrokh.blend"
UV = "DiffuseUV"

SHELL_MIN_Z = 0.80          # onderkant bovenstuk (onder de taille, de rok valt eroverheen)
NECK_MAX_Z = 1.335          # halslijn (kraag van de blouse eraf)
OFFSET = 0.008              # schil naar buiten over de blouse (m)
SKIRT_TOP, SKIRT_BOT = 0.98, 0.07
HAND_GROUPS = ("hand_", "thumb_", "index_", "middle_", "ring_", "pinky_")


def load_body():
    """Lichaam (volledig skelet) + blouse en broek van Ada (vorm van romp, armen en benen; het lichaam zelf is
    bijgesneden). Eén armature (die van het lichaam); de andere twee weg, de meshes eraan gehangen."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    meshes = {}
    arm = None
    for naam in ("f_med_nrw_body", "f_med_nrw_shirt", "f_med_nrw_slacks"):
        voor = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=str(BODY.parent / f"{naam}.fbx"))
        nieuw = [o for o in bpy.data.objects if o not in voor]
        a = next(o for o in nieuw if o.type == "ARMATURE")
        m = next(o for o in nieuw if o.type == "MESH")
        for o in [o for o in nieuw if o.type == "EMPTY"]:     # schaal-leeg van de export (0,01): weg, wereldmaat houden
            for c in o.children:
                mw = c.matrix_world.copy()
                c.parent = None
                c.matrix_world = mw
            bpy.data.objects.remove(o)
        bpy.context.view_layer.update()
        for o in (a, m):
            for x in bpy.data.objects:
                x.select_set(False)
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if arm is None:
            arm = a
        else:
            bpy.data.objects.remove(a)
        m.parent = arm
        md = m.modifiers.get("Armature") or m.modifiers.new("Armature", "ARMATURE")
        md.object = arm
        meshes[naam] = m
    arm.name = "Armature"                             # Unreal slaat een knoop met deze naam over
    # echte root-bot (2026-12-03): Blender maakt van de FBX-knoop "root" het armature-object, niet een bot; zonder deze
    # bot werd het bekken de wortel en kregen alle botten in Unreal schaal 100 (kleding kromp tot een draadje).
    bpy.context.view_layer.objects.active = arm
    for x in bpy.data.objects:
        x.select_set(x == arm)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    root = eb.new("root")
    root.head, root.tail, root.roll = (0, 0, 0), (0, 0.1, 0), 0.0
    for b in eb:
        if b.parent is None and b.name != "root":
            b.parent = root
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm, meshes


def main_group(v, body):
    best, w = None, 0.0
    for g in v.groups:
        if g.weight > w:
            best, w = body.vertex_groups[g.group].name, g.weight
    return best or ""


def bovenstuk(arm, shirt):
    o = shirt.copy()
    o.data = shirt.data.copy()
    o.name = "Mantel_Boven"
    bpy.context.collection.objects.link(o)
    me = o.data
    weg = set()
    for v in me.vertices:
        if v.co.z < SHELL_MIN_Z or v.co.z > NECK_MAX_Z:     # zoom onder de taille, kraag van de blouse weg
            weg.add(v.index)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in weg], context="VERTS")
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * OFFSET
    bm.to_mesh(me)
    bm.free()
    sol = o.modifiers.new("Dikte", "SOLIDIFY")
    sol.thickness = 0.004
    sol.offset = -1.0
    return o


def doorsnede(body, z, band=0.03):
    """Breedte en diepte van romp/benen op hoogte z (armen niet meegeteld); body = broek (of een lijst meshes)."""
    xs, ys = [], []
    for v in body.data.vertices:
        if abs(v.co.z - z) < band and abs(v.co.x) < 0.24:
            xs.append(v.co.x)
            ys.append(v.co.y)
    if not xs:
        return 0.0, 0.0, 0.17, 0.12
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2


def rok(arm, body):
    seg, rings = 48, 34
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new(UV)
    grid = []
    hip = doorsnede(body, 0.86)
    for j in range(rings + 1):
        t = j / rings
        z = SKIRT_TOP + (SKIRT_BOT - SKIRT_TOP) * t
        cx, cy, rx, ry = doorsnede(body, max(z, 0.55))
        if z < 0.86:                                  # onder de heup: rok valt recht en wordt wijder
            f = (0.86 - z) / (0.86 - SKIRT_BOT)
            rx = max(rx, hip[2]) + 0.03 + 0.13 * f
            ry = max(ry, hip[3]) + 0.03 + 0.11 * f
            cx, cy = hip[0], hip[1] - 0.01
        else:
            rx, ry = rx + 0.025, ry + 0.025
        row = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            plooi = 0.012 * math.sin(a * 9) * t        # zachte plooien naar onderen
            row.append(bm.verts.new((cx + (rx + plooi) * math.cos(a), cy + (ry + plooi) * math.sin(a), z)))
        grid.append(row)
    for j in range(rings):
        for i in range(seg):
            k = (i + 1) % seg
            f = bm.faces.new([grid[j][i], grid[j][k], grid[j + 1][k], grid[j + 1][i]])
            for loop, (u, v) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uv].uv = (u / seg * 2.0, 1.0 - v / rings * 2.0)
    bm.normal_update()
    for f in bm.faces:                                # normalen naar buiten, glad belicht
        f.smooth = True
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.dot(Vector((c.x, c.y, 0))) < 0:
            f.normal_flip()
    me = bpy.data.meshes.new("Mantel_Rok")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Mantel_Rok", me)
    bpy.context.collection.objects.link(o)
    o.parent = arm
    groups = {n: o.vertex_groups.new(name=n) for n in ("pelvis", "thigh_l", "thigh_r", "calf_l", "calf_r", "spine_01")}
    for v in me.vertices:
        z, x = v.co.z, v.co.x
        if z > 0.90:
            groups["spine_01"].add([v.index], min(1.0, (z - 0.90) / 0.08), "REPLACE")
            groups["pelvis"].add([v.index], 1.0 - min(1.0, (z - 0.90) / 0.08), "REPLACE")
            continue
        leg = min(0.55, max(0.0, (0.88 - z) / 0.6) * 0.75)
        s = min(1.0, max(0.0, 0.5 + x / 0.14))          # 1 = links (+X)
        calf = min(0.5, max(0.0, (0.45 - z) / 0.35))
        groups["pelvis"].add([v.index], 1.0 - leg, "REPLACE")
        for side, sw in (("l", s), ("r", 1.0 - s)):
            if sw > 0.0:
                groups[f"thigh_{side}"].add([v.index], leg * sw * (1.0 - calf), "REPLACE")
                groups[f"calf_{side}"].add([v.index], leg * sw * calf, "REPLACE")
    sol = o.modifiers.new("Dikte", "SOLIDIFY")
    sol.thickness = 0.004
    return o


def materiaal(objs, naam, rgb):
    m = bpy.data.materials.get(naam) or bpy.data.materials.new(naam)
    m.diffuse_color = (*rgb, 1.0)
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(m)


def export(arm, objs, naam):
    for o in bpy.data.objects:
        o.select_set(False)
    arm.select_set(True)
    for o in objs:
        o.select_set(True)
        m = o.modifiers.get("Armature") or o.modifiers.new("Armature", "ARMATURE")
        m.object = arm
    bpy.context.view_layer.objects.active = arm
    # in centimeters zetten (2026-12-03): met meters + schaal kreeg de root in Unreal schaal 100 en kromp de kleding
    # (leader pose kopieert de botten van het lichaam). Getallen in cm, geen schaal in het bestand, Unreal schaal 1.
    arm.scale = (100.0, 100.0, 100.0)
    bpy.context.view_layer.update()
    for o in [arm] + list(objs):
        for x in bpy.data.objects:
            x.select_set(False)
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    arm.scale = (0.01, 0.01, 0.01)                    # de exporter zet x100 op de Armature-knoop: samen schaal 1
    bpy.context.view_layer.update()
    for o in [arm] + list(objs):
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=str(OUT / f"{naam}.fbx"), use_selection=True, object_types={"ARMATURE", "MESH"},
                             apply_scale_options="FBX_SCALE_NONE",
                             add_leaf_bones=False, bake_anim=False,
                             use_mesh_modifiers=True, mesh_smooth_type="FACE", use_armature_deform_only=False)
    print(f"GEEXPORTEERD: {naam}.fbx")


def main():
    arm, meshes = load_body()
    body = meshes["f_med_nrw_slacks"]
    boven = bovenstuk(arm, meshes["f_med_nrw_shirt"])
    onder = rok(arm, body)
    # samenvoegen tot één mesh (één onderdeel in de blueprint: Torso)
    for o in bpy.data.objects:
        o.select_set(False)
    for o in (boven, onder):
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.modifier_apply(modifier="Dikte")
        o.select_set(False)
    boven.select_set(True)
    onder.select_set(True)
    bpy.context.view_layer.objects.active = boven
    bpy.ops.object.join()
    mantel = boven
    mantel.name = "SK_Mahrokh_Mantel"
    materiaal([mantel], "MI_Mahrokh_Mantel", (0.45, 0.06, 0.05))
    for m in meshes.values():
        m.hide_set(True)
    export(arm, [mantel], "SK_Mahrokh_Mantel")
    BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
    zs = [v.co.z for v in mantel.data.vertices]
    print(f"MANTEL: {len(mantel.data.vertices)} punten, z {min(zs):.2f}..{max(zs):.2f}, groepen {len(mantel.vertex_groups)}")


main()
