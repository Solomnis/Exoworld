"""Draait een Blender-generator naar een testpad en vergelijkt het resultaat met de bestaande .blend (zonder die te overschrijven).

Gebruik:  blender -b --factory-startup -P Tools/Scripts/regen_compare.py -- <module> <testmap>
          bv. -- props_1535 Saved/RegenTest
Vergelijkt per collectie: aantal objecten, hoekpunten, vlakken en een vingerafdruk (som van afgeronde coördinaten).
Schrijft één regel per collectie: GELIJK / ANDERS / NIEUW / WEG, en aan het eind [EW] regen <module>: N gelijk, M anders.
Let op: dijkpoort_voorpoort schrijft ook Art/Terrain/Hattem_1535/dijkpoort_hof.json (zelfde inhoud bij een gelijke build).
"""
import importlib
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Tools/Blender/generators"))


def stats():
    out = {}
    for coll in bpy.data.collections:
        obs = [o for o in coll.all_objects if o.type == "MESH"]
        if not obs:
            continue
        v = f = 0
        fp = 0.0
        for o in obs:
            me = o.data
            v += len(me.vertices)
            f += len(me.polygons)
            m = o.matrix_world
            for vert in me.vertices:
                co = m @ vert.co
                fp += round(co.x, 3) * 1.0 + round(co.y, 3) * 1.7 + round(co.z, 3) * 2.3
        out[coll.name] = (len(obs), v, f, round(fp, 1))
    return out


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    name, folder = argv[0], Path(argv[1])
    if not folder.is_absolute():
        folder = ROOT / folder
    folder.mkdir(parents=True, exist_ok=True)
    mod = importlib.import_module(name)
    orig = Path(mod.OUT)
    mod.OUT = folder / orig.name
    mod.build()
    new = stats()
    bpy.ops.wm.open_mainfile(filepath=str(orig))
    old = stats()
    same = diff = 0
    for k in sorted(set(new) | set(old)):
        a, b = old.get(k), new.get(k)
        if a == b:
            same += 1
            print(f"[EW]   GELIJK {k} {b}")
        elif a is None:
            diff += 1
            print(f"[EW]   NIEUW  {k} {b}")
        elif b is None:
            diff += 1
            print(f"[EW]   WEG    {k} {a}")
        else:
            diff += 1
            print(f"[EW]   ANDERS {k} oud {a} nieuw {b}")
    print(f"[EW] regen {name}: {same} gelijk, {diff} anders")


if __name__ == "__main__":
    main()
