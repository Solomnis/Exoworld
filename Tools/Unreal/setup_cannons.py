"""Bedienbare bussen op de bolwerken (2026-11-27, feedback 2 "ik kan het cannon niet gebruiken").

1. SW_Kanonschot: importeert Art/Export/Audio/SW_Kanonschot.wav (eerst: python Tools/Audio/gen_kanonschot.py) naar
   /Game/Exoworld/Shared/Audio.
2. M_EW_Kruitrook: doorschijnend rookmateriaal (parameter Opacity, zachte randen via Fresnel en DepthFade) in
   /Game/Exoworld/Shared/Materials; AEWCannon zet er bolletjes mee neer die uitdijen en vervagen.
3. AEWCannon op de voet van elke bus (bridges.json "outworks"; bus-plekken uit de generators, zie GUNS), outlinermap
   "Kanonnen", label EWKanon_<id>. Bij opnieuw draaien eerst de oude weg.

Gebruik (editor dicht):
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_cannons.py --quit"
"""
import json
import math
import sys
from pathlib import Path

import unreal

ARGS = list(sys.argv)
REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
ORIGIN_RD = (201330.0, 498760.0)
AUDIO_DIR = "/Game/Exoworld/Shared/Audio"
MAT_DIR = "/Game/Exoworld/Shared/Materials"
FOLDER = "Kanonnen"
LABEL = "EWKanon_"
# outwork-asset -> (x, y, yaw graden, z van de voet) in het stelsel van de mesh; uit de generators:
#   dijkpoort_bolwerk.py GUN = (20,2; -8,35; 10 gr), bus() op WALK_Z + 0,08 = 0,83
#   hattem_gates_1535.py build_bolwerk: bus(g, 9,0, -4,3, 18 gr) op z 0
GUNS = {"SM_Poort_Dijkpoort_Bolwerk": (20.2, -8.35, 10.0, 0.83),
        "SM_Poort_Nieuwstad_Bolwerk": (9.0, -4.3, 18.0, 0.0)}
# monding in bus(): u 1,45, z 0,9 + 0,05 u
MUZZLE = unreal.Vector(145.0, 0.0, 97.0)

eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
    unreal.log_warning(f"[EW] kanon: {msg}")


def import_sound():
    wav = REPO / "Art/Export/Audio/SW_Kanonschot.wav"
    if not wav.exists():
        log(f"geen {wav}; eerst python Tools/Audio/gen_kanonschot.py")
        return
    t = unreal.AssetImportTask()
    t.filename = str(wav)
    t.destination_path = AUDIO_DIR
    t.destination_name = "SW_Kanonschot"
    t.replace_existing = True
    t.automated = True
    t.save = True
    tools.import_asset_tasks([t])
    log(f"geluid: {list(t.imported_object_paths)}")


def make_smoke_material():
    path = f"{MAT_DIR}/M_EW_Kruitrook"
    mel = unreal.MaterialEditingLibrary
    if eal.does_asset_exist(path):
        mat = eal.load_asset(path)
        mel.delete_all_material_expressions(mat)
    else:
        mat = tools.create_asset("M_EW_Kruitrook", MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    mat.set_editor_property("used_with_static_lighting", False)
    col = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -700, -200)
    col.set_editor_property("parameter_name", "Kleur")
    col.set_editor_property("default_value", unreal.LinearColor(0.62, 0.6, 0.57, 1.0))
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    rough = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, -50)
    rough.set_editor_property("r", 1.0)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    op = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -900, 150)
    op.set_editor_property("parameter_name", "Opacity")
    op.set_editor_property("default_value", 0.6)
    fres = mel.create_material_expression(mat, unreal.MaterialExpressionFresnel, -900, 300)
    fres.set_editor_property("exponent", 1.6)
    inv = mel.create_material_expression(mat, unreal.MaterialExpressionOneMinus, -700, 300)
    mel.connect_material_expressions(fres, "", inv, "")
    mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -500, 200)
    mel.connect_material_expressions(op, "", mul, "A")
    mel.connect_material_expressions(inv, "", mul, "B")
    fade = mel.create_material_expression(mat, unreal.MaterialExpressionDepthFade, -300, 200)
    fade.set_editor_property("fade_distance_default", 60.0)
    mel.connect_material_expressions(mul, "", fade, "Opacity")
    mel.connect_material_property(fade, "", unreal.MaterialProperty.MP_OPACITY)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    log(f"materiaal {path}")


def world(x, y, z):
    return unreal.Vector((x - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y) * 100.0, z * 100.0)


# munitie (2026-11-28): plek in het stelsel van het outwork (x, y, z m), item, aantal. Dijkpoort: in de kelder naast de
# kogelpiramide (keldervloer FLOOR_Z -2,15); Nieuwstad: naast de bus op de wal.
AMMO = {"SM_Poort_Dijkpoort_Bolwerk": [((17.9, -9.6, -2.15), "Kogel", 4), ((17.4, -10.1, -2.15), "Kruit", 4)],
        "SM_Poort_Nieuwstad_Bolwerk": [((8.0, -5.1, 0.0), "Kogel", 3), ((7.6, -4.6, 0.0), "Kruit", 3)]}


def munitie(works):
    for a in actors_ss.get_all_level_actors():
        if a.get_actor_label().startswith("EWMunitie_"):
            actors_ss.destroy_actor(a)
    n = 0
    for o in works:
        for (lx, ly, lz), key, count in AMMO.get(o["asset"], []):
            item = eal.load_asset(f"/Game/Exoworld/Shared/Data/Items/DA_Item_{key}")
            if not item:
                log(f"DA_Item_{key} ontbreekt (eerst setup_market_items.py)")
                continue
            a = math.radians(o["yaw_rd"])
            px = o["rd"][0] + lx * math.cos(a) - ly * math.sin(a)
            py = o["rd"][1] + lx * math.sin(a) + ly * math.cos(a)
            p = actors_ss.spawn_actor_from_class(unreal.EWPickup, world(px, py, o["z"] + lz), unreal.Rotator(0, 0, 0))
            p.set_actor_label(f"EWMunitie_{o['id']}_{key}")
            p.set_folder_path(FOLDER)
            p.set_editor_property("item", item)
            p.set_editor_property("shape_from_item", True)
            p.set_editor_property("count", count)
            n += 1
    log(f"munitie: {n} stapels")


def place():
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    levels.load_level(MAP_PATH)
    wpl = getattr(unreal, "WorldPartitionBlueprintLibrary", None)
    if wpl:
        try:
            guids = [d.guid for d in wpl.get_actor_descs() if "EWCannon" in str(getattr(d, "native_class", ""))]
            if guids:
                wpl.load_actors(guids)
        except Exception as exc:   # noqa: BLE001
            log(f"laden uit World Partition mislukt: {exc}")
    old = [a for a in actors_ss.get_all_level_actors() if a.get_actor_label().startswith(LABEL)]
    for a in old:
        actors_ss.destroy_actor(a)
    works = json.loads((TERRAIN / "bridges.json").read_text(encoding="utf-8")).get("outworks", [])
    n = 0
    for o in works:
        gun = GUNS.get(o["asset"])
        if not gun:
            continue
        gx, gy, gyaw, gz = gun
        a = math.radians(o["yaw_rd"])
        px = o["rd"][0] + gx * math.cos(a) - gy * math.sin(a)
        py = o["rd"][1] + gx * math.sin(a) + gy * math.cos(a)
        yaw_ue = -(o["yaw_rd"] + gyaw)                     # RD tegen de klok in, Unreal-Y gespiegeld
        act = actors_ss.spawn_actor_from_class(unreal.EWCannon, world(px, py, o["z"] + gz),
                                               unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw_ue))
        act.set_actor_label(f"{LABEL}{o['id']}")
        act.set_folder_path(FOLDER)
        act.set_editor_property("muzzle_offset", MUZZLE)
        n += 1
        loc = act.get_actor_location()
        log(f"{o['id']}: ({loc.x:.0f}, {loc.y:.0f}, {loc.z:.0f}) yaw {yaw_ue:.1f}")
    munitie(works)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"{n} bussen geplaatst, {len(old)} oude verwijderd")


try:
    import_sound()
    make_smoke_material()
    place()
finally:
    if "--quit" in ARGS:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
