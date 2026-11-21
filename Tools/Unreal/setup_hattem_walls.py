"""
Stadsmuur, muurtorens, bruggen en beschoeiing van Hattem 1535 (v2) op L_Hattem_1535; vervangt de blokmodel-muur
(Blockout/Muur) en de blokmodel-torens (Blockout/Torens) van setup_hattem_blockout.py.

Data (offline gemaakt, zie de docstrings):
  Art/Terrain/Hattem_1535/walls.json    <- Tools/Terrain/build_hattem_walls.py   (muurstukken + torens langs de ring)
  Art/Terrain/Hattem_1535/bridges.json  <- Tools/Terrain/build_hattem_bridges.py (bruggen + beschoeiing)
Meshes: Tools/Blender/generators/hattem_walls.py (SM_Muur_*, SM_Toren_Rond) en hattem_bridges.py (SM_Brug_*, SM_Sluis_*,
SM_Beschoeiing_*), geexporteerd met Tools/Scripts/Export-BlenderAssets.ps1. Dit script importeert ze eerst (alleen wat
gewijzigd is; --no-import slaat dat over) en zet alles in de outlinermap "Muren/..." (bij opnieuw draaien eerst weg).
setup_hattem_blockout.py slaat zijn eigen muur en torens over zodra SM_Muur_Recht_10 bestaat.

Gebruik (editor):  py "<repo>/Tools/Unreal/setup_hattem_walls.py" [--no-import] [--walls-only] [--bridges-only] [--quit]
Editor dicht:      UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_hattem_walls.py --quit"
"""
import json
import math
import runpy
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
ARCH = "/Game/Exoworld/Era1500/Architecture"
ORIGIN_RD = (201330.0, 498760.0)          # zelfde als setup_hattem_map.py / setup_hattem_blockout.py
FOLDER = "Muren"
OLD_FOLDERS = ("Blockout/Muur", "Blockout/Torens")
VARIANTS = {"SM_Muur_Recht_10": ("SM_Muur_Recht_10", "SM_Muur_Recht_10_B", "SM_Muur_Recht_10_C"),   # hattem_walls.py v3
            "SM_Muur_Recht_5": ("SM_Muur_Recht_5", "SM_Muur_Recht_5_B"),
            "SM_Toren_Rond": ("SM_Toren_Rond", "SM_Toren_Rond_B", "SM_Toren_Rond_C")}

eal = unreal.EditorAssetLibrary
actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
args = sys.argv[1:]


def log(msg):
    unreal.log_warning(f"[EW] muren: {msg}")


def world(x, y, z):
    return unreal.Vector((x - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y) * 100.0, z * 100.0)


_meshes = {}


def mesh(name):
    if name not in _meshes:
        path = f"{ARCH}/{name}"
        _meshes[name] = eal.load_asset(path) if eal.does_asset_exist(path) else None
        if _meshes[name] is None:
            unreal.log_error(f"[EW] muren: asset ontbreekt: {path} (exporteren + importeren?)")
    return _meshes[name]


def spawn(asset, rd, z, yaw_rd, label, folder, pitch=0.0, scale_x=1.0):
    sm = mesh(asset)
    if sm is None:
        return None
    # Rotator(roll, pitch, yaw); RD-hoek tegen de klok in -> Unreal-yaw = -hoek (Y wijst naar het zuiden)
    actor = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, world(rd[0], rd[1], z),
                                             unreal.Rotator(0.0, pitch, -yaw_rd))
    actor.static_mesh_component.set_static_mesh(sm)
    if abs(scale_x - 1.0) > 1e-4:
        actor.set_actor_scale3d(unreal.Vector(scale_x, 1.0, 1.0))
    actor.set_actor_label(label)
    actor.set_folder_path(f"{FOLDER}/{folder}")
    return actor


def run_import(filters):
    for f in filters:
        saved = sys.argv
        sys.argv = [str(Path(__file__).with_name("import_assets.py")), "--filter", f]
        try:
            runpy.run_path(sys.argv[0], run_name="__main__")
        finally:
            sys.argv = saved


def load_all_static_mesh_actors():
    """World Partition: actors in niet-geladen cellen staan niet in get_all_level_actors (zie setup_hattem_blockout.py)."""
    wpl = getattr(unreal, "WorldPartitionBlueprintLibrary", None)
    if not wpl:
        return
    try:
        descs = wpl.get_actor_descs()
        guids = [d.guid for d in descs if "StaticMeshActor" in str(getattr(d, "native_class", "")) or
                 "StaticMeshActor" in str(getattr(d, "actor_class", ""))]
        if guids:
            wpl.load_actors(guids)
        log(f"{len(guids)} StaticMeshActors geladen om op te ruimen")
    except Exception as exc:   # noqa: BLE001
        unreal.log_error(f"[EW] muren: laden van niet-geladen actors mislukt: {exc}")


def remove(prefixes):
    old = [a for a in actors_ss.get_all_level_actors() if str(a.get_folder_path()).startswith(prefixes)]
    if old:
        actors_ss.destroy_actors(old)
    return len(old)


def place_walls():
    data = json.loads((TERRAIN / "walls.json").read_text(encoding="utf-8"))
    n = 0
    for i, p in enumerate(data["pieces"]):
        kind = "Hoeken" if "Hoek" in p["asset"] else "Muur"
        asset = p["asset"]
        opts = VARIANTS.get(asset)                      # v3: varianten afwisselen (vast per plek, geen twee gelijke naast elkaar)
        if opts:
            pick = opts[(i * 7 + i // 3) % len(opts)]
            asset = pick if mesh(pick) else asset
        if spawn(asset, p["rd"], p["z"], p["yaw_rd"], f"Muur_{i:03d}_{asset[8:]}", kind,
                 p.get("pitch", 0.0), p.get("scale_x", 1.0)):
            n += 1
    for k, t in enumerate(data["towers"]):
        opts = VARIANTS["SM_Toren_Rond"]
        asset = opts[(k * 2 + k // 3) % len(opts)]
        label = t["name"].replace(" ", "")
        if spawn(asset if mesh(asset) else "SM_Toren_Rond", t["rd"], t["z"], t["yaw_rd"], label, "Torens"):
            n += 1
            place_tower_stair(t, label)
    log(f"{n} muurstukken en torens geplaatst ({len(data['pieces'])} stukken, {len(data['towers'])} torens in walls.json)")


def place_tower_stair(t, label):
    """Torentrap (2026-11-21): treden laten Pawn door (voet-IK ziet ze via Visibility), de onzichtbare helling
    (InvisibleWall) draagt de capsule; zelfde aanpak als de Waterpoorttrap hieronder."""
    stair = spawn("SM_Toren_Trap", t["rd"], t["z"], t["yaw_rd"], label + "_Trap", "Torens")
    if stair:
        stair.static_mesh_component.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN,
                                                                      unreal.CollisionResponseType.ECR_IGNORE)
    ramp = spawn("SM_Toren_Trap_Helling", t["rd"], t["z"], t["yaw_rd"], label + "_Trap_Helling", "Torens")
    if ramp:
        ramp.static_mesh_component.set_collision_profile_name("InvisibleWall")
        ramp.set_actor_hidden_in_game(True)
        ramp.static_mesh_component.set_editor_property("cast_shadow", False)


def place_bridges():
    path = TERRAIN / "bridges.json"
    if not path.exists():
        log("bridges.json ontbreekt: geen bruggen (draai Tools/Terrain/build_hattem_bridges.py)")
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    n = 0
    for b in data["bridges"]:
        if spawn(b["asset"], b["rd"], b["z"], b["yaw_rd"], b["id"], "Bruggen"):
            n += 1
    m = 0
    for k, s in enumerate(data.get("revetments", [])):
        if spawn(s["asset"], s["rd"], s["z"], s["yaw_rd"], f"Beschoeiing_{k:03d}", "Beschoeiing", s.get("pitch", 0.0),
                 s.get("scale_x", 1.0)):
            m += 1
    k = 0
    for o in data.get("outworks", []):                     # bolwerk e.d. (poorten v4)
        actor = spawn(o["asset"], o["rd"], o["z"], o["yaw_rd"], o["id"], "Voorwerken")
        if actor:
            k += 1
        if actor and "stair" in o:
            # trap (CLAUDE.md): de treden laten de capsule door maar blijven zichtbaar voor de voet-IK (Visibility);
            # een onzichtbare helling door de neuzen (profiel InvisibleWall) draagt de speler
            actor.static_mesh_component.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN,
                                                                          unreal.CollisionResponseType.ECR_IGNORE)
            ramp = spawn(o["asset"] + "_Helling", o["rd"], o["z"], o["yaw_rd"], o["id"] + "_Helling", "Voorwerken")
            if ramp:
                ramp.static_mesh_component.set_collision_profile_name("InvisibleWall")
                ramp.set_actor_hidden_in_game(True)
                ramp.static_mesh_component.set_editor_property("cast_shadow", False)
                log(f"{o['id']}: treden laten Pawn door, helling {o['id']}_Helling (InvisibleWall) geplaatst")
    log(f"{n} bruggen, {m} stukken beschoeiing en {k} voorwerken geplaatst")


def main():
    if "--no-import" not in args:
        filters = []
        if "--bridges-only" not in args:
            filters += ["SM_Muur_", "SM_Toren_Rond", "SM_Toren_Trap"]
        if "--walls-only" not in args:
            filters += ["SM_Brug_", "SM_Sluis_", "SM_Beschoeiing_"]
        run_import(filters)
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    world_now = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world_now or world_now.get_path_name().split(".")[0] != MAP_PATH:
        levels.load_level(MAP_PATH)
    load_all_static_mesh_actors()
    if "--bridges-only" not in args:
        log(f"{remove(OLD_FOLDERS + (FOLDER + '/Muur', FOLDER + '/Hoeken', FOLDER + '/Torens'))} oude muur/torens verwijderd")
        place_walls()
    if "--walls-only" not in args:
        log(f"{remove((FOLDER + '/Bruggen', FOLDER + '/Beschoeiing', FOLDER + '/Voorwerken'))} oude bruggen/beschoeiing/voorwerken verwijderd")
        place_bridges()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("klaar en opgeslagen")
    if "--quit" in args:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


main()
