"""Draaiende slagboomen (AEWTurnBar) bij de poorten op L_Hattem_1535 (2026-12-01).

  py "<repo>/Tools/Unreal/setup_hattem_turnbars.py"

Zet per "SM_Poort_Slagboom" uit Art/Terrain/Hattem_1535/bridges.json (outworks) een AEWTurnBar met
SM_Poort_Slagboom_Boom op dezelfde plek en met dezelfde stand. De palen (SM_Poort_Slagboom) blijven van
setup_hattem_walls.py. Eerst: gate_surrounds_1535.py, export.py en import_assets.py --filter SM_Poort_Slagboom.
Raakt alleen eigen actors aan (label EWTurnBar_...): een bestaande wordt bijgewerkt in plaats van vervangen, zodat de
naam in savegames gelijk blijft. Slaat alleen de slagboomen op. Logregels: [EW] slagboom: ...
"""
import json
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
MESH = "/Game/Exoworld/Era1500/Architecture/SM_Poort_Slagboom_Boom"
ORIGIN_RD = (201330.0, 498760.0)
LABEL = "EWTurnBar_"


def log(msg):
    unreal.log_warning(f"[EW] slagboom: {msg}")


def main():
    eal = unreal.EditorAssetLibrary
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    mesh = eal.load_asset(MESH)
    if mesh is None:
        raise RuntimeError(f"{MESH} ontbreekt (eerst importeren)")
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world or world.get_path_name().split(".")[0] != MAP_PATH:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    # World Partition: bestaande slagboomen in niet-geladen cellen eerst laden, anders komen er dubbele bij
    wpl = unreal.WorldPartitionBlueprintLibrary
    guids = [d.guid for d in wpl.get_actor_descs()
             if "EWTurnBar" in str(getattr(d, "native_class", "")) or "EWTurnBar" in str(getattr(d, "actor_class", ""))]
    if guids:
        wpl.load_actors(guids)
    old = {a.get_actor_label(): a for a in actors.get_all_level_actors() if isinstance(a, unreal.EWTurnBar)}
    log(f"{len(old)} bestaande gevonden")

    works = json.loads((REPO / "Art/Terrain/Hattem_1535/bridges.json").read_text(encoding="utf-8"))["outworks"]
    done = []
    for o in works:
        if o["asset"] != "SM_Poort_Slagboom":
            continue
        loc = unreal.Vector((o["rd"][0] - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - o["rd"][1]) * 100.0, o["z"] * 100.0)
        rot = unreal.Rotator(0.0, 0.0, -o["yaw_rd"])
        label = LABEL + o["id"]
        bar = old.get(label)
        if bar:
            bar.set_actor_location_and_rotation(loc, rot, False, False)
        else:
            bar = actors.spawn_actor_from_class(unreal.EWTurnBar, loc, rot)
            bar.set_actor_label(label)
            bar.set_folder_path("Blockout/Poorten")
        bar.set_editor_property("bar_mesh", mesh)
        done.append(bar)
        log(f"{label}: {loc.x:.0f} {loc.y:.0f} {loc.z:.0f}, yaw {-o['yaw_rd']:.1f}")
    packages = [b.get_package() for b in done]
    log(f"{len(done)} geplaatst, opgeslagen: {unreal.EditorLoadingAndSavingUtils.save_packages(packages, False)}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
