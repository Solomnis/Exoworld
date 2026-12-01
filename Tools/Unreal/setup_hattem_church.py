"""Plaatst de holle kerk met twee deuren in Hattem 1535 (2026-12-01, akkoord van de gebruiker; roadmap blok 1.1).

  py "<repo>/Tools/Unreal/setup_hattem_church.py" --check      alleen kijken
  py "<repo>/Tools/Unreal/setup_hattem_church.py"              de bestaande kerk-actor krijgt SM_Kerk_Hattem_Hol + 2 deuren
  py "<repo>/Tools/Unreal/setup_hattem_church.py" --oud        terug naar SM_Kerk_Hattem, deuren weg

Modellen (vooraf maken en importeren): hattem_church_hollow.py -> Art/Blender/Era1500/Architecture/Hattem_Kerk_Hol.blend,
church_doors.py -> .../KerkDeuren.blend, exporteren, setup_church_materials.py, import_assets.py --filter Kerk_.
Maak eerst een back-up van de kerk-actor (Content staat niet in git). Alleen de kerk-actor en de deuren worden opgeslagen.
Opnieuw draaien mag: bestaande kerkdeuren (tag EWKerkDeur) worden bijgewerkt, niet nog eens geplaatst.
Plek en instellingen van de deuren: zelfde als setup_church_test_map.py en EWChurchTest.cpp (cm, t.o.v. de kerk).
Logregels: [EW] hattemkerk: ...
"""
import sys

import unreal

ARGS = list(sys.argv)
CHECK, BACK = "--check" in ARGS, "--oud" in ARGS
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
ARCH = "/Game/Exoworld/Era1500/Architecture"
OLD, NEW = "SM_Kerk_Hattem", "SM_Kerk_Hattem_Hol"
EXPECTED_UCX = 159
TAG = "EWKerkDeur"
WHERE = (8511.0, 2904.0)                                  # ongeveer het midden van de kerk
DOORS = [("L", -977.5, 52.5), ("R", -872.5, -52.5)]       # naam, x t.o.v. de kerk, HingeY
DOOR_Y, DOOR_Z = 701.6, 13.4
SETTINGS = (("inward_only", True), ("auto_open_for_np_cs", True), ("open_angle", 170.0), ("open_time", 1.6),
            ("trigger_depth", 420.0), ("trigger_extra_width", 150.0), ("retry_when_blocked", True))
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(m):
    unreal.log_warning(f"[EW] hattemkerk: {m}")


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

    churches, doors = [], {}
    for a in eas.get_all_level_actors():
        if isinstance(a, unreal.EWDoor) and a.actor_has_tag(TAG):
            doors[a.get_actor_label()] = a
        elif isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh:
            if a.static_mesh_component.static_mesh.get_name() in (OLD, NEW):
                churches.append(a)
    if len(churches) != 1:
        raise RuntimeError(f"precies een kerk verwacht, gevonden: {[c.get_actor_label() for c in churches]}")
    church = churches[0]
    comp = church.static_mesh_component
    tf = church.get_actor_transform()
    own = list(comp.get_editor_property("override_materials"))      # niet in de f-string: Python in Unreal is ouder
    log(f"kerk {church.get_actor_label()} met {comp.static_mesh.get_name()} op {tf.translation.x:.1f} {tf.translation.y:.1f} "
        f"{tf.translation.z:.1f}, yaw {tf.rotation.rotator().yaw:.2f}, schaal {tf.scale3d.x:.2f}, "
        f"{len(own)} eigen materialen, kerkdeuren {sorted(doors)}, pakket {church.get_package().get_name()}")
    mesh = eal.load_asset(f"{ARCH}/{OLD if BACK else NEW}")
    if not mesh:
        raise RuntimeError(f"model ontbreekt in {ARCH}")
    panels = {}
    if not BACK:
        geom = mesh.get_editor_property("body_setup").get_editor_property("agg_geom")
        n = len(geom.get_editor_property("convex_elems"))
        missing = [str(m.material_slot_name) for m in mesh.static_materials
                   if not m.material_interface or m.material_interface.get_name() != str(m.material_slot_name)]
        panels = {s: eal.load_asset(f"{ARCH}/SM_Kerk_Deur_{s}") for s, _, _ in DOORS}
        log(f"nieuw model: {n} botsingsvormen, slots zonder eigen materiaal {missing}, deuren {[k for k, v in panels.items() if v]}")
        if n != EXPECTED_UCX or missing or not all(panels.values()) or own:
            raise RuntimeError("model, materialen of deuren kloppen niet: niets veranderd")
    if CHECK:
        log("controle: niets veranderd")
        return

    changed = [church]
    church.modify()
    comp.modify()
    comp.set_static_mesh(mesh)
    if BACK:
        gone = [d.get_package() for d in doors.values()]
        eas.destroy_actors(list(doors.values()))
        ok = unreal.EditorLoadingAndSavingUtils.save_packages([church.get_package()] + gone, False)
        log(f"oude kerk terug, {len(gone)} deuren weg, opgeslagen {ok}")
        return
    for side, x, hinge in DOORS:
        label = f"Kerk_Deur_{side}"
        local = unreal.Transform(unreal.Vector(x, DOOR_Y, DOOR_Z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=90.0),
                                 unreal.Vector(1, 1, 1))
        place = unreal.MathLibrary.compose_transforms(local, tf)
        rot = place.rotation.rotator()
        d = doors.get(label) or eas.spawn_actor_from_class(unreal.EWDoor, place.translation, rot)
        d.set_actor_location_and_rotation(place.translation, rot, False, False)
        d.set_actor_label(label)
        d.set_folder_path(church.get_folder_path())
        d.set_editor_property("tags", [unreal.Name(TAG)])
        for prm, value in (("panel_mesh", panels[side]), ("hinge_y", hinge), *SETTINGS):
            d.set_editor_property(prm, value)
        changed.append(d)
        log(f"{label} op {place.translation.x:.1f} {place.translation.y:.1f} {place.translation.z:.1f}, yaw {rot.yaw:.2f}, "
            f"pakket {d.get_package().get_name()}")
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in changed], False)
    log(f"{comp.static_mesh.get_name()} en {len(changed) - 1} deuren geplaatst, opgeslagen {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
