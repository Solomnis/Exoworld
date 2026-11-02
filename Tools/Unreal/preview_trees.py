"""Zet alle geexporteerde PVE-bomen (SK_* in Vegetation/Trees) op een rij in L_Proving_Flat om ze te bekijken.
Niets wordt opgeslagen. Gebruik in de editor:  py @Tools/Unreal/preview_trees.py  (via -EWExec of de console)
De bomen staan op y = 6000 cm, x = 0, 2000, 4000 ...; camera's: zie [EW]-regels in het log.
"""
import sys

import unreal

FILTER = sys.argv[sys.argv.index("--filter") + 1] if "--filter" in sys.argv else ""   # bijv. --filter Test

BASE = "/Game/Exoworld/Era1500/Vegetation/Trees"
MAP = "/Game/Exoworld/Maps/Debug/L_Proving_Flat"

unreal.AssetRegistryHelpers.get_asset_registry().wait_for_completion()
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if unreal.EditorLevelLibrary.get_editor_world().get_path_name().split(".")[0] != MAP:
    les.load_level(MAP)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("EWPreview_"):
        eas.destroy_actor(a)

assets = sorted(a.package_name for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(BASE, False)
                if str(a.asset_class_path.asset_name) == "SkeletalMesh" and FILTER in str(a.asset_name))
for i, path in enumerate(assets):
    mesh = unreal.load_asset(str(path))
    loc = unreal.Vector(i * 2000.0, 6000.0, 0.0)
    actor = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, loc)
    actor.skeletal_mesh_component.set_skeletal_mesh_asset(mesh)
    actor.set_actor_label(f"EWPreview_{mesh.get_name()}")
    b = mesh.get_bounds()
    h = b.box_extent.z * 2
    unreal.log(f"[EW] preview {mesh.get_name()} op x={i * 2000}: hoogte {h / 100:.1f} m, breedte {b.box_extent.x * 2 / 100:.1f} m")
unreal.log(f"[EW] preview: {len(assets)} bomen geplaatst")
