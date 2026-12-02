"""Lichtjes in karavaanland, gebied 1 (2026-12-02, verfijnronde): warme gloed in het badhuis (binnen was alleen blauw
hemellicht door de daklichten). Losse actors met tag EWKaravaanLicht; opnieuw draaien vervangt ze. Na
setup_karavaan_map.py --rebuild opnieuw draaien. Sterktes zijn speelwaarden ❓.

  py "<repo>/Tools/Unreal/setup_karavaan_lights.py"
"""
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "Tools/Terrain"))
from karavaan_gebied1 import BAD_C, BAD_Z, KAMP_C, KAMP_Z, SIZE  # noqa: E402

MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1"
TAG = "EWKaravaanLicht"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
# (naam, lokaal x, lokaal y, hoogte m, sterkte cd, bereik cm, kleur): badhuis lokaal (badhuis.py), yaw 0 = gebied-oost
LIGHTS = [("Bad_Kleed", -4.0, 0.0, 2.2, 6.0, 700.0, (255, 196, 140)),
          ("Bad_Warm", 3.2, 0.0, 2.4, 40.0, 700.0, (255, 170, 110)),
          ("Bad_Stook", 6.0, 0.0, 0.7, 60.0, 450.0, (255, 120, 50))]


def log(m):
    unreal.log_warning(f"[EW] karavaanlicht: {m}")


def world(x, y, z_m):
    return unreal.Vector((x - SIZE / 2) * 100.0, -(y - SIZE / 2) * 100.0, z_m * 100.0)


def main():
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAP_PATH:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    wpl = unreal.WorldPartitionBlueprintLibrary
    wpl.load_actors([d.guid for d in wpl.get_actor_descs()])
    old = [a for a in eas.get_all_level_actors() if a.actor_has_tag(TAG)]
    old_pk = [a.get_package() for a in old]
    if old:
        eas.destroy_actors(old)
    made = []
    for name, lx, ly, h, cd, rad, col in LIGHTS:
        # lokaal y -> gebied y: de FBX-import spiegelt Y niet zichtbaar (symmetrisch genoeg); y = 0 voor alle lampjes
        a = eas.spawn_actor_from_class(unreal.PointLight, world(BAD_C[0] + lx, BAD_C[1] + ly, BAD_Z + h))
        a.set_actor_label(f"Licht_{name}")
        a.set_folder_path("Lighting/Karavaan")
        a.set_editor_property("tags", [unreal.Name(TAG)])
        lc = a.get_component_by_class(unreal.PointLightComponent)
        lc.set_mobility(unreal.ComponentMobility.MOVABLE)
        lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        lc.set_editor_property("intensity", cd)
        lc.set_editor_property("attenuation_radius", rad)
        lc.set_editor_property("light_color", unreal.Color(r=col[0], g=col[1], b=col[2], a=255))
        lc.set_editor_property("cast_shadows", False)
        made.append(a)
    # kampvuur van de rovers: flakkerend vuurlicht (zoals de vuurkorven in setup_npcs.py)
    fl = eas.spawn_actor_from_class(unreal.EWFireLight, world(KAMP_C[0], KAMP_C[1], KAMP_Z + 0.6))
    light = fl.get_editor_property("light")
    for prop, val in (("base_intensity", 20.0), ("flicker_amount", 0.3), ("jitter_cm", 4.0), ("attenuation_radius", 1400.0),
                      ("cast_shadows", True), ("light_color", unreal.Color(r=255, g=140, b=50, a=255))):
        light.set_editor_property(prop, val)
    fl.set_actor_label("Licht_Kampvuur")
    fl.set_folder_path("Lighting/Karavaan")
    fl.set_editor_property("tags", [unreal.Name(TAG)])
    made.append(fl)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made] + old_pk, False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"{len(old)} oude weg, {len(made)} lampjes geplaatst, opgeslagen {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
