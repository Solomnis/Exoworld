"""
Kaart L_Hattem_1535 (World Partition) met het landschap uit Tools/Terrain/build_hattem_heightmap.py.

Assen: X = oost, Y = zuid, Z = NAP. Oorsprong van de wereld = midden van de oude binnenstad
(RD 201330, 498760), zodat de coördinaten rond het speelgebied klein blijven.
Licht: dageraad (zon laag in het noordoosten, boven de IJssel), vaste belichting.

Gebruik (in de editor):  py "<repo>/Tools/Unreal/setup_hattem_map.py" [--rebuild]
of bij het opstarten:    UnrealEditor.exe <uproject> -ExecutePythonScript="<dit script>"
"""
import json
import struct
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
ORIGIN_RD = (201330.0, 498760.0)          # midden van de binnenstad
PLAYER_RD = (201300.0, 498930.0)          # bij de Dijkpoort, noordkant van de stad
GRID_MATERIAL = "/Game/Exoworld/Shared/Debug/Materials/M_Debug_Grid"

eal = unreal.EditorAssetLibrary


def spawn(cls, location=(0, 0, 0), rotation=(0, 0, 0), label=None, folder=None):
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actor = actors.spawn_actor_from_class(
        cls, unreal.Vector(*location), unreal.Rotator(roll=rotation[0], pitch=rotation[1], yaw=rotation[2]))
    if label:
        actor.set_actor_label(label)
    if folder:
        actor.set_folder_path(folder)
    return actor


def rd_to_world(x, y, z_m=0.0):
    return ((x - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y) * 100.0, z_m * 100.0)


def height_at(meta, raw, x, y):
    """Hoogte (m NAP) uit de RAW-hoogtekaart op een RD-punt."""
    col = int(round(x - meta["rd_top_left"][0]))
    row = int(round(meta["rd_top_left"][1] - y))
    w = meta["width_px"]
    v = struct.unpack_from("<H", raw, (row * w + col) * 2)[0]
    return (v - 32768) / 128.0 * meta["zscale_cm"] / 100.0


def main(argv):
    meta = json.loads((TERRAIN / "heightmap.json").read_text(encoding="utf-8"))
    w, h = meta["width_px"], meta["height_px"]
    raw_path = TERRAIN / f"heightmap_{w}x{h}.r16"
    raw = raw_path.read_bytes()

    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if eal.does_asset_exist(MAP_PATH):
        if "--rebuild" not in argv:
            unreal.log_warning(f"[EW] {MAP_PATH} bestaat al; gebruik --rebuild om opnieuw te bouwen")
            return
        levels.load_level(MAP_PATH)
        actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        # 2026-12-02: WorldDataLayers en andere World Partition-actors laten staan; anders crasht het opslaan
        # (CanResolveDataLayers, gezien bij setup_karavaan_map.py --rebuild)
        keep = ("WorldSettings", "WorldDataLayers", "WorldPartition")
        old = [a for a in actors.get_all_level_actors() if not any(k in a.get_class().get_name() for k in keep)]
        actors.destroy_actors(old)
    elif not levels.new_level(MAP_PATH, is_partitioned_world=True):
        unreal.log_error(f"[EW] kon {MAP_PATH} niet aanmaken")
        return

    # Landschap: hoek (0,0) van de hoogtekaart = noordwesthoek (rij 0 = noord = -Y)
    top_left = rd_to_world(meta["rd_top_left"][0], meta["rd_top_left"][1])
    material = eal.load_asset(GRID_MATERIAL)
    landscape = unreal.EWEditorBlueprintLibrary.create_landscape_from_raw(
        str(raw_path), w, h, unreal.Vector(top_left[0], top_left[1], 0.0),
        unreal.Vector(100.0, 100.0, meta["zscale_cm"]), material, "Landscape_Hattem_1535", 4)
    if not landscape:
        unreal.log_error("[EW] landschap niet gemaakt")
        return

    # Dageraad: zon net boven de horizon in het noordoosten (lichtrichting naar het zuidwesten)
    sun = spawn(unreal.DirectionalLight, (0, 0, 5000), (0, -6, 135), "Sun", "Lighting")
    sun_comp = sun.get_component_by_class(unreal.DirectionalLightComponent)
    sun_comp.set_mobility(unreal.ComponentMobility.MOVABLE)
    sun_comp.set_editor_property("atmosphere_sun_light", True)
    sun_comp.set_editor_property("intensity", 100000.0)   # boven de atmosfeer; de atmosfeer dempt en kleurt
    spawn(unreal.SkyAtmosphere, label="SkyAtmosphere", folder="Lighting")
    spawn(unreal.VolumetricCloud, label="VolumetricCloud", folder="Lighting")
    fog = spawn(unreal.ExponentialHeightFog, (0, 0, 0), label="HeightFog", folder="Lighting")
    fog_comp = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    fog_comp.set_volumetric_fog(True)
    fog_comp.set_editor_property("fog_density", 0.04)        # ochtendnevel boven de IJsselvlakte
    fog_comp.set_editor_property("fog_height_falloff", 0.6)
    sky = spawn(unreal.SkyLight, (0, 0, 2000), label="SkyLight", folder="Lighting")
    sky_comp = sky.get_component_by_class(unreal.SkyLightComponent)
    sky_comp.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky_comp.set_editor_property("real_time_capture", True)

    # Vaste belichting voor de schemering: ISO 100, 1/30 s, f/5.6 -> EV100 ~ 9,9
    ppv = spawn(unreal.PostProcessVolume, label="PostProcess_Global", folder="Lighting")
    ppv.set_editor_property("unbound", True)
    pps = ppv.get_editor_property("settings")
    for prop, value in (("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
                        ("auto_exposure_apply_physical_camera_exposure", True),
                        ("camera_iso", 100.0), ("camera_shutter_speed", 30.0),
                        ("depth_of_field_fstop", 5.6), ("auto_exposure_bias", 0.0)):
        pps.set_editor_property("override_" + prop, True)
        pps.set_editor_property(prop, value)
    ppv.set_editor_property("settings", pps)

    ground = height_at(meta, raw, *PLAYER_RD)
    spawn(unreal.PlayerStart, rd_to_world(*PLAYER_RD, ground + 1.2), (0, 0, 90), "PlayerStart")

    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log_warning(f"[EW] {MAP_PATH} klaar: landschap {w}x{h} m, speler op {ground:.1f} m NAP")


main(sys.argv[1:])
