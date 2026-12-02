"""Koster Jasper staat in de kerk bij zijn eigen tafel (2026-12-02, roadmap blok 1.4 e / 1.5).

  py "<repo>/Tools/Unreal/setup_koster_spot.py" [--check]

Reden: zijn kerkstops lagen op een kerkgangerplek (u 2,2 v 4,1) vlak voor de muur van het koor; hij stond met zijn gezicht
naar de muur (`docs/lookdev/koster_jasper_taro.jpg`). Nu: voor de tafel van de koster (setup_church_koster.py, u -21,0
v -5,4), kijkend naar de tafel. Past bij zijn profiel (eerst in de kerk, blijft om te vegen). Alleen de locatie en het
kijkpunt van zijn kerk- en misstops op de oude plek veranderen; de rest wordt vergeleken. Logregels: [EW] kosterplek: ...
"""
import math
import sys

import unreal

CHECK = "--check" in sys.argv
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
CHURCH = "SM_Kerk_Hattem_Hol"
FLOOR = 12.6
OLD = (2.2, 4.1)                                    # (u, v) kerkgangerplek uit setup_church_inside.py
TABLE = (-21.0, -5.4)                               # tafel van de koster (setup_church_koster.py)
STAND = (-20.25, -5.4)                              # 0,75 m oostelijk van het midden: voor de tafel
ACTS = ("Kerk", "Mis")


def log(m):
    unreal.log_warning(f"[EW] kosterplek: {m}")


def main():
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAP_PATH:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    church = [a for a in actors if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh
              and a.static_mesh_component.static_mesh.get_name() == CHURCH]
    npc = [a for a in actors if a.get_actor_label() == "EWNPC_Koster"]
    if len(church) != 1 or len(npc) != 1:
        raise RuntimeError(f"kerk {len(church)}x, koster {len(npc)}x gevonden; niets veranderd")
    tf = church[0].get_actor_transform()

    def place(u, v, up):
        return unreal.MathLibrary.transform_location(tf, unreal.Vector(u * 100.0, -v * 100.0, up))

    old = place(*OLD, 0.0)
    c = npc[0].get_component_by_class(unreal.EWDailyRoutineComponent)
    stops = list(c.get_editor_property("stops"))
    idx = [i for i, s in enumerate(stops) if str(s.get_editor_property("activity")) in ACTS
           and math.hypot(s.get_editor_property("location").x - old.x, s.get_editor_property("location").y - old.y) < 60.0]
    log(f"stops op de oude plek: {[(round(stops[i].get_editor_property('start_hour'), 2), str(stops[i].get_editor_property('activity')), stops[i].get_editor_property('days')) for i in idx]}")
    if not idx:
        log("niets te doen")
        return
    z = stops[idx[0]].get_editor_property("location").z - tf.translation.z
    new = place(*STAND, z)
    look = place(*TABLE, FLOOR + 80.0)
    log(f"nieuw {new.x:.0f} {new.y:.0f} {new.z:.0f}, kijkt naar {look.x:.0f} {look.y:.0f} {look.z:.0f}")
    if CHECK:
        log("controle: niets veranderd")
        return
    before = [s.export_text() for s in stops]
    for i in idx:
        s = stops[i]
        s.set_editor_property("location", new)
        s.set_editor_property("look_at", look)
        stops[i] = s
    npc[0].modify()
    c.set_editor_property("stops", stops)
    after = [s.export_text() for s in c.get_editor_property("stops")]
    if len(after) != len(before) or any(after[i] != before[i] for i in range(len(before)) if i not in idx):
        raise RuntimeError("een andere stop veranderde mee; niets opgeslagen (sluit zonder opslaan)")
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([npc[0].get_package()], False)
    log(f"{len(idx)} stops verplaatst, opgeslagen {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
