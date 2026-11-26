"""Controle voorwerpen en huizen (2026-11-27, afspraak "automatische controles" (c) na de speelronde van de gebruiker:
door de hoefstal (36), het wasgoed (21) en de borstwering (47) lopen; huizen zonder deur (43) of waar je niet in kunt (14)).

1. Alle StaticMeshActors en ISM-componenten op L_Hattem_1535, per mesh: botst hij met de speler (Pawn-kanaal) en heeft
   de mesh eenvoudige botsingsvormen of "complex als simpel"? Meshes die groter zijn dan MIN_SIZE (hoogte of breedte) en
   niet botsen staan in het rapport; klein spul en dingen die bewust niet botsen (gras, decals, ...) niet.
2. Huizen (huizen_kit.json): zonder deur uit de bouwset, zonder ramen.
Rapport: docs/audit/props_<datum>.md

Gebruik (editor dicht):  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/audit_props.py --quit"
"""
import collections
import datetime
import json
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
MIN_SIZE = 40.0       # cm
SKIP = ("Decal", "Gras", "Bloem", "Onkruid", "Mos", "Klimop", "Riet_Pol", "Varen", "Blad", "Kruid", "Water", "Licht",
        "Glas", "Rook", "Spinnenweb", "Strooi", "Vlek", "Schaduw", "Sky", "Wolk",
        "Vuil_", "Schoorsteenkop", "SM_Veg_Fern", "SM_Veg_Shrub", "SM_Veg_Jeneverbes", "SM_Veg_DryBranches",
        "LandscapeNaniteMesh",
        "SM_Kit_Deur_")     # deurbladen: bewust zonder botsing (ew.KitDoorCollision, EWModularBuilding.cpp; roadmap deur open/dicht)
# bomen/struiken van AEWScatterCell: botsing via een onzichtbare stamcilinder (setup_hattem_scatter.py TRUNK), niet de mesh
TRUNK_SPECIES = ("SM_Eik_", "SM_Beuk_", "SM_Berk_", "SM_Hazelaar_", "SM_Meidoorn_", "SM_Appel_", "SM_Vlier_",
                 "SK_Eik_", "SK_Beuk_", "SK_Berk_", "SK_Hazelaar_", "SK_Meidoorn_", "SK_Appel_", "SK_Vlier_")
# gameplay-actors met eigen (bewuste) botsing: zit-/ligplekken, deuren (open/dicht), ladders, ...
GAMEPLAY = ("EWSeat", "EWDoor", "EWLadder", "EWPickup", "EWPushable", "EWSwitch")


def load():
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    wpl = getattr(unreal, "WorldPartitionBlueprintLibrary", None)
    if wpl:
        wpl.load_actors([d.guid for d in wpl.get_actor_descs()])


def blocks_pawn(comp):
    if comp.get_collision_enabled() in (unreal.CollisionEnabled.NO_COLLISION, unreal.CollisionEnabled.QUERY_ONLY):
        return False
    return comp.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN) == unreal.CollisionResponseType.ECR_BLOCK


def mesh_has_shapes(sm):
    """Eenvoudige botsingsvormen (agg_geom, zoals import_assets.py telt) of 'complex als simpel'."""
    bs = sm.get_editor_property("body_setup")
    if bs is None:
        return False
    if bs.get_editor_property("collision_trace_flag") == unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
        return True
    g = bs.get_editor_property("agg_geom")
    return any(len(g.get_editor_property(k)) for k in ("convex_elems", "box_elems", "sphere_elems", "sphyl_elems"))


def main():
    stats = collections.defaultdict(lambda: {"n": 0, "pawn": 0, "size": 0.0, "where": None, "folder": ""})
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_class().get_name().startswith(GAMEPLAY):
            continue
        for comp in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = comp.static_mesh
            if sm is None:
                continue
            name = sm.get_name()
            if any(k in name for k in SKIP) or name.startswith(TRUNK_SPECIES) or not comp.is_visible():
                continue
            n = comp.get_instance_count() if isinstance(comp, unreal.InstancedStaticMeshComponent) else 1
            if n == 0:
                continue
            st = stats[name]
            st["n"] += n
            if blocks_pawn(comp):
                st["pawn"] += n
            if st["where"] is None:
                st["where"] = a.get_actor_location()
                st["folder"] = str(a.get_folder_path())
                ext = sm.get_bounds().box_extent
                st["size"] = max(ext.x, ext.y, ext.z) * 2.0
            st["shapes"] = mesh_has_shapes(sm)
    bad = []
    # gevelonderdelen van de huizen-bouwset (kozijnen, luiken, ankers, balkkoppen, luifels): zitten tegen/boven de muur;
    # alleen de deuren tellen mee
    FACADE = ("SM_Kit_Kozijn", "SM_Kit_Luik", "SM_Kit_Anker", "SM_Kit_Balkkop", "SM_Kit_Korbeel", "SM_Kit_Luifel")
    for name, st in stats.items():
        if name.startswith(FACADE):
            continue
        if st["size"] < MIN_SIZE:
            continue
        if st["pawn"] < st["n"] or not st["shapes"]:
            bad.append((name, st))
    bad.sort(key=lambda x: (-x[1]["size"] * (x[1]["n"] - x[1]["pawn"] + (0 if x[1]["shapes"] else x[1]["n"]))))

    kit = json.loads((TERRAIN / "huizen_kit.json").read_text(encoding="utf-8"))
    no_door = [n[8:] for n, p in kit.items() if n.startswith("SM_Huis_") and not any("Deur" in q["m"] for q in p)]
    no_win = [n[8:] for n, p in kit.items() if n.startswith("SM_Huis_") and not any("Kozijn" in q["m"] for q in p)]

    day = datetime.date.today().isoformat()
    out = REPO / "docs" / "audit" / f"props_{day}.md"
    lines = [f"# Controle voorwerpen en huizen {day}", "",
             f"{len(stats)} meshes bekeken (groter dan {MIN_SIZE:.0f} cm, zonder gras/decals/glas). "
             f"**{len(bad)} meshes waar de speler (deels) doorheen loopt.**", "",
             "| mesh | grootte (cm) | stuks | botst met speler | botsingsvorm | map | voorbeeld (x, y, z) |", "|---|---|---|---|---|---|---|"]
    for name, st in bad:
        w = st["where"]
        lines.append(f"| {name} | {st['size']:.0f} | {st['n']} | {st['pawn']} | {'ja' if st['shapes'] else '**nee**'} | "
                     f"{st['folder']} | {w.x:.0f}, {w.y:.0f}, {w.z:.0f} |")
    lines += ["", f"**Huizen zonder deur uit de bouwset ({len(no_door)}):** {', '.join(no_door) or '-'}",
              f"**Huizen zonder ramen ({len(no_win)}):** {', '.join(no_win) or '-'}"]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    unreal.log_warning(f"[EW] audit-props: {len(stats)} meshes, {len(bad)} zonder (volledige) botsing, "
                       f"{len(no_door)} huizen zonder deur -> {out}")


_state = {"n": 0, "h": None}


def _tick(_dt):
    _state["n"] += 1
    if _state["n"] == 60:
        unreal.unregister_slate_post_tick_callback(_state["h"])
        main()
        if "--quit" in sys.argv:
            unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


load()
_state["h"] = unreal.register_slate_post_tick_callback(_tick)
