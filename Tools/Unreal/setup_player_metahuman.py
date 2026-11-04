"""MetaHuman voor de speler: character-asset maken (of hergebruiken), vast lichaamstype zetten en assembleren.

Gebruik (editor dicht):
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_player_metahuman.py --body <EMetaHumanBodyType> [--rebuild] --quit"
  --body     naam uit EMetaHumanBodyType (zie MetaHumanSDK/MetaHumanBodyType.h); zonder: lichaam ongewijzigd
  --rebuild  character-asset opnieuw maken
Uitvoer: /Game/Exoworld/Shared/Characters/MetaHumans/MHC_Speler (character) en de geassembleerde blueprint +
meshes in /Game/Exoworld/Shared/Characters/MetaHumans/Speler (BuildMetaHuman, geoptimaliseerde pijplijn).
Logregels: [EW] metahuman: ...
"""
import sys

import unreal

DIR = "/Game/Exoworld/Shared/Characters/MetaHumans"
NAME = "MHC_Speler"
BUILD_DIR = f"{DIR}/Speler"
eal = unreal.EditorAssetLibrary


def log(msg):
    unreal.log_warning(f"[EW] metahuman: {msg}")


def arg(name, default=None):
    if name in sys.argv:
        i = sys.argv.index(name)
        return sys.argv[i + 1] if i + 1 < len(sys.argv) else default
    return default


def main():
    path = f"{DIR}/{NAME}"
    if "--rebuild" in sys.argv and eal.does_asset_exist(path):
        eal.delete_asset(path)
    if eal.does_asset_exist(path):
        character = eal.load_asset(path)
        log(f"{NAME} bestaat al")
    else:
        character = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            asset_name=NAME, package_path=DIR, asset_class=unreal.MetaHumanCharacter,
            factory=unreal.MetaHumanCharacterFactoryNew())
        log(f"{NAME} aangemaakt")

    body = arg("--body")
    if body:
        bt = getattr(unreal.MetaHumanBodyType, body.upper(), None)
        if bt is None:
            log(f"onbekend lichaamstype {body}; mogelijk: {[n for n in dir(unreal.MetaHumanBodyType) if n.isupper()]}")
        else:
            ok = unreal.EWEditorBlueprintLibrary.set_meta_human_fixed_body_type(character, bt)
            log(f"lichaamstype gezet: {ok}")
    eal.save_loaded_asset(character)

    sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    if not sub.try_add_object_to_edit(character):
        log("character kan niet bewerkt worden (al open?)")
        return
    try:
        log(f"kan bouwen: {sub.can_build_meta_human(character)}")
        params = unreal.MetaHumanCharacterEditorBuildParameters()
        params.pipeline_type = unreal.MetaHumanDefaultPipelineType.OPTIMIZED
        params.pipeline_quality = unreal.MetaHumanQualityLevel.MEDIUM
        params.absolute_build_path = BUILD_DIR
        params.common_folder_path = f"{DIR}/Common"
        params.enable_wardrobe_item_validation = False
        sub.build_meta_human(character=character, params=params)
        log("assembleren aangevraagd")
    finally:
        if sub.is_object_added_for_editing(character):
            sub.remove_object_to_edit(character)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    built = eal.list_assets(BUILD_DIR, recursive=True)
    log(f"klaar: {len(built)} assets in {BUILD_DIR}: {[p.split('/')[-1].split('.')[0] for p in built][:20]}")


try:
    main()
finally:
    if "--quit" in sys.argv:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
