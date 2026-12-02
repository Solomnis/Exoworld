"""Zondagsmis in de kerk van Hattem 1535: wie, wanneer en waar (2026-12-01, roadmap blok 1.4 a en b).

  py "<repo>/Tools/Unreal/setup_church_mass.py" [--check]

Volgorde na setup_npcs.py: setup_church_inside.py, setup_church_furniture.py --hattem (als de inrichting ontbreekt), dan dit
script. Opnieuw draaien mag: wat al goed staat, blijft gelijk. Met --check wordt niets veranderd.

Tijden zijn speelwaarden ❓ (geen bron voor Hattem). Bij normaal tempo (30) duurt 100 s lopen 50 spelminuten, dus wie om 8 uur
vertrekt, is er pas rond 9 uur. Mis ongeveer 9.30-10.30; om 11 uur gaan de meesten naar huis.
- De zondagsstop "Kerk" van de kerkgangers wordt "Mis": zelfde gevoel en even stil, maar geen openbare plek (BuildOptions).
- Iedereen met een eigen zondagsstop vertrekt om 7.30, de dorpelingen van buiten de stad veel eerder (FAR_START).
- Elke kerk- en misstop krijgt RouteGoal buiten voor de deur, anders eindigt de straatroute soms achter de kerk.
- Het zondagse marktbezoek van koster en pastoor wordt een kerkbezoek (SUNDAY_MARKET).
- Gewone dagstops die op zondag door de mis heen liepen, gelden op zondag niet meer (NOT_SUNDAY).
- De pastoor staat op zondag vanaf 9.00 op de trede voor het hoofdaltaar en van 10.30 tot 12.00 op zijn oude plek in het koor.
Vooraf: precies een kerk en een hoofdaltaar, de vloer van de trede en een vrije plek. Alle andere stops en velden worden
vergeleken. Alleen veranderde NPC's worden opgeslagen. Logregels: [EW] mis: ...
"""
import sys

import unreal

CHECK = "--check" in sys.argv
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
CHURCH, ALTAR_LABEL = "SM_Kerk_Hattem_Hol", "KerkInr_Altaar_Hoofd"
WHERE = (8511.0, 2904.0)
FLOOR, STEP = 12.6, 16.0                            # cm: vloer boven de oorsprong van de kerk, hoogte van de trede
PRIEST = (24.30, -0.1)                              # (u, v) op de trede; de voorkant van het altaarkleed zit op u ~24,84
LOOK = (25.6, -0.1)
PRIEST_HOUR = 8.5                                   # zt4: om 9.00 vertrokken, pas 9.37 bij het altaar (stil tussen de mensen)
SUNDAY = 1                                          # FEWRoutineStop.Days: bit 0 = zondag, 0 = elke dag
# iedereen in de stad om 7.30: om 8 uur waren wie eerst ging praten pas ~9.55 in de kerk, of niet (test zt1, 2026-12-01)
MASS_START = 7.5
# dorpelingen: bij tempo 30 kost de weg (555-732 m hemelsbreed) ongeveer 4 tot 4,5 spelluren (test zt3). Een speelwaarde door de
# snelle klok ❓, geen echte reistijd. De poort gaat om 6 uur open; ze zijn daar pas rond 7 uur. Thuis begint daarom om 4.00.
FAR_START = {"Zandkamp_Boer": 4.25, "Zandkamp_Boerin": 4.25, "Dorp_Keuterboer": 4.75}   # zt4: 9.19-9.42 aan, mis 9.30
FAR_HOME = (5.5, 4.0)                               # begin van de zondagse "Thuis": oud, nieuw
DOOR_OUT = (-9.25, -9.6)                            # (u, v) buiten voor de kerkdeur: einde van de straatroute (RouteGoal)
EXPECTED = 15                                       # kerkgangers met een eigen zondagsstop (zonder pastoor en koster)
# (NPC, begin, activiteit): geldt niet meer op zondag
NOT_SUNDAY = [("Pastoor", 8.5, "Thuis"), ("Huisvrouw", 10.0, "Thuis"), ("Knecht", 10.0, "Werken"),
              # 2026-12-02: op zondag werd niet gesmeed (zondagsrust); zs1-zs3 hamerden smid en knecht nog
              ("Smid", 7.0, "Werken"), ("Smid", 13.0, "Werken"), ("Smidsknecht", 6.75, "Werken"), ("Smidsknecht", 13.0, "Werken")]
# marktbezoek dat alleen op zondag geldt (de markt is dan dicht) wordt een kerkbezoek op de eigen kerkplek. Zondag weghalen
# kan niet: dan wordt Days 0 en dat betekent elke dag. (NPC, begin, begin van de kerkstop waarvan de plek komt)
SUNDAY_MARKET = [("Koster", 10.0, 6.0), ("Pastoor", 11.0, 5.5)]


def log(m):
    unreal.log_warning(f"[EW] mis: {m}")


def info(s):
    return round(s.get_editor_property("start_hour"), 2), str(s.get_editor_property("activity")), s.get_editor_property("days")


def main():
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAP_PATH:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    world = ues.get_editor_world()
    if world.get_path_name().split(".")[0] != MAP_PATH:
        raise RuntimeError("Hattem openen mislukt")
    r, wpl = 4000.0, unreal.WorldPartitionBlueprintLibrary
    res = wpl.get_intersecting_actor_descs(unreal.Box(unreal.Vector(WHERE[0] - r, WHERE[1] - r, -3000),
                                                      unreal.Vector(WHERE[0] + r, WHERE[1] + r, 6000)))
    wpl.load_actors([d.guid for d in (res[1] if isinstance(res, tuple) else res)])

    churches, altars, npcs = [], [], {}
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_component_by_class(unreal.EWDailyRoutineComponent):
            npcs[a.get_actor_label().replace("EWNPC_", "")] = a
        elif isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh:
            if a.static_mesh_component.static_mesh.get_name() == CHURCH:
                churches.append(a)
            elif a.get_actor_label() == ALTAR_LABEL:
                altars.append(a)
    if len(churches) != 1 or len(altars) != 1:
        raise RuntimeError(f"precies een kerk en een hoofdaltaar verwacht, gevonden: {len(churches)} en {len(altars)}")
    tf = churches[0].get_actor_transform()

    def place(u, v, up):
        return unreal.MathLibrary.transform_location(tf, unreal.Vector(u * 100.0, -v * 100.0, up))

    # --- de plek van de pastoor: op de trede van het altaar, niets in de weg
    everyone = list(npcs.values())
    hit = unreal.SystemLibrary.line_trace_single(world, place(*PRIEST, 250.0), place(*PRIEST, -100.0),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, everyone,
                                                 unreal.DrawDebugTrace.NONE, True)
    d = hit.to_dict() if hit else None
    z = d["impact_point"].z - tf.translation.z if d and d["blocking_hit"] else None
    on = d["hit_actor"].get_actor_label() if z is not None else None

    def touches(u, v):
        got = unreal.SystemLibrary.capsule_overlap_actors(
            world, place(u, v, FLOOR + STEP + 102.0), 38.0, 92.0,
            [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2], None, everyone)
        return [a.get_actor_label() for a in (got or [])]

    here, test = touches(*PRIEST), touches(25.3, -0.1)
    log(f"plek pastoor: vloer {z if z is None else round(z, 1)} cm ({on}), raakt {here or 'niets'}; zelftest in het altaar raakt {test}")
    if on != ALTAR_LABEL or abs(z - FLOOR - STEP) > 2.0 or here or ALTAR_LABEL not in test:
        raise RuntimeError("plek van de pastoor klopt niet: niets veranderd (na het laden: opnieuw proberen)")
    goal = place(*DOOR_OUT, FLOOR + 100.0)
    log(f"straatroutes eindigen bij {goal.x:.0f} {goal.y:.0f} {goal.z:.0f}")
    p_altar, p_look = place(*PRIEST, FLOOR + STEP + 100.0), place(*LOOK, FLOOR + STEP + 100.0)

    # --- nieuwe stops uitrekenen (nog niets veranderen)
    plan, people = {}, 0
    for name, a in sorted(npcs.items()):
        c = a.get_component_by_class(unreal.EWDailyRoutineComponent)
        stops = list(c.get_editor_property("stops"))
        edits = {}                                  # nummer -> (veld, waarde)
        for i, s in enumerate(stops):
            start, act, days = info(s)
            if days == SUNDAY and act in ("Kerk", "Mis") and 4.0 <= start <= 8.5 and name != "Pastoor":
                people += 1
                want = [("activity", unreal.Name("Mis")), ("start_hour", FAR_START.get(name, MASS_START))]
                edits[i] = [(k, v) for k, v in want if str(s.get_editor_property(k)) != str(v)]
            elif name in FAR_START and days == SUNDAY and act == "Thuis" and start == FAR_HOME[0]:
                edits[i] = [("start_hour", FAR_HOME[1])]
        for who, hour, act in NOT_SUNDAY:
            if who != name:
                continue
            found = [i for i, s in enumerate(stops) if info(s)[:2] == (hour, act)]
            if len(found) != 1:
                raise RuntimeError(f"{name}: precies een stop {hour} {act} verwacht, gevonden {len(found)}; niets veranderd")
            days = info(stops[found[0]])[2]
            new = (127 if days == 0 else days) & ~SUNDAY
            if not new:
                raise RuntimeError(f"{name}: stop {hour} {act} geldt alleen op zondag; niets veranderd")
            edits[found[0]] = [("days", new)] if new != days else []
        swap = {}
        for who, hour, church_hour in SUNDAY_MARKET:
            if who != name:
                continue
            base = [s for s in stops if info(s) == (church_hour, "Kerk", 0)]
            old = [i for i, s in enumerate(stops) if info(s) == (hour, "Markt", SUNDAY)]
            done = [i for i, s in enumerate(stops) if info(s) == (hour, "Kerk", SUNDAY)]
            if len(base) != 1 or len(old) + len(done) != 1:
                raise RuntimeError(f"{name}: kerkstop {len(base)}x, zondagse markt {len(old)}x, al omgezet {len(done)}x; niets veranderd")
            if old:
                swap[old[0]] = base[0]
        add = []
        if name == "Pastoor":
            base = [s for s in stops if info(s) == (5.5, "Kerk", 0)]
            if len(base) != 1:
                raise RuntimeError("pastoor: geen kerkstop om 5.30; niets veranderd")
            for i, s in enumerate(stops):
                if info(s) == (9.0, "Mis", SUNDAY):
                    edits[i] = [("start_hour", PRIEST_HOUR)]
            for hour, act, loc, look in ((PRIEST_HOUR, "Mis", p_altar, p_look),
                                         (10.5, "Kerk", base[0].get_editor_property("location"), base[0].get_editor_property("look_at"))):
                if not any(info(s)[1:] == (act, SUNDAY) and (info(s)[0] == hour or (act == "Mis" and info(s)[0] == 9.0)) for s in stops):
                    add.append((base[0], hour, act, loc, look))
        for i, s in enumerate(stops):
            g = s.get_editor_property("route_goal")
            if (info(s)[1] in ("Kerk", "Mis") or i in swap) and (abs(g.x - goal.x) + abs(g.y - goal.y) + abs(g.z - goal.z)) > 1.0:
                edits.setdefault(i, []).append(("route_goal", goal))
        edits = {i: e for i, e in edits.items() if e}
        if edits or add or swap:
            plan[name] = (a, c, edits, add, swap)
            text = "; ".join(f"{info(stops[i])} -> {', '.join('deur' if k == 'route_goal' else f'{k}={v}' for k, v in e)}"
                             for i, e in edits.items())
            parts = [text] if text else []
            parts += [f"{info(stops[i])} -> kerkbezoek" for i in swap] + [f"nieuw {h:g} {act} (zondag)" for _, h, act, _, _ in add]
            log(f"{name}: {'; '.join(parts)}")
    log(f"{people} kerkgangers met een zondagsstop, {len(plan)} NPC's te veranderen")
    if people != EXPECTED:
        raise RuntimeError(f"{EXPECTED} kerkgangers verwacht: niets veranderd")
    if CHECK:
        log("controle: niets veranderd")
        return

    changed = []
    for name, (a, c, edits, add, swap) in plan.items():
        stops = list(c.get_editor_property("stops"))
        before = [s.export_text() for s in stops]
        for i, e in edits.items():
            s = stops[i]
            for k, v in e:
                s.set_editor_property(k, v)
            stops[i] = s
        for i, base in swap.items():
            s = base.copy()
            s.set_editor_property("route_goal", goal)
            s.set_editor_property("start_hour", info(stops[i])[0])
            s.set_editor_property("days", SUNDAY)
            stops[i] = s
        for base, hour, act, loc, look in add:
            s = base.copy()
            for k, v in (("start_hour", hour), ("activity", unreal.Name(act)), ("days", SUNDAY), ("location", loc), ("look_at", look),
                         ("accept_radius", 20.0), ("route_goal", goal)):
                s.set_editor_property(k, v)
            stops.append(s)
        a.modify()
        c.set_editor_property("stops", stops)
        after = c.get_editor_property("stops")
        same = all(after[i].export_text() == before[i] for i in range(len(before)) if i not in edits and i not in swap)
        if len(after) != len(before) + len(add) or not same:
            raise RuntimeError(f"{name}: een andere stop is veranderd; niets opgeslagen (sluit zonder opslaan)")
        changed.append(a)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in changed], False) if changed else True
    log(f"{len(changed)} NPC's aangepast, opgeslagen: {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
