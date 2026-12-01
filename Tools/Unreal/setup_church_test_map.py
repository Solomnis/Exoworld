"""Maakt de losse testkaart L_Test_Kerk met de proefkerk (SM_KerkProef) en een test-NPC (2026-12-01).

  py "<pad>/setup_church_test_map.py" [--hol] [--rebuild]

Eerst: church_interior_test.py -- --out <map> --asset Art/Blender/Shared/Debug/KerkProef.blend, dan
Export-BlenderAssets.ps1 -Path <die blend> en import_assets.py --filter KerkProef. Raakt Hattem en L_Proving_Flat niet
aan. Een bestaande testkaart blijft staan, tenzij --rebuild (dan wordt alleen deze kaart leeggemaakt).
Met --hol: kaart L_Test_Kerk_Hol met SM_Kerk_Hattem_Hol (hattem_church_hollow.py -- --out
Art/Blender/Shared/Debug/Hattem_Kerk_Hol.blend, exporteren, import_assets.py --filter Kerk_Hattem_Hol) en een belichting
die zich aanpast (anders is het binnen zwart). Dat is niet de belichting van Hattem.
De NPC loopt: 7 uur buiten, 8 uur koor, 9 uur noordkapel, 10 uur zuidkapel, 11 uur buiten (ew.Time <uur> 1).
Logregels: [EW] kerkkaart: ...
"""
import sys
from pathlib import Path

import unreal

HOL = "--hol" in sys.argv
MAP_PATH = "/Game/Exoworld/Maps/Debug/" + ("L_Test_Kerk_Hol" if HOL else "L_Test_Kerk")
MESH = "/Game/Exoworld/Shared/Debug/" + ("SM_Kerk_Hattem_Hol" if HOL else "SM_KerkProef")
GROUND_MAT = "/Game/Exoworld/Shared/Debug/Materials/M_Debug_Grid"
NPC_BP = "/Game/Exoworld/Shared/Characters/NPC/BP_EW_NPC"
EXPECTED_UCX = 159 if HOL else 44
# (uur, u, v) in meters, zoals TARGETS in church_interior_test.py; Unreal: X = u * 100, Y = -v * 100
STOPS = [(7.0, -9.25, -12.0), (8.0, 12.0, -0.1), (9.0, 11.0, 7.8), (10.0, 13.0, -8.5), (11.0, -9.25, -12.0)]
ARGS = list(sys.argv)
eal = unreal.EditorAssetLibrary
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def log(m):
    unreal.log_warning(f"[EW] kerkkaart: {m}")


def spawn(cls, label, loc=(0, 0, 0), pitch=0.0, yaw=0.0):
    a = actors.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    a.set_actor_label(label)
    return a


def main():
    mesh = eal.load_asset(MESH)
    if not mesh:
        raise RuntimeError(f"{MESH} ontbreekt: eerst exporteren en importeren")
    geom = mesh.get_editor_property("body_setup").get_editor_property("agg_geom")
    n = {k: len(geom.get_editor_property(k)) for k in ("convex_elems", "box_elems", "sphere_elems", "sphyl_elems")}
    slots = {str(m.material_slot_name): (m.material_interface.get_name() if m.material_interface else None)
             for m in mesh.static_materials}
    log(f"materialen: {slots}")
    log(f"botsing van {MESH.split('/')[-1]}: {n}")
    if sum(n.values()) != EXPECTED_UCX:
        raise RuntimeError(f"{EXPECTED_UCX} botsingsvormen verwacht: kaart niet gemaakt")

    umap = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())) / (MAP_PATH[6:] + ".umap")
    if umap.exists() or eal.does_asset_exist(MAP_PATH):
        if "--rebuild" not in ARGS:
            log("kaart bestaat al; niets veranderd (gebruik --rebuild)")
            return
        if not levels.load_level(MAP_PATH):
            raise RuntimeError("kaart openen mislukt")
    elif not levels.new_level(MAP_PATH):
        raise RuntimeError("kaart maken mislukt")
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world.get_path_name().split(".")[0] != MAP_PATH:      # nooit een andere kaart leegmaken of opslaan
        raise RuntimeError(f"verkeerde kaart open: {world.get_path_name()}")
    actors.destroy_actors([a for a in actors.get_all_level_actors() if not isinstance(a, unreal.WorldSettings)])

    ground = spawn(unreal.StaticMeshActor, "Grond")
    ground.static_mesh_component.set_static_mesh(eal.load_asset("/Engine/BasicShapes/Plane"))
    ground.static_mesh_component.set_material(0, eal.load_asset(GROUND_MAT))
    ground.set_actor_scale3d(unreal.Vector(200, 200, 1))     # 200 x 200 m
    church = spawn(unreal.StaticMeshActor, "KerkProef")
    church.static_mesh_component.set_static_mesh(mesh)

    sun = spawn(unreal.DirectionalLight, "Sun", (0, 0, 3000), pitch=-55.0, yaw=-60.0)
    c = sun.get_component_by_class(unreal.DirectionalLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property("atmosphere_sun_light", True)
    c.set_editor_property("intensity", 100000.0)
    spawn(unreal.SkyAtmosphere, "SkyAtmosphere")
    sky = spawn(unreal.SkyLight, "SkyLight", (0, 0, 3000)).get_component_by_class(unreal.SkyLightComponent)
    sky.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky.set_editor_property("real_time_capture", True)
    ppv = spawn(unreal.PostProcessVolume, "PostProcess_Global")
    ppv.set_editor_property("unbound", True)
    pps = ppv.get_editor_property("settings")                # zelfde vaste belichting als L_Proving_Flat
    exposure = (("auto_exposure_method", unreal.AutoExposureMethod.AEM_HISTOGRAM),
                ("auto_exposure_min_brightness", 2.0), ("auto_exposure_max_brightness", 15.0)) if HOL else (
                       ("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
                        ("auto_exposure_apply_physical_camera_exposure", True),
                        ("camera_iso", 100.0), ("camera_shutter_speed", 100.0),
                        ("depth_of_field_fstop", 16.0), ("auto_exposure_bias", 0.0))
    for prop, value in exposure:
        pps.set_editor_property("override_" + prop, True)
        pps.set_editor_property(prop, value)
    ppv.set_editor_property("settings", pps)
    spawn(unreal.PlayerStart, "PlayerStart", (-925, 1600, 100), yaw=-90.0)
    nav = spawn(unreal.NavMeshBoundsVolume, "NavBounds", (0, 0, 300))
    nav.set_actor_scale3d(unreal.Vector(60, 40, 8))          # basisbrush 200 cm -> 120 x 80 x 16 m

    u, v = STOPS[0][1:]
    npc = spawn(eal.load_asset(NPC_BP).generated_class(), "EWNPC_Kerktest", (u * 100, -v * 100, 100))
    stops = []
    for hour, su, sv in STOPS:
        s = unreal.EWRoutineStop()
        s.set_editor_property("start_hour", hour)
        s.set_editor_property("location", unreal.Vector(su * 100, -sv * 100, 100.0))
        s.set_editor_property("activity", "Werken")
        s.set_editor_property("accept_radius", 20.0)
        stops.append(s)
    npc.get_component_by_class(unreal.EWDailyRoutineComponent).set_editor_property("stops", stops)
    ok = levels.save_current_level()
    log(f"{MAP_PATH} met {len(actors.get_all_level_actors())} actors, opgeslagen: {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
