"""VERVANGEN door setup_church_inside.py (kerkgangers staan nu binnen). Draait alleen nog met --toch-buiten.

Geeft elke kerkganger in Hattem 1535 een eigen plek bij het zuidportaal (2026-12-01).

  py "<repo>/Tools/Unreal/setup_church_spots.py" [--check]

Reden: 22 van de 38 NPC's hadden voor "Kerk" precies hetzelfde punt (setup_npcs.py, `kerk`). Ze stonden door elkaar heen
en de dienstmeid kon niet meer weg. Dit script past in de bestaande NPC's alleen de stops met activiteit "Kerk" aan:
plek, kijkpunt (naar de kerk) en AcceptRadius 20 (zoals bij werkplekken met een kijkpunt). De rest blijft gelijk en dat
wordt gecontroleerd; daarna worden alleen deze NPC's opgeslagen. Met --check wordt niets veranderd.
Na setup_npcs.py opnieuw draaien (dat zet alle NPC's weer op hetzelfde punt); setup_npcs.py herinnert daaraan.

Plekken: raster rond het oude punt, op de grond (niet op een graf), met een vrije capsule, SPACING uit elkaar en CLEAR
van grafkruisen, zerken en hek, en zonder hek of muur tussen de plek en het oude punt. SPACING is meer dan twee
NPC-breedtes (2 x 70 cm), zodat iemand ook tussen de anderen weg kan. De capsuletest wordt eerst gecontroleerd op een
plek waar een grafkruis staat; ziet hij dat niet, dan stopt het script. Vaste volgorde, dus elke keer hetzelfde. Alles ligt binnen MAX_DIST van het oude punt:
samen minder dan 20 m, zodat BuildOptions (EWDailyRoutineComponent) de kerk als een openbare plek blijft tellen.
Wie de kerk in zijn vrije tijd kiest, krijgt de plek van een ander en kan dus nog iemand overlappen.
Logregels: [EW] kerkplek: ...
"""
import math
import sys

import unreal

CHECK = "--check" in sys.argv
if not CHECK and "--toch-buiten" not in sys.argv:
    raise RuntimeError("[EW] vervangen door setup_church_inside.py; alleen met --toch-buiten zet dit iedereen weer buiten")
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
OLD = (8364.5, 4604.8)            # het oude gedeelde punt (Unreal, cm)
CHURCH_Y = 2904.0                 # midden van de kerk: kerkgangers kijken naar -Y
SPACING, CLEAR, MAX_DIST, STEP = 165.0, 55.0, 1000.0, 15.0
ENTRANCE = (7500.0, 4900.0)       # hekpoort waar de kerkgangers binnenkomen (blockout.json kerkhof.gates)
# Volgorde van aankomst op zondag (uit een spellog van 2026-12-01). Wie het eerst komt staat het verst van ENTRANCE,
# zodat wie later komt niet tussen de anderen door hoeft. Achteraan (dichtst bij de poort) wie op zondag niet komt: die
# plekken zijn dan vrij als looppad. Namen die hier niet in staan komen daar nog achter, op alfabet.
ORDER = ["Pastoor", "Koster", "Zandkamp_Boer", "Zandkamp_Boerin", "Dorp_Keuterboer", "Knecht", "Bakker", "Pottenbakker",
         "Groenteboerin", "Weduwe", "Kaasboer", "Timmerman", "Marktvrouw", "Visvrouw", "Metselaar", "Huisvrouw",
         "Eierboerin", "Boerin", "Buurvrouw", "Dienstmeid", "Drost", "Tuinvrouw"]


def log(m):
    unreal.log_warning(f"[EW] kerkplek: {m}")


def ground(world, x, y, ignore):
    """Grondhoogte (cm) en de actor daar, of None."""
    hit = unreal.SystemLibrary.line_trace_single(
        world, unreal.Vector(x, y, 1500.0), unreal.Vector(x, y, -500.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False,
        ignore, unreal.DrawDebugTrace.NONE, True)
    if not hit:
        return None
    d = hit.to_dict()
    return (d["impact_point"].z, d["hit_actor"]) if d["blocking_hit"] else None


def blockers(world, x, y, gz, ignore):
    """Wat een NPC hier in de weg zit; capsule iets groter dan een NPC (35/90 cm), net boven de grond."""
    hits = unreal.SystemLibrary.capsule_overlap_actors(
        world, unreal.Vector(x, y, gz + 105.0), 42.0, 92.0,
        [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2], None, ignore)
    return [h for h in (hits or []) if not isinstance(h, unreal.LandscapeProxy)]


def walled_off(world, x, y, gz, base_z, ignore):
    """Staat er een hek of muur tussen het oude punt en deze plek? (50 cm boven de grond, kruisen e.d. tellen niet)"""
    hit = unreal.SystemLibrary.line_trace_single(
        world, unreal.Vector(OLD[0], OLD[1], base_z + 50.0), unreal.Vector(x, y, gz + 50.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, ignore, unreal.DrawDebugTrace.NONE, True)
    return bool(hit and hit.to_dict()["blocking_hit"])


def main():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world.get_path_name().split(".")[0] != MAP_PATH:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    r = MAX_DIST + 400.0
    res = unreal.WorldPartitionBlueprintLibrary.get_intersecting_actor_descs(
        unreal.Box(unreal.Vector(OLD[0] - r, OLD[1] - r, -3000), unreal.Vector(OLD[0] + r, OLD[1] + r, 6000)))
    descs = res[1] if isinstance(res, tuple) else res
    unreal.WorldPartitionBlueprintLibrary.load_actors([d.guid for d in descs])
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()

    people, npcs, obstacles, see_past, crosses = [], [], [], [], []
    for a in actors:
        c = a.get_component_by_class(unreal.EWDailyRoutineComponent)
        if c:
            npcs.append(a)
            if any(str(s.get_editor_property("activity")) == "Kerk" for s in c.get_editor_property("stops")):
                people.append(a)
        elif isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh:
            name = a.static_mesh_component.static_mesh.get_name()
            if name.startswith(("SM_Kerkhof_", "SM_Prop_")):
                o, e = a.get_actor_bounds(False)
                if math.dist((o.x, o.y), OLD) < MAX_DIST + 300.0:
                    obstacles.append((o.x, o.y, e.x, e.y))
                    if "_Hek" not in name:
                        see_past.append(a)
                    if "_Kruis" in name:
                        crosses.append((o.x, o.y))
    rank = {f"EWNPC_{name}": i for i, name in enumerate(ORDER)}
    people.sort(key=lambda a: (rank.get(a.get_actor_label(), len(ORDER)), a.get_actor_label()))
    log(f"{len(people)} kerkgangers van {len(npcs)} NPC's, {len(obstacles)} voorwerpen in de buurt")

    base = ground(world, OLD[0], OLD[1], npcs)
    if not base or not people:
        raise RuntimeError("geen grond bij het oude punt of geen kerkgangers")
    # zelftest: een capsule op een grafkruis moet iets raken, en een lijn naar het midden van de kerk een muur
    if not crosses:
        raise RuntimeError("geen grafkruis gevonden voor de zelftest")
    kx, ky = min(crosses, key=lambda c: math.dist(c, OLD))
    found = blockers(world, kx, ky, base[0], npcs)
    wall = walled_off(world, OLD[0], CHURCH_Y, base[0], base[0], npcs + see_past)
    log(f"zelftest: op het kruis ({kx:.0f}, {ky:.0f}) raakt de capsule {[b.get_actor_label() for b in found]}; kerkmuur gezien: {wall}")
    if not found or not wall:
        raise RuntimeError("de ruimte- of muurtest werkt niet: niets veranderd")
    n = int(MAX_DIST / STEP)
    grid = sorted(((OLD[0] + i * STEP, OLD[1] + j * STEP) for i in range(-n, n + 1) for j in range(-n, n + 1)),
                  key=lambda p: (round(math.dist(p, OLD), 1), p))
    spots, why = [], {"afstand": 0, "voorwerp": 0, "grond": 0, "hek of muur": 0, "geen ruimte": 0}
    for x, y in grid:
        if len(spots) == len(people):
            break
        if math.dist((x, y), OLD) > MAX_DIST or any(math.dist((x, y), s[:2]) < SPACING for s in spots):
            why["afstand"] += 1
            continue
        if any(math.hypot(max(abs(x - ox) - ex, 0.0), max(abs(y - oy) - ey, 0.0)) < CLEAR for ox, oy, ex, ey in obstacles):
            why["voorwerp"] += 1
            continue
        g = ground(world, x, y, npcs)
        if not g or not isinstance(g[1], unreal.LandscapeProxy) or abs(g[0] - base[0]) > 60.0:
            why["grond"] += 1
            continue
        if walled_off(world, x, y, g[0], base[0], npcs + see_past):
            why["hek of muur"] += 1
            continue
        if blockers(world, x, y, g[0], npcs):
            why["geen ruimte"] += 1
            continue
        spots.append((x, y, g[0]))
    log(f"{len(spots)} plekken gevonden; afgekeurd: {why}")
    if len(spots) < len(people):
        raise RuntimeError("te weinig vrije plekken: niets veranderd")
    spots.sort(key=lambda q: (-round(math.dist(q[:2], ENTRANCE), 1), q))
    gap = min(math.dist(a[:2], b[:2]) for i, a in enumerate(spots) for b in spots[:i])
    width = max(math.dist(a[:2], b[:2]) for i, a in enumerate(spots) for b in spots[:i])
    log(f"kleinste onderlinge afstand {gap:.0f} cm, grootste {width:.0f} cm (moet onder 2000 blijven)")
    if width >= 2000.0:
        raise RuntimeError("plekken liggen te ver uit elkaar: niets veranderd")

    changed = []
    for a, (x, y, gz) in zip(people, spots):
        c = a.get_component_by_class(unreal.EWDailyRoutineComponent)
        stops = list(c.get_editor_property("stops"))
        before = [s.export_text() for s in stops]
        kerk = [i for i, s in enumerate(stops) if str(s.get_editor_property("activity")) == "Kerk"]
        log(f"{a.get_actor_label()}: stops {kerk} -> {x:.0f} {y:.0f} (grond {gz:.0f})")
        if CHECK:
            continue
        for i in kerk:
            s = stops[i]
            z = gz + 100.0                       # net als het oude punt (setup_npcs.py `at`): 1 m boven de grond
            s.set_editor_property("location", unreal.Vector(x, y, z))
            s.set_editor_property("look_at", unreal.Vector(x, CHURCH_Y, z))
            s.set_editor_property("accept_radius", 20.0)
            stops[i] = s
        a.modify()
        c.set_editor_property("stops", stops)
        after = [s.export_text() for s in c.get_editor_property("stops")]
        if len(after) != len(before) or any(after[i] != before[i] for i in range(len(before)) if i not in kerk):
            raise RuntimeError(f"{a.get_actor_label()}: een andere stop is veranderd; niets opgeslagen (sluit zonder opslaan)")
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
