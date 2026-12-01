"""Zet het standaarduiterlijk van de SPELER zonder de NPC's te veranderen (2026-12-01, Jeremy).

  py "<pad>/setup_default_appearance.py" --report <bestand.json>   alleen kijken: blueprints en alle NPC's op de kaart
  py "<pad>/setup_default_appearance.py" --set JeremyTest          speler omzetten, kind-blueprints houden hun waarde

Reden: BP_EW_NPC is een kind van BP_ThirdPersonCharacter en Unreal bewaart alleen afwijkingen. Een NPC met dezelfde
waarde als zijn blueprint (0 = Taro) heeft niets opgeslagen; verandert alleen de ouder, dan verandert zo'n NPC mee.
Daarom krijgen de kind-blueprints hun oude waarde NA de ouder: dan is die een afwijking en wordt ze wel opgeslagen.
Werkwijze: --report, back-up van de blueprints, --set, editor herstarten, weer --report en de bestanden vergelijken.
Alleen de blueprints worden opgeslagen, geen kaart of NPC. Logregels: [EW] standaard: ...
"""
import json
import sys

import unreal

ARGS = list(sys.argv)
PLAYER_BP = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
eal = unreal.EditorAssetLibrary


def log(m):
    unreal.log_warning(f"[EW] standaard: {m}")


def component(bp):
    return unreal.get_default_object(bp.generated_class()).get_editor_property("appearance")


def children():
    """Alle blueprints (ook kleinkinderen) die van de speler-blueprint afstammen, ouders eerst."""
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    reg.wait_for_completion()
    data = reg.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine", "Blueprint"), True)
    parents = {str(d.package_name): str(d.get_tag_value("ParentClass") or "") for d in data}
    found, todo = [], [PLAYER_BP]
    while todo:
        cur = todo.pop(0)
        for path, parent in sorted(parents.items()):
            if f"{cur}." in parent and path not in found:
                found.append(path)
                todo.append(path)
    return found


def report(path):
    out = {"blueprints": {}, "npcs": {}}
    for p in [PLAYER_BP] + children():
        c = component(eal.load_asset(p))
        out["blueprints"][p] = [c.get_editor_property("default_appearance"),
                                [str(a.get_editor_property("name")) for a in c.get_editor_property("appearances")],
                                [a.export_text() for a in c.get_editor_property("appearances")]]
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world.get_path_name().split(".")[0] != MAP_PATH:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_component_by_class(unreal.EWDailyRoutineComponent):
            out["npcs"][f"{a.get_actor_label()}|{a.get_name()}"] = \
                a.get_editor_property("appearance").get_editor_property("default_appearance")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    counts = {}
    for v in out["npcs"].values():
        counts[v] = counts.get(v, 0) + 1
    for p, (v, names, _) in out["blueprints"].items():
        log(f"{p.split('/')[-1]}: standaard {v} van {names}")
    log(f"{len(out['npcs'])} NPC's, uiterlijk -> aantal: {counts}")


def set_default(name):
    player = eal.load_asset(PLAYER_BP)
    comp = component(player)
    names = [str(a.get_editor_property("name")) for a in comp.get_editor_property("appearances")]
    if name not in names:
        raise RuntimeError(f"{name} staat niet in {names}: niets veranderd")
    kids = [(p, eal.load_asset(p)) for p in children()]
    if not kids:
        raise RuntimeError("geen kind-blueprints gevonden (BP_EW_NPC hoort erbij): niets veranderd")
    before = {p: component(bp).get_editor_property("default_appearance") for p, bp in kids}
    old = comp.get_editor_property("default_appearance")
    comp.set_editor_property("default_appearance", names.index(name))
    player.modify()
    ok = eal.save_loaded_asset(player, only_if_is_dirty=False)
    log(f"speler: {old} -> {comp.get_editor_property('default_appearance')} ({name}), opgeslagen {ok}")
    for p, bp in kids:
        c = component(bp)
        c.set_editor_property("default_appearance", before[p])
        bp.modify()
        ok = eal.save_loaded_asset(bp, only_if_is_dirty=False)
        log(f"{p.split('/')[-1]}: blijft {c.get_editor_property('default_appearance')} (was {before[p]}), opgeslagen {ok}")


try:
    if "--report" in ARGS:
        report(ARGS[ARGS.index("--report") + 1])
    elif "--set" in ARGS:
        set_default(ARGS[ARGS.index("--set") + 1])
    else:
        log("geef --report <bestand> of --set <naam>")
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
