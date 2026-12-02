"""Begroeiing voor het blokmodel van karavaanland, gebied 1 (2026-12-02, roadmap 2.3, stap 3).

  py "<repo>/Tools/Unreal/setup_karavaan_scatter.py"

Bestaande meshes, zelfde AEWScatterCell als Hattem (setup_hattem_scatter.py). Regels (ontwerp ❓):
  - jeneverbes op de droge hellingen (20-105 m, niet steiler dan ~30 graden), los en in groepjes. Jeneverbes groeit
    echt in de Zagros; de mesh is de Europese soort uit Hattem (later eigen soort ❓);
  - dorre takken tussen de duinen (< 20 m) en onderin de kloof;
  - gras (kropaar, raaigras) en riet in een strook van 6 m langs de watergoot (qanat, niet op de goot zelf), en gras op
    de akkers onder het dorp (310-370 x 235-285 m);
  - niets op routes (3 m), in en rond gebouwen (6 m) of op rots.
Hoogte en helling uit Tools/Terrain/karavaan_gebied1.py. Cellen EWKScatter_* worden eerst verwijderd (opnieuw draaien
mag; vaste seed). Logregels: [EW] karavaanplant: ...
"""
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "Tools/Terrain"))
from karavaan_gebied1 import PLACES, ROUTES, SIZE, height  # noqa: E402

MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1"
VEG = "/Game/Exoworld/Shared/Vegetation"
WIND = f"{VEG}/DA_EW_Wind_Bomen"
CELL = 64.0                                         # m
PREFIX = "EWKScatter_"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(m):
    unreal.log_warning(f"[EW] karavaanplant: {m}")


def seg_dist(px, py, a, b):
    (x0, y0), (x1, y1) = a, b
    dx, dy = x1 - x0, y1 - y0
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / (dx * dx + dy * dy or 1)))
    return math.hypot(px - (x0 + t * dx), py - (y0 + t * dy))


def route_dist(px, py, names=None):
    best = 1e9
    for name, pts, _ in ROUTES:
        if names and name not in names:
            continue
        for a, b in zip(pts, pts[1:]):
            best = min(best, seg_dist(px, py, a, b))
    return best


def slope_deg(x, y):
    gx = (height(x + 1, y) - height(x - 1, y)) / 2
    gy = (height(x, y + 1) - height(x, y - 1)) / 2
    return math.degrees(math.atan(math.hypot(gx, gy)))


def in_place(x, y, margin):
    for kind, g, _ in PLACES.values():
        if kind == "rect" and g[0] - margin <= x <= g[2] + margin and g[1] - margin <= y <= g[3] + margin:
            return True
        if kind == "dot" and math.hypot(x - g[0], y - g[1]) < margin:
            return True
    return False


def plan():
    rng = random.Random(1535)
    out = defaultdict(list)                          # mesh -> [(x, y, z_m, yaw, schaal)]
    water = ["watergoten en qanat"]
    step = 3.0
    y = 0.0
    while y <= SIZE:
        x = 0.0
        while x <= SIZE:
            px, py = x + rng.uniform(-1.4, 1.4), y + rng.uniform(-1.4, 1.4)
            if not (0 <= px <= SIZE and 0 <= py <= SIZE):
                x += step
                continue
            h, sl = height(px, py), slope_deg(px, py)
            paths = [n for n, _, _ in ROUTES if n not in water]
            if sl > 33 or in_place(px, py, 6.0) or route_dist(px, py, paths) < 3.0:
                x += step
                continue
            clump = 0.5 + 0.5 * math.sin(px * 0.071 + 1.3) * math.sin(py * 0.053 + 0.7)   # groepjes
            dw = route_dist(px, py, water)
            r = rng.random()
            field = 310 <= px <= 370 and 235 <= py <= 285            # akkers onder het dorp (qanatwater)
            if 0.8 < dw < 6.0 and r < 0.55:
                kind = "Riet" if dw < 2.0 and rng.random() < 0.6 else rng.choice(["Kropaar", "Raaigras"])
                out[kind].append((px, py, h, rng.uniform(0, 360), rng.uniform(0.8, 1.2)))
            elif field and r < 0.12:
                out[rng.choice(["Kropaar", "Raaigras"])].append((px, py, h, rng.uniform(0, 360), rng.uniform(0.8, 1.2)))
            elif h < 20 and r < 0.006 + 0.01 * clump:
                out["DryBranchesMedium01"].append((px, py, h, rng.uniform(0, 360), rng.uniform(1.2, 2.0)))
            elif 20 <= h <= 105 and sl < 30 and r < 0.004 + 0.016 * clump ** 3:
                # groepje zoals op de heide van Hattem: een grote moederstruik met 2-4 kleinere eromheen
                out["Jeneverbes"].append((px, py, h, rng.uniform(0, 360), rng.uniform(1.3, 2.2)))
                for _ in range(rng.randint(2, 4)):
                    qx, qy = px + rng.uniform(-3.5, 3.5), py + rng.uniform(-3.5, 3.5)
                    if not in_place(qx, qy, 4.0) and route_dist(qx, qy, paths) > 2.5 and slope_deg(qx, qy) < 33:
                        out["Jeneverbes"].append((qx, qy, height(qx, qy), rng.uniform(0, 360), rng.uniform(0.6, 1.4)))
            x += step
        y += step
    # dorre takken onderin de kloof
    for name, pts, _ in ROUTES:
        if name != "karavaanroute":
            continue
        for a, b in zip(pts[2:4], pts[3:5]):
            for _ in range(10):
                t = rng.random()
                px, py = a[0] + (b[0] - a[0]) * t + rng.uniform(-5, 5), a[1] + (b[1] - a[1]) * t + rng.uniform(-5, 5)
                if route_dist(px, py) > 2.5 and not in_place(px, py, 3.0):
                    out["DryBranchesMedium01"].append((px, py, height(px, py), rng.uniform(0, 360), rng.uniform(0.6, 1.0)))
    return out


def main():
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAP_PATH:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    wpl = unreal.WorldPartitionBlueprintLibrary
    guids = [d.guid for d in wpl.get_actor_descs() if str(d.label).startswith(PREFIX)]
    if guids:
        wpl.load_actors(guids)
    old = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(PREFIX)]
    old_pk = [a.get_package() for a in old]
    if old:
        eas.destroy_actors(old)
    wind = unreal.load_asset(WIND)
    meshes = {}
    cells = defaultdict(lambda: defaultdict(list))
    for kind, items in plan().items():
        variants = [f"{VEG}/SM_Veg_{kind}_{i:02d}" for i in (1, 2, 3)]
        for j, it in enumerate(items):
            path = variants[j % 3]
            if path not in meshes:
                meshes[path] = unreal.load_asset(path)
            cx, cy = math.floor(it[0] / CELL), math.floor(it[1] / CELL)
            cells[(cx, cy)][path].append(it)
    missing = [p for p, m in meshes.items() if m is None]
    if missing:
        raise RuntimeError(f"meshes ontbreken: {missing}")
    made, n_inst = [], 0
    for (cx, cy), batches in sorted(cells.items()):
        ox, oy = (cx + 0.5) * CELL, (cy + 0.5) * CELL
        oz = min(it[2] for items in batches.values() for it in items)
        loc = unreal.Vector((ox - SIZE / 2) * 100, -(oy - SIZE / 2) * 100, oz * 100)
        a = eas.spawn_actor_from_class(unreal.EWScatterCell, loc)
        a.set_actor_location(loc, False, False)
        a.set_actor_label(f"{PREFIX}{cx}_{cy}")
        a.set_folder_path("Begroeiing")
        if wind:
            a.set_editor_property("wind_provider", wind)
        out = []
        for path, items in batches.items():
            b = unreal.EWScatterBatch()
            b.set_editor_property("mesh", meshes[path])
            b.set_editor_property("wind", True)
            b.set_editor_property("collision", False)
            b.set_editor_property("transforms", [
                unreal.Transform(unreal.Vector((x - ox) * 100, -(y - oy) * 100, (z - oz) * 100 - 3.0),
                                 unreal.Rotator(0, 0, yaw), unreal.Vector(s, s, s)) for x, y, z, yaw, s in items])
            out.append(b)
            n_inst += len(items)
        a.set_editor_property("batches", out)
        a.rebuild()
        made.append(a)
    per = defaultdict(int)
    for batches in cells.values():
        for path, items in batches.items():
            per[path.rsplit("_", 2)[0].rsplit("/", 1)[-1]] += len(items)
    log(f"{len(made)} cellen, {n_inst} planten: {dict(per)}")
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made] + old_pk, False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"opgeslagen {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
