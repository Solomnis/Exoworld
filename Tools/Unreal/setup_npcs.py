"""NPC's: BP_EW_NPC (kind van BP_ThirdPersonCharacter, AI-gestuurd, met UEWDailyRoutineComponent) en plaatsing op een kaart.

BP_EW_NPC erft alles van de speler (GASP-animatie, klimmen, uiterlijk-component), maar wordt door een AIController
bestuurd; AEWCharacter zet dan de interactie en de camera-rig uit. Het dagritme komt per geplaatste NPC uit NPCS.
De navmesh wordt alleen rond NPC's gebouwd (navigation invokers, DefaultEngine.ini); dit script zet een grote
NavMeshBoundsVolume op de kaart (altijd geladen).

Gebruik (editor dicht):
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_npcs.py --map proving --quit"
  --map proving | hattem   welke kaart (standaard proving = L_Proving_Flat, testopstelling)
Logregels: [EW] npc-setup: ...
"""
import sys

import unreal

ARGS = list(sys.argv)
NPC_DIR = "/Game/Exoworld/Shared/Characters/NPC"
NPC_BP = f"{NPC_DIR}/BP_EW_NPC"
PARENT_BP = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
MAPS = {"proving": "/Game/Exoworld/Maps/Debug/L_Proving_Flat", "hattem": "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"}
LABEL = "EWNPC_"
eal = unreal.EditorAssetLibrary
actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary

# Per kaart: (naam, uiterlijk (naam in de Appearance-lijst of -1), [(uur, x, y, z, activiteit), ...]) in cm.
NPCS = {
    "proving": [
        ("Testboer", "Taro", [(6.0, 1500, 1500, 100, "Werken"), (12.0, -1500, 1500, 100, "Eten"),
                              (13.0, 1500, -1500, 100, "Werken"), (19.0, -1500, -1500, 100, "Slapen")]),
        ("Testvrouw", "Ada", [(7.0, -1500, -1500, 100, "Markt"), (11.0, 1500, 1500, 100, "Kerk"),
                              (15.0, -1500, 1500, 100, "Thuis")]),
    ],
}


def log(msg):
    unreal.log_warning(f"[EW] npc-setup: {msg}")


def arg(name, default=None):
    if name in ARGS:
        i = ARGS.index(name)
        return ARGS[i + 1] if i + 1 < len(ARGS) else default
    return default


def ensure_npc_bp():
    if eal.does_asset_exist(NPC_BP):
        bp = eal.load_asset(NPC_BP)
    else:
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", eal.load_asset(PARENT_BP).generated_class())
        bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_EW_NPC", NPC_DIR, unreal.Blueprint, f)
        log("BP_EW_NPC aangemaakt")
    names = [str(sdl.get_variable_name(sdl.get_data(h))) for h in sds.k2_gather_subobject_data_for_blueprint(bp)]
    if "Routine" not in names:
        root = sds.k2_gather_subobject_data_for_blueprint(bp)[0]
        h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.EWDailyRoutineComponent,
                                                                      blueprint_context=bp))
        sds.rename_subobject(h, unreal.Text("Routine"))
        log("Routine-component toegevoegd")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.set_editor_property("auto_possess_ai", unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED)
    cdo.set_editor_property("auto_possess_player", unreal.AutoReceiveInput.DISABLED)
    cdo.set_editor_property("ai_controller_class", unreal.AIController)
    bp.modify()
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    return bp


def main():
    key = arg("--map", "proving")
    bp = ensure_npc_bp()
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    levels.load_level(MAPS[key])

    old = [a for a in actors_ss.get_all_level_actors() if a.get_actor_label().startswith(LABEL)]
    for a in old:
        actors_ss.destroy_actor(a)

    vol = actors_ss.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(0, 0, 0))
    vol.set_actor_label(f"{LABEL}NavBounds")
    vol.set_actor_scale3d(unreal.Vector(1500, 1500, 50))          # basisbrush 200 cm -> 3 x 3 km, 100 m hoog
    vol.set_folder_path("NPC")
    try:
        vol.set_editor_property("is_spatially_loaded", False)     # World Partition: altijd geladen
    except Exception as e:  # noqa: BLE001
        log(f"is_spatially_loaded niet te zetten: {e}")

    names = None
    n = 0
    for name, look, stops in NPCS.get(key, []):
        x, y, z = stops[0][1], stops[0][2], stops[0][3]
        npc = actors_ss.spawn_actor_from_class(bp.generated_class(), unreal.Vector(x, y, z + 100))
        npc.set_actor_label(f"{LABEL}{name}")
        npc.set_folder_path("NPC")
        app = npc.get_editor_property("appearance")
        if names is None:
            names = [str(a.get_editor_property("name")) for a in app.get_editor_property("appearances")]
        app.set_editor_property("default_appearance", names.index(look) if look in names else -1)
        routine = npc.get_component_by_class(unreal.EWDailyRoutineComponent)
        rs = []
        for hour, sx, sy, sz, act in stops:
            s = unreal.EWRoutineStop()
            s.set_editor_property("start_hour", hour)
            s.set_editor_property("location", unreal.Vector(sx, sy, sz))
            s.set_editor_property("activity", act)
            rs.append(s)
        routine.set_editor_property("stops", rs)
        n += 1
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"{key}: {n} NPC's geplaatst, navmesh-volume gezet, {len(old)} oude verwijderd (uiterlijken: {names})")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"fout: {e}")
    raise
finally:
    if "--quit" in ARGS:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
