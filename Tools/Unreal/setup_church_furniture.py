"""Zet de inrichting en het kaarslicht in de holle kerk (2026-12-01, roadmap blok 1.3).

  py "<repo>/Tools/Unreal/setup_church_furniture.py" [--check] [--weg] [--hattem]

Zonder --hattem: alleen de testkaart L_Test_Kerk_Hol. Met --hattem: L_Hattem_1535 (pas na de test op de testkaart).
--check verandert niets; --weg haalt alleen deze inrichting weg. Eerst
setup_church_furniture_materials.py, church_furniture.py, export en import_assets.py --filter SM_Kerk_ . Alles krijgt tag EWKerkInrichting; opnieuw draaien vervangt alleen die actors.

Plekken in kerkcoördinaten (u = oost, v = noord, meters; Unreal lokaal X = u * 100, Y = -v * 100), omgerekend met de echte
plek van de kerk. Alle plekken zijn een voorstel ❓ (docs/research/KERK_INTERIEUR_1535.md). Vooraf: modellen, materialen en
botsing, vloer onder elke hoek, niets in muur/pijler/elkaar, vrij van de deur en van de kerkgangers. Zelftest: een
blok op een pijler moet de kerk raken. Direct na het laden kan de botsing nog ontbreken: gewoon opnieuw draaien.
Licht: een lamp per altaar en per staande kandelaar, met schaduw (anders schijnt het door de muur) en dus zonder
bewegende bron; brandt alleen als het donker is. Logregels: [EW] kerkinrichting: ...
"""
import math
import sys

import unreal

ARGS = list(sys.argv)
CHECK, REMOVE, HATTEM = "--check" in ARGS, "--weg" in ARGS, "--hattem" in ARGS
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535" if HATTEM else "/Game/Exoworld/Maps/Debug/L_Test_Kerk_Hol"
CHURCH = "SM_Kerk_Hattem_Hol"
PROPS = "/Game/Exoworld/Era1500/Props/"
TAG, FOLDER, PREFIX = "EWKerkInrichting", "Kerk/Inrichting", "KerkInr_"
WHERE = (8511.0, 2904.0)                            # Hattem: ongeveer het midden van de kerk
FLOOR = 12.6                                        # cm boven de oorsprong van de kerk
PILLAR = (-6.6, -2.95)
DOOR = (-9.25, -7.06, 2.6)                          # midden van het portaal en vrije straal (m)
# halve maten (m) in kerkrichting voor de controle: (west, oost, halve breedte noord-zuid, hoogte); zie church_furniture.py
SIZE = {"SM_Kerk_Altaar_Hoofd": (1.70, 0.80, 1.85, 1.2), "SM_Kerk_Altaar_Zij": (0.44, 0.40, 0.86, 1.0),
        "SM_Kerk_Doopvont": (0.86, 0.86, 0.86, 1.1), "SM_Kerk_Kandelaar_Groot": (0.27, 0.27, 0.27, 1.75),
        "SM_Prop_Bank": (0.80, 0.80, 0.20, 0.5)}
# naam, model, u, v, yaw ten opzichte van de kerk (graden)
ITEMS = [("Altaar_Hoofd", "SM_Kerk_Altaar_Hoofd", 25.4, -0.1, 0.0),
         ("Altaar_Noord", "SM_Kerk_Altaar_Zij", 15.2, 7.85, 0.0),
         ("Altaar_Zuid", "SM_Kerk_Altaar_Zij", 19.3, -8.5, 0.0),
         ("Doopvont", "SM_Kerk_Doopvont", -19.5, 1.2, 0.0),
         ("Kandelaar_N", "SM_Kerk_Kandelaar_Groot", 23.3, 2.4, 0.0),
         ("Kandelaar_Z", "SM_Kerk_Kandelaar_Groot", 23.3, -2.6, 0.0),
         ("Bank_Z", "SM_Prop_Bank", -16.6, -6.6, -90.0),            # rug naar de zuidmuur, kijkt naar het noorden
         ("Bank_N1", "SM_Prop_Bank", -14.5, 9.0, 90.0),             # rug naar de noordmuur
         ("Bank_N2", "SM_Prop_Bank", -3.9, 9.0, 90.0)]
# kandelaars op de altaren: naam, altaar, dx, dy (m, kerkrichting), hoogte van het blad (SIZES in church_furniture.py)
ON_ALTAR = [("Altaar_Hoofd", 0.23, 0.85, 1.20), ("Altaar_Hoofd", 0.23, -0.85, 1.20),
            ("Altaar_Noord", 0.18, 0.52, 1.02), ("Altaar_Noord", 0.18, -0.52, 1.02),
            ("Altaar_Zuid", 0.18, 0.52, 1.02), ("Altaar_Zuid", 0.18, -0.52, 1.02)]
# lichten: naam, u, v, hoogte boven de vloer (m), sterkte (cd), bereik (cm)
# minstens ~1,1 m van een muur: op 0,7 m gaf het noordaltaar een felle gele vlek (testkaart, 2026-12-01)
LIGHTS = [("Hoofd", 25.0, -0.1, 1.95, 5.0, 800.0), ("Noord", 14.65, 7.85, 1.75, 2.5, 600.0),
          ("Zuid", 18.9, -8.5, 1.75, 2.5, 600.0), ("Kandelaar_N", 23.2, 2.3, 1.95, 3.0, 700.0),
          ("Kandelaar_Z", 23.2, -2.5, 1.95, 3.0, 700.0)]
# plekken van de kerkgangers in Hattem, zoals in setup_church_inside.py
PEOPLE = [(7.0, -0.1), (2.2, 4.1)] + [(0.3 - 1.9 * i, v) for i in range(5) for v in (0.1, 2.3, -1.7, 4.1)]
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def log(m):
    unreal.log_warning(f"[EW] kerkinrichting: {m}")


def rect(model, u, v, yaw):
    """Grondvlak (u0, u1, v0, v1) van een voorwerp; banken zijn 1,6 m langs u (SIZE geldt al na de draaiing)."""
    w, e, h, _ = SIZE[model]
    return u - w, u + e, v - h, v + h


def gap(r, p):
    """Afstand (m) van punt p tot rechthoek r."""
    return math.hypot(max(r[0] - p[0], 0.0, p[0] - r[1]), max(r[2] - p[1], 0.0, p[1] - r[3]))


def open_map():
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAP_PATH:
        dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
        if dirty:
            raise RuntimeError(f"er staan onopgeslagen kaarten open ({dirty[:3]}): niets gedaan")
        levels.load_level(MAP_PATH)
    world = ues.get_editor_world()
    if world.get_path_name().split(".")[0] != MAP_PATH:
        raise RuntimeError(f"verkeerde kaart open: {world.get_path_name()}")
    if HATTEM:
        r = 4000.0
        wpl = unreal.WorldPartitionBlueprintLibrary
        res = wpl.get_intersecting_actor_descs(unreal.Box(unreal.Vector(WHERE[0] - r, WHERE[1] - r, -3000),
                                                          unreal.Vector(WHERE[0] + r, WHERE[1] + r, 6000)))
        wpl.load_actors([d.guid for d in (res[1] if isinstance(res, tuple) else res)])
    return world


def main():
    meshes = {}
    for name in sorted({m for _, m, *_ in ITEMS} | {"SM_Kerk_Kandelaar"}):
        mesh = eal.load_asset(PROPS + name)
        if not mesh:
            raise RuntimeError(f"{PROPS}{name} ontbreekt: eerst exporteren en importeren")
        geom = mesh.get_editor_property("body_setup").get_editor_property("agg_geom")
        shapes = sum(len(geom.get_editor_property(k)) for k in ("convex_elems", "box_elems", "sphere_elems", "sphyl_elems"))
        wrong = [str(m.material_slot_name) for m in mesh.static_materials
                 if not m.material_interface or m.material_interface.get_name() != str(m.material_slot_name)]
        b = mesh.get_bounding_box()
        log(f"{name}: {shapes} botsvormen, slots zonder eigen materiaal {wrong}, x {b.min.x:.0f}..{b.max.x:.0f}, "
            f"y {b.min.y:.0f}..{b.max.y:.0f}, z {b.min.z:.0f}..{b.max.z:.0f}")
        if not shapes or (wrong and name.startswith("SM_Kerk_")):
            raise RuntimeError(f"{name}: botsing of materialen kloppen niet; niets veranderd")
        meshes[name] = mesh

    world = open_map()
    churches, mine, npcs = [], [], []
    for a in eas.get_all_level_actors():
        if a.actor_has_tag(TAG):
            mine.append(a)
        elif isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh:
            if a.static_mesh_component.static_mesh.get_name() == CHURCH:
                churches.append(a)
        elif isinstance(a, unreal.Pawn):
            npcs.append(a)
    if len(churches) != 1:
        raise RuntimeError(f"precies een {CHURCH} verwacht, gevonden: {len(churches)}")
    church = churches[0]
    tf = church.get_actor_transform()
    yaw0 = tf.rotation.rotator().yaw
    log(f"kaart {MAP_PATH.split('/')[-1]}, kerk op {tf.translation.x:.1f} {tf.translation.y:.1f} {tf.translation.z:.1f}, "
        f"yaw {yaw0:.2f}; nu {len(mine)} actors van deze inrichting")

    def place(u, v, h):
        """Kerkcoördinaten (m) en hoogte boven de vloer (m) -> wereld (cm)."""
        return unreal.MathLibrary.transform_location(tf, unreal.Vector(u * 100.0, -v * 100.0, FLOOR + h * 100.0))

    def floor_at(u, v):
        hit = unreal.SystemLibrary.line_trace_single(world, place(u, v, 2.5), place(u, v, -1.0),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, npcs + mine,
                                                     unreal.DrawDebugTrace.NONE, True)
        d = hit.to_dict() if hit else None
        if not d or not d["blocking_hit"] or d["hit_actor"] != church:
            return None
        return d["impact_point"].z - tf.translation.z - FLOOR

    def blockers(r, z0, z1):
        """Wat een blok met grondvlak r tussen z0 en z1 (m boven de vloer) raakt."""
        mid = place((r[0] + r[1]) / 2, (r[2] + r[3]) / 2, (z0 + z1) / 2)
        ext = unreal.Vector((r[1] - r[0]) * 50.0, (r[3] - r[2]) * 50.0, (z1 - z0) * 50.0)
        # het blok is recht op de assen: bij een gedraaide kerk (3,2 graden in Hattem) in stukjes van hooguit 40 cm
        found = set()
        nu, nv = max(1, math.ceil(ext.x / 20.0)), max(1, math.ceil(ext.y / 20.0))
        for i in range(nu):
            for j in range(nv):
                u = r[0] + (r[1] - r[0]) * (i + 0.5) / nu
                v = r[2] + (r[3] - r[2]) * (j + 0.5) / nv
                c = place(u, v, (z0 + z1) / 2)
                got = unreal.SystemLibrary.box_overlap_actors(
                    world, unreal.Vector(c.x, c.y, mid.z), unreal.Vector(ext.x / nu, ext.y / nv, ext.z),
                    [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2], None, npcs + mine)
                found |= {a.get_actor_label() for a in (got or [])}
        return sorted(found)

    if REMOVE:
        log(f"weghalen: {[a.get_actor_label() for a in mine]}")
    else:
        p = PILLAR
        test = blockers((p[0] - 0.3, p[0] + 0.3, p[1] - 0.3, p[1] + 0.3), 0.3, 1.0)
        free = blockers((-5.0, -4.4, 1.0, 1.6), 0.3, 1.0)
        log(f"zelftest: pijler raakt {test}, leeg stuk schip raakt {free}")
        if church.get_actor_label() not in test or free:
            raise RuntimeError("de botsingstest klopt niet: niets veranderd (na het laden: opnieuw proberen)")
        errors = []
        for i, (name, model, u, v, yaw) in enumerate(ITEMS):
            r = rect(model, u, v, yaw)
            zs = [floor_at(a, b) for a in (r[0] + 0.03, (r[0] + r[1]) / 2, r[1] - 0.03) for b in (r[2] + 0.03, v, r[3] - 0.03)]
            hits = blockers(r, 0.06, SIZE[model][3])
            near = min(gap(r, q) for q in PEOPLE)
            door = gap(r, DOOR[:2])
            others = [n2 for n2, m2, u2, v2, y2 in ITEMS[:i] for r2 in [rect(m2, u2, v2, y2)]
                      if r[0] < r2[1] and r2[0] < r[1] and r[2] < r2[3] and r2[2] < r[3]]
            bad = []
            if any(z is None or abs(z) > 3.0 for z in zs):
                bad.append(f"vloer {[None if z is None else round(z, 1) for z in zs]}")
            if hits:
                bad.append(f"raakt {hits}")
            if near < 0.8:
                bad.append(f"{near:.2f} m van een kerkganger")
            if door < DOOR[2]:
                bad.append(f"{door:.2f} m van de deur")
            if others:
                bad.append(f"overlapt {others}")
            log(f"{name}: u {u}, v {v}; kerkganger {near:.1f} m, deur {door:.1f} m -> {'; '.join(bad) or 'goed'}")
            errors += [f"{name}: {x}" for x in bad]
        if errors:
            raise RuntimeError(f"{len(errors)} fouten: niets veranderd")
    if CHECK:
        log("controle: niets veranderd")
        return

    old = [a.get_package() for a in mine]
    if mine:
        eas.destroy_actors(mine)
    made = []

    def finish(a, label):
        a.set_actor_label(PREFIX + label)
        a.set_folder_path(FOLDER)
        a.set_editor_property("tags", [unreal.Name(TAG)])
        made.append(a)
        return a

    def spawn(cls, label, loc, yaw=0.0):
        return finish(eas.spawn_actor_from_class(cls, loc, unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw0 + yaw)), label)

    if not REMOVE:
        where = {}
        for name, model, u, v, yaw in ITEMS:
            where[name] = (u, v)
            spawn(unreal.StaticMeshActor, name, place(u, v, 0.0), yaw).static_mesh_component.set_static_mesh(meshes[model])
            if model == "SM_Prop_Bank":             # zoals place_seats in setup_hattem_deco.py
                seat = spawn(unreal.EWSeat, name + "_Zit", place(u, v, 0.0), yaw)
                for prop, value in (("seat_height", 45.0), ("seat_depth", 30.0), ("length", 160.0),
                                    ("approach_offset", unreal.Vector2D(60.0, 0.0))):
                    seat.set_editor_property(prop, value)
                seat.set_actor_hidden_in_game(True)
                for comp in seat.get_components_by_class(unreal.StaticMeshComponent):
                    comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        for k, (alt, du, dv, h) in enumerate(ON_ALTAR):
            u, v = where[alt]
            a = spawn(unreal.StaticMeshActor, f"{alt}_Kaars{k}", place(u + du, v + dv, h))
            a.static_mesh_component.set_static_mesh(meshes["SM_Kerk_Kandelaar"])
        for name, u, v, h, cd, radius in LIGHTS:
            light = spawn(unreal.EWFireLight, "Licht_" + name, place(u, v, h)).get_editor_property("light")
            for prop, value in (("base_intensity", cd), ("flicker_amount", 0.08), ("jitter_cm", 0.0), ("attenuation_radius", radius),
                                ("cast_shadows", True), ("source_radius", 2.0), ("only_when_dark", True),
                                ("light_color", unreal.Color(r=255, g=192, b=124, a=255))):
                light.set_editor_property(prop, value)
            light.set_editor_property("intensity", cd)
    if HATTEM:
        els = unreal.EditorLoadingAndSavingUtils
        # ook de (nieuwe) outlinermappen: dat zijn eigen bestanden (2026-12-01: bleven onopgeslagen staan)
        ext = [q for q in els.get_dirty_map_packages() if "/__ExternalObjects__/" in q.get_name()]
        inside = {q.get_name(): [] for q in ext}
        for f in unreal.ObjectIterator(unreal.Object):           # geen get_class(): die botst bij sommige objecten
            q = f.get_outermost()
            if q in ext and f != q:
                inside[q.get_name()].append(f.get_name())
        folders = [q for q in ext if inside[q.get_name()] and all(x.startswith("ActorFolder_UID_") for x in inside[q.get_name()])]
        ok = els.save_packages([a.get_package() for a in made] + old + folders, False)
    else:
        ok = levels.save_current_level()
    log(f"{len(old)} oude actors weg, {len(made)} geplaatst, opgeslagen: {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
