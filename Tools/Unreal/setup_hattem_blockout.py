"""
Blokmodel (greybox) van de binnenstad van Hattem op L_Hattem_1535, uit Art/Terrain/Hattem_1535/blockout.json
(gemaakt door Tools/Terrain/build_hattem_blockout.py). Vormen uit de kit SM_Blockout_* (Tools/Blender/generators/
blockout_kit.py). Alles staat in de outliermap "Blockout/..." en wordt bij opnieuw draaien eerst verwijderd.

Gebruik (editor, met of zonder de kaart open):  py "<repo>/Tools/Unreal/setup_hattem_blockout.py"
"""
import json
import math
import runpy
import struct
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
KIT = "/Game/Exoworld/Shared/Debug"
ORIGIN_RD = (201330.0, 498760.0)
FOLDER = "Blockout"

eal = unreal.EditorAssetLibrary
actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


# --- hoogte en coördinaten -------------------------------------------------------------------
meta = json.loads((TERRAIN / "heightmap.json").read_text(encoding="utf-8"))
raw = (TERRAIN / f"heightmap_{meta['width_px']}x{meta['height_px']}.r16").read_bytes()


def ground(x, y):
    col = min(max(int(round(x - meta["rd_top_left"][0])), 0), meta["width_px"] - 1)
    row = min(max(int(round(meta["rd_top_left"][1] - y)), 0), meta["height_px"] - 1)
    v = struct.unpack_from("<H", raw, (row * meta["width_px"] + col) * 2)[0]
    return (v - 32768) / 128.0 * meta["zscale_cm"] / 100.0


def world(x, y, z):
    return unreal.Vector((x - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y) * 100.0, z * 100.0)


def rd_yaw(angle_deg):
    """Hoek in RD (tegen de klok in vanaf oost) -> Unreal-yaw (Y = zuid)."""
    return -angle_deg


def corners(cx, cy, L, W, ang_deg):
    a = math.radians(ang_deg); c, s = math.cos(a), math.sin(a)
    return [(cx + u * c - v * s, cy + u * s + v * c) for u, v in ((-L/2, -W/2), (L/2, -W/2), (L/2, W/2), (-L/2, W/2))]


# --- plaatsen --------------------------------------------------------------------------------
meshes = {}
materials = {}


def mesh(name):
    if name not in meshes:
        meshes[name] = eal.load_asset(f"{KIT}/{name}")
    return meshes[name]


WORLD_BRICK = "/Game/Exoworld/Era1500/Materials/M_EW_BaksteenWereld"   # setup_building_materials.py


def mat(name):
    if name not in materials:
        # roze debugraster -> echte baksteen in wereldprojectie (visuele review 2026-11-06), als die er is
        world_brick = eal.load_asset(WORLD_BRICK) if name == "M_Debug_Brick" else None
        materials[name] = world_brick or eal.load_asset(f"{KIT}/Materials/{name}")
    return materials[name]


def place(kind, x, y, z, yaw, scale, label, folder, material=None):
    actor = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, world(x, y, z), unreal.Rotator(0, 0, yaw))
    comp = actor.static_mesh_component
    comp.set_static_mesh(mesh(kind))
    actor.set_actor_scale3d(unreal.Vector(*scale))
    if material:
        comp.set_material(0, mat(material))
    actor.set_actor_label(label)
    actor.set_folder_path(f"{FOLDER}/{folder}")
    return actor


HOUSE_DIR = "/Game/Exoworld/Era1500/Architecture"


def house(h):
    (cx, cy), L, W = h["center"], h["length"], h["width"]
    # echt huismodel (Tools/Blender/generators/hattem_houses.py), straatkant = lokale +X
    path = f"{HOUSE_DIR}/SM_Huis_{h['id'][-6:]}"
    if eal.does_asset_exist(path):
        if path not in meshes:
            meshes[path] = eal.load_asset(path)
        yaw = rd_yaw(h["yaw_deg"]) + (180.0 if h.get("front", 1) < 0 else 0.0)
        actor = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, world(cx, cy, ground(cx, cy)), unreal.Rotator(0, 0, yaw))
        actor.static_mesh_component.set_static_mesh(meshes[path])
        actor.set_actor_label(f"Huis_{h['id'][-6:]}")
        actor.set_folder_path(f"{FOLDER}/Huizen")
        return
    pts = corners(cx, cy, L, W, h["yaw_deg"])
    g_min = min(ground(*p) for p in pts + [(cx, cy)])
    eave = ground(cx, cy) + h["eave"]
    base = g_min - 0.5
    yaw = rd_yaw(h["yaw_deg"])
    old = h["bouwjaar"] < 1700
    place("SM_Blockout_Box", cx, cy, base, yaw, (L, W, eave - base), f"Huis_{h['id'][-6:]}",
          "Huizen", "M_Debug_Brick" if old else None)
    # nok langs de lange as (haaks op de straat): de topgevels staan aan de korte kanten
    rise = W / 2 * math.tan(math.radians(h["pitch"]))
    place("SM_Blockout_Gable", cx, cy, eave, yaw, (L + 0.3, W + 0.6, rise), f"Dak_{h['id'][-6:]}", "Huizen")


def ring_segments(ring):
    return list(zip(ring, ring[1:] + ring[:1]))


def gate_half_width(g):
    if g.get("model"):
        return g.get("half_width", 3.0)
    return 6.0 if g["name"].startswith("Hoenwaard") else 4.5


def wall(data, gates, towers):
    """Muur langs de ring, in stukken van max. 10 m. Rond elke poort wordt de muur precies weggeknipt
    (halve poortbreedte), zodat de doorgang vrij is; de pijlers van de poort sluiten erop aan."""
    hgt, thick = data["wall"]["height"], data["wall"]["thickness"]
    n = 0
    for (x1, y1), (x2, y2) in ring_segments(data["ring"]):
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        ang = math.degrees(math.atan2(dy, dx))
        # stukken van de lijn (parameter t in 0..1) die binnen een poort vallen
        cuts = []
        for g in gates:
            gx, gy = g["pos"]
            t = ((gx - x1) * dx + (gy - y1) * dy) / (length * length)
            dist = abs((gx - x1) * dy - (gy - y1) * dx) / length
            r = gate_half_width(g)
            if dist < r:
                half = math.sqrt(r * r - dist * dist) / length
                cuts.append((t - half, t + half))
        spans, start = [], 0.0
        for c0, c1 in sorted(cuts):
            if c1 <= 0 or c0 >= 1:
                continue
            if c0 > start:
                spans.append((start, c0))
            start = max(start, c1)
        if start < 1:
            spans.append((start, 1.0))
        for s0, s1 in spans:
            span_len = (s1 - s0) * length
            if span_len < 0.3:
                continue
            pieces = max(1, int(math.ceil(span_len / 10.0)))
            for i in range(pieces):
                t0 = s0 + (s1 - s0) * i / pieces
                t1 = s0 + (s1 - s0) * (i + 1) / pieces
                ax, ay = x1 + dx * t0, y1 + dy * t0
                bx, by = x1 + dx * t1, y1 + dy * t1
                mx, my = (ax + bx) / 2, (ay + by) / 2
                g0 = min(ground(ax, ay), ground(bx, by), ground(mx, my)) - 1.0
                top = ground(mx, my) + hgt
                # alleen overlap (+0,4 m) als het stuk niet tegen een poort eindigt
                extra = 0.4 if (t0 > s0 or s0 == 0.0) and (t1 < s1 or s1 == 1.0) else 0.0
                place("SM_Blockout_Box", mx, my, g0, rd_yaw(ang), (span_len / pieces + extra, thick, top - g0),
                      f"Muur_{n:03d}", "Muur", "M_Debug_Brick")
                n += 1
    return n


def wall_angle_at(ring, x, y):
    best = None
    for (x1, y1), (x2, y2) in ring_segments(ring):
        dx, dy = x2 - x1, y2 - y1
        t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
        d = math.hypot(x - (x1 + t * dx), y - (y1 + t * dy))
        if best is None or d < best[0]:
            best = (d, math.degrees(math.atan2(dy, dx)))
    return best[1]


def gate(g, ring):
    x, y = g["pos"]
    path = f"{HOUSE_DIR}/{g.get('model', '-')}"
    if g.get("model") and eal.does_asset_exist(path):      # echt poortmodel (Blender), lokaal +X = naar buiten
        actor = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, world(x, y, ground(x, y)), unreal.Rotator(0, 0, rd_yaw(g["yaw_deg"])))
        actor.static_mesh_component.set_static_mesh(eal.load_asset(path))
        actor.set_actor_label(g["name"].replace(" ", ""))
        actor.set_folder_path(f"{FOLDER}/Poorten")
        return
    ang = wall_angle_at(ring, x, y)
    yaw = rd_yaw(ang)
    big = g["name"].startswith("Hoenwaard")       # naar het voorbeeld van de Sassenpoort
    w_along, depth, height = (12.0, 12.0, 16.0) if big else (9.0, 10.0, 13.0)
    passage_w, passage_h = 3.6, 4.5
    pier = (w_along - passage_w) / 2
    base = min(ground(x, y), ground(x + 4, y + 4), ground(x - 4, y - 4)) - 1.0
    top = ground(x, y) + height
    a = math.radians(ang); c, s = math.cos(a), math.sin(a)
    name = g["name"].replace(" ", "")
    for side in (-1, 1):
        off = side * (passage_w / 2 + pier / 2)
        place("SM_Blockout_Box", x + off * c, y + off * s, base, yaw, (pier, depth, top - base),
              f"{name}_Pijler{'L' if side < 0 else 'R'}", "Poorten", "M_Debug_Brick")
    place("SM_Blockout_Box", x, y, ground(x, y) + passage_h, yaw, (passage_w + 0.2, depth, height - passage_h),
          f"{name}_Boog", "Poorten", "M_Debug_Brick")
    place("SM_Blockout_Gable", x, y, top, yaw, (w_along + 0.4, depth + 0.4, 6.0 if big else 5.0), f"{name}_Dak", "Poorten")
    if big:
        for u in (-1, 1):
            for v in (-1, 1):
                px = x + u * w_along / 2 * c - v * depth / 2 * s
                py = y + u * w_along / 2 * s + v * depth / 2 * c
                place("SM_Blockout_Tower", px, py, base, 0, (3.5, 3.5, top - base + 2.0), f"{name}_Hoektoren", "Poorten",
                      "M_Debug_Brick")
                place("SM_Blockout_Cone", px, py, top + 2.0, 0, (3.9, 3.9, 4.0), f"{name}_Hoektorendak", "Poorten")


def tower(t):
    x, y = t["pos"]
    base = ground(x, y) - 1.0
    top = ground(x, y) + 11.0
    name = t["name"].replace(" ", "")
    place("SM_Blockout_Tower", x, y, base, 0, (7.0, 7.0, top - base), name, "Torens", "M_Debug_Brick")
    place("SM_Blockout_Cone", x, y, top, 0, (7.8, 7.8, 5.0), f"{name}_Dak", "Torens")


def castle(c):
    x, y = c["center"]; sx, sy = c["size"]; kx, ky, kh = c["keep"]
    yaw = rd_yaw(c["yaw_deg"])
    a = math.radians(c["yaw_deg"]); co, si = math.cos(a), math.sin(a)
    g = ground(x, y)
    place("SM_Blockout_Box", x, y, g - 1.0, yaw, (kx, ky, kh + 1.0), "Kasteel_DikkeTinne", "Kasteel", "M_Debug_Brick")
    place("SM_Blockout_Gable", x, y, g + kh, yaw, (kx + 0.4, ky + 0.4, 6.0), "Kasteel_DikkeTinne_Dak", "Kasteel")
    # ringmuur van de voorburcht
    for u, v, L, W in ((0, -sy / 2, sx, 1.5), (0, sy / 2, sx, 1.5), (-sx / 2, 0, 1.5, sy), (sx / 2, 0, 1.5, sy)):
        px, py = x + u * co - v * si, y + u * si + v * co
        place("SM_Blockout_Box", px, py, g - 1.0, yaw, (L, W, 8.0 + 1.0), "Kasteel_Ringmuur", "Kasteel", "M_Debug_Brick")


CHURCH_AXIS_DEG = -3.2          # zelfde als AXIS_DEG in Tools/Blender/generators/hattem_church.py


def church(ch):
    cx, cy, L, W, ang = ch["rect"]
    g = ground(cx, cy)
    # echte kerk (Tools/Blender/generators/hattem_church.py): draaipunt = middelpunt van de BAG-rechthoek
    path = f"{HOUSE_DIR}/SM_Kerk_Hattem"
    # sinds 2026-12-01 staat de holle kerk in Hattem; de deuren zet setup_hattem_church.py erbij (daarna altijd draaien)
    if eal.does_asset_exist(f"{path}_Hol"):
        path = f"{path}_Hol"
        unreal.log_warning("[EW] LET OP: draai nu setup_hattem_church.py voor de deuren van de kerk")
    if eal.does_asset_exist(path):
        actor = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, world(cx, cy, g), unreal.Rotator(0, 0, rd_yaw(CHURCH_AXIS_DEG)))
        actor.static_mesh_component.set_static_mesh(eal.load_asset(path))
        actor.set_actor_label("Kerk_SintAndreas")
        actor.set_folder_path(f"{FOLDER}/Kerk")
        return
    yaw = rd_yaw(ang)
    place("SM_Blockout_Box", cx, cy, g - 1.0, yaw, (L, W, 13.0), "Kerk_Schip", "Kerk", "M_Debug_Brick")
    place("SM_Blockout_Gable", cx, cy, g + 12.0, yaw, (L + 0.4, W + 0.8, W / 2 * math.tan(math.radians(55))), "Kerk_Dak", "Kerk")
    # toren (tufsteen, 12e eeuw) aan de westkant van de lange as
    a = math.radians(ang); c, s = math.cos(a), math.sin(a)
    sign = -1 if c >= 0 else 1                    # het uiteinde met de kleinste x = west
    # het BAG-pand bevat de toren al: toren binnen de westkant van de plattegrond
    tx, ty = cx + sign * (L / 2 - 4.5) * c, cy + sign * (L / 2 - 4.5) * s
    place("SM_Blockout_Box", tx, ty, g - 1.0, yaw, (9.0, 9.0, 27.0), "Kerk_Toren", "Kerk", "M_Debug_Neutral")
    place("SM_Blockout_Cone", tx, ty, g + 26.0, 0, (10.0, 10.0, 14.0), "Kerk_Torenspits", "Kerk")


def place_props(data):
    n_props = 0
    for pr in data.get("props", []):
        path = f"/Game/Exoworld/Era1500/Props/{pr['model']}"
        if pr["model"].startswith("SM_Boerderij_"):            # losse hooiberg (hattem_farm.py) staat bij de gebouwen
            path = f"{HOUSE_DIR}/{pr['model']}"
        if not eal.does_asset_exist(path):
            continue
        x, y = pr["pos"]
        actor = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, world(x, y, ground(x, y) + pr.get("z", 0.0)),
                                                 unreal.Rotator(0, 0, rd_yaw(pr["yaw_deg"])))
        if path not in meshes:
            meshes[path] = eal.load_asset(path)
        actor.static_mesh_component.set_static_mesh(meshes[path])
        actor.set_actor_label(pr["model"][8:])
        actor.set_folder_path(f"{FOLDER}/Rekwisieten")
        n_props += 1
    return n_props


def place_farms(data, only_farms=False, only_landmarks=False):
    """Boerderijen, keuterijen (ook de gehuchten) en de watermolen; only_farms: alleen wat in de map Boerderijen hoort."""
    n = 0
    for f in data.get("farms", []):
        path = f"{HOUSE_DIR}/{f['model']}"
        is_farm = "Boerderij" in f["model"]
        if (only_farms and not is_farm) or (only_landmarks and is_farm) or not eal.does_asset_exist(path):
            if is_farm and not eal.does_asset_exist(path):
                unreal.log_warning(f"[EW] model ontbreekt: {path}")
            continue
        x, y = f["pos"]
        # gehuchten: het laagste punt onder de hoeken, zodat de keien-voet nergens zweeft (vlak < 0,9 m nagerekend)
        z = ground(x, y)
        if f.get("gehucht"):
            a = math.radians(f["yaw_deg"]); c, s = math.cos(a), math.sin(a)
            L = 12.0 if f["model"][-1] in "DE" else 20.0
            z = min([z] + [ground(x + u * c - v * s, y + u * s + v * c) for u in (-L / 2, L / 2) for v in (-3.5, 3.5)]) + 0.1
        actor = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, world(x, y, z),
                                                 unreal.Rotator(0, 0, rd_yaw(f["yaw_deg"])))
        actor.static_mesh_component.set_static_mesh(eal.load_asset(path))
        kind = "Boerderijen" if is_farm else "Buitengebied"
        actor.set_actor_label(f"{f['model'][3:]}_{int(x)}_{int(y)}")
        actor.set_folder_path(f"{FOLDER}/{kind}")
        if f.get("gehucht"):
            actor.tags = [unreal.Name("EWGehucht"), unreal.Name(f"Gehucht_{f['gehucht'].replace(' ', '_')}")]
        n += 1
    return n


def main():
    # kit importeren (alleen wat gewijzigd is)
    saved = sys.argv
    sys.argv = [str(Path(__file__).with_name("import_assets.py")), "--filter", "Blockout"]
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
    finally:
        sys.argv = saved

    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    world_now = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world_now or world_now.get_path_name().split(".")[0] != MAP_PATH:
        levels.load_level(MAP_PATH)

    # World Partition: actors in niet-geladen gebieden staan niet in get_all_level_actors. Eerst alle
    # StaticMeshActors laden (dat zijn hier alleen blokmodel-stukken), anders blijven oude versies op schijf staan.
    wpl = getattr(unreal, "WorldPartitionBlueprintLibrary", None)
    if wpl:
        try:
            descs = wpl.get_actor_descs()
            guids = [d.guid for d in descs if "StaticMeshActor" in str(getattr(d, "native_class", "")) or
                     "StaticMeshActor" in str(getattr(d, "actor_class", ""))]
            if guids:
                wpl.load_actors(guids)
            unreal.log_warning(f"[EW] {len(guids)} van {len(descs)} World Partition-actors geladen om op te ruimen")
        except Exception as exc:   # noqa: BLE001
            unreal.log_error(f"[EW] laden van niet-geladen actors mislukt: {exc}")
    # --gates-only: alleen de poortgebouwen vervangen (poorten v3, 2026-11-14); de rest van het blokmodel blijft staan
    gates_only = "--gates-only" in sys.argv
    # --props-only (2026-11-20): alleen de rekwisieten (blockout.json "props") opnieuw; daarna setup_hattem_market.py
    # --no-import draaien (die ruimt de drie oude blokmodel-kramen weer op)
    props_only = "--props-only" in sys.argv
    # --farms-only (2026-11-23, gehuchten): alleen de boerderijen/keuterijen (blockout.json "farms") opnieuw
    farms_only = "--farms-only" in sys.argv
    # --landmarks-only (2026-11-25, schaapskooi): alleen de losse bouwwerken buiten de stad (watermolen, schaapskooi)
    landmarks_only = "--landmarks-only" in sys.argv
    prefix = (f"{FOLDER}/Poorten" if gates_only else f"{FOLDER}/Rekwisieten" if props_only
              else f"{FOLDER}/Boerderijen" if farms_only else f"{FOLDER}/Buitengebied" if landmarks_only else FOLDER)
    # alleen statische meshes: in Blockout/Poorten staan ook de beweegbare poorten (AEWGate, setup_hattem_gates.py);
    # die werden op 2026-11-14 door --gates-only meegewist
    old = [a for a in actors_ss.get_all_level_actors()
           if str(a.get_folder_path()).startswith(prefix) and isinstance(a, unreal.StaticMeshActor)]
    if old:
        actors_ss.destroy_actors(old)
        unreal.log_warning(f"[EW] {len(old)} oude blokmodel-actors verwijderd ({prefix})")

    data = json.loads((TERRAIN / "blockout.json").read_text(encoding="utf-8"))
    if props_only:
        n = place_props(data)
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        unreal.log_warning(f"[EW] blokmodel Hattem: {n} rekwisieten opnieuw geplaatst (--props-only)")
        return
    if landmarks_only:
        n = place_farms(data, only_landmarks=True)
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        unreal.log_warning(f"[EW] blokmodel Hattem: {n} losse bouwwerken opnieuw geplaatst (--landmarks-only)")
        return
    if farms_only:
        n = place_farms(data, only_farms=True)
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        unreal.log_warning(f"[EW] blokmodel Hattem: {n} boerderijen opnieuw geplaatst (--farms-only)")
        return
    if gates_only:
        for g in data["gates"]:
            gate(g, data["ring"])
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        unreal.log_warning(f"[EW] blokmodel Hattem: {len(data['gates'])} poorten vervangen (--gates-only)")
        return
    # huizen die in de doorgang van een poort staan (binnen 15 m in/uit de stad) weglaten
    def blocks_gate(h):
        cx, cy = h["center"]
        a = math.radians(h["yaw_deg"]); c, s = math.cos(a), math.sin(a)
        for g in data["gates"]:
            gx, gy = g["pos"]
            wa = math.radians(wall_angle_at(data["ring"], gx, gy))
            nx, ny = -math.sin(wa), math.cos(wa)          # haaks op de muur
            for k in range(-15, 16):
                for side in (-1.5, 0.0, 1.5):              # doorgang van ~3 m breed
                    px = gx + nx * k + math.cos(wa) * side - cx
                    py = gy + ny * k + math.sin(wa) * side - cy
                    u, v = px * c + py * s, -px * s + py * c
                    if abs(u) <= h["length"] / 2 and abs(v) <= h["width"] / 2:
                        return True
        return False
    blocked = [h for h in data["houses"] if blocks_gate(h)]
    data["houses"] = [h for h in data["houses"] if h not in blocked]
    if blocked:
        unreal.log_warning(f"[EW] {len(blocked)} huizen weggelaten omdat ze een poortdoorgang blokkeren")
    # panden die hattem_houses.py weglaat (dubbel in de BAG, of op de muurlijn): ook geen blokmodel plaatsen
    plan_v2 = TERRAIN / "huizen_v2.json"
    if plan_v2.exists():
        weg = set(json.loads(plan_v2.read_text(encoding="utf-8")).get("weggelaten", []))
        before = len(data["houses"])
        data["houses"] = [h for h in data["houses"] if h["id"][-6:] not in weg]
        unreal.log_warning(f"[EW] {before - len(data['houses'])} huizen weggelaten volgens huizen_v2.json (overlap/stadsmuur)")
    with unreal.ScopedSlowTask(len(data["houses"]) + 30, "Blokmodel Hattem") as task:
        task.make_dialog(False)
        for h in data["houses"]:
            house(h)
            task.enter_progress_frame(1)
        # muur + torens v2 (Tools/Unreal/setup_hattem_walls.py, 2026-11-07): blokmodel-muur/-torens alleen zonder die assets
        walls_v2 = eal.does_asset_exist(f"{HOUSE_DIR}/SM_Muur_Recht_10")
        walls = 0 if walls_v2 else wall(data, data["gates"], data["towers"])
        for g in data["gates"]:
            gate(g, data["ring"])
        if not walls_v2:
            for t in data["towers"]:
                tower(t)
        else:
            unreal.log_warning("[EW] muur en torens v2 bestaan: blokmodel-muur/-torens overgeslagen (setup_hattem_walls.py)")
        if eal.does_asset_exist(f"{HOUSE_DIR}/SM_Kasteel_DikkeTinne"):     # kasteel v3: setup_hattem_castle.py
            unreal.log_warning("[EW] kasteel v3 bestaat: blokkendoos overgeslagen (setup_hattem_castle.py)")
        else:
            castle(data["castle"])
        if data.get("church"):
            church(data["church"])
        n_props = place_props(data)
        unreal.log_warning(f"[EW] {n_props} rekwisieten geplaatst")
        place_farms(data)

    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log_warning(f"[EW] blokmodel Hattem: {len(data['houses'])} huizen, {walls} muurstukken, "
                       f"{len(data['gates'])} poorten, {len(data['towers'])} torens, kasteel, kerk")


main()
