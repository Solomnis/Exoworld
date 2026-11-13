"""Lijst de actors binnen een straal rond een punt op een kaart (label, klasse, mesh, plek, map in de outliner).

Gebruik (editor):  py "<repo>/Tools/Unreal/list_actors_near.py" --map hattem --at 5140 -10400 --radius 800
                   -> logregels [EW] buren: ... en Saved/actors_near.txt
"""
import math
import sys
from pathlib import Path

import unreal

ARGS = list(sys.argv)
MAPS = {"proving": "/Game/Exoworld/Maps/Debug/L_Proving_Flat", "hattem": "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"}
REPO = Path(__file__).resolve().parents[2]


def arg(name, n=1, default=None):
    if name in ARGS:
        i = ARGS.index(name)
        return ARGS[i + 1:i + 1 + n] if n > 1 else ARGS[i + 1]
    return default


def main():
    key = arg("--map", default="hattem")
    x, y = (float(v) for v in arg("--at", 2, ["0", "0"]))
    radius = float(arg("--radius", default="800"))
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    levels.load_level(MAPS[key])
    wpl = unreal.WorldPartitionBlueprintLibrary
    # alle actors in de buurt laden (World Partition)
    box = unreal.Box(unreal.Vector(x - radius, y - radius, -100000), unreal.Vector(x + radius, y + radius, 100000))
    try:
        wpl.load_actors([d.guid for d in wpl.get_intersecting_actor_descs(box)])
    except Exception as e:  # noqa: BLE001
        unreal.log_warning(f"[EW] buren: laden via WP lukte niet ({e})")
    lines = []
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        p = a.get_actor_location()
        d = math.hypot(p.x - x, p.y - y)
        if d > radius:
            continue
        mesh = ""
        if isinstance(a, unreal.StaticMeshActor):
            sm = a.static_mesh_component.static_mesh
            mesh = sm.get_name() if sm else "-"
        lines.append((d, f"{d:6.0f} cm  {a.get_actor_label():40s} {a.get_class().get_name():24s} {mesh:30s} "
                         f"({p.x:.0f}, {p.y:.0f}, {p.z:.0f})  map {a.get_folder_path()}"))
    lines.sort()
    out = [l for _, l in lines]
    (REPO / "Saved/actors_near.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    for l in out[:60]:
        unreal.log_warning(f"[EW] buren: {l}")
    unreal.log_warning(f"[EW] buren: {len(out)} actors binnen {radius:.0f} cm van ({x:.0f}, {y:.0f})")


main()
