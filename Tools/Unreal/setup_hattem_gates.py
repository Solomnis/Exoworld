"""Beweegbare stadspoorten op L_Hattem_1535 (roadmap "Poortwachters", 2026-11-13).

Per poort uit Art/Terrain/Hattem_1535/blockout.json een AEWGate (C++) met deuren en valhek uit
Tools/Blender/generators/gate_parts_1535.py (eerst importeren: import_assets.py --filter SM_Poort_). De poortgebouwen
zelf blijven van setup_hattem_blockout.py (Dijkpoort = echt model, de rest blokmodel).

Maten (zelfde getallen als de generators):
  Dijkpoort   (hattem_dijkpoort.py): doorgang 3,2 m, deuren aan de stadszijde op x = -3,3 m, valhek in de sleuf x = 2,6 m
  poorten v3  (hattem_gates_1535.py): zelfde doorgang; door_x/slot_x per poort in blockout.json
  blokmodel   (setup_hattem_blockout.py gate()): doorgang 3,6 x 4,5 m, diepte 10 m (Hoenwaard 12 m)
Met een wachter (setup_npcs.py, activiteit "Wacht"): Dijkpoort, Hoenwaardsche poort en (2026-11-20) de Waterpoort; de rest
gaat op de klok dicht.

Gebruik (editor):  py "<repo>/Tools/Unreal/setup_hattem_gates.py"
"""
import json
import math
import struct
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
ARCH = "/Game/Exoworld/Era1500/Architecture"
ORIGIN_RD = (201330.0, 498760.0)
LABEL = "EWGate_"
GUARDED = {"Dijkpoort", "Hoenwaardsche poort", "Waterpoort"}   # Waterpoort: "up ende toe" door de poortwachter [21]

eal = unreal.EditorAssetLibrary
actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
meta = json.loads((TERRAIN / "heightmap.json").read_text(encoding="utf-8"))
raw = (TERRAIN / f"heightmap_{meta['width_px']}x{meta['height_px']}.r16").read_bytes()


def log(msg):
    unreal.log_warning(f"[EW] poorten: {msg}")


def ground(x, y):
    col = min(max(int(round(x - meta["rd_top_left"][0])), 0), meta["width_px"] - 1)
    row = min(max(int(round(meta["rd_top_left"][1] - y)), 0), meta["height_px"] - 1)
    v = struct.unpack_from("<H", raw, (row * meta["width_px"] + col) * 2)[0]
    return (v - 32768) / 128.0 * meta["zscale_cm"] / 100.0


def world(x, y, z):
    return unreal.Vector((x - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y) * 100.0, z * 100.0)


def wall_angle_at(ring, x, y):
    best = None
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        dx, dy = x2 - x1, y2 - y1
        t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
        d = math.hypot(x - (x1 + t * dx), y - (y1 + t * dy))
        if best is None or d < best[0]:
            best = (d, math.degrees(math.atan2(dy, dx)))
    return best[1]


def outward_angle(g, ring):
    """RD-hoek (tegen de klok in vanaf oost) van de richting naar buiten door de poort."""
    if g.get("model"):
        return g["yaw_deg"]                                    # echt model: lokale +X = naar buiten
    x, y = g["pos"]
    cx, cy = sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)
    a = wall_angle_at(ring, x, y)
    for cand in (a + 90.0, a - 90.0):
        r = math.radians(cand)
        if math.cos(r) * (x - cx) + math.sin(r) * (y - cy) > 0:
            return cand
    return a + 90.0


def part(gate, comp_name, mesh_path, loc_m):
    mesh = eal.load_asset(mesh_path)
    if not mesh:
        log(f"{mesh_path} ontbreekt (eerst import_assets.py --filter SM_Poort_)")
        return False
    comp = gate.get_editor_property(comp_name)
    comp.set_static_mesh(mesh)
    comp.set_editor_property("relative_location", unreal.Vector(loc_m[0] * 100.0, loc_m[1] * 100.0, loc_m[2] * 100.0))
    return True


def main():
    data = json.loads((TERRAIN / "blockout.json").read_text(encoding="utf-8"))
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not w or w.get_path_name().split(".")[0] != MAP_PATH:
        levels.load_level(MAP_PATH)
    # World Partition: poorten in niet-geladen cellen staan niet in get_all_level_actors -> eerst laden, anders blijven
    # de oude staan en komen er dubbele bij (2026-11-14: "0 oude verwijderd" na poorten v3)
    wpl = getattr(unreal, "WorldPartitionBlueprintLibrary", None)
    if wpl:
        try:
            guids = [d.guid for d in wpl.get_actor_descs()
                     if "EWGate" in str(getattr(d, "native_class", "")) or "EWGate" in str(getattr(d, "actor_class", ""))]
            if guids:
                wpl.load_actors(guids)
            log(f"{len(guids)} poort-actors uit World Partition geladen")
        except Exception as exc:   # noqa: BLE001
            log(f"laden uit World Partition mislukt: {exc}")
    old = [a for a in actors_ss.get_all_level_actors() if a.get_actor_label().startswith(LABEL)]
    for a in old:
        actors_ss.destroy_actor(a)
    n = 0
    for g in data["gates"]:
        x, y = g["pos"]
        out = outward_angle(g, data["ring"])
        gate = actors_ss.spawn_actor_from_class(unreal.EWGate, world(x, y, ground(x, y)), unreal.Rotator(0, 0, -out))
        gate.set_actor_label(LABEL + g["name"].replace(" ", ""))
        gate.set_folder_path("Blockout/Poorten")
        if g.get("model"):          # echt model (Dijkpoort, poorten v3): spitsboog 3,2 m, plekken uit blockout.json
            half, door_x, slot_x, kind, lift = 1.6, g.get("door_x", -3.3), g.get("slot_x", 2.6), "Spits", 440.0
            if g.get("pw", 3.2) < 3.0:   # smalle doorgang (Waterpoort, 2026-11-15): deuren SpitsSmal
                half, kind = g["pw"] / 2, "SpitsSmal"
        else:
            depth = 12.0 if g["name"].startswith("Hoenwaard") else 10.0
            half, door_x, slot_x, kind, lift = 1.8, -depth / 2 + 0.8, depth / 2 - 1.2, "Recht", 420.0
        ok = part(gate, "door_l", f"{ARCH}/SM_Poort_Deur_{kind}_L", (door_x, -half, 0.0))
        ok &= part(gate, "door_r", f"{ARCH}/SM_Poort_Deur_{kind}_R", (door_x, half, 0.0))
        if g.get("portcullis", True):     # Waterpoort: geen valhek (te laag gebouw)
            ok &= part(gate, "portcullis", f"{ARCH}/SM_Poort_Valhek_{kind}", (slot_x, 0.0, 0.0))
        # deuren draaien naar de veldzijde de doorgang in (tegen de dagkanten): L (loopt langs +Y) met -90
        gate.set_editor_property("door_open_angle", -92.0)
        gate.set_editor_property("portcullis_lift", lift)
        gate.set_editor_property("needs_guard", g["name"] in GUARDED)
        n += 1
        log(f"{g['name']}: naar buiten {out:.1f} graden, {kind}, wachter {g['name'] in GUARDED}, delen {'ok' if ok else 'ONVOLLEDIG'}")
    n += voorpoort(data)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"{n} poorten geplaatst, {len(old)} oude verwijderd")


def dijk_point(data, lx, ly, lz):
    """Lokaal stelsel van de Dijkpoort (m; +X naar buiten, +Y links; z t.o.v. het maaiveld midden poort) -> Unreal."""
    g = next(x for x in data["gates"] if x["name"] == "Dijkpoort")
    a = math.radians(g["yaw_deg"])
    x = g["pos"][0] + lx * math.cos(a) - ly * math.sin(a)
    y = g["pos"][1] + lx * math.sin(a) + ly * math.cos(a)
    vp = next(o for o in json.loads((TERRAIN / "bridges.json").read_text(encoding="utf-8"))["outworks"]
              if o["id"] == "Voorpoort_Dijkpoort")
    return world(x, y, vp["z"] + lz), g["yaw_deg"]


def voorpoort(data):
    """Dijkpoort vervolg c1 (2026-11-16): deuren van de voorpoort (dijkpoort_voorpoort.py, scharnieren op x 13,05,
    y +-1,6) als AEWGate zonder valhek. Ze draaien naar de hofkant open (andersom dan de Dijkpoort zelf: +92), en sluiten
    alleen met de wacht erbij (setup_npcs.py zet de wacht in het hof). Plekken uit dijkpoort_hof.json."""
    hof_path = TERRAIN / "dijkpoort_hof.json"
    if not hof_path.exists():
        log("dijkpoort_hof.json ontbreekt (eerst dijkpoort_voorpoort.py): geen voorpoortdeuren")
        return 0
    hof = json.loads(hof_path.read_text(encoding="utf-8"))
    gd = hof["gate"]
    # 7 cm boven de bestrating (de vloer loopt naar de hofkant 14 cm op: anders schuurt de open vleugel erdoor)
    loc, yaw = dijk_point(data, gd["x"], 0.0, gd["z"] + 0.03 + 0.07)
    gate = actors_ss.spawn_actor_from_class(unreal.EWGate, loc, unreal.Rotator(0, 0, -yaw))
    gate.set_actor_label(LABEL + "DijkpoortVoorpoort")
    gate.set_folder_path("Blockout/Poorten")
    ok = part(gate, "door_l", f"{ARCH}/SM_Poort_Deur_Spits_L", (0.0, -gd["half"], 0.0))
    ok &= part(gate, "door_r", f"{ARCH}/SM_Poort_Deur_Spits_R", (0.0, gd["half"], 0.0))
    gate.set_editor_property("door_open_angle", 92.0)
    gate.set_editor_property("needs_guard", True)
    log(f"Dijkpoort-voorpoort: deuren {'ok' if ok else 'ONVOLLEDIG'}, open naar de hofkant")
    readable(data, hof)
    hekje(data, hof)
    bank(data, hof)
    schuurdeurtjes()
    tolcontrole(data)
    return 1


def schuurdeurtjes():
    """Deurtje van het houtschuurtje bij elk waakhuis (2026-11-28) als AEWDoor. In het stelsel van SM_Poort_Waakhuis
    (gate_surrounds_1535.py): opening x 1,95..2,65 op y 0,3, onderkant z 0,2, scharnier aan de huiskant (x 1,95).
    Actor-X wijst het schuurtje in (+Y van het waakhuis), zodat 'alleen naar binnen' = naar buiten draait (binnen ligt
    het hout)."""
    mesh = eal.load_asset(f"{ARCH}/SM_Poort_Schuurdeurtje")
    if mesh is None:
        log("schuurdeurtjes overgeslagen (SM_Poort_Schuurdeurtje ontbreekt)")
        return
    for a in actors_ss.get_all_level_actors():
        if a.get_actor_label().startswith(LABEL + "Schuurdeurtje_"):
            actors_ss.destroy_actor(a)
    works = json.loads((TERRAIN / "bridges.json").read_text(encoding="utf-8")).get("outworks", [])
    n = 0
    for o in works:
        if o["asset"] != "SM_Poort_Waakhuis":
            continue
        a = math.radians(o["yaw_rd"])
        lx, ly = 2.3, 0.3
        px = o["rd"][0] + lx * math.cos(a) - ly * math.sin(a)
        py = o["rd"][1] + lx * math.sin(a) + ly * math.cos(a)
        d = actors_ss.spawn_actor_from_class(unreal.EWDoor, world(px, py, o["z"] + 0.2),
                                             unreal.Rotator(0, 0, -(o["yaw_rd"] + 90.0)))
        d.set_actor_label(LABEL + "Schuurdeurtje_" + o["id"])
        d.set_folder_path("Blockout/Poorten")
        d.set_editor_property("panel_mesh", mesh)
        d.set_editor_property("hinge_y", 34.0)
        d.set_editor_property("inward_only", True)
        d.set_editor_property("auto_open_for_np_cs", False)
        d.set_editor_property("open_angle", 100.0)
        d.set_editor_property("open_time", 0.6)
        n += 1
    log(f"schuurdeurtjes: {n}")


def tolcontrole(data):
    """Tolcontrole in de doorgang van de Dijkpoort (2026-11-27, feedback 2026-11-26 (7)): AEWTollCheck midden in de poort
    (stelsel van de Dijkpoort: x 0, +X = naar buiten); niet betaald + wacht in de buurt -> terug naar het hof."""
    cls = getattr(unreal, "EWTollCheck", None)
    if cls is None:
        log("tolcontrole overgeslagen (klasse EWTollCheck ontbreekt: eerst bouwen)")
        return
    loc, yaw = dijk_point(data, 0.0, 0.0, 1.2)
    t = actors_ss.spawn_actor_from_class(cls, loc, unreal.Rotator(0, 0, -yaw))
    t.set_actor_label(LABEL + "Tol_Dijkpoort")
    t.set_folder_path("Blockout/Poorten")
    t.set_editor_property("fact", "TolBetaald_Dijkpoort")
    t.set_editor_property("guard", unreal.Text("Poortwachter Dijkpoort"))
    log(f"tolcontrole Dijkpoort op {loc}")


def bank(data, hof):
    """Stenen bank tegen de veldgevel van de Dijkpoort (2026-11-27, feedback 2026-11-26 (11)): onzichtbare AEWSeat op de
    zandstenen zitplank (dijkpoort_hof.json "bank": midden x/y, maaiveld z, zithoogte h, lengte l, diepte d; je kijkt
    naar +X = het hof in)."""
    b = hof.get("bank")
    if not b:
        log("bank overgeslagen (geen gegevens; eerst dijkpoort_voorpoort.py)")
        return
    loc, yaw = dijk_point(data, b["x"], b["y"], b["z"])
    seat = actors_ss.spawn_actor_from_class(unreal.EWSeat, loc, unreal.Rotator(0, 0, -yaw))
    seat.set_actor_label(LABEL + "Bank_Dijkpoort_Zit")
    seat.set_folder_path("Blockout/Poorten")
    seat.set_editor_property("seat_height", b["h"] * 100.0)
    seat.set_editor_property("seat_depth", b["d"] * 100.0 * 0.7)
    seat.set_editor_property("length", b["l"] * 100.0)
    seat.set_actor_hidden_in_game(True)
    for comp in seat.get_components_by_class(unreal.StaticMeshComponent):
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    log(f"bank Dijkpoort-hof: AEWSeat op {loc}, {b['l']} m lang, zithoogte {b['h']} m")


def hekje(data, hof):
    """Hekje naar het bolwerk (2026-11-27, feedback 4 "ik kan dit deurtje niet dicht doen"): SM_Poort_Hekje als
    AEWDoor, standaard dicht, met E open naar de wegkant. dijkpoort_hof.json "hekje": midden (x, y, z) in het stelsel
    van de Dijkpoort, breedte w, scharnier bij x = hinge_x. De actor-X wijst naar de bolwerkkant (lokaal -Y): daarom
    yaw + 90; de actor-Y is dan lokaal -X, dus het scharnier (lokaal +X) ligt op HingeY < 0."""
    hk = hof.get("hekje")
    mesh = eal.load_asset(f"{ARCH}/SM_Poort_Hekje")
    if not hk or mesh is None:
        log(f"hekje overgeslagen (gegevens {bool(hk)}, mesh {mesh is not None})")
        return
    loc, yaw = dijk_point(data, hk["x"], hk["y"], hk["z"])
    d = actors_ss.spawn_actor_from_class(unreal.EWDoor, loc, unreal.Rotator(0, 0, -yaw + 90.0))
    d.set_actor_label(LABEL + "Hekje_Bolwerk")
    d.set_folder_path("Blockout/Poorten")
    d.set_editor_property("panel_mesh", mesh)
    d.set_editor_property("hinge_y", -(hk["hinge_x"] - hk["x"]) * 100.0)
    d.set_editor_property("inward_only", True)
    d.set_editor_property("auto_open_for_np_cs", True)
    d.set_editor_property("open_angle", 92.0)
    d.set_editor_property("open_time", 0.6)
    log(f"hekje bolwerk: AEWDoor op {loc}, scharnier {-(hk['hinge_x'] - hk['x']) * 100.0:.0f} cm")


def readable(data, hof):
    """Dijkpoort vervolg c4: het plakkaat tegen de wederdopers als AEWReadable (tekst in Config/EWGesprekken.json)."""
    cls = getattr(unreal, "EWReadable", None)
    mesh = eal.load_asset(f"{ARCH}/SM_Prop_Plakkaat_Dijkpoort")
    if cls is None or mesh is None:
        log(f"plakkaat overgeslagen (klasse {cls is not None}, mesh {mesh is not None})")
        return
    for a in actors_ss.get_all_level_actors():
        if a.get_actor_label() == "EWRead_Plakkaat_Dijkpoort":
            actors_ss.destroy_actor(a)
    loc, yaw = dijk_point(data, *hof["plakkaat"])
    act = actors_ss.spawn_actor_from_class(cls, loc, unreal.Rotator(0, 0, -yaw))
    act.set_actor_label("EWRead_Plakkaat_Dijkpoort")
    act.set_folder_path("Blockout/Poorten")
    act.get_component_by_class(unreal.StaticMeshComponent).set_static_mesh(mesh)
    act.set_editor_property("text_key", "Plakkaat_Dijkpoort")
    log("plakkaat geplaatst (EWRead_Plakkaat_Dijkpoort)")




try:
    main()
except Exception as e:  # noqa: BLE001
    import traceback
    unreal.log_error(f"[EW] poorten mislukt: {e}\n{traceback.format_exc()}")
