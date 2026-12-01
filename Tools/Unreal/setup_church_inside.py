"""Kerkgangers van Hattem 1535 binnen in de kerk (2026-12-01, roadmap blok 1.2). Vervangt de plekken op het kerkhof van
setup_church_spots.py (dat draait alleen nog met --toch-buiten).

  py "<repo>/Tools/Unreal/setup_church_inside.py" [--check]

Past in de bestaande NPC's alleen de stops met activiteit "Kerk" aan (plek, kijkpunt, AcceptRadius 20) en slaat alleen
die NPC's op; met --check wordt niets veranderd. Andere stops worden vergeleken. Na setup_npcs.py opnieuw draaien.

Plekken in kerkcoördinaten (u = oost, v = noord, meters; Unreal lokaal X = u * 100, Y = -v * 100), omgerekend met de
echte plek van de kerk. Schip: rijen om de 1,9 m, in het midden een looppad van 2,2 m, vrij van de pijlers. Wie op zondag
het eerst komt, staat vooraan (oost). Vooraf: precies een holle kerk, vloerhoogte, vrije capsule, onderlinge afstand en
alles samen minder dan 20 m uit elkaar: dan blijft de kerk een openbare plek (BuildOptions, EWDailyRoutineComponent).
Daarom staat de pastoor nog voor in het koor en niet bij het hoofdaltaar (komt bij de mis, blok 1.4).
Niemand mag in het gebied staan waarin de deur voor NPC's open blijft (anders staat hij de hele dienst open).
Direct na het laden van de kaart is de botsing soms nog niet klaar: het script stopt dan vanzelf, gewoon opnieuw draaien.
Zelftest: op een pijler moet de ruimtetest iets raken. Wie de kerk in zijn vrije tijd kiest, krijgt de plek van een
ander en kan die dus nog overlappen. Logregels: [EW] kerkbinnen: ...
"""
import math
import sys

import unreal

CHECK = "--check" in sys.argv
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
CHURCH = "SM_Kerk_Hattem_Hol"
WHERE = (8511.0, 2904.0)
FLOOR = 12.6                                        # cm boven de oorsprong van de kerk
ALTAR = (24.0, -0.1)                                # hier kijkt iedereen naar (u, v)
PILLAR = (-6.6, -2.95)                              # midden van een pijler, voor de zelftest
MIN_GAP, MAX_WIDTH = 165.0, 1950.0
# vaste plekken; de rest op volgorde van aankomst op zondag (zoals ORDER in setup_church_spots.py)
FIXED = {"Pastoor": (7.0, -0.1), "Koster": (2.2, 4.1)}
ORDER = ["Zandkamp_Boer", "Zandkamp_Boerin", "Dorp_Keuterboer", "Knecht", "Bakker", "Pottenbakker", "Groenteboerin",
         "Weduwe", "Kaasboer", "Timmerman", "Marktvrouw", "Visvrouw", "Metselaar", "Huisvrouw", "Eierboerin", "Boerin",
         "Buurvrouw", "Dienstmeid", "Drost", "Tuinvrouw"]
ROWS = [0.3 - 1.9 * i for i in range(5)]            # u van voor (oost) naar achter (west)
COLS = [0.1, 2.3, -1.7, 4.1]                        # v; het looppad ligt tussen 0,1 en 2,3
SPOTS = [(u, v) for u in ROWS for v in COLS]


def log(m):
    unreal.log_warning(f"[EW] kerkbinnen: {m}")


def main():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world.get_path_name().split(".")[0] != MAP_PATH:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        if world.get_path_name().split(".")[0] != MAP_PATH:
            raise RuntimeError("Hattem openen mislukt")
    r = 4000.0
    res = unreal.WorldPartitionBlueprintLibrary.get_intersecting_actor_descs(
        unreal.Box(unreal.Vector(WHERE[0] - r, WHERE[1] - r, -3000), unreal.Vector(WHERE[0] + r, WHERE[1] + r, 6000)))
    unreal.WorldPartitionBlueprintLibrary.load_actors([d.guid for d in (res[1] if isinstance(res, tuple) else res)])

    churches, npcs, people, doors = [], [], {}, []
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        c = a.get_component_by_class(unreal.EWDailyRoutineComponent)
        if c:
            npcs.append(a)
            if any(str(s.get_editor_property("activity")) == "Kerk" for s in c.get_editor_property("stops")):
                people[a.get_actor_label().replace("EWNPC_", "")] = a
        elif isinstance(a, unreal.EWDoor) and a.actor_has_tag("EWKerkDeur"):
            doors.append(a)
        elif isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh:
            if a.static_mesh_component.static_mesh.get_name() == CHURCH:
                churches.append(a)
    if len(churches) != 1:
        raise RuntimeError(f"precies een {CHURCH} verwacht, gevonden: {len(churches)}")
    if len(doors) != 2:
        raise RuntimeError(f"twee kerkdeuren verwacht, gevonden: {len(doors)}")
    wanted = set(FIXED) | set(ORDER)
    if set(people) != wanted or len(ORDER) != len(SPOTS):
        raise RuntimeError(f"namen kloppen niet: onbekend {sorted(set(people) - wanted)}, mist {sorted(wanted - set(people))}, "
                           f"{len(ORDER)} namen en {len(SPOTS)} plekken")
    tf = churches[0].get_actor_transform()

    def place(u, v, up):
        """Kerkcoördinaten (m) -> wereld (cm); up = cm boven de oorsprong van de kerk."""
        return unreal.MathLibrary.transform_location(tf, unreal.Vector(u * 100.0, -v * 100.0, up))

    def floor_hit(u, v):
        hit = unreal.SystemLibrary.line_trace_single(
            world, place(u, v, 250.0), place(u, v, -100.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, npcs,
            unreal.DrawDebugTrace.NONE, True)
        d = hit.to_dict() if hit else None
        return (d["impact_point"].z - tf.translation.z, d["hit_actor"]) if d and d["blocking_hit"] else (None, None)

    def blockers(u, v):
        """Wat een NPC hier raakt (capsule iets groter dan 35/90 cm, 10 cm boven de vloer)."""
        hits = unreal.SystemLibrary.capsule_overlap_actors(
            world, place(u, v, FLOOR + 102.0), 42.0, 92.0,
            [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2], None, npcs + doors)
        return [h.get_actor_label() for h in (hits or [])]

    def holds_door_open(u, v):
        """Staat een NPC (straal 35 cm + 15 cm ruimte) hier in het gebied waarin een deur voor NPC's open blijft?"""
        for d in doors:
            q = d.get_actor_transform().inverse_transform_location(place(u, v, FLOOR))
            wide = abs(d.get_editor_property("hinge_y")) + d.get_editor_property("trigger_extra_width")
            if abs(q.x) < d.get_editor_property("trigger_depth") + 50.0 and abs(q.y) < wide + 50.0:
                return True
        return False

    if not holds_door_open(-9.25, -5.0) or holds_door_open(*FIXED["Pastoor"]):
        raise RuntimeError("de deurtest werkt niet: niets veranderd")
    test = blockers(*PILLAR)
    log(f"{len(people)} kerkgangers van {len(npcs)} NPC's; zelftest op een pijler raakt {test}")
    if churches[0].get_actor_label() not in test:
        raise RuntimeError("de ruimtetest ziet de pijler niet: niets veranderd")
    plan = {**FIXED, **dict(zip(ORDER, SPOTS))}
    bad = []
    for name, (u, v) in plan.items():
        z, what = floor_hit(u, v)
        hits = blockers(u, v)
        if z is None or what != churches[0] or abs(z - FLOOR) > 3.0 or hits or holds_door_open(u, v):
            bad.append((name, u, v, z, what.get_actor_label() if what else None, hits,
                        "houdt de deur open" if holds_door_open(u, v) else ""))
    pts = [(n, place(u, v, 0.0)) for n, (u, v) in plan.items()]
    dist = sorted((math.hypot(p.x - q.x, p.y - q.y), n, m) for i, (n, p) in enumerate(pts) for m, q in pts[:i])
    log(f"{len(plan)} plekken; kleinste afstand {dist[0][0]:.0f} cm ({dist[0][1]}-{dist[0][2]}), grootste {dist[-1][0]:.0f} cm "
        f"(moet onder {MAX_WIDTH:.0f} blijven); fout: {bad or 'geen'}")
    if bad or dist[0][0] < MIN_GAP or dist[-1][0] > MAX_WIDTH:
        raise RuntimeError("plekken kloppen niet: niets veranderd")

    altar = place(*ALTAR, FLOOR + 100.0)
    changed = []
    for name, (u, v) in plan.items():
        a = people[name]
        c = a.get_component_by_class(unreal.EWDailyRoutineComponent)
        stops = list(c.get_editor_property("stops"))
        before = [s.export_text() for s in stops]
        kerk = [i for i, s in enumerate(stops) if str(s.get_editor_property("activity")) == "Kerk"]
        p = place(u, v, FLOOR + 100.0)
        log(f"{name}: stops {kerk} -> {p.x:.0f} {p.y:.0f} {p.z:.0f} (u {u:.1f}, v {v:.1f})")
        if CHECK:
            continue
        for i in kerk:
            s = stops[i]
            s.set_editor_property("location", p)
            s.set_editor_property("look_at", altar)
            s.set_editor_property("accept_radius", 20.0)
            stops[i] = s
        a.modify()
        c.set_editor_property("stops", stops)
        after = [s.export_text() for s in c.get_editor_property("stops")]
        if len(after) != len(before) or any(after[i] != before[i] for i in range(len(before)) if i not in kerk):
            raise RuntimeError(f"{name}: een andere stop is veranderd; niets opgeslagen (sluit zonder opslaan)")
        changed.append(a)
    if CHECK:
        log("controle: niets veranderd")
        return
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in changed], False)
    log(f"{len(changed)} NPC's aangepast, opgeslagen: {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
