"""Fruitbomen in de boomvakken van de rijke huizen (2026-12-02, verfijnen 2.4). Appelboom uit Hattem (SK_Appel_A/B, PVE
met wind), kleiner geschaald; appels groeien ook in de Zagros. Eén EWScatterCell per huis (label EWKHofbomen_<i>);
opnieuw draaien vervangt ze. Na setup_karavaan_map.py --rebuild opnieuw draaien. Logregels: [EW] hofbomen: ...

  py "<repo>/Tools/Unreal/setup_karavaan_hofbomen.py"
"""
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "Tools/Terrain"))
from karavaan_gebied1 import RIJK, RIJK_YAW, RIJK_Z, SIZE, height, local_to_area  # noqa: E402

MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1"
TREES = "/Game/Exoworld/Era1500/Vegetation/Trees"
WIND = "/Game/Exoworld/Shared/Vegetation/DA_EW_Wind_Bomen"
BEDS = [(-3.2, -0.7), (3.2, -0.7)]                   # boomvakken in rijkhuis.py (Blender, m)
# boomgaard voor de muur, aan de dalkant naast de poort (2026-12-03, PLAN: rijke huizen met tuinen); x wordt gespiegeld
# bij het gespiegelde huis (1), zodat de bomen niet voor de poort staan
GAARD = [(1.5, -10.5), (4.5, -11.5), (7.0, -10.0)]
SCALE = 0.6                                          # ❓ speelwaarde: hof van 10 x 8 m
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(m):
    unreal.log_warning(f"[EW] hofbomen: {m}")


def main():
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAP_PATH:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    wpl = unreal.WorldPartitionBlueprintLibrary
    wpl.load_actors([d.guid for d in wpl.get_actor_descs()])
    old = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("EWKHofbomen_")]
    pk = [a.get_package() for a in old]
    if old:
        eas.destroy_actors(old)
    wind = unreal.load_asset(WIND)
    made = []
    for i, ((cx, cy), z, yaw) in enumerate(zip(RIJK, RIJK_Z, RIJK_YAW)):
        o = unreal.Vector((cx - SIZE / 2) * 100.0, -(cy - SIZE / 2) * 100.0, z * 100.0)
        cell = eas.spawn_actor_from_class(unreal.EWScatterCell, o)
        cell.set_actor_location(o, False, False)
        cell.set_actor_label(f"EWKHofbomen_{i}")
        cell.set_folder_path("Rijk")
        cell.set_editor_property("wind_provider", wind)
        batches = []
        spots = BEDS + [((-gx if i == 1 else gx), gy) for gx, gy in GAARD]
        for k, (bx, by) in enumerate(spots):
            ax, ay = local_to_area(cx, cy, yaw, bx, by)
            mesh = unreal.load_asset(f"{TREES}/SK_Appel_{'AB'[(i + k) % 2]}")
            b = unreal.EWScatterBatch()
            b.set_editor_property("mesh", mesh)
            b.set_editor_property("wind", True)
            b.set_editor_property("collision", True)
            b.set_editor_property("trunk_radius", 22.0 * SCALE)
            b.set_editor_property("trunk_height", 250.0 * SCALE)
            b.set_editor_property("transforms", [unreal.Transform(
                unreal.Vector((ax - SIZE / 2) * 100.0 - o.x, -(ay - SIZE / 2) * 100.0 - o.y,
                              25.0 if k < 2 else (height(ax, ay) - z) * 100.0 - 10.0),   # boomgaard: op het echte land
                unreal.Rotator(0, 0, (i * 70 + k * 130) % 360), unreal.Vector(*([SCALE * (1.0 if k < 2 else 1.25)] * 3)))])
            batches.append(b)
        cell.set_editor_property("batches", batches)
        made.append(cell)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made] + pk, False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"{len(old)} oude weg, {len(made)} huizen met 2 hofbomen en 3 in de boomgaard, opgeslagen {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
