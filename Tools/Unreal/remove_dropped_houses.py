"""Huizen weghalen die Tools/Blender/generators/hattem_houses.py (inmiddels) weglaat (huizen_v2.json "weggelaten").

Waarom (2026-11-21): setup_hattem_blockout.py slaat weggelaten panden over, maar alleen bij een volledige run (die zet
ook alle rekwisieten, poorten en boerderijen opnieuw). Dit script haalt alleen de actors `Huis_<id>` (map
Blockout/Huizen) van die panden weg, plus hun bouwset-houder `HuisKit_<id>` als die nog bestaat.

Gebruik (editor):  py "<repo>/Tools/Unreal/remove_dropped_houses.py" [--quit]
"""
import json
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
PLAN = REPO / "Art/Terrain/Hattem_1535/huizen_v2.json"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"


def main():
    actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world or world.get_path_name().split(".")[0] != MAP_PATH:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    wpl = getattr(unreal, "WorldPartitionBlueprintLibrary", None)
    if wpl:
        keep = ("StaticMeshActor", "ModularBuilding")
        wpl.load_actors([d.guid for d in wpl.get_actor_descs()
                         if any(k in str(getattr(d, "native_class", "")) + str(getattr(d, "actor_class", "")) for k in keep)])
    weg = set(json.loads(PLAN.read_text(encoding="utf-8")).get("weggelaten", []))
    labels = {f"Huis_{i}" for i in weg} | {f"HuisKit_{i}" for i in weg}
    old = [a for a in actors_ss.get_all_level_actors() if a.get_actor_label() in labels]
    if old:
        names = sorted(a.get_actor_label() for a in old)
        actors_ss.destroy_actors(old)
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        unreal.log_warning(f"[EW] weggelaten huizen: {len(old)} actors verwijderd: {', '.join(names)}")
    else:
        unreal.log_warning(f"[EW] weggelaten huizen: niets te doen ({len(weg)} panden weggelaten, geen actors meer)")
    if "--quit" in sys.argv:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


main()
