"""Paard als skeletmesh in Unreal (roadmap 2.8, 2026-12-03). Leest Art/Export/Era1500/Animals/SK_Paard.fbx (gemaakt door
Tools/Blender/animals/paard_spel.py) en de textures in Art/Textures/Era1500/Animals/Paard/, maakt:

  /Game/Exoworld/Era1500/Animals/Paard/SK_Paard (+ skelet, physics asset)
  M_EW_Paard (huid: textuur x vachtkleur 'Kleur', ruwheid) + MI_Paard_Valk (de bronvacht)
  M_EW_PaardOog (donker, glanzend), MI_Paard_Haar (donker, voor de haarkaarten later)

  py "<repo>/Tools/Unreal/import_paard.py"
Logregels: [EW] paard-import: ...
"""
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
FBX = REPO / "Art/Export/Era1500/Animals/SK_Paard.fbx"
TEX = REPO / "Art/Textures/Era1500/Animals/Paard"
DEST = "/Game/Exoworld/Era1500/Animals/Paard"
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(m):
    unreal.log_warning(f"[EW] paard-import: {m}")


def import_texture(name, srgb=True):
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", str(TEX / f"{name}.png"))
    t.set_editor_property("destination_path", DEST)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("automated", True)
    t.set_editor_property("save", True)
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{DEST}/{name}")
    if tex and not srgb:
        tex.set_editor_property("srgb", False)
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        eal.save_loaded_asset(tex)
    return tex


def new_material(name):
    path = f"{DEST}/{name}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    return tools.create_asset(name, DEST, unreal.Material, unreal.MaterialFactoryNew())


def skin_material(huid, ruw):
    m = new_material("M_EW_Paard")
    t = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -700, 0)
    t.set_editor_property("parameter_name", "Huid")
    t.set_editor_property("texture", huid)
    kleur = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -700, 250)
    kleur.set_editor_property("parameter_name", "Kleur")
    kleur.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, 50)
    mel.connect_material_expressions(t, "RGB", mul, "A")
    mel.connect_material_expressions(kleur, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -700, 450)
    r.set_editor_property("parameter_name", "Ruwheid")
    r.set_editor_property("texture", ruw)
    r.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    mel.connect_material_property(r, "R", unreal.MaterialProperty.MP_ROUGHNESS)
    m.set_editor_property("used_with_skeletal_mesh", True)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m


def flat_material(name, rgb, rough, spec=0.5):
    m = new_material(name)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(*rgb, 1))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200)
    r.set_editor_property("r", rough)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    s = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 300)
    s.set_editor_property("r", spec)
    mel.connect_material_property(s, "", unreal.MaterialProperty.MP_SPECULAR)
    m.set_editor_property("used_with_skeletal_mesh", True)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m


def hair_material(tex):
    """Haarkaarten (2026-12-03): gemaskeerd, tweezijdig; kleur = textuur x 'Kleur' (donkerbruin), masker = alfa."""
    m = new_material("M_EW_PaardHaar")
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property("two_sided", True)
    m.set_editor_property("opacity_mask_clip_value", 0.2)
    t = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -700, 0)
    t.set_editor_property("parameter_name", "Haar")
    t.set_editor_property("texture", tex)
    kleur = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -700, 250)
    kleur.set_editor_property("parameter_name", "Kleur")
    kleur.set_editor_property("default_value", unreal.LinearColor(0.035, 0.024, 0.017, 1))
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, 50)
    mel.connect_material_expressions(t, "RGB", mul, "A")
    mel.connect_material_expressions(kleur, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(t, "A", unreal.MaterialProperty.MP_OPACITY_MASK)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -350, 300)
    r.set_editor_property("r", 0.5)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    m.set_editor_property("used_with_skeletal_mesh", True)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m


def instance(name, parent, kleur=None):
    path = f"{DEST}/{name}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    mi = tools.create_asset(name, DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, parent)
    if kleur:
        mel.set_material_instance_vector_parameter_value(mi, "Kleur", unreal.LinearColor(*kleur, 1))
    eal.save_loaded_asset(mi)
    return mi


def import_mesh():
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", True)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("import_animations", False)
    ui.set_editor_property("create_physics_asset", True)
    sk = ui.get_editor_property("skeletal_mesh_import_data")
    sk.set_editor_property("import_morph_targets", True)
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", str(FBX))
    t.set_editor_property("destination_path", DEST)
    t.set_editor_property("destination_name", "SK_Paard")
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("automated", True)
    t.set_editor_property("save", True)
    t.set_editor_property("options", ui)
    tools.import_asset_tasks([t])
    return unreal.load_asset(f"{DEST}/SK_Paard")


def coats(skin, haar):
    """Vachten (Tools/Textures/paard_vachten.py): per vacht een huid-instantie met eigen textuur en een haar-instantie."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("paard_vachten", REPO / "Tools/Textures/paard_vachten.py")
    pv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pv)
    made = []
    for naam, (_, _, hair_rgb, _) in pv.VACHTEN.items():
        tex = import_texture(f"T_Paard_Huid_{naam}")
        mi = instance(f"MI_Paard_{naam}", skin)
        mel.set_material_instance_texture_parameter_value(mi, "Huid", tex)
        eal.save_loaded_asset(mi)
        hi = instance(f"MI_Paard_Haar_{naam}", haar, hair_rgb)
        made.append(naam)
    log(f"vachten: {made}")


def main():
    huid = import_texture("T_Paard_Huid")
    ruw = import_texture("T_Paard_Ruwheid", srgb=False)
    skin = skin_material(huid, ruw)
    valk = instance("MI_Paard_Valk", skin)                          # de bronvacht (valk/bruin)
    oog = flat_material("M_EW_PaardOog", (0.035, 0.022, 0.015), 0.08, 0.8)
    haar = hair_material(import_texture("T_Paard_Haar"))
    coats(skin, haar)
    mesh = import_mesh()
    if not isinstance(mesh, unreal.SkeletalMesh):
        log(f"FOUT: geen skeletmesh ({mesh})")
        return
    pick = {"horse_material": valk, "eyes": oog, "horse_hair": haar}            # Unreal maakt van spaties _
    # nieuwe SkeletalMaterial-structs + modify(): de structs uit get_editor_property aanpassen werd niet bewaard
    # (2026-12-03: paard bleef grijs met WorldGridMaterial)
    mats = []
    for old in mesh.get_editor_property("materials"):
        slot = old.get_editor_property("material_slot_name")
        sm = unreal.SkeletalMaterial()
        sm.set_editor_property("material_interface", pick.get(str(slot)) or old.get_editor_property("material_interface"))
        sm.set_editor_property("material_slot_name", slot)
        mats.append(sm)
    mesh.modify()
    mesh.set_editor_property("materials", mats)
    eal.save_loaded_asset(mesh, False)
    skel = mesh.get_editor_property("skeleton")
    b = mesh.get_bounds()
    log(f"SK_Paard: {len(mats)} vakken {[str(m.get_editor_property('material_slot_name')) for m in mats]}, "
        f"skelet {skel.get_name() if skel else None}, maat {b.box_extent}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
