"""Twee deurhelften voor het zuidportaal van de holle kerk (2026-12-01): SM_Kerk_Deur_L en SM_Kerk_Deur_R.

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/church_doors.py -- --out Art/Blender/Shared/Debug/KerkDeuren.blend

Elke helft is een eigen AEWDoor (PanelMesh, HingeY = +-HALF / 2, alleen naar binnen). De deuren zitten aan de BINNENkant
van de muur en zijn iets groter dan de opening: in de spitsboog zelf zou het hoge midden bij het draaien tegen het lage
deel van de boog komen. Oorsprong = midden onderaan de helft; Blender X = naar buiten, Y = langs de muur (Unreal Y = -Y).
L heeft het scharnier op Unreal +Y (westkant van het portaal), R op -Y. Vormgeving is een eigen ontwerp (❓).
PLANE_V is gemeten: de kromme binnenmuur komt bij de deur tot v = -7,058; de stenen aanslag (frame) vult de kier.
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hattem_church as hc  # noqa: E402

hw, OAK, IRON = hc.hw, hc.OAK, hc.IRON
SPRING, OPEN_W, OVER = 3.2, 2.0, 0.05
HALF = OPEN_W / 2 + OVER                            # breedte van een deurhelft
THICK, STRAP = 0.05, 0.009
WALL_V = -7.058                                     # verste punt van de binnenmuur bij de deur (gemeten)
FRAME_V = WALL_V + 0.011                            # voorkant van de stenen aanslag
PLANE_V = FRAME_V + 0.006 + THICK / 2               # midden van het deurblad
BOTTOM_Z = 0.134                                    # net boven de vloer (0,126)


def top(t):
    """Bovenkant van de deur (lokaal) op afstand t van het midden van het portaal."""
    return hc.arch_top(min(abs(t), HALF), 2 * HALF, SPRING, "spits") - BOTTOM_Z - 0.006


def leaf(name, hinge):
    """hinge = -1: scharnier op Blender -Y (= Unreal +Y), +1: andersom."""
    rng = random.Random(1535 + hinge)
    coll = hw.new_asset(name, Vector((0.0, 0.0, 0.0)))
    part = hw.Part()
    g = hc.Group(part)

    def y(s):                                       # s = afstand vanaf het scharnier (0..HALF)
        return hinge * (HALF / 2 - s)

    def board(mat, s0, s1, x0, x1, z0=0.0, steps=5, drop=0.0):
        # een vorm per plank (de halve boog is convex); losse stukjes kregen elk afgeschuinde randjes en leken latjes
        ss = [s0 + (s1 - s0) * k / steps for k in range(steps + 1)]
        g.hull(mat, [(x, y(s), z) for x in (x0, x1) for s in (s0, s1) for z in (z0,)] +
               [(x, y(s), top(HALF - s) - drop) for x in (x0, x1) for s in ss])
    out, inn = THICK / 2, -THICK / 2
    edges = [0.0] + [HALF * (k + rng.uniform(-0.12, 0.12)) / 5 for k in range(1, 5)] + [HALF + 0.0007]        # kier tussen de helften ~2 mm
    for a, b in zip(edges, edges[1:]):
        board(OAK, a + 0.0015, b - 0.0015, 0.0 + rng.uniform(0.0, 0.002), out - rng.uniform(0.0, 0.003))
    board(OAK, 0.004, HALF - 0.001, inn + 0.012, 0.004, steps=14, drop=0.004)          # binnenlaag: geen licht tussen de planken
    for z in (0.35, 1.75, 3.0):                     # klampen aan de binnenkant
        g.hull(OAK, [(x, y(s), zz) for x in (inn - 0.02, inn + 0.014) for s in (0.05, HALF - 0.05) for zz in (z, z + 0.16)])
    for z in (0.43, 1.83, 3.08):                    # gehengen aan de buitenkant (alleen binnen de opening, vrij van de aanslag)
        g.hull(IRON, [(x, y(s), zz) for x in (out - 0.004, out + STRAP - 0.005) for s, h in ((OVER + 0.02, 0.035), (0.82, 0.022))
                      for zz in (z - h, z + h)])
        for k in range(5):
            s = OVER + 0.08 + k * 0.15
            g.hull(IRON, [(x, y(s + a), z + b) for x in (out, out + STRAP - 0.003) for a in (-0.011, 0.011) for b in (-0.011, 0.011)])
    for side, x in ((1, out), (-1, inn)):           # ring aan beide kanten, bij de vrije rand op handhoogte
        s0, z0, r = HALF - 0.14, 1.0, 0.055
        for k in range(14):
            q = [2 * math.pi * (k + j) / 14 for j in (0, 1)]
            g.hull(IRON, [(x + side * d, y(s0 + rr * math.sin(a)), z0 + rr * math.cos(a))
                          for d in (0.0, 0.006) for a in q for rr in (r - 0.006, r + 0.006)])
    # botsing: een convexe vorm met de spitse bovenkant
    ss = [HALF * k / 8 for k in range(9)]
    part.ucx.append([(x, y(s), z) for x in (inn, out) for s in ss for z in (0.0, top(HALF - s))])
    hw.finish(part, coll, lambda co, n, mat: (0.12 * (co[2] < 0.5), 0.0, 0.0, 0.3), ())
    return coll


def frame_pieces():
    """Stenen aanslag op de binnenmuur rond de opening: lijst van 8 punten per stuk (kerkcoördinaten)."""
    f = hc.wall_frame((0.0, 0.0), (0, -1))
    a = hc.arch_profile(OPEN_W + 0.006, 0.12, SPRING, "spits")
    b = hc.arch_profile(OPEN_W + 2 * OVER + 0.06, 0.12, SPRING, "spits")
    uc = hc.NAVE["u0"] + (hc.NAVE["u1"] - hc.NAVE["u0"]) / hc.BAYS * 2.5
    out = []
    for i in range(1, len(a)):                      # niet het stuk langs de vloer (0 -> 1)
        j = (i + 1) % len(a)
        out.append([Vector((uc + f(t, 0, z).x, v, z)) for t, z in (a[i], a[j], b[i], b[j]) for v in (-7.13, FRAME_V)])
    return out


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--out" not in argv:
        raise SystemExit("geef --out <pad.blend>")
    target = Path(argv[argv.index("--out") + 1])
    hc.reset_scene()
    for name, rgb in hw.MAT_RGB.items():
        hw.MATS[name] = hc.material(name, rgb)
    leaf("SM_Kerk_Deur_L", -1)
    leaf("SM_Kerk_Deur_R", 1)
    target.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
    print(f"[EW] kerkdeuren: 2 helften van {HALF * 100:.0f} cm, hoogte {top(0):.2f} m (scharnierkant {top(HALF):.2f}), "
          f"vlak op v = {PLANE_V:.3f} -> {target.name}")


if __name__ == "__main__":
    main()
