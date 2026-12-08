"""Alleen de grass maps van Hadem 1535 opnieuw bouwen en opslaan (order 002, 2026-12-08).

Waarom los van setup_landscape_material.py: dat script bouwt eerst het hele landschapsmateriaal opnieuw (crashte 2x, GPU)
en daarna pas de grass maps. Na alleen een nieuw masker (bv. het veerpad VEERPAD_HQ01) is dit genoeg: in het spel stond
anders het oude gras/riet midden op het pad (`docs/orders/002/v09_pad_gras_*.jpg`); grass.FlushCache in het spel haalt
dan al het gras weg (het spel bouwt het niet zelf, het gebruikt de opgeslagen grass maps).

Met EW_REIMPORT=landmask_4096 eerst het masker opnieuw inlezen (instellingen van het asset blijven).
Gebruik: in de editor (Unreal MCP / Python-console) of
    UnrealEditor.exe ExoWorld.uproject -ExecutePythonScript="<pad>/rebuild_grass_hattem.py" (sluit de editor na afloop
    als de omgevingsvariabele EW_QUIT=1 staat).
"""
import os

import unreal

MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
REPO = os.path.abspath(unreal.Paths.project_dir())   # __file__ bestaat niet altijd bij -ExecutePythonScript
TEX_DIR = "/Game/Exoworld/Era1500/Textures"


def reimport_masks(names):
    """Maskers opnieuw inlezen met de bestaande instellingen (BC7, never_stream...) van het asset; materiaal blijft."""
    tasks = []
    for name in names:
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", os.path.join(REPO, "Art", "Terrain", "Hattem_1535", f"{name}.png"))
        t.set_editor_property("destination_path", TEX_DIR)
        t.set_editor_property("destination_name", name)
        t.set_editor_property("replace_existing", True)
        t.set_editor_property("replace_existing_settings", False)
        t.set_editor_property("automated", True)
        t.set_editor_property("save", True)
        tasks.append(t)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    for t in tasks:
        unreal.log_warning(f"[EW] masker opnieuw ingelezen: {list(t.get_editor_property('imported_object_paths'))}")


def main():
    # EW_REIMPORT=landmask_4096[,landmask3_4096] : eerst deze maskers opnieuw inlezen (na build_hattem_landmask.py)
    names = [n for n in os.environ.get("EW_REIMPORT", "").split(",") if n]
    if names:
        reimport_masks(names)
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world or world.get_path_name().split(".")[0] != MAP_PATH:
        levels.load_level(MAP_PATH)
    # alle landschapsdelen laden (zoals setup_landscape_material.py), anders worden alleen de geladen delen herbouwd
    wpl = unreal.WorldPartitionBlueprintLibrary
    guids = [d.guid for d in wpl.get_actor_descs() if "Landscape" in str(getattr(d, "native_class", ""))]
    if guids:
        wpl.load_actors(guids)
    n = unreal.EWEditorBlueprintLibrary.rebuild_landscape_grass_maps()
    unreal.log_warning(f"[EW] grass maps opnieuw gebouwd ({n} proxies, {len(guids)} landschapsdelen geladen)")
    ok = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log_warning(f"[EW] grass maps opgeslagen: {ok}")


main()
if os.environ.get("EW_QUIT") == "1":
    unreal.SystemLibrary.quit_editor()
