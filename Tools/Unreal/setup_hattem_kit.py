"""Bouwset-onderdelen (kozijnen, luiken, deuren) als instanties op de huizen van L_Hattem_1535.

Bron: Art/Terrain/Hattem_1535/huizen_kit.json (Tools/Blender/generators/hattem_houses.py), meshes SM_Kit_* uit
Tools/Blender/generators/kit_houses_1535.py. Per huis met onderdelen een actor AEWModularBuilding (ExoworldWorld),
label HuisKit_<id>, op dezelfde plek en draaiing als het huis-actor Huis_<id>. Oude HuisKit_*-actors worden eerst
verwijderd (ook van huizen die geen onderdelen meer hebben).
Omrekening Blender -> Unreal (zoals de FBX-export: Blender +X == Unreal +X, Y gespiegeld, m -> cm):
    plek (x, y, z) m -> (100x, -100y, 100z) cm; assen x/z van het onderdeel idem gespiegeld; schaal (sx, sy, sz).
Draaien (editor dicht):
    UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_hattem_kit.py;QUIT_EDITOR"
"""
import json
import re
from collections import defaultdict
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
KIT_JSON = REPO / "Art/Terrain/Hattem_1535/huizen_kit.json"
MAP = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
ARCH = "/Game/Exoworld/Era1500/Architecture"
PREFIX = "HuisKit_"

eal = unreal.EditorAssetLibrary


def main():
    data = json.loads(KIT_JSON.read_text(encoding="utf-8"))
    data.pop("_uitleg", None)
    unreal.AssetRegistryHelpers.get_asset_registry().wait_for_completion()
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.load_level(MAP)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    wpl = unreal.WorldPartitionBlueprintLibrary
    # World Partition: huizen en oude kit-actors buiten het geladen gebied eerst laden
    want = {f"Huis_{k[-6:]}" for k in data}
    guids = [d.guid for d in wpl.get_actor_descs() if str(d.label).startswith(PREFIX) or str(d.label) in want]
    if guids:
        wpl.load_actors(guids)
    removed = 0
    houses = {}
    for a in eas.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(PREFIX):
            eas.destroy_actor(a)
            removed += 1
        elif label in want:
            houses[label] = a
    meshes, missing = {}, set()
    n_act = n_inst = n_doors = 0
    for coll_name, pieces in sorted(data.items()):
        hid = coll_name[-6:]
        house = houses.get(f"Huis_{hid}")
        if house is None:
            unreal.log_warning(f"[EW] kit: huis-actor Huis_{hid} niet gevonden")
            continue
        batches = defaultdict(list)
        doors = []
        for pc in pieces:
            path = f"{ARCH}/{pc['m']}"
            if path not in meshes:
                meshes[path] = unreal.load_asset(path) if eal.does_asset_exist(path) else None
                if meshes[path] is None:
                    missing.add(path)
            if meshes[path] is None:
                continue
            t, x, z = pc["t"], pc["x"], pc["z"]
            sc = pc.get("s", (1.0, 1.0))
            sx, sy, sz = sc if len(sc) == 3 else (1.0, *sc)
            rot = unreal.MathLibrary.make_rot_from_xz(unreal.Vector(x[0], -x[1], x[2]), unreal.Vector(z[0], -z[1], z[2]))
            tf = unreal.Transform(unreal.Vector(t[0] * 100, -t[1] * 100, t[2] * 100), rot, unreal.Vector(sx, sy, sz))
            if pc["m"].endswith("_Blad"):
                doors.append((pc["m"], meshes[path], tf, sy, sz))
                continue
            batches[path].append(tf)
        actor = eas.spawn_actor_from_class(unreal.EWModularBuilding, house.get_actor_location(), house.get_actor_rotation())
        actor.set_actor_location_and_rotation(house.get_actor_location(), house.get_actor_rotation(), False, False)
        actor.set_actor_label(f"{PREFIX}{hid}")
        actor.set_folder_path(str(house.get_folder_path()) or "Blockout/Huizen")
        out = []
        for path, tfs in batches.items():
            b = unreal.EWKitBatch()
            b.set_editor_property("mesh", meshes[path])
            b.set_editor_property("transforms", tfs)
            out.append(b)
            n_inst += len(tfs)
        actor.set_editor_property("batches", out)
        actor.rebuild()
        n_act += 1
        # losse deurbladen (2026-11-27): AEWDoor, dicht, E opent, NPC's openen zelf. Scharnier: _L = Blender -y = Unreal +y
        htf = house.get_actor_transform()
        for k, (name, mesh, tf, sy, sz) in enumerate(doors):
            m = re.search(r"_(\d+)x(\d+)_([LR])_Blad$", name)
            width = int(m.group(1)) * sy if m else 90.0 * sy
            wtf = unreal.MathLibrary.compose_transforms(unreal.Transform(tf.translation, tf.rotation.rotator(), unreal.Vector(1, 1, 1)), htf)
            d = eas.spawn_actor_from_class(unreal.EWDoor, wtf.translation, wtf.rotation.rotator())
            d.set_actor_location_and_rotation(wtf.translation, wtf.rotation.rotator(), False, False)
            d.set_editor_property("panel_mesh", mesh)
            d.set_editor_property("panel_scale", unreal.Vector(1.0, sy, sz))
            d.set_editor_property("hinge_y", (width / 2.0) if (m and m.group(3) == "L") else -(width / 2.0))
            d.set_editor_property("inward_only", True)
            d.set_editor_property("auto_open_for_np_cs", True)
            d.set_editor_property("open_angle", 92.0)
            d.set_editor_property("open_time", 0.6)
            d.set_actor_label(f"{PREFIX}{hid}_Deur{k}")
            d.set_folder_path(str(house.get_folder_path()) or "Blockout/Huizen")
            n_doors += 1
    for m in sorted(missing):
        unreal.log_warning(f"[EW] kit: mesh ontbreekt: {m}")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log_warning(f"[EW] kit: {n_act} huizen, {n_inst} onderdelen geplaatst, {removed} oude kit-actors weg, "
                       f"{len(missing)} meshes ontbreken, {n_doors} deuren (AEWDoor)")


main()
