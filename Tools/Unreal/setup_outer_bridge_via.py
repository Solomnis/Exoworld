"""Tussenpunten aan beide kanten van de buitenste brug bij de Dorppoort (2026-12-01).

  py "<repo>/Tools/Unreal/setup_outer_bridge_via.py" [--check]

Reden: de padzoeker ziet alleen de navmesh rond de NPC (30-100 m). dorp_out in setup_npcs.py ligt tussen de twee bruggen,
dus niets stuurde mensen van buiten naar de buitenste brug (Brug_Dorppoort_Buiten). Op zondag met tempo 30 bleven drie
dorpelingen bij de buitengracht rondlopen (test zt1). Met deze punten halen ze ook dorp_out, maar ze komen daarna nog
steeds niet door de Dorppoort (test zt2): dat is een ander probleem en nog niet opgelost. Dit script zoekt stops met precies [dorp_out, dorp_in] (naar de stad) of
[dorp_in, dorp_out] (naar buiten) en zet de twee punten erbij aan de buitenkant. De rest van de stops wordt vergeleken.
Na setup_npcs.py opnieuw draaien; opnieuw draaien mag. Logregels: [EW] brugvia: ...
"""
import json
import math
import sys
from pathlib import Path

import unreal

CHECK = "--check" in sys.argv
REPO = Path(__file__).resolve().parents[2]
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
BRIDGE, ORIGIN = "Brug_Dorppoort_Buiten", (201330.0, 498760.0)
DORP_OUT = (-22500.0, -4000.0)                      # zoals in setup_npcs.py
BEYOND = 2.5                                        # m voorbij het einde van het brugdek
HALF = 90.0                                         # cm: midden van een NPC boven de grond


def log(m):
    unreal.log_warning(f"[EW] brugvia: {m}")


def main():
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAP_PATH:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    world = ues.get_editor_world()
    if world.get_path_name().split(".")[0] != MAP_PATH:
        raise RuntimeError("Hattem openen mislukt")

    data = json.loads((REPO / "Art/Terrain/Hattem_1535/bridges.json").read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else next(v for v in data.values() if isinstance(v, list))
    b = [x for x in items if x.get("id") == BRIDGE]
    if len(b) != 1:
        raise RuntimeError(f"{BRIDGE}: {len(b)}x gevonden in bridges.json")
    b = b[0]
    a = math.radians(b["yaw_rd"])
    ends = []
    for s in (1.0, -1.0):
        d = s * (b["length"] / 2 + BEYOND)
        x, y = b["rd"][0] + d * math.cos(a), b["rd"][1] + d * math.sin(a)
        ends.append(((x - ORIGIN[0]) * 100.0, (ORIGIN[1] - y) * 100.0))
    ends.sort()                                     # west (buiten) eerst: kleinste X
    mid = ((b["rd"][0] - ORIGIN[0]) * 100.0, (ORIGIN[1] - b["rd"][1]) * 100.0)

    r, wpl = 3000.0, unreal.WorldPartitionBlueprintLibrary
    res = wpl.get_intersecting_actor_descs(unreal.Box(unreal.Vector(mid[0] - r, mid[1] - r, -3000),
                                                      unreal.Vector(mid[0] + r, mid[1] + r, 4000)))
    wpl.load_actors([x.guid for x in (res[1] if isinstance(res, tuple) else res)])
    npcs = [x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
            if x.get_component_by_class(unreal.EWDailyRoutineComponent)]

    def ground(p):
        hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(*p, 1500.0), unreal.Vector(*p, -500.0),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, npcs,
                                                     unreal.DrawDebugTrace.NONE, True)
        d = hit.to_dict() if hit else None
        return (d["impact_point"].z, d["hit_actor"].get_actor_label()) if d and d["blocking_hit"] else (None, None)

    deck = ground(mid)
    g = [ground(p) for p in ends]
    log(f"brug midden {mid[0]:.0f} {mid[1]:.0f}: {deck}; buiten {ends[0][0]:.0f} {ends[0][1]:.0f}: {g[0]}; binnen {ends[1][0]:.0f} {ends[1][1]:.0f}: {g[1]}")
    if deck[0] is None or any(z is None for z, _ in g) or any(abs(z - deck[0]) > 120.0 for z, _ in g):
        raise RuntimeError("brug of oevers kloppen niet (meer dan 1,2 m hoogteverschil): niets veranderd")
    outer, inner = (unreal.Vector(*p, z + HALF) for p, (z, _) in zip(ends, g))

    def near(v, p):
        return math.hypot(v.x - p[0], v.y - p[1]) < 30.0

    plan = []
    other = 0
    for npc in npcs:
        c = npc.get_component_by_class(unreal.EWDailyRoutineComponent)
        stops = list(c.get_editor_property("stops"))
        edits = {}
        for i, s in enumerate(stops):
            via = list(s.get_editor_property("via"))
            k = [j for j, v in enumerate(via) if near(v, DORP_OUT)]
            if not k:
                continue
            if any(near(v, ends[0]) or near(v, ends[1]) for v in via):
                continue                            # al gedaan
            if len(via) == 2 and k == [0]:
                edits[i] = [outer, inner] + via     # naar de stad
            elif len(via) == 2 and k == [1]:
                edits[i] = via + [inner, outer]     # naar buiten
            else:
                other += 1
        if edits:
            plan.append((npc, c, edits))
            t = [(round(stops[i].get_editor_property("start_hour"), 2), str(stops[i].get_editor_property("activity")),
                  "naar de stad" if e[0] is outer else "naar buiten") for i, e in edits.items()]
            log(f"{npc.get_actor_label()}: {t}")
    log(f"{len(plan)} NPC's, {sum(len(e) for _, _, e in plan)} stops te veranderen; {other} stops met een andere vorm (niet aangeraakt)")
    if CHECK:
        log("controle: niets veranderd")
        return
    changed = []
    for npc, c, edits in plan:
        stops = list(c.get_editor_property("stops"))
        before = [s.export_text() for s in stops]
        for i, via in edits.items():
            s = stops[i]
            s.set_editor_property("via", via)
            stops[i] = s
        npc.modify()
        c.set_editor_property("stops", stops)
        after = [s.export_text() for s in c.get_editor_property("stops")]
        if len(after) != len(before) or any(after[i] != before[i] for i in range(len(before)) if i not in edits):
            raise RuntimeError(f"{npc.get_actor_label()}: een andere stop is veranderd; niets opgeslagen (sluit zonder opslaan)")
        changed.append(npc)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([n.get_package() for n in changed], False) if changed else True
    log(f"{len(changed)} NPC's aangepast, opgeslagen: {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
