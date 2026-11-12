"""
Kasteel Sint-Lucia ("de Dikke Tinne") op L_Hattem_1535: vervangt de blokkendoos (Blockout/Kasteel) van
setup_hattem_blockout.py door SM_Kasteel_DikkeTinne (Tools/Blender/generators/hattem_castle.py, geexporteerd met
Tools/Scripts/Export-BlenderAssets.ps1). Plek, maat en draaiing uit Art/Terrain/Hattem_1535/blockout.json ("castle").
setup_hattem_blockout.py slaat zijn eigen kasteel over zodra het asset bestaat.

Gebruik (editor):  py "<repo>/Tools/Unreal/setup_hattem_castle.py" [--no-import]
Editor dicht:      UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_hattem_castle.py;QUIT_EDITOR"
"""
import json
import runpy
import struct
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
ASSET = "/Game/Exoworld/Era1500/Architecture/SM_Kasteel_DikkeTinne"
ORIGIN_RD = (201330.0, 498760.0)
FOLDER = "Kasteel"
OLD_FOLDERS = ("Blockout/Kasteel", FOLDER)

eal = unreal.EditorAssetLibrary
actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
args = sys.argv[1:]
meta = json.loads((TERRAIN / "heightmap.json").read_text(encoding="utf-8"))
raw = (TERRAIN / f"heightmap_{meta['width_px']}x{meta['height_px']}.r16").read_bytes()


def log(msg):
    unreal.log_warning(f"[EW] kasteel: {msg}")


def ground(x, y):
    col = min(max(int(round(x - meta["rd_top_left"][0])), 0), meta["width_px"] - 1)
    row = min(max(int(round(meta["rd_top_left"][1] - y)), 0), meta["height_px"] - 1)
    v = struct.unpack_from("<H", raw, (row * meta["width_px"] + col) * 2)[0]
    return (v - 32768) / 128.0 * meta["zscale_cm"] / 100.0


def main():
    if "--no-import" not in args:
        saved = sys.argv
        sys.argv = [str(Path(__file__).with_name("import_assets.py")), "--filter", "SM_Kasteel_"]
        try:
            runpy.run_path(sys.argv[0], run_name="__main__")
        finally:
            sys.argv = saved
    if not eal.does_asset_exist(ASSET):
        unreal.log_error(f"[EW] kasteel: asset ontbreekt: {ASSET} (exporteren + importeren?)")
        return
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    world_now = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world_now or world_now.get_path_name().split(".")[0] != MAP_PATH:
        levels.load_level(MAP_PATH)
    wpl = getattr(unreal, "WorldPartitionBlueprintLibrary", None)
    if wpl:                                      # World Partition: ook actors in niet-geladen cellen opruimen
        try:
            guids = [d.guid for d in wpl.get_actor_descs() if "StaticMeshActor" in str(getattr(d, "native_class", "")) or
                     "StaticMeshActor" in str(getattr(d, "actor_class", ""))]
            if guids:
                wpl.load_actors(guids)
        except Exception as exc:   # noqa: BLE001
            unreal.log_error(f"[EW] kasteel: laden van niet-geladen actors mislukt: {exc}")
    old = [a for a in actors_ss.get_all_level_actors() if str(a.get_folder_path()).startswith(OLD_FOLDERS)]
    if old:
        actors_ss.destroy_actors(old)
    c = json.loads((TERRAIN / "blockout.json").read_text(encoding="utf-8"))["castle"]
    x, y = c["center"]
    hx, hy = c["size"][0] / 2, c["size"][1] / 2
    # maaiveld: het hoogste punt van het plein (de voet van het model loopt 5 m door naar beneden)
    g = max(ground(x + u, y + v) for u in (-hx * 0.5, 0.0, hx * 0.5) for v in (-hy * 0.5, 0.0, hy * 0.5))
    loc = unreal.Vector((x - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y) * 100.0, g * 100.0)
    actor = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, loc, unreal.Rotator(0.0, 0.0, -c["yaw_deg"]))
    actor.static_mesh_component.set_static_mesh(eal.load_asset(ASSET))
    actor.set_actor_label("Kasteel_DikkeTinne")
    actor.set_folder_path(FOLDER)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"{len(old)} oude kasteelblokken weg; SM_Kasteel_DikkeTinne geplaatst op maaiveld {g:.2f} m; klaar en opgeslagen")


main()
