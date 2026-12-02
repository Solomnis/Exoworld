"""Uiterlijk van één NPC op de kaart van Hattem omzetten (2026-12-02; eerst voor koster Jasper: had Ada, hij is een man).

  py "<repo>/Tools/Unreal/setup_npc_look.py" --npc Koster --look Taro [--check]

Zoekt het uiterlijk op naam in de lijst Appearances van die NPC (deel van de naam, hoofdletters maken niet uit) en zet
DefaultAppearance. Alleen die ene NPC verandert; de rest van zijn instellingen wordt vergeleken. Kleding komt later
(blok 1.4 e, eerst ontwerp laten zien). Logregels: [EW] uiterlijk: ...
"""
import sys

import unreal

MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
ARGS = list(sys.argv)
CHECK = "--check" in ARGS


def arg(name):
    return ARGS[ARGS.index(name) + 1] if name in ARGS and ARGS.index(name) + 1 < len(ARGS) else None


def log(m):
    unreal.log_warning(f"[EW] uiterlijk: {m}")


def main():
    who, look = arg("--npc"), arg("--look")
    if not who or not look:
        raise RuntimeError("gebruik: --npc <label zonder EWNPC_> --look <naam>")
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAP_PATH:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    found = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
             if a.get_actor_label() == f"EWNPC_{who}"]
    if len(found) != 1:
        raise RuntimeError(f"EWNPC_{who}: {len(found)}x gevonden; niets veranderd")
    npc = found[0]
    comp = npc.get_component_by_class(unreal.EWAppearanceComponent)
    names = [str(a.get_editor_property("name")) if hasattr(a, "get_editor_property") else str(a)
             for a in comp.get_editor_property("appearances")]
    hits = [i for i, n in enumerate(names) if look.lower() in n.lower()]
    now = comp.get_editor_property("default_appearance")
    log(f"{who}: uiterlijken {names}, nu {now} ({names[now] if 0 <= now < len(names) else '-'})")
    if len(hits) != 1:
        raise RuntimeError(f"'{look}' past op {len(hits)} uiterlijken; niets veranderd")
    if CHECK or now == hits[0]:
        log(f"{'controle' if CHECK else 'al goed'}: zou {now} -> {hits[0]} worden; niets veranderd")
        return
    feel = npc.get_component_by_class(unreal.EWFeelingsComponent)
    routine = npc.get_component_by_class(unreal.EWDailyRoutineComponent)
    before = (str(feel.get_editor_property("speaker_name")) if feel else "", [s.export_text() for s in routine.get_editor_property("stops")] if routine else [])
    npc.modify()
    comp.set_editor_property("default_appearance", hits[0])
    after = (str(feel.get_editor_property("speaker_name")) if feel else "", [s.export_text() for s in routine.get_editor_property("stops")] if routine else [])
    if before != after:
        raise RuntimeError("gevoelens of stops veranderden mee; niets opgeslagen (sluit zonder opslaan)")
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([npc.get_package()], False)
    log(f"{who}: {now} -> {hits[0]} ({names[hits[0]]}), opgeslagen {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
