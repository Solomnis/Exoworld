"""Straatvuil in L_Hattem_1535: mest, stro, plassen en modder (roadmap visuele review c2, 2026-11-24).

Bron: Art/Terrain/Hattem_1535/straatvuil.json (Tools/Terrain/build_hattem_straatvuil.py).
Meshes: kopieën van de bouwset-grondvlakjes SM_Kit_Decal_Modder_A..D (1 x 1 m, UV = atlascel A..D) met een eigen materiaal:
  SM_Vuil_Mest_*  (MI_Decal_Mest, Modulate), SM_Vuil_Stro_* (M_EW_GrondStro), SM_Vuil_Plas_* (M_EW_GrondPlas);
  modder gebruikt de bouwset-vlakjes zelf. Materialen: Tools/Unreal/setup_decals.py (eerst draaien).
Plaatsing: instanties in AEWModularBuilding-actors per 64 x 64 m ('Straatvuil_<i>_<j>', map Blockout/Straatvuil), zonder
botsing; hoogte = landschap (lijntest, eerste treffer op een landschap) + 1 cm. Oude Straatvuil_-actors gaan eerst weg.

Draaien (editor dicht):  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_hattem_straatvuil.py;QUIT_EDITOR"
"""
import json
from collections import defaultdict
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "Art/Terrain/Hattem_1535/straatvuil.json"
MAP = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
KIT_DIR = "/Game/Exoworld/Era1500/Architecture"
OUT_DIR = "/Game/Exoworld/Era1500/Props/Straatvuil"
MAT_DIR = "/Game/Exoworld/Era1500/Materials"
PREFIX = "Straatvuil_"
FOLDER = "Blockout/Straatvuil"
CELL_CM = 6400.0
LIFT_CM = 1.0
MATS = {"Mest": f"{MAT_DIR}/MI_Decal_Mest", "Stro": f"{MAT_DIR}/M_EW_GrondStro", "Plas": f"{MAT_DIR}/M_EW_GrondPlas"}
eal = unreal.EditorAssetLibrary


def rd_to_ue(x, y):
    """Zelfde omrekening als setup_npcs.py at()."""
    return (x - 201330.0) * 100.0, (498760.0 - y) * 100.0


def find_kit_meshes():
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    out = {}
    for ad in reg.get_assets_by_path(KIT_DIR, recursive=True):
        n = str(ad.asset_name)
        if n.startswith("SM_Kit_Decal_Modder_") and n[-1] in "ABCD" and len(n) == len("SM_Kit_Decal_Modder_A"):
            out[n[-1]] = f"{ad.package_name}.{n}"
    return out


def make_meshes(kit):
    meshes = {("modder", c): eal.load_asset(p) for c, p in kit.items()}
    for soort, mpath in MATS.items():
        mat = eal.load_asset(mpath)
        if mat is None:
            unreal.log_error(f"[EW] straatvuil: materiaal {mpath} ontbreekt (eerst setup_decals.py)")
            continue
        for c, src in kit.items():
            dst = f"{OUT_DIR}/SM_Vuil_{soort}_{c}"
            if not eal.does_asset_exist(dst):
                eal.duplicate_asset(src.split(".")[0], dst)
            m = eal.load_asset(dst)
            m.set_material(0, mat)
            eal.save_loaded_asset(m)
            meshes[(soort.lower(), c)] = m
    return meshes


def ground_z(world, x, y):
    hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x, y, 6000.0), unreal.Vector(x, y, -3000.0),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [],
                                                 unreal.DrawDebugTrace.NONE, True)
    for h in hits or []:
        t = h.to_tuple()
        actor = t[9] if len(t) > 9 else None
        if isinstance(actor, unreal.LandscapeProxy):
            return t[5].z
    # geen landschap getroffen (multi-trace stopt bij de eerste blokkerende treffer): laagste treffer
    zs = [h.to_tuple()[5].z for h in hits or []]
    return min(zs) if zs else None


def main():
    data = json.loads(SRC.read_text(encoding="utf-8"))["items"]
    unreal.AssetRegistryHelpers.get_asset_registry().wait_for_completion()
    kit = find_kit_meshes()
    if len(kit) < 4:
        unreal.log_error(f"[EW] straatvuil: bouwset-grondvlakjes niet gevonden ({sorted(kit)})")
        return
    meshes = make_meshes(kit)
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.load_level(MAP)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    wpl = unreal.WorldPartitionBlueprintLibrary
    guids = [d.guid for d in wpl.get_actor_descs() if str(d.label).startswith(PREFIX)]
    if guids:
        wpl.load_actors(guids)
    removed = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(PREFIX):
            eas.destroy_actor(a)
            removed += 1
    cells = defaultdict(lambda: defaultdict(list))
    n_ok = n_skip = 0
    letters = "ABCD"
    for it in data:
        mesh = meshes.get((it["k"], letters[it["cell"]]))
        if mesh is None:
            n_skip += 1
            continue
        x, y = rd_to_ue(it["x"], it["y"])
        z = ground_z(world, x, y)
        if z is None:
            n_skip += 1
            continue
        key = (int(x // CELL_CM), int(y // CELL_CM))
        cells[key][mesh.get_path_name()].append((x, y, z + LIFT_CM, -it["yaw"], it["sx"], it["sy"]))
        n_ok += 1
    n_act = 0
    for (i, j), batches in cells.items():
        ox, oy = (i + 0.5) * CELL_CM, (j + 0.5) * CELL_CM
        oz = min(p[2] for tfs in batches.values() for p in tfs)
        act = eas.spawn_actor_from_class(unreal.EWModularBuilding, unreal.Vector(ox, oy, oz), unreal.Rotator(0, 0, 0))
        act.set_actor_label(f"{PREFIX}{i}_{j}")
        act.set_folder_path(FOLDER)
        out = []
        for path, pts in batches.items():
            b = unreal.EWKitBatch()
            b.set_editor_property("mesh", unreal.load_asset(path))
            b.set_editor_property("transforms", [unreal.Transform(unreal.Vector(x - ox, y - oy, z - oz),
                                                                  unreal.Rotator(0, 0, yaw), unreal.Vector(sx, sy, 1.0))
                                                 for x, y, z, yaw, sx, sy in pts])
            out.append(b)
        act.set_editor_property("batches", out)
        act.rebuild()
        n_act += 1
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log_warning(f"[EW] straatvuil: {n_ok} stuks in {n_act} actors, {n_skip} overgeslagen, {removed} oude weg")


main()
