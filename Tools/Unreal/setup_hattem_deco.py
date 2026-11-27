"""Set dressing rond de huizen in L_Hattem_1535 (roadmap fase 2, huizen v3 stap 6, 2026-11-19).

Bron: Art/Terrain/Hattem_1535/huizen_deco.json (Tools/Blender/generators/hattem_houses.py, dress()): per huis modder voor
de deur, regenton, houtstapel, hakblok, bank en onkruid langs de voorgevel, in huiscoördinaten (zoals huizen_kit.json).
Stukken met botsing ("c" = 1: ton, bank, hout, hakblok) worden een StaticMeshActor 'HuisDeco_<id>_<n>'; de rest
(onkruid, modder; ~3000 stuks) per huis instanties in één AEWModularBuilding 'HuisDeco_<id>_ism' (zonder botsing, net als de
bouwset) - losse actors kosten te veel tekenwerk. Map Blockout/HuisDeco. De hoogte komt uit een lijntest naar de grond
(huis en bouwset genegeerd), zodat het ook op hellingen en keien klopt. Stukken waar de grond > 0,5 m van het huisnulpunt afwijkt vallen weg.
Oude HuisDeco_-actors gaan eerst weg (opnieuw draaien is veilig).

Draaien (editor dicht):  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_hattem_deco.py;QUIT_EDITOR"
Vooraf: Tools/Unreal/setup_decals.py (MI_Decal_Modder) en de bouwset-import (SM_Kit_Brandhout_*, SM_Kit_Decal_Modder_*).
"""
import json
from pathlib import Path

import math
import unreal

REPO = Path(__file__).resolve().parents[2]
DECO_JSON = REPO / "Art/Terrain/Hattem_1535/huizen_deco.json"
MAP = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
PREFIX = "HuisDeco_"
BED_PELVIS = 76.0      # cm boven de vloer: matras 64 + bekken (slaaplus AS_KM_slapen_lus_00L)
BED_YAW = -90.0        # (beeld 2026-11-26: bij 90 lag het hoofd links in het zijschot, het kussen ligt rechts) graden: AS_KM_slapen_lus_00L ligt langs de kijkrichting (hoofd +46 cm voor, voeten -60..-77 cm achter het bekken, gemeten 2026-11-26) -> 90 = langs de bedstee; -90 = hoofd aan de andere kant
FOLDER = "Blockout/HuisDeco"
MAX_DZ = 50.0          # cm


def hit_z(world, start, end, ignore):
    hit = unreal.SystemLibrary.line_trace_single(world, start, end, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True,
                                                 ignore, unreal.DrawDebugTrace.NONE, True)
    if hit is None:
        return None
    if isinstance(hit, tuple):
        hit = next((h for h in hit if isinstance(h, unreal.HitResult)), None)
        if hit is None:
            return None
    t = hit.to_tuple()
    if not t[0]:                      # blocking_hit
        return None
    return t[5].z                     # impact_point


def place_seats(eas, hid, sit_props, tables, hearths):
    """Zitten op banken en krukjes (2026-11-27, feedback 2026-11-26 (11) "ik kan niet zitten op dit bankje", (24) "...
    krukje"): een onzichtbare AEWSeat op elke SM_Prop_Bank (1,6 m, langs Y) en SM_Prop_Kruk (40 cm), zithoogte 45 cm.
    AEWSeat laat je naar +X kijken: naar de tafel als die binnen 1,3 m staat, anders een kruk naar de schouw (warmen),
    anders de eigen richting van het rekwisiet (gevelbank: van de muur af)."""
    n = 0
    for base, loc, yaw, i in sit_props:
        def dist(p):
            return math.hypot(p.x - loc.x, p.y - loc.y)
        target = min(tables, key=dist, default=None)
        if target is not None and dist(target) > 130.0:
            target = None
        if target is None and base == "SM_Prop_Kruk":
            target = min(hearths, key=dist, default=None)
            if target is not None and dist(target) > 400.0:
                target = None
        face = yaw
        if target is not None:
            to = math.degrees(math.atan2(target.y - loc.y, target.x - loc.x))
            if base == "SM_Prop_Bank":            # bank: alleen voor- of achterkant (lengte blijft langs Y)
                face = yaw if math.cos(math.radians(to - yaw)) >= 0 else yaw + 180.0
            else:
                face = to
        seat = eas.spawn_actor_from_class(unreal.EWSeat, loc, unreal.Rotator(0.0, 0.0, face))
        seat.set_actor_label(f"{PREFIX}{hid}_{i:02d}_Zit")
        seat.set_folder_path(FOLDER)
        seat.set_editor_property("seat_height", 45.0)
        seat.set_editor_property("seat_depth", 30.0 if base == "SM_Prop_Bank" else 25.0)
        seat.set_editor_property("length", 160.0 if base == "SM_Prop_Bank" else 40.0)
        # aanloop: aan een tafel van achter de bank (anders onder de tafel), anders ervoor
        seat.set_editor_property("approach_offset", unreal.Vector2D(-60.0 if (target is not None and base == "SM_Prop_Bank") else 60.0, 0.0))
        seat.set_actor_hidden_in_game(True)
        for comp in seat.get_components_by_class(unreal.StaticMeshComponent):
            comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        n += 1
    return n


def main():
    data = json.loads(DECO_JSON.read_text(encoding="utf-8"))
    data.pop("_uitleg", None)
    unreal.AssetRegistryHelpers.get_asset_registry().wait_for_completion()
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.load_level(MAP)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    wpl = unreal.WorldPartitionBlueprintLibrary
    ids = {k[-6:] for k in data}
    want = {f"Huis_{i}" for i in ids} | {f"HuisKit_{i}" for i in ids}
    guids = [d.guid for d in wpl.get_actor_descs() if str(d.label).startswith(PREFIX) or str(d.label) in want]
    if guids:
        wpl.load_actors(guids)
    removed, houses, kits = 0, {}, {}
    for a in eas.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(PREFIX):
            eas.destroy_actor(a)
            removed += 1
        elif label.startswith("Huis_") and label in want:
            houses[label[-6:]] = a
        elif label.startswith("HuisKit_") and label in want:
            kits[label[-6:]] = a
    meshes, missing = {}, set()
    n_ok = n_skip = n_ism = n_links = n_seats = n_hearths = 0
    from collections import defaultdict
    for coll_name, pieces in sorted(data.items()):
        hid = coll_name[-6:]
        house = houses.get(hid)
        if house is None:
            unreal.log_warning(f"[EW] deco: huis-actor Huis_{hid} niet gevonden")
            continue
        ignore = [house] + ([kits[hid]] if hid in kits else [])
        htf = house.get_actor_transform()
        hz = house.get_actor_location().z
        batches = defaultdict(list)
        sit_props, tables, hearths = [], [], []      # zitplekken (2026-11-27), zie place_seats
        for i, pc in enumerate(pieces):
            path = pc["m"]
            if path == "EW_NavLink":
                # NavLinkProxy door de voordeur: links 1 m buiten, rechts 1,3 m binnen (deurmidden t, +X = naar buiten)
                t = pc["t"]
                def to_world(lx):
                    return unreal.MathLibrary.transform_location(htf, unreal.Vector((t[0] + lx) * 100.0, -t[1] * 100.0, 10.0))
                outside, inside = to_world(1.0), to_world(-1.3)
                mid = unreal.Vector((outside.x + inside.x) / 2, (outside.y + inside.y) / 2, (outside.z + inside.z) / 2)
                proxy = eas.spawn_actor_from_class(unreal.NavLinkProxy, mid)
                proxy.set_actor_label(f"{PREFIX}{hid}_{i:02d}_NavLink")
                proxy.set_folder_path(FOLDER)
                link = unreal.NavigationLink()
                link.set_editor_property("left", outside - mid)
                link.set_editor_property("right", inside - mid)
                link.set_editor_property("direction", unreal.NavLinkDirection.BOTH_WAYS)
                proxy.set_editor_property("point_links", [link])
                n_links += 1
                continue
            if path not in meshes:
                meshes[path] = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
                if meshes[path] is None:
                    missing.add(path)
            mesh = meshes[path]
            if mesh is None:
                continue
            t, x, z = pc["t"], pc["x"], pc["z"]
            rot = unreal.MathLibrary.make_rot_from_xz(unreal.Vector(x[0], -x[1], x[2]), unreal.Vector(z[0], -z[1], z[2]))
            local = unreal.Transform(unreal.Vector(t[0] * 100, -t[1] * 100, t[2] * 100), rot, unreal.Vector(*pc["s"]))
            wtf = unreal.MathLibrary.compose_transforms(local, htf)
            loc = wtf.translation
            if pc.get("c", 1) == 2:
                # binnen (hattem_houses.py interior_dress, 2026-11-25): op de vloer van het huis (huiscoördinaten,
                # vloer +4 cm), geen lijntest (die negeert het huis en kwam op het landschap onder de vloer)
                loc = unreal.Vector(loc.x, loc.y, loc.z + 4.0)
            else:
                gz = hit_z(world, unreal.Vector(loc.x, loc.y, hz + 120.0), unreal.Vector(loc.x, loc.y, hz - 250.0), ignore)
                if gz is None or abs(gz - hz) > MAX_DZ:
                    n_skip += 1
                    continue
                loc = unreal.Vector(loc.x, loc.y, gz)
            base = path.rsplit("/", 1)[-1]
            if base in ("SM_Prop_Bank", "SM_Prop_Kruk"):
                sit_props.append((base, loc, wtf.rotation.rotator().yaw, i))
            elif base == "SM_Markt_Schragentafel":
                tables.append(loc)
            elif base.startswith("SM_Prop_Schouw"):
                hearths.append(loc)
            if not pc.get("c", 1):                    # instantie in het huis-ISM (relatief t.o.v. het huis)
                w2 = unreal.Transform(loc, wtf.rotation.rotator(), wtf.scale3d)
                batches[path].append(unreal.MathLibrary.make_relative_transform(w2, htf))
                n_ism += 1
                continue
            actor = eas.spawn_actor_from_object(mesh, loc, wtf.rotation.rotator())
            actor.set_actor_scale3d(wtf.scale3d)
            actor.set_actor_label(f"{PREFIX}{hid}_{i:02d}")
            actor.set_folder_path(FOLDER)
            comp = actor.static_mesh_component
            comp.set_mobility(unreal.ComponentMobility.STATIC)
            if not pc.get("c", 1):
                comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
                comp.set_editor_property("can_character_step_up_on", unreal.CanBeCharacterBase.ECB_NO)
            if pc.get("c", 1) == 2 and not path.endswith(("SM_Prop_Schouw", "SM_Prop_Bedstee")):
                # los binnenmeubilair telt niet mee voor de navmesh (2026-11-25): tafel + banken + haard sloten in lange
                # huizen (006220, 006252, 006275) de doorgang naar het achterhuis af -> de bedstee was een los eiland
                comp.set_editor_property("can_ever_affect_navigation", False)
            ignore.append(actor)
            if path.endswith("SM_Prop_Bedstee"):
                # ligplek (2026-11-25): onzichtbare AEWSeat midden op de matras (bedstee: 1,3 m diep langs +X, matras op
                # 64 cm; bekken ~12 cm erboven), tag Bed_<huis>; de bewoner slaapt hier (setup_npcs.py SeatTag)
                fwd = wtf.rotation.get_axis_x()
                seat = eas.spawn_actor_from_class(unreal.EWSeat, unreal.Vector(loc.x + fwd.x * 65.0, loc.y + fwd.y * 65.0, loc.z),
                                                  unreal.Rotator(0.0, 0.0, wtf.rotation.rotator().yaw + BED_YAW))
                seat.set_actor_label(f"{PREFIX}{hid}_{i:02d}_Lig")
                seat.set_folder_path(FOLDER)
                seat.set_editor_property("seat_height", BED_PELVIS)
                seat.set_editor_property("seat_depth", 100.0)
                seat.set_editor_property("length", 60.0)
                # aanloop aan de open kant (+X van de bedstee), 65 cm tot de rand + 25 cm; de koster strandde eerst langs de
                # bedstee tegen de zijwand (test 2026-11-25). Met BED_YAW <> 0 meedraaien.
                a = math.radians(-BED_YAW)
                seat.set_editor_property("approach_offset", unreal.Vector2D(90.0 * math.cos(a), 90.0 * math.sin(a)))
                seat.set_editor_property("tags", [unreal.Name(f"Bed_{hid}")])
                seat.set_actor_hidden_in_game(True)
                for comp in seat.get_components_by_class(unreal.StaticMeshComponent):
                    comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            if path.endswith("SM_Prop_Schouw"):
                # haardvuur (2026-11-25): EWFireLight vóór de haardplaat, brandt als het donker is
                fwd = wtf.rotation.get_axis_x()   # +X van de schouw = de kamer in
                fire = eas.spawn_actor_from_class(unreal.EWFireLight, unreal.Vector(loc.x + fwd.x * 42.0, loc.y + fwd.y * 42.0, loc.z + 45.0))
                fire.set_actor_label(f"{PREFIX}{hid}_{i:02d}_Vuur")
                # haard gebruiken (2026-11-27, feedback 2026-11-26 (25)(27)): warmen en eten uit de pot (AEWHearth)
                hearth = eas.spawn_actor_from_class(unreal.EWHearth, loc, unreal.Rotator(0.0, 0.0, wtf.rotation.rotator().yaw))
                hearth.set_actor_label(f"{PREFIX}{hid}_{i:02d}_Haard")
                hearth.set_folder_path(FOLDER)
                n_hearths += 1
                fire.set_folder_path(FOLDER)
                fl = fire.get_editor_property("light")
                fl.set_editor_property("base_intensity", 25.0)
                fl.set_editor_property("flicker_amount", 0.2)
                fl.set_editor_property("attenuation_radius", 700.0)
                fl.set_editor_property("cast_shadows", True)
                fl.set_editor_property("light_color", unreal.Color(r=255, g=142, b=40, a=255))
            n_ok += 1
        n_seats += place_seats(eas, hid, sit_props, tables, hearths)
        if batches:
            ism = eas.spawn_actor_from_class(unreal.EWModularBuilding, house.get_actor_location(), house.get_actor_rotation())
            ism.set_actor_location_and_rotation(house.get_actor_location(), house.get_actor_rotation(), False, False)
            ism.set_actor_label(f"{PREFIX}{hid}_ism")
            ism.set_folder_path(FOLDER)
            out = []
            for path, tfs in batches.items():
                b = unreal.EWKitBatch()
                b.set_editor_property("mesh", meshes[path])
                b.set_editor_property("transforms", tfs)
                out.append(b)
            ism.set_editor_property("batches", out)
            ism.rebuild()
    for m in sorted(missing):
        unreal.log_warning(f"[EW] deco: mesh ontbreekt: {m}")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log_warning(f"[EW] deco: {n_seats} zitplekken (bank/kruk), {n_hearths} haarden (AEWHearth)")
    unreal.log_warning(f"[EW] deco: {n_ok} actors + {n_ism} instanties geplaatst, {n_skip} overgeslagen (geen grond / te steil), {removed} oude weg, {n_links} navlinks, "
                       f"{len(missing)} meshes ontbreken")


main()
