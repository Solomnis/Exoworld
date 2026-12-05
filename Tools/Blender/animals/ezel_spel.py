"""Ezel uit het spelpaard (roadmap 2.8, 2026-12-03; geen vrije ezel te vinden, zie DIEREN_BRONNEN.md). Leest
Art/Blender/Era1500/Animals/Paard_spel.blend (paard_spel.py) en vervormt het met het skelet:

  oren 1,9x zo lang en breder, hoofd groter, hals iets korter, onderbenen korter, romp iets ronder; daarna de pose als
  nieuwe ruststand vastgezet en geschaald tot een schofthoogte van SCHOFT m. Zelfde botten -> zelfde animaties.

Gebruik:  blender -b Art/Blender/Era1500/Animals/Paard_spel.blend -P Tools/Blender/animals/ezel_spel.py
Uit: Art/Blender/Era1500/Animals/Ezel_spel.blend + Art/Export/Era1500/Animals/SK_Ezel.fbx
"""
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
OUT_BLEND = ROOT / "Art/Blender/Era1500/Animals/Ezel_spel.blend"
OUT_FBX = ROOT / "Art/Export/Era1500/Animals/SK_Ezel.fbx"
SCHOFT = 1.15
# bot: (breedte, lengte, diepte) als schaal in de botruimte (Y = langs het bot) ❓ naar foto's van ezels bijstellen
VORM = {
    "DEF-ear.L": (1.4, 2.3, 1.4), "DEF-ear.R": (1.4, 2.3, 1.4),
    "DEF-head": (1.12, 1.1, 1.12),
    "DEF-neck.001": (1.05, 0.9, 1.05), "DEF-neck.002": (1.0, 0.9, 1.0),
    "DEF-spine.003": (1.08, 1.0, 1.08), "DEF-spine.004": (1.08, 1.0, 1.08),
}
# poten: speeltest 2026-12-03 ("achterpoten korter dan de voorpoten"). Vroeger alle onderbeenstukken x0,84; het
# achteronderbeen is langer dan het voorste, dus achter ging er meer af. Nu per been dezelfde absolute verkorting
# (zie poten_korter): alleen het bovenste onderbeenstuk schalen, de rest volgt.
KORTER = 0.16                                            # verkorting = 16 % van het voorste onderbeen (onderarm+voet)
ACHTER_FACTOR = -0.3                                     # deel van die verkorting achter (gemeten, zie poten_korter)


def log(m):
    print(f"[EW] ezel: {m}")


def ezel_haar(arm, body):
    """Ezelhaar (2026-12-03): dunne staart (1 op de 5 haarkaarten van de staart blijft) en geen kuif."""
    import bmesh
    mw = arm.matrix_world
    staart_y = (mw @ arm.data.bones["DEF-thigh.L"].head_local).y + 0.05
    kop = mw @ arm.data.bones["DEF-head"].head_local
    me = body.data
    haar = {i for i, m in enumerate(me.materials) if m and m.name == "horse hair"}
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    seen, weg, staart, kuif = set(), [], 0, 0
    for f in bm.faces:
        if f.index in seen or f.material_index not in haar:
            continue
        island, stack = [], [f]
        seen.add(f.index)
        while stack:
            g = stack.pop()
            island.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen and h.material_index in haar:
                        seen.add(h.index)
                        stack.append(h)
        c = sum((v.co for g in island for v in g.verts), Vector()) / sum(len(g.verts) for g in island)
        if c.y > staart_y:
            staart += 1
            if staart % 5:
                weg += island
        elif (c - kop).length < 0.35:
            kuif += 1
            weg += island
    bmesh.ops.delete(bm, geom=list(set(weg)), context="FACES")
    bm.to_mesh(me)
    bm.free()
    log(f"haar: staart {staart} kaarten -> {staart // 5}, kuif {kuif} weg")


def licht_masker(arm, body):
    """Vertexkleur R = lichte delen van een ezel (snuit, oogringen, buik); M_EW_Paard mengt daar de kleur 'Licht' in
    (parameter 'Lichtheid', alleen MI_Paard_Ezel). Haarkaarten 0."""
    from mathutils import Vector
    mw = arm.matrix_world
    bones = arm.data.bones
    neus = [mw @ bones[n].tail_local for n in ("DEF-nose.L", "DEF-nose.R", "DEF-jaw.001")]
    ogen = [mw @ bones[n].head_local for n in ("DEF-eye.L", "DEF-eye.R")]
    voor_y = (mw @ bones["DEF-upper_arm.L"].head_local).y
    achter_y = (mw @ bones["DEF-thigh.L"].head_local).y
    romp_z = (mw @ bones["DEF-spine.003"].head_local).z
    me = body.data
    haar = {i for i, m in enumerate(me.materials) if m and m.name == "horse hair"}
    me.calc_normals_split() if hasattr(me, "calc_normals_split") else None
    val = [0.0] * len(me.vertices)
    for v in me.vertices:
        p = v.co
        a = 0.0
        d = min((p - n).length for n in neus)
        a = max(a, min(1.0, max(0.0, 1.0 - (d - 0.06) / 0.10)))             # snuit
        e = min((p - o).length for o in ogen)
        a = max(a, min(1.0, max(0.0, 1.0 - abs(e - 0.045) / 0.02)) * 0.8)  # ring om het oog
        if min(voor_y, achter_y) - 0.1 < p.y < max(voor_y, achter_y) + 0.1 and p.z < romp_z - 0.12 and v.normal.z < -0.3:
            a = max(a, min(1.0, (-v.normal.z - 0.3) / 0.4))                   # buik
        val[v.index] = a
    attr = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    for poly in me.polygons:
        for li in poly.loop_indices:
            a = 0.0 if poly.material_index in haar else val[me.loops[li].vertex_index]
            attr.data[li].color = (a, a, a, 1.0)
    log(f"lichte delen: {sum(1 for x in val if x > 0.5)} punten")


def keten(arm, start):
    """Lengte van een poot vanaf `start` naar de hoef (bot + kinderen langs het been)."""
    b = arm.data.bones[start]
    L = 0.0
    while b is not None:
        L += b.length
        kids = [c for c in b.children if c.name.startswith("DEF-")]
        b = kids[0] if kids else None
    return L


def poten_korter(arm):
    for kant in ("L", "R"):
        voor, achter = keten(arm, f"DEF-forearm.{kant}"), keten(arm, f"DEF-lower_leg.{kant}")
        drop = KORTER * voor
        VORM[f"DEF-forearm.{kant}"] = (1.0, 1.0 - drop / voor, 1.0)
        # gemeten (2026-12-03): met dezelfde absolute verkorting hingen de achterhoeven nog 13 cm hoger dan de voorste
        # (de achterbenen staan in dit model gebogen/hoger); achter daarom bijna niet verkorten (ACHTER_FACTOR)
        VORM[f"DEF-lower_leg.{kant}"] = (1.0, 1.0 - ACHTER_FACTOR * drop / achter, 1.0)
        log(f"poot {kant}: voor {voor:.3f} m -> {drop:.3f} m korter, achter {achter:.3f} m -> "
            f"{ACHTER_FACTOR * drop:.3f} m korter (schaal {1 - drop / voor:.3f} / {1 - ACHTER_FACTOR * drop / achter:.3f})")


def main():
    arm = bpy.data.objects["Armature"]
    body = bpy.data.objects["SK_Paard"]
    poten_korter(arm)
    if body.data.shape_keys:                              # 'Key 1' stond op 0 en verschoof max 2 cm: weg
        body.shape_key_clear()
    pb = arm.pose.bones
    for n, sc in VORM.items():
        pb[n].scale = sc
    bpy.context.view_layer.update()
    # vorm vastzetten: lijf met de pose toepassen, daarna de pose als ruststand
    bpy.context.view_layer.objects.active = body
    mod = [m for m in body.modifiers if m.type == "ARMATURE"][0]
    name = mod.name
    bpy.ops.object.modifier_apply(modifier=name)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    m2 = body.modifiers.new("Armature", "ARMATURE")
    m2.object = arm
    # schalen tot de schofthoogte
    mw = arm.matrix_world
    withers = max((mw @ arm.data.bones[n].head_local).z for n in ("DEF-spine.005", "DEF-spine.006"))
    s = SCHOFT / withers
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=False)
    arm.scale = (s, s, s)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for v in body.data.vertices:
        v.co *= s
    body.matrix_parent_inverse.identity()
    body.matrix_basis.identity()
    body.name = "SK_Ezel"
    ezel_haar(arm, body)
    licht_masker(arm, body)
    # v15: halster opnieuw op de ezelkop (de paardenhalster liep na het vervormen over het oog), zie halster.py
    import sys as _sys
    _sys.path.insert(0, str(Path(__file__).resolve().parent))
    import halster
    halster.maak_halster(arm, body)
    bpy.context.view_layer.update()
    d = body.dimensions
    log(f"schaal {s:.3f}, maat {d.x:.2f} x {d.y:.2f} x {d.z:.2f} m")
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.fbx(filepath=str(OUT_FBX), use_selection=True, object_types={"ARMATURE", "MESH"},
                             add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", armature_nodetype="NULL", colors_type="LINEAR",
                             primary_bone_axis="Y", secondary_bone_axis="X")
    log(f"klaar: {OUT_FBX}")


main()
