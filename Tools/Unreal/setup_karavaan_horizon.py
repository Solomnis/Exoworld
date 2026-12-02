"""Verre bergen bij L_Karavaan_Gebied1 importeren en plaatsen (2026-12-02, roadmap 2.3).

  python Tools/Terrain/build_karavaan_horizon.py
  py "<repo>/Tools/Unreal/setup_karavaan_horizon.py"

Importeert SM_Karavaan_Bergen.obj naar /Game/Exoworld/Era1500/Landscape, maakt M_EW_Verte_Karavaan (effen stoffig
rotsbruin, ruw; de stofmist doet de rest) en zet één actor EWHorizon_Bergen in het midden (geen botsing, geen schaduw,
altijd geladen). Opnieuw draaien vervangt de actor. Logregels: [EW] karavaanbergen: ...
"""
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
OBJ = REPO / "Art/Export/Era1500/Landscape/SM_Karavaan_Bergen.obj"
DEST = "/Game/Exoworld/Era1500/Landscape"
MAT = "/Game/Exoworld/Era1500/Materials/M_EW_Verte_Karavaan"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1"
LABEL = "EWHorizon_Bergen"
COLOR = (0.30, 0.24, 0.18)                          # lineair; donkerder dan de grond dichtbij (ver weg, schaduwzijden)
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(m):
    unreal.log_warning(f"[EW] karavaanbergen: {m}")


def material():
    mat = eal.load_asset(MAT) if eal.does_asset_exist(MAT) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        MAT.rsplit("/", 1)[1], MAT.rsplit("/", 1)[0], unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(mat)
    col = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(*COLOR, 1))
    rough = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 150)
    rough.set_editor_property("r", 1.0)
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    return mat


def main():
    if not OBJ.exists():
        raise RuntimeError(f"{OBJ} ontbreekt: eerst build_karavaan_horizon.py")
    t = unreal.AssetImportTask()
    t.filename, t.destination_path, t.destination_name = str(OBJ), DEST, "SM_Karavaan_Bergen"
    t.automated, t.save, t.replace_existing = True, True, True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    mesh = eal.load_asset(f"{DEST}/SM_Karavaan_Bergen")
    if not mesh:
        raise RuntimeError(f"import mislukt: {list(t.imported_object_paths)}")
    # 2026-12-02: als Nanite ingelezen bleven er 265 van de 3328 punten over (reservemesh) en zweefde de ring; klein model,
    # dus geen Nanite
    ns = mesh.get_editor_property("nanite_settings")
    ns.set_editor_property("enabled", False)
    mesh.set_editor_property("nanite_settings", ns)
    mat = material()
    mesh.set_material(0, mat)
    eal.save_loaded_asset(mesh)
    b = mesh.get_bounding_box()
    log(f"mesh {b.min.x / 100:.0f}..{b.max.x / 100:.0f} m, z {b.min.z / 100:.0f}..{b.max.z / 100:.0f} m")

    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAP_PATH:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staat een onopgeslagen kaart open: niets geplaatst")
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    old = [a for a in eas.get_all_level_actors() if a.get_actor_label() == LABEL]
    old_pk = [a.get_package() for a in old]
    if old:
        eas.destroy_actors(old)
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0))
    a.set_actor_label(LABEL)
    a.set_folder_path("Lighting")
    smc = a.static_mesh_component
    smc.set_static_mesh(mesh)
    smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    smc.set_editor_property("cast_shadow", False)
    a.set_editor_property("is_spatially_loaded", False)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package()] + old_pk, False)
    log(f"geplaatst, opgeslagen {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
