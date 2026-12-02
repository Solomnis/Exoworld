"""Thuisplek voor de gevel bij huizen zonder binnenkant (2026-12-02).

  py "<repo>/Tools/Unreal/setup_home_front.py" [--check]

Reden: smid en smidsknecht wonen in de smidse (006379, bewoners.json). Dat huis heeft geen binnenkant en geen NavLink aan
de deur, dus hun Thuis/Eten/Slapen-stops lagen in het midden van een dichte mesh. De padzoeker nam het dichtstbijzijnde
bereikbare punt, en dat lag binnen bij de buren (006375, achter Deur0): op zondag stonden ze daar 12-46 keer vast
(tests zs1/zs2). setup_npcs.py doet dit sinds vandaag ook zelf; dit script past alleen die stops aan op de bestaande kaart,
zonder alles opnieuw te maken. Alleen de locatie van stops op het huismidden verandert; de rest wordt vergeleken.
Opnieuw draaien mag. Logregels: [EW] thuisgevel: ...
"""
import json
import math
import sys
from pathlib import Path

import unreal

CHECK = "--check" in sys.argv
REPO = Path(__file__).resolve().parents[2]
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
ORIGIN = (201330.0, 498760.0)                       # zoals in setup_outer_bridge_via.py / setup_npcs.py
OUT = 1.0                                           # m voor de voorgevel
HALF = 90.0                                         # cm: midden van een NPC boven de grond
HOME_ACTS = ("Thuis", "Eten", "Slapen")              # werk in de herberg (waard, meid) blijft waar het is


def log(m):
    unreal.log_warning(f"[EW] thuisgevel: {m}")


def ue(x, y):
    return (x - ORIGIN[0]) * 100.0, (ORIGIN[1] - y) * 100.0


def main():
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAP_PATH:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    world = ues.get_editor_world()
    terrain = REPO / "Art/Terrain/Hattem_1535"
    bewoners = json.loads((terrain / "bewoners.json").read_text(encoding="utf-8")).get("bewoners", {})
    houses = {h["id"]: h for h in json.loads((terrain / "blockout.json").read_text(encoding="utf-8"))["houses"] if h.get("id")}

    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    with_door = {a.get_actor_label().split("_")[1] for a in actors
                 if isinstance(a, unreal.NavLinkProxy) and a.get_actor_label().startswith("HuisDeco_")
                 and a.get_actor_label().endswith("_NavLink")}
    npcs = {}
    for a in actors:
        c = a.get_component_by_class(unreal.EWDailyRoutineComponent)
        if c:
            npcs[a.get_actor_label().replace("EWNPC_", "")] = (a, c)

    def ground(x, y, ignore):
        hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 3000.0), unreal.Vector(x, y, -500.0),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, ignore,
                                                     unreal.DrawDebugTrace.NONE, True)
        d = hit.to_dict() if hit else None
        return (d["impact_point"].z, d["hit_actor"].get_actor_label()) if d and d["blocking_hit"] else (None, None)

    everyone = [a for a, _ in npcs.values()]
    plan = []
    for name, info in sorted(bewoners.items()):
        hid = info["huis"]
        if hid[-6:] in with_door or hid not in houses or name not in npcs:
            continue
        h = houses[hid]
        cx, cy = ue(*h["center"])
        ang = math.radians(h["yaw_deg"] + (180.0 if h.get("front", 1) < 0 else 0.0))
        d = h["length"] / 2 + OUT
        fx, fy = ue(h["center"][0] + d * math.cos(ang), h["center"][1] + d * math.sin(ang))
        z, on = ground(fx, fy, everyone)
        if z is None:
            raise RuntimeError(f"{name}: geen grond voor de gevel van {hid[-6:]}; niets veranderd")
        a, c = npcs[name]
        stops = list(c.get_editor_property("stops"))
        idx = [i for i, s in enumerate(stops)
               if str(s.get_editor_property("activity")) in HOME_ACTS
               and math.hypot(s.get_editor_property("location").x - cx, s.get_editor_property("location").y - cy) < 100.0]
        log(f"{name}: huis {hid[-6:]} zonder binnenkant, {len(idx)} stops op het midden "
            f"{[(round(stops[i].get_editor_property('start_hour'), 2), str(stops[i].get_editor_property('activity'))) for i in idx]}"
            f" -> {fx:.0f} {fy:.0f} {z + HALF:.0f} (grond: {on})")
        if idx:
            plan.append((a, c, idx, unreal.Vector(fx, fy, z + HALF)))
    log(f"{len(plan)} NPC's te veranderen")
    if CHECK:
        log("controle: niets veranderd")
        return
    changed = []
    for a, c, idx, loc in plan:
        stops = list(c.get_editor_property("stops"))
        before = [s.export_text() for s in stops]
        for i in idx:
            s = stops[i]
            s.set_editor_property("location", loc)
            stops[i] = s
        a.modify()
        c.set_editor_property("stops", stops)
        after = [s.export_text() for s in c.get_editor_property("stops")]
        if len(after) != len(before) or any(after[i] != before[i] for i in range(len(before)) if i not in idx):
            raise RuntimeError(f"{a.get_actor_label()}: een andere stop is veranderd; niets opgeslagen (sluit zonder opslaan)")
        changed.append(a)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in changed], False) if changed else True
    log(f"{len(changed)} NPC's aangepast, opgeslagen: {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
