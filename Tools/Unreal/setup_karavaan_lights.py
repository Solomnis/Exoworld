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
from karavaan_gebied1 import (BAD_C, BAD_Z, DORP_HUIZEN, KAMP_C, KAMP_Z, RIJK, RIJK_YAW, RIJK_Z, SERAI_C, SERAI_Z, SIZE,  # noqa: E402
                              local_to_area)

MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1"
TAG = "EWKaravaanLicht"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
# (naam, lokaal x, lokaal y, hoogte m, sterkte cd, bereik cm, kleur): badhuis lokaal (badhuis.py), yaw 0 = gebied-oost
# geler (2026-12-03): met het koele nachtfilter (EWNightCool) werd 255/170/110 roze-paars in de warme ruimte
LIGHTS = [("Bad_Kleed", -4.0, 0.0, 2.2, 6.0, 700.0, (255, 205, 140)),
          ("Bad_Warm", 3.2, 0.0, 2.4, 160.0, 700.0, (255, 192, 105)),
          ("Bad_Warm_Vloer", 3.2, 0.0, 0.4, 80.0, 450.0, (255, 165, 70)),   # gloed van de verwarmde vloer (2026-12-03)
          ("Bad_Stook", 6.0, 0.0, 0.7, 60.0, 450.0, (255, 120, 50))]


def log(m):
    unreal.log_warning(f"[EW] karavaanlicht: {m}")


def world(x, y, z_m):
    return unreal.Vector((x - SIZE / 2) * 100.0, -(y - SIZE / 2) * 100.0, z_m * 100.0)


# geler dan Hattem (255/142/40): met het koelere nachtfilter van het karavaanland (EWNightCool=2) werd dat roze op de leem
VUUR = unreal.Color(r=255, g=168, b=72, a=255)


def fire(name, loc, cd, radius, shadows):
    """Flakkerend vuurlicht (EWFireLight; brandt alleen als het donker wordt), zoals setup_hattem_lights.py."""
    fl = eas.spawn_actor_from_class(unreal.EWFireLight, loc)
    light = fl.get_editor_property("light")
    for prop, val in (("base_intensity", cd), ("flicker_amount", 0.2), ("jitter_cm", 2.0), ("attenuation_radius", radius),
                      ("cast_shadows", shadows), ("light_color", VUUR)):
        light.set_editor_property(prop, val)
    fl.set_actor_label(f"Licht_{name}")
    fl.set_folder_path("Lighting/Karavaan")
    fl.set_editor_property("tags", [unreal.Name(TAG)])
    return fl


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
    # olielampjes op de banken van het badhuis (2026-12-03, verfijnen): aardewerk lampje + klein flakkerend licht
    lamp = unreal.load_asset("/Game/Exoworld/Era1500/Architecture/SM_K_Olielamp")
    for k, (lx, ly) in enumerate(((-4.6, 1.9), (-3.4, -1.9), (2.6, 1.9), (3.9, 1.9), (3.4, -1.9))):
        if lamp:
            m = eas.spawn_actor_from_class(unreal.StaticMeshActor, world(BAD_C[0] + lx, BAD_C[1] + ly, BAD_Z + 0.45),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=(k * 67) % 360))
            m.static_mesh_component.set_static_mesh(lamp)
            m.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            m.set_actor_label(f"Licht_Olielamp{k}")
            m.set_folder_path("Lighting/Karavaan")
            m.set_editor_property("tags", [unreal.Name(TAG)])
            made.append(m)
        made.append(fire(f"Olielamp{k}_Vlam", world(BAD_C[0] + lx, BAD_C[1] + ly, BAD_Z + 0.65), 9.0, 400.0, False))
    # De Drie Lantaarns (2026-12-03): twee lantaarnpalen buiten naast de poort, een binnen; branden als het donker wordt
    lantern = unreal.load_asset("/Game/Exoworld/Era1500/Props/SM_Prop_Lantaarn")   # arm naar +X, vlam x 0,5 / z 2,62
    gy = SERAI_C[1] - 20.0
    for k, (lx, ly, yaw) in enumerate(((SERAI_C[0] - 5.5, gy - 2.0, 0.0), (SERAI_C[0] + 5.5, gy - 2.0, 180.0),
                                       (SERAI_C[0] - 3.0, gy + 3.5, 0.0))):
        if lantern:
            pole = eas.spawn_actor_from_class(unreal.StaticMeshActor, world(lx, ly, SERAI_Z),
                                              unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            pole.static_mesh_component.set_static_mesh(lantern)
            pole.set_actor_label(f"Licht_Lantaarn{k}_Paal")
            pole.set_folder_path("Lighting/Karavaan")
            pole.set_editor_property("tags", [unreal.Name(TAG)])
            made.append(pole)
        fx = lx + (0.5 if yaw == 0.0 else -0.5)
        made.append(fire(f"Lantaarn{k}", world(fx, ly, SERAI_Z + 2.55), 28.0, 1400.0, True))   # serai v05: was 8 cd / 9 m
    # serai v05 (2026-12-03): 's avonds leeft de serai: lamp in de poortdoorgang, vuurkorf bij de waterbak,
    # olielampjes in de kamers van de bewoners (licht valt uit de bogen)
    made.append(fire("Serai_Poortlamp", world(SERAI_C[0], SERAI_C[1] - 19.0, SERAI_Z + 3.2), 18.0, 1100.0, False))
    korf = unreal.load_asset("/Game/Exoworld/Era1500/Props/SM_Prop_Vuurkorf")
    kx, ky = SERAI_C[0] + 2.6, SERAI_C[1] + 2.4
    if korf:
        m = eas.spawn_actor_from_class(unreal.StaticMeshActor, world(kx, ky, SERAI_Z))
        m.static_mesh_component.set_static_mesh(korf)
        m.set_actor_label("Licht_Serai_Vuurkorf")
        m.set_folder_path("Lighting/Karavaan")
        m.set_editor_property("tags", [unreal.Name(TAG)])
        made.append(m)
    made.append(fire("Serai_Vuurkorf_Vlam", world(kx, ky, SERAI_Z + 1.1), 45.0, 1600.0, True))
    # serai v10 (2026-12-03): fakkels langs de buitenmuur aan de poortkant, zodat de hele gevel 's avonds leeft
    fakkel = unreal.load_asset("/Game/Exoworld/Era1500/Props/SM_Prop_Fakkel")
    for k, dx in enumerate((-17.0, -11.0, 11.0, 17.0)):
        fx_, fy_ = SERAI_C[0] + dx, gy - 1.4
        if fakkel:
            m = eas.spawn_actor_from_class(unreal.StaticMeshActor, world(fx_, fy_, SERAI_Z))
            m.static_mesh_component.set_static_mesh(fakkel)
            m.set_actor_label(f"Licht_Serai_Fakkel{k}_Paal")
            m.set_folder_path("Lighting/Karavaan")
            m.set_editor_property("tags", [unreal.Name(TAG)])
            made.append(m)
        made.append(fire(f"Serai_Fakkel{k}", world(fx_, fy_, SERAI_Z + 2.6), 22.0, 1200.0, False))
    d = 20.0 - 1.2 - 2.5
    for side, k in (("N", 3), ("N", 1), ("N", 5), ("W", 0), ("W", 1), ("O", 2)):
        if side == "N":
            x, y = SERAI_C[0] - 13.2 + 4.4 * k, SERAI_C[1] + d + 1.0
        else:
            x, y = SERAI_C[0] + (d + 1.0 if side == "O" else -d - 1.0), SERAI_C[1] - 11.0 + 4.4 * k
        made.append(fire(f"Serai_Kamer_{side}{k}", world(x, y, SERAI_Z + 1.1), 6.0, 700.0, False))
    # dorp: zacht lampje achter de deur van ongeveer een op de drie huizen (olielamp binnen)
    for i, (x, y, t, z, yaw, row) in enumerate(DORP_HUIZEN):
        if i % 3:
            continue
        dx, dy = local_to_area(x, y, yaw, -1.2 if t == "A" else -0.9, -1.2)
        made.append(fire(f"Dorp{i}", world(dx, dy, z + 1.3), 3.0, 600.0, False))
    # rijke huizen: licht in de galerij (talar)
    for i, ((x, y), z, yaw) in enumerate(zip(RIJK, RIJK_Z, RIJK_YAW)):
        gx, gy2 = local_to_area(x, y, yaw, 0.0, 3.0)
        made.append(fire(f"Rijk{i}", world(gx, gy2, z + 2.6), 6.0, 900.0, False))
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made] + old_pk, False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"{len(old)} oude weg, {len(made)} lampjes geplaatst, opgeslagen {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
