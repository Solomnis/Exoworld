"""Vuurlicht op L_Hattem_1535 (AEWFireLight met UEWFlickerLightComponent; brandt alleen als het donker wordt).

- Fakkels aan beide kanten van elke stadspoort, aan de veld- en de stadszijde (4 per poort, 2,6 m hoog).
- Smidsvuur in de smidse (blockout.json: huis met role "smidse"): sterker, met schaduw.
Uit Art/Terrain/Hattem_1535/blockout.json; alles in de outlinermap "Licht" en bij opnieuw draaien eerst verwijderd.

Gebruik (editor dicht):
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_hattem_lights.py --quit"
Logregels: [EW] licht: ...
"""
import json
import math
import struct
import sys
from pathlib import Path

import unreal

ARGS = list(sys.argv)
REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
ORIGIN_RD = (201330.0, 498760.0)
FOLDER = "Licht"
LABEL = "EWVuur_"
actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

meta = json.loads((TERRAIN / "heightmap.json").read_text(encoding="utf-8"))
raw = (TERRAIN / f"heightmap_{meta['width_px']}x{meta['height_px']}.r16").read_bytes()


def log(msg):
    unreal.log_warning(f"[EW] licht: {msg}")


def ground(x, y):
    col = min(max(int(round(x - meta["rd_top_left"][0])), 0), meta["width_px"] - 1)
    row = min(max(int(round(meta["rd_top_left"][1] - y)), 0), meta["height_px"] - 1)
    v = struct.unpack_from("<H", raw, (row * meta["width_px"] + col) * 2)[0]
    return (v - 32768) / 128.0 * meta["zscale_cm"] / 100.0


def world(x, y, z):
    return unreal.Vector((x - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y) * 100.0, z * 100.0)


def wall_angle(ring, x, y):
    """Richting (graden, RD) van het muursegment het dichtst bij (x, y)."""
    best, ang = 1e18, 0.0
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy or 1)))
        d = (ax + t * dx - x) ** 2 + (ay + t * dy - y) ** 2
        if d < best:
            best, ang = d, math.degrees(math.atan2(dy, dx))
    return ang


TORCH = "/Game/Exoworld/Era1500/Props/SM_Prop_Fakkel"   # props_1535.py; vlam op ~2,6-2,9 m
LANTERN = "/Game/Exoworld/Era1500/Props/SM_Prop_Lantaarn"   # props_1535.py; arm naar +X, vlam op x 0,5 / z 2,62 m


def torch(label, x, y):
    """Fakkelpaal op de grond (als het model bestaat); het licht komt net boven de vlam."""
    if not unreal.EditorAssetLibrary.does_asset_exist(TORCH):
        return False
    a = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, world(x, y, ground(x, y)))
    a.static_mesh_component.set_static_mesh(unreal.EditorAssetLibrary.load_asset(TORCH))
    a.set_actor_label(f"{LABEL}{label}_Paal")
    a.set_folder_path(FOLDER)
    return True


def spawn(label, x, y, z, intensity, amount, radius, shadows=False, jitter=3.0):
    actor = actors_ss.spawn_actor_from_class(unreal.EWFireLight, world(x, y, z))
    actor.set_actor_label(f"{LABEL}{label}")
    actor.set_folder_path(FOLDER)
    light = actor.get_editor_property("light")
    light.set_editor_property("base_intensity", intensity)
    light.set_editor_property("flicker_amount", amount)
    light.set_editor_property("jitter_cm", jitter)
    light.set_editor_property("attenuation_radius", radius)
    light.set_editor_property("cast_shadows", shadows)
    # verzadigd oranje: het nachtfilter (ew.NightSaturation) haalt anders de warmte eruit
    light.set_editor_property("light_color", unreal.Color(r=255, g=105, b=28, a=255))
    return actor


def main():
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    world_now = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world_now or world_now.get_path_name().split(".")[0] != MAP_PATH:
        levels.load_level(MAP_PATH)
    old = [a for a in actors_ss.get_all_level_actors() if a.get_actor_label().startswith(LABEL)]
    for a in old:
        actors_ss.destroy_actor(a)

    data = json.loads((TERRAIN / "blockout.json").read_text(encoding="utf-8"))
    ring = [tuple(p) for p in data["ring"]]
    n = 0
    for g in data["gates"]:
        x, y = g["pos"]
        along = wall_angle(ring, x, y)
        a = math.radians(along)
        ux, uy = math.cos(a), math.sin(a)             # langs de muur
        vx, vy = -uy, ux                               # dwars (door de poort)
        half = g.get("half_width", 3.0) + 0.7
        depth = 6.0
        for s_along in (-1, 1):
            for s_across in (-1, 1):
                px = x + s_along * half * ux + s_across * depth * vx
                py = y + s_along * half * uy + s_across * depth * vy
                label = f"{g['name'].replace(' ', '')}_{n % 4}"
                torch(label, px, py)
                spawn(label, px, py, ground(px, py) + 2.75, 12.0, 0.3, 650.0)
                n += 1
    smithy = next((h for h in data["houses"] if h.get("role") == "smidse"), None)
    if smithy:
        sx, sy = smithy["center"]
        spawn("Smidsvuur", sx, sy, ground(sx, sy) + 1.0, 80.0, 0.2, 1100.0, shadows=True, jitter=1.5)
        n += 1

    # Lantaarns (2026-11-06, gebruiker: meer licht in en rond de stad). In 1535 geen straatverlichting; wel een
    # lantaarn bij de herberg, rijkere huizen (trapgevel) aan de straatkant, bij de kerk en op de erven.
    spots = []   # (label, x, y, hoek RD in graden = richting van de arm)
    for h in data["houses"]:
        rich = h.get("facade") == "trapgevel" and (int(h["id"][-4:]) % 3 == 0)
        if h.get("role") == "herberg" or rich:
            a = math.radians(h["yaw_deg"] + (180.0 if h.get("front", 1) < 0 else 0.0))
            fx, fy = math.cos(a), math.sin(a)
            sx_, sy_ = -fy, fx
            px = h["center"][0] + fx * (h["length"] / 2 + 0.9) + sx_ * h["width"] * 0.3
            py = h["center"][1] + fy * (h["length"] / 2 + 0.9) + sy_ * h["width"] * 0.3
            spots.append((f"Huis_{h['id'][-5:]}", px, py, math.degrees(a)))
    rect = data["church"]["rect"]
    side = math.radians(rect[4] + 90.0)
    off = rect[3] / 2 + 2.5
    spots.append(("Kerk", rect[0] + off * math.cos(side), rect[1] + off * math.sin(side), math.degrees(side)))
    for i, f in enumerate(data.get("farms", [])):
        a = math.radians(f.get("yaw_deg", 0.0))
        spots.append((f"Erf_{i}", f["pos"][0] + 9.0 * math.cos(a), f["pos"][1] + 9.0 * math.sin(a), f.get("yaw_deg", 0.0)))
    lantern = unreal.EditorAssetLibrary.load_asset(LANTERN)
    for label, px, py, ang in spots:
        gz = ground(px, py)
        if lantern:
            post = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, world(px, py, gz), unreal.Rotator(0, 0, -ang))
            post.static_mesh_component.set_static_mesh(lantern)
            post.set_actor_label(f"{LABEL}{label}_Lantaarnpaal")
            post.set_folder_path(FOLDER)
        a = math.radians(ang)
        spawn(f"{label}_Lantaarn", px + 0.5 * math.cos(a), py + 0.5 * math.sin(a), gz + 2.62, 8.0, 0.12, 700.0, jitter=1.0)
        n += 1
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"{n} vuurlichten geplaatst ({len(data['gates'])} poorten x 4 fakkels{', smidsvuur' if smithy else ''}, "
        f"{len(spots)} lantaarns), {len(old)} oude verwijderd")


try:
    main()
finally:
    if "--quit" in ARGS:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
