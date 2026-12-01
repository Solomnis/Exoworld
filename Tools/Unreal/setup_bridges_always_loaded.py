"""Bruggen van Hattem 1535 altijd geladen (2026-12-01).

  py "<repo>/Tools/Unreal/setup_bridges_always_loaded.py" [--check] [--terug]

Reden: het landschap is altijd geladen (setup_hattem_horizon.py), dus NPC's ver van de speler gaan niet meer in de
zweefstand en lopen echt. Bruggen werden alleen dichtbij geladen: met de speler bij de kerk (~300 m) liepen dorpelingen bij de Dorppoort
door de droge bodem en langs de gracht heen en weer; met de camera bij de brug staken ze gewoon over. Zes bruggen van 4.000-6.500
punten. --terug zet ze weer op alleen dichtbij. Alleen de bruggen worden opgeslagen. Wordt een brug opnieuw geplaatst, draai dit
dan opnieuw. Logregels: [EW] bruggen: ...
"""
import sys

import unreal

CHECK, BACK = "--check" in sys.argv, "--terug" in sys.argv
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
NAMES = {"Brug_Dijkpoort", "Brug_Dorppoort", "Brug_Dorppoort_Buiten", "Brug_Hoenwaard", "Brug_Kasteel", "Brug_Nieuwstadpoort"}


def log(m):
    unreal.log_warning(f"[EW] bruggen: {m}")


def main():
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAP_PATH:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAP_PATH:
        raise RuntimeError("Hattem openen mislukt")
    wpl = unreal.WorldPartitionBlueprintLibrary
    res = wpl.get_actor_descs()
    wpl.load_actors([d.guid for d in (res[1] if isinstance(res, tuple) else res) if str(d.label) in NAMES])
    found = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
             if a.get_actor_label() in NAMES and isinstance(a, unreal.StaticMeshActor)]
    if len(found) != len(NAMES) or {a.get_actor_label() for a in found} != NAMES:
        raise RuntimeError(f"bruggen kloppen niet: {sorted(a.get_actor_label() for a in found)}; niets veranderd")
    todo = [a for a in found if a.get_editor_property("is_spatially_loaded") != BACK]
    log(f"{len(found)} bruggen, {len(todo)} te veranderen naar {'alleen dichtbij' if BACK else 'altijd geladen'}")
    if CHECK or not todo:
        log("niets veranderd")
        return
    for a in todo:
        a.modify()
        a.set_editor_property("is_spatially_loaded", BACK)
    bad = [a.get_actor_label() for a in todo if a.get_editor_property("is_spatially_loaded") != BACK]
    if bad:
        raise RuntimeError(f"niet te zetten op {bad}; niets opgeslagen (sluit zonder opslaan)")
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in todo], False)
    log(f"{len(todo)} bruggen aangepast, opgeslagen: {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
