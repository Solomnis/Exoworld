"""
Kerkhof rond de Sint-Andreaskerk op L_Hattem_1535 (roadmap fase 2, huizen v3 stap 7d, 2026-11-20).

Vorm, hekpoorten en paden uit blockout.json "kerkhof" (Tools/Terrain/build_hattem_blockout.py KERKHOF); modellen uit
Tools/Blender/generators/kerkhof_1535.py (SM_Kerkhof_*). Achtergrond: docs/research/KERKHOF_1535.md.

1. MI_Graf (aarde van een vers graf) als kind van MI_Leem; import SM_Kerkhof_* (alleen gewijzigde).
2. Opruimen: alle actors met label "Kerkhof_" (ook in niet-geladen World Partition-cellen).
3. Hek: langs elke zijde van de vorm stukken van ~2 m (gerekt tot de zijde past), niet in de kerk en niet in een
   hekpoort; een hekpoort (SM_Kerkhof_Poort) op elke poortplek.
4. Graven: een raster in de vorm (rijen noord-zuid 1,3 m, oost-west 2,7 m), vrij van kerk (1,8 m), hek (1,0 m),
   paden (1,2 m) en poorten (2,5 m). Per graf uit een hash (geen random-staat): 20 % vers (aarden heuvel + kruis),
   45 % alleen een houten kruis of grafplank, 5 % stenen kruis, 3 % zerk, rest gras
   (oude, onzichtbare graven). Het hoofd ligt west: het kruis staat aan de westkant.

Gebruik (editor):  py "<repo>/Tools/Unreal/setup_hattem_kerkhof.py" [--no-import] [--quit]
Logregels: [EW] kerkhof: ...
"""
import json
import math
import random
import runpy
import struct
import sys
from pathlib import Path

import unreal

ARGS = list(sys.argv)
REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
ORIGIN_RD = (201330.0, 498760.0)
PROPS = "/Game/Exoworld/Era1500/Props"
MAT_DIR = "/Game/Exoworld/Era1500/Materials"
FOLDER = "Kerkhof"
LABEL = "Kerkhof_"
FENCE_LEN = 2.0

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
meta = json.loads((TERRAIN / "heightmap.json").read_text(encoding="utf-8"))
raw = (TERRAIN / f"heightmap_{meta['width_px']}x{meta['height_px']}.r16").read_bytes()


def log(msg):
    unreal.log_warning(f"[EW] kerkhof: {msg}")


def ground_map(x, y):
    col = min(max(int(round(x - meta["rd_top_left"][0])), 0), meta["width_px"] - 1)
    row = min(max(int(round(meta["rd_top_left"][1] - y)), 0), meta["height_px"] - 1)
    v = struct.unpack_from("<H", raw, (row * meta["width_px"] + col) * 2)[0]
    return (v - 32768) / 128.0 * meta["zscale_cm"] / 100.0


def world(x, y, z):
    return unreal.Vector((x - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y) * 100.0, z * 100.0)


def ground(x, y):
    g = ground_map(x, y)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    try:
        hits = unreal.SystemLibrary.line_trace_multi_for_objects(
            w, world(x, y, g + 5.0), world(x, y, g - 5.0), [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1], True, [],
            unreal.DrawDebugTrace.NONE, True)
        for h in hits or []:
            t = h.to_tuple()
            if t[9] and "Landscape" in t[9].get_class().get_name():
                return t[4].z / 100.0
    except Exception as exc:  # noqa: BLE001
        log(f"lijn naar het landschap mislukt ({exc})")
    return g


# --- geometrie in RD -----------------------------------------------------------------------------
def inside(p, poly):
    x, y = p
    c = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def dseg(p, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy)


def dpoly(p, poly, closed=True):
    n = len(poly)
    return min(dseg(p, poly[i], poly[(i + 1) % n]) for i in range(n if closed else n - 1))


def h01(*k):
    """Vaste 'willekeur' (0..1) uit gehele getallen: zelfde uitkomst bij elke run (Python's hash() wisselt per sessie)."""
    return random.Random(sum(v * m for v, m in zip(k, (7919, 104729, 1299709))) + 17).random()


# --- 1. materiaal en import ----------------------------------------------------------------------
def ensure_materials():
    base = eal.load_asset(f"{MAT_DIR}/MI_Leem")
    if not base:
        log("MI_Leem ontbreekt (setup_building_materials.py); MI_Graf overgeslagen")
        return
    path = f"{MAT_DIR}/MI_Graf"
    mi = eal.load_asset(path) if eal.does_asset_exist(path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        "MI_Graf", MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, base.get_editor_property("parent"))
    for p in ("Kleur", "Normal", "ARM"):
        mel.set_material_instance_texture_parameter_value(mi, p, mel.get_material_instance_texture_parameter_value(base, p))
    for p in ("TegelX", "TegelY"):
        mel.set_material_instance_scalar_parameter_value(mi, p, mel.get_material_instance_scalar_parameter_value(base, p) * 0.5)
    mel.set_material_instance_scalar_parameter_value(mi, "Ruwheid", 1.0)
    # verse, donkere aarde (leem is lichter en geler)
    mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(0.36, 0.33, 0.32, 1.0))
    eal.save_loaded_asset(mi)


def import_meshes():
    saved = sys.argv
    sys.argv = [str(Path(__file__).with_name("import_assets.py")), "--filter", "SM_Kerkhof_"]
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
    finally:
        sys.argv = saved


# --- 2. opruimen ---------------------------------------------------------------------------------
def cleanup():
    wpl = getattr(unreal, "WorldPartitionBlueprintLibrary", None)
    if wpl:
        try:
            res = wpl.get_actor_descs()
            descs = res[1] if isinstance(res, tuple) else res
            guids = [d.guid for d in descs or [] if str(d.label).startswith(LABEL)]
            if guids:
                wpl.load_actors(guids)
        except Exception as exc:  # noqa: BLE001
            log(f"laden via World Partition mislukt ({exc})")
    old = [a for a in actors_ss.get_all_level_actors() if a.get_actor_label().startswith(LABEL)]
    if old:
        actors_ss.destroy_actors(old)
    return len(old)


# --- 3/4. plan -----------------------------------------------------------------------------------
def plan(kh, church):
    poly = [tuple(p) for p in kh["poly"]]
    gates = [tuple(g["pos"]) for g in kh["gates"]]
    paths = [(tuple(a), tuple(b)) for a, b in kh["paths"]]
    out = []          # (asset, x, y, rd-hoek, schaal of None)
    # hek
    for i in range(len(poly) - 1):                       # de vorm is open aan de kerkkant (laatste -> eerste = kerk)
        a, b = poly[i], poly[i + 1]
        L = math.dist(a, b)
        if L < 0.5:
            continue
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        n = max(1, round(L / FENCE_LEN))
        seg = L / n
        for k in range(n):
            t = (k + 0.5) / n
            c = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            if inside(c, church) or any(math.dist(c, g) < seg / 2 + 0.9 for g in gates):
                continue
            out.append(("Kerkhof_Hek", c[0], c[1], ang, (seg / FENCE_LEN * 1.01, 1.0, 1.0)))
        for g in gates:
            if dseg(g, a, b) < 0.3:
                out.append(("Kerkhof_Poort", g[0], g[1], ang, None))
    # graven
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    n_g = {"vers": 0, "kruis": 0, "steen": 0, "zerk": 0, "gras": 0}
    y = min(ys) + 1.0
    row = 0
    while y < max(ys):
        x = min(xs) + 1.2 + (row % 2) * 1.1
        col = 0
        while x < max(xs):
            gx = x + (h01(row, col, 1) - 0.5) * 0.4
            gy = y + (h01(row, col, 2) - 0.5) * 0.25
            head = (gx - 0.9, gy)
            foot = (gx + 0.9, gy)
            ok = inside((gx, gy), poly) and inside(head, poly) and inside(foot, poly)
            ok = ok and min(dpoly(p, church) for p in (head, (gx, gy), foot)) > 1.8 and not inside((gx, gy), church)
            ok = ok and min(dpoly(p, poly, closed=False) for p in (head, (gx, gy), foot)) > 1.0
            ok = ok and min(dseg(p, a, b) for a, b in paths for p in (head, (gx, gy), foot)) > 1.2
            ok = ok and min(math.dist((gx, gy), g) for g in gates) > 2.5
            if ok:
                r = h01(row, col, 3)
                yaw = (h01(row, col, 4) - 0.5) * 8.0               # graven liggen niet strak in het gelid
                cx, cy = gx - 0.95, gy                             # kruis aan het hoofdeind (west)
                if r < 0.20:
                    out.append((f"Kerkhof_Heuvel_{'AB'[int(h01(row, col, 5) * 2)]}", gx, gy, yaw, None))
                    out.append((f"Kerkhof_Kruis_{'AB'[int(h01(row, col, 6) * 2)]}", cx, cy, yaw, None))
                    n_g["vers"] += 1
                elif r < 0.65:
                    out.append((["Kerkhof_Kruis_A", "Kerkhof_Kruis_B", "Kerkhof_Kruis_C", "Kerkhof_Plank"]
                                [int(h01(row, col, 7) * 4)], cx, cy, yaw + (h01(row, col, 8) - 0.5) * 14.0, None))
                    n_g["kruis"] += 1
                elif r < 0.70:
                    out.append(("Kerkhof_Steenkruis", cx, cy, yaw, None))
                    n_g["steen"] += 1
                elif r < 0.73:
                    out.append(("Kerkhof_Zerk", gx, gy, yaw, None))
                    n_g["zerk"] += 1
                else:
                    n_g["gras"] += 1
            x += 2.7
            col += 1
        y += 1.3
        row += 1
    return out, n_g


meshes = {}
counter = {}


def spawn(name, x, y, z, ang, scale):
    path = f"{PROPS}/SM_{name}"
    if path not in meshes:
        meshes[path] = eal.load_asset(path) if eal.does_asset_exist(path) else None
        if meshes[path] is None:
            log(f"model ontbreekt: {path}")
    if meshes[path] is None:
        return False
    a = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, world(x, y, z), unreal.Rotator(0, 0, -ang))
    a.static_mesh_component.set_static_mesh(meshes[path])
    if scale:
        a.set_actor_scale3d(unreal.Vector(*scale))
    if "Heuvel" in name or "Zerk" in name:
        a.static_mesh_component.set_editor_property("can_character_step_up_on", unreal.CanBeCharacterBase.ECB_YES)
    k = counter.get(name, 0)
    counter[name] = k + 1
    a.set_actor_label(f"{name}_{k:03d}")
    a.set_folder_path(FOLDER)
    return True


def main():
    if "--no-import" not in ARGS:
        ensure_materials()
        import_meshes()
    blk = json.loads((TERRAIN / "blockout.json").read_text(encoding="utf-8"))
    kh = blk.get("kerkhof")
    if not kh:
        log("geen 'kerkhof' in blockout.json (build_hattem_blockout.py)")
        return
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not w or w.get_path_name().split(".")[0] != MAP_PATH:
        levels.load_level(MAP_PATH)
    removed = cleanup()
    items, n_g = plan(kh, [tuple(p) for p in blk["church"]["footprint"]])
    placed = [(nm, x, y, ground(x, y), ang, sc) for nm, x, y, ang, sc in items]   # eerst alle hoogtes, dan plaatsen
    n = sum(1 for it in placed if spawn(*it))
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"{n} stukken geplaatst, graven {n_g}, {removed} oude verwijderd; map '{FOLDER}'")


try:
    main()
finally:
    if "--quit" in ARGS:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
