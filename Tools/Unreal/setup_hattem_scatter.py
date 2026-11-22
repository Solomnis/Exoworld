"""Verspreide begroeiing in L_Hattem_1535: bomen, hagen, bosrand, keien, brandnetels.

Bron: Art/Terrain/Hattem_1535/scatter.json (Tools/Terrain/build_hattem_scatter.py). Per vak van 128 x 128 m een actor
AEWScatterCell (ExoworldWorld) met per mesh een lijst plekken; de cel maakt er instanties van:
  - bomen/struiken met "wind": true -> SK_<soort> (InstancedSkinnedMesh + DynamicWind)  [dichtbij paden, erven, stad]
  - bomen/struiken zonder wind      -> SM_<soort> (statisch, goedkoper)                   [verder weg]
  - Poly Haven-dingen               -> SM_Veg_* (statisch; botsing op keien, stronken en stammen)
World Partition laadt de cellen per gebied. Oude cellen (label EWScatter_*) worden eerst verwijderd.

Draaien (editor dicht):
    UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_hattem_scatter.py --quit"
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
SCATTER = REPO / "Art/Terrain/Hattem_1535/scatter.json"
MAP = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
TREES = "/Game/Exoworld/Era1500/Vegetation/Trees"
VEG = "/Game/Exoworld/Shared/Vegetation"
WIND_SRC = "/ProceduralVegetationEditor/SampleAssets/Materials/GlobalFoliageActor/Wind_TransformProvider"
WIND_DST = f"{VEG}/DA_EW_Wind_Bomen"
CELL = 12800.0   # cm

PVE = {"Eik_A", "Eik_B", "Eik_C", "Beuk_A", "Beuk_B", "Berk_A", "Berk_B",
       "Hazelaar_A", "Hazelaar_B", "Meidoorn_A", "Meidoorn_B", "Appel_A", "Appel_B", "Vlier_A", "Vlier_B"}
# eigen statische meshes (generator in Tools/Blender, import_assets.py): sleutel-voorvoegsel -> map; botsing uit hun UCX
OWN = {"Knotwilg": "/Game/Exoworld/Era1500/Vegetation"}
# Stambotsing (onzichtbare cilinder, AEWScatterCell): straal in cm bij schaal 1, hoogte in cm. Gemeten 2026-11-06 op
# SM_<soort> (mediaan van de hoekpunten tussen 30 en 80 cm hoogte); struiken: alleen een kern, zodat je er niet doorheen loopt.
TRUNK = {"Eik": (42, 400), "Beuk": (33, 400), "Berk": (18, 400), "Hazelaar": (40, 200), "Meidoorn": (40, 200), "Appel": (22, 250), "Vlier": (35, 200)}
# Poly Haven-sleutel -> (SM_Veg-basis, aantal varianten, botsing)
POLY = {
    "nettle_plant": ("NettlePlant", 6, False), "fern_02": ("Fern02", 4, False),
    "shrub_02": ("Shrub02", 4, False), "shrub_03": ("Shrub03", 4, False), "shrub_04": ("Shrub04", 1, False),
    "dead_tree_trunk": ("DeadTreeTrunk", 1, True), "tree_stump_01": ("TreeStump01", 1, True),
    "tree_stump_02": ("TreeStump02", 1, True), "dry_branches_medium_01": ("DryBranchesMedium01", 3, False),
    "root_cluster_01": ("RootCluster01", 1, True), "rock_moss_set_01": ("RockMossSet01", 6, True),
    "stone_01": ("Stone01", 1, True),
    "jeneverbes": ("Jeneverbes", 3, False),     # wildflowers_1535.py; in groepjes op de heide (2026-11-21)
}

eal = unreal.EditorAssetLibrary


def mesh_path(item, index):
    key = item["m"]
    if key.split("_")[0] in OWN:
        return f"{OWN[key.split('_')[0]]}/SM_{key}", False, True
    if key in PVE:
        prefix = "SK" if item.get("wind") else "SM"
        return f"{TREES}/{prefix}_{key}", item.get("wind", False), False
    base, n, collision = POLY[key]
    variant = (index * 2654435761 + int(item["x"]) ^ int(item["y"])) % n + 1   # vaste keuze per plek
    return f"{VEG}/SM_Veg_{base}_{variant:02d}", False, collision


def main():
    args = sys.argv[1:]
    data = json.loads(SCATTER.read_text(encoding="utf-8"))
    unreal.AssetRegistryHelpers.get_asset_registry().wait_for_completion()

    if not eal.does_asset_exist(WIND_DST):
        eal.duplicate_asset(WIND_SRC, WIND_DST)
        eal.save_asset(WIND_DST)
    wind = unreal.load_asset(WIND_DST)

    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.load_level(MAP)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    # World Partition: cellen buiten het geladen gebied ziet get_all_level_actors niet -> eerst alle oude cellen laden
    wpl = unreal.WorldPartitionBlueprintLibrary
    guids = [d.guid for d in wpl.get_actor_descs() if str(d.label).startswith("EWScatter_")]
    if guids:
        wpl.load_actors(guids)
        unreal.log(f"[EW] scatter: {len(guids)} bestaande cellen geladen om te vervangen")
    removed = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith("EWScatter_"):
            eas.destroy_actor(a)
            removed += 1

    # cel -> mesh -> [transform], plus vlaggen per mesh
    cells = defaultdict(lambda: defaultdict(list))
    flags = {}
    missing = set()
    index = 0
    for category, items in data["categories"].items():
        for item in items:
            path, w, coll = mesh_path(item, index)
            index += 1
            if path not in flags:
                if not eal.does_asset_exist(path):
                    missing.add(path)
                flags[path] = (w, coll)
            if path in missing:
                continue
            cx = math.floor(item["x"] / CELL)
            cy = math.floor(item["y"] / CELL)
            cells[(cx, cy)][path].append(item)

    loaded = {}
    n_actors = n_inst = 0
    for (cx, cy), batches in sorted(cells.items()):
        ox, oy = (cx + 0.5) * CELL, (cy + 0.5) * CELL
        oz = min(it["z"] for items in batches.values() for it in items)
        actor = eas.spawn_actor_from_class(unreal.EWScatterCell, unreal.Vector(ox, oy, oz))
        # de spawnplek wordt genegeerd (statische root): expliciet zetten
        actor.set_actor_location(unreal.Vector(ox, oy, oz), False, False)
        actor.set_actor_label(f"EWScatter_{cx}_{cy}")
        actor.set_folder_path("Begroeiing")
        actor.set_editor_property("wind_provider", wind)
        out = []
        for path, items in batches.items():
            if path not in loaded:
                loaded[path] = unreal.load_asset(path)
            w, coll = flags[path]
            b = unreal.EWScatterBatch()
            b.set_editor_property("mesh", loaded[path])
            b.set_editor_property("wind", w)
            b.set_editor_property("collision", coll)
            species = path.rsplit("/", 1)[-1].split("_")[1] if path.startswith(TREES) else ""
            if species in TRUNK:
                b.set_editor_property("trunk_radius", float(TRUNK[species][0]))
                b.set_editor_property("trunk_height", float(TRUNK[species][1]))
            b.set_editor_property("transforms", [
                unreal.Transform(unreal.Vector(it["x"] - ox, it["y"] - oy, it["z"] - oz),
                                 unreal.Rotator(0, 0, it.get("yaw", 0.0)),
                                 unreal.Vector(it.get("s", 1.0), it.get("s", 1.0), it.get("s", 1.0)))
                for it in items])
            out.append(b)
            n_inst += len(items)
        actor.set_editor_property("batches", out)
        actor.rebuild()
        n_actors += 1

    for m in sorted(missing):
        unreal.log_warning(f"[EW] scatter: mesh ontbreekt: {m}")
    # controle: liggen de cellen echt verspreid?
    locs = [a.get_actor_location() for a in eas.get_all_level_actors() if a.get_actor_label().startswith("EWScatter_")]
    if locs:
        xs = [l.x for l in locs]
        unreal.log(f"[EW] scatter: cellen x van {min(xs) / 100:.0f} tot {max(xs) / 100:.0f} m")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log(f"[EW] scatter: {n_actors} cellen, {n_inst} instanties, {removed} oude cellen verwijderd, "
               f"{len(missing)} ontbrekende meshes")
    if "--quit" in args:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


main()
