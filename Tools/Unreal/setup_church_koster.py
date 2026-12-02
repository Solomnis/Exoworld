"""Hoek van de koster in de kerk van Hattem (2026-12-02, roadmap blok 1.5): tafel met zijn schrift om te lezen.

  py "<repo>/Tools/Unreal/setup_church_koster.py" [--check] [--weg]

Eerst: setup_church_furniture_materials.py (MI_Leer, MI_Papier), church_furniture.py, export en
import_assets.py --filter SM_Kerk_. Het schrift is een AEWReadable met tekst "Schrift_Koster" uit Config/EWGesprekken.json
(verzonnen, KERK_HINTS.md hints 1-4). Eigen tag EWKerkKoster: opnieuw draaien vervangt alleen deze twee actors; de rest
van de inrichting (setup_church_furniture.py) blijft staan. Logregels: [EW] kosterhoek: ...
"""
import math
import sys

import unreal

CHECK, REMOVE = "--check" in sys.argv, "--weg" in sys.argv
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
CHURCH = "SM_Kerk_Hattem_Hol"
PROPS = "/Game/Exoworld/Era1500/Props/"
TAG, FOLDER, PREFIX = "EWKerkKoster", "Kerk/Inrichting", "KerkInr_Koster_"
WHERE = (8511.0, 2904.0)
FLOOR = 12.6                                        # cm boven de oorsprong van de kerk (zoals setup_church_furniture.py)
TOP = 0.78                                          # m: blad van SM_Kerk_Kostertafel (SIZES in church_furniture.py)
HALF = (0.275, 0.50)                                # m: halve maten van de tafel langs u en v (yaw 0)
DOOR = (-9.25, -7.06, 2.6)
# kandidaten (u, v): zuidwesthoek van het schip, bij de toren (klokkentouw) en ver van de kerkgangers; de eerste die past
SPOTS = [(-21.7, -5.4), (-21.4, -5.4), (-21.0, -5.4), (-21.7, -4.6), (-20.6, -5.8)]
PEOPLE = [(7.0, -0.1), (2.2, 4.1)] + [(0.3 - 1.9 * i, v) for i in range(5) for v in (0.1, 2.3, -1.7, 4.1)]
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(m):
    unreal.log_warning(f"[EW] kosterhoek: {m}")


def main():
    meshes = {n: eal.load_asset(PROPS + n) for n in ("SM_Kerk_Kostertafel", "SM_Kerk_Schrift")}
    if not all(meshes.values()) or not hasattr(unreal, "EWReadable"):
        raise RuntimeError(f"ontbreekt: {[n for n, m in meshes.items() if not m]} of klasse EWReadable; niets veranderd")
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAP_PATH:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staan onopgeslagen kaarten open: niets gedaan")
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    world = ues.get_editor_world()
    r = 4000.0
    wpl = unreal.WorldPartitionBlueprintLibrary
    res = wpl.get_intersecting_actor_descs(unreal.Box(unreal.Vector(WHERE[0] - r, WHERE[1] - r, -3000),
                                                      unreal.Vector(WHERE[0] + r, WHERE[1] + r, 6000)))
    wpl.load_actors([d.guid for d in (res[1] if isinstance(res, tuple) else res)])

    churches, mine, others = [], [], []
    for a in eas.get_all_level_actors():
        if a.actor_has_tag(TAG):
            mine.append(a)
        elif isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh \
                and a.static_mesh_component.static_mesh.get_name() == CHURCH:
            churches.append(a)
        elif isinstance(a, unreal.Pawn):
            others.append(a)
    if len(churches) != 1:
        raise RuntimeError(f"precies een {CHURCH} verwacht, gevonden: {len(churches)}")
    church = churches[0]
    tf = church.get_actor_transform()
    yaw0 = tf.rotation.rotator().yaw

    def place(u, v, h):
        return unreal.MathLibrary.transform_location(tf, unreal.Vector(u * 100.0, -v * 100.0, FLOOR + h * 100.0))

    def floor_at(u, v):
        hit = unreal.SystemLibrary.line_trace_single(world, place(u, v, 2.5), place(u, v, -1.0),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, others + mine,
                                                     unreal.DrawDebugTrace.NONE, True)
        d = hit.to_dict() if hit else None
        return d["impact_point"].z - tf.translation.z - FLOOR if d and d["blocking_hit"] and d["hit_actor"] == church else None

    def blockers(u, v, hu, hv, z0, z1):
        got = set()
        for i in range(4):
            for j in range(6):
                c = place(u - hu + hu * (2 * i + 1) / 4, v - hv + hv * (2 * j + 1) / 6, (z0 + z1) / 2)
                hits = unreal.SystemLibrary.box_overlap_actors(
                    world, c, unreal.Vector(hu * 25.0, hv * 100.0 / 6, (z1 - z0) * 50.0),
                    [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2], None, others + mine)
                got |= {a.get_actor_label() for a in (hits or [])}
        return sorted(got)

    test = blockers(-6.6, -2.95, 0.3, 0.3, 0.3, 1.0)
    if church.get_actor_label() not in test:
        raise RuntimeError(f"botsingstest klopt niet (pijler raakt {test}): niets veranderd")
    spot = None
    if not REMOVE:
        for u, v in SPOTS:
            hu, hv = HALF
            zs = [floor_at(u + a * (hu - 0.03), v + b * (hv - 0.03)) for a in (-1, 0, 1) for b in (-1, 0, 1)]
            hits = blockers(u, v, hu + 0.05, hv + 0.05, 0.06, TOP)
            near = min(math.hypot(u - p[0], v - p[1]) for p in PEOPLE)
            door = math.hypot(u - DOOR[0], v - DOOR[1])
            bad = []
            if any(z is None or abs(z) > 3.0 for z in zs):
                bad.append(f"vloer {[None if z is None else round(z, 1) for z in zs]}")
            if hits:
                bad.append(f"raakt {hits}")
            if near < 1.5:
                bad.append(f"{near:.1f} m van een kerkganger")
            if door < DOOR[2]:
                bad.append(f"{door:.1f} m van de deur")
            # dicht bij een muur? (achter de tafel: naar -u en -v kijken)
            wall_u = blockers(u - HALF[0] - 0.35, v, 0.25, 0.3, 0.3, 1.0)
            wall_v = blockers(u, v - HALF[1] - 0.35, 0.25, 0.3, 0.3, 1.0)
            log(f"plek u {u} v {v}: muur achter (u) {bool(wall_u)}, opzij (v) {bool(wall_v)} -> {'; '.join(bad) or 'goed'}")
            if not bad and spot is None:
                spot = (u, v)
        if spot is None:
            raise RuntimeError("geen enkele plek past: niets veranderd")
        log(f"gekozen: u {spot[0]} v {spot[1]}")
    if CHECK:
        log("controle: niets veranderd")
        return
    old = [a.get_package() for a in mine]
    if mine:
        eas.destroy_actors(mine)
    made = []
    if not REMOVE:
        u, v = spot
        rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw0)
        # model heeft de lange kant langs X (houtnerf, 2026-12-02): 90 graden draaien = lange kant langs v, zoals HALF
        t = eas.spawn_actor_from_class(unreal.StaticMeshActor, place(u, v, 0.0),
                                       unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw0 + 90.0))
        t.static_mesh_component.set_static_mesh(meshes["SM_Kerk_Kostertafel"])
        t.set_actor_label(PREFIX + "Tafel")
        # schrift iets naar de kant van de lezer (+u), licht schuin
        b = eas.spawn_actor_from_class(unreal.EWReadable, place(u + 0.04, v - 0.1, TOP + 0.002),
                                       unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw0 + 8.0))
        b.get_component_by_class(unreal.StaticMeshComponent).set_static_mesh(meshes["SM_Kerk_Schrift"])
        b.set_editor_property("text_key", "Schrift_Koster")
        b.set_actor_label(PREFIX + "Schrift")
        for a in (t, b):
            a.set_folder_path(FOLDER)
            a.set_editor_property("tags", [unreal.Name(TAG)])
            made.append(a)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made] + old, False)
    log(f"{len(old)} oude weg, {len(made)} geplaatst, opgeslagen: {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
