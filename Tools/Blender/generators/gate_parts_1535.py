"""Genereert Art/Blender/Era1500/Architecture/Poortdelen_1535.blend: de beweegbare delen van de stadspoorten van Hattem
(poortdeuren en valhekken), los van het poortgebouw, zodat AEWGate ze kan draaien en laten zakken (roadmap
"Poortwachters", 2026-11-13).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/gate_parts_1535.py

Assets (draaipunt = scharnier of onderkant midden, op de vloer van de doorgang):
  SM_Poort_Deur_Spits_L / _R   deurvleugel voor de Dijkpoort (doorgang 3,2 m, spitsboog vanaf 3,4 m): L loopt in Unreal
                               van het scharnier langs +Y, R langs -Y (in Blender andersom: de import spiegelt Y)
  SM_Poort_Deur_SpitsSmal_L/_R deurvleugel voor de Waterpoort (doorgang 2,0 m, spitsboog vanaf 3,0 m)
  SM_Poort_Deur_Recht_L / _R   deurvleugel voor de blokmodel-poorten (doorgang 3,6 x 4,5 m), rechthoekig
  SM_Poort_Valhek_Spits        valhek voor de Dijkpoort, 3,7 x 6,8 m (in de sleuf; boven de boog verdwijnt het in de muur)
  SM_Poort_Valhek_Recht        valhek voor de blokmodel-poorten, 4,0 x 5,2 m
Deur: dikte langs X (0 = buitenkant/veldzijde, -0,11 = binnenkant). Valhek: in het YZ-vlak, dikte langs X.

Opbouw deur (zoals bewaard gebleven 15e/16e-eeuwse stadspoortdeuren): staande eiken planken (buitenkant, ~22 cm, iets
ongelijk), liggende planken aan de binnenkant, ijzeren banden (gehengen) aan de binnenkant tot over het scharnier,
rijen spijkerkoppen aan de buitenkant waar de banden zitten, een klinket (deurtje) is weggelaten.
Valhek: eiken staanders met ijzeren punten, liggende regels, alles vastgezet met ijzeren banden.
"""
import math
import random
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hattem_church as hc  # noqa: E402
from props_1535 import Asset, bm_box, bm_hull  # noqa: E402
from scale_refs import reset_scene, material  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Poortdelen_1535.blend"

# Dijkpoort (zelfde getallen als hattem_dijkpoort.py)
PW, PSPRING = 3.2, 3.4
SW, SSPRING = 2.0, 3.0       # smalle doorgang (Waterpoort)
# blokmodel-poorten (setup_hattem_blockout.py: passage_w, passage_h)
RW, RH = 3.6, 4.5
T = 0.11                     # dikte van de deur
GAP = 0.012                  # speling tussen de vleugels en langs de dagkant


def spits_top(t, w=PW, spring=PSPRING):
    """Hoogte van de spitsboog (gelijkzijdig) op afstand t van het midden van de doorgang."""
    t = min(abs(t), w / 2)
    return spring + math.sqrt(max(w * w - (t + w / 2) ** 2, 0.0))


def door(name, width, top, side, seed):
    """Deurvleugel van het scharnier (y=0) tot het midden (y=side*width); top(y_vanaf_midden) = hoogte."""
    rng = random.Random(seed)
    a = Asset(name)
    s = side
    # staande planken buitenkant (x 0 .. -0,05)
    n = max(4, round(width / 0.22))
    edges = [0.0] + sorted(width * (k + rng.uniform(-0.12, 0.12)) / n for k in range(1, n)) + [width - GAP]
    for y0, y1 in zip(edges, edges[1:]):
        ya, yb = y0 + 0.002, y1 - 0.002
        za, zb = top(width - ya) - 0.01, top(width - yb) - 0.01      # afstand tot het midden = width - y
        d = rng.uniform(-0.006, 0.004)
        pts = [(x, s * y, z) for x in (0.0 + d, -0.05) for y, zt in ((ya, za), (yb, zb)) for z in (0.02, zt)]
        a.add("MI_Eiken", bm_hull(pts))
    # liggende planken binnenkant (x -0,05 .. -0,11), tot onder de boog
    # (de top stijgt van het scharnier naar het midden: hoger in de boog wordt de plank korter)
    y_end = width - GAP - 0.02
    z = 0.05
    while True:
        z1 = z + rng.uniform(0.24, 0.3) - 0.006
        ys = [y_end * i / 24 for i in range(25)]
        ok = [y for y in ys if top(width - y) - 0.05 >= z + 0.08]
        if len(ok) < 2:
            break
        samples = [ok[0] + (y_end - ok[0]) * i / 4 for i in range(5)]
        pts = [(x, s * y, zz) for x in (-0.05, -T) for y in samples for zz in (z, min(z1, top(width - y) - 0.05))]
        a.add("MI_Eiken", bm_hull(pts))
        z = z1 + 0.006
    # ijzeren banden binnenkant (gehengen), van voorbij het scharnier tot bijna het midden, met een geschulpt eind
    bands = [0.45, 1.55, 2.65] + ([3.55] if top(width) > 4.3 else [])
    for zb in bands:
        if zb > top(width) - 0.3:
            continue
        a.add("MI_IJzer", bm_box(-T, -T - 0.012, s * -0.06, s * (width * 0.82), zb, zb + 0.07))
        a.add("MI_IJzer", bm_hull([(x, s * width * 0.82, zb + dz) for x in (-T, -T - 0.012) for dz in (-0.02, 0.09)] +
                                  [(x, s * width * 0.9, zb + 0.035) for x in (-T, -T - 0.012)]))
        # spijkerkoppen buitenkant op dezelfde hoogte (door plank en band heen geslagen)
        k = 0
        y = 0.08
        while y < width * 0.82:
            for dz in (0.015, 0.055):
                a.add("MI_IJzer", bm_hull([(0.011, s * (y + dy), zb + dz + ez) for dy in (-0.012, 0.012) for ez in (-0.012, 0.012)] +
                                          [(0.0, s * (y + dy), zb + dz + ez) for dy in (-0.016, 0.016) for ez in (-0.016, 0.016)]))
            y += 0.16 + rng.uniform(-0.02, 0.02)
            k += 1
    # scharnierpen (taats) onder en boven
    for z0 in (0.0, max(top(width) - 0.35, 2.0)):
        a.add("MI_IJzer", bm_box(-0.09, -0.02, s * -0.08, s * 0.0, z0, z0 + 0.12))
    # ring als trekker aan de binnenkant
    a.add("MI_IJzer", bm_box(-T - 0.03, -T, s * (width - 0.35), s * (width - 0.3), 1.05, 1.2))
    # botsing: de hele vleugel (convex volstaat: de top is maar licht gebogen)
    a.ucx(bm_hull([(x, s * y, z) for x in (0.0, -T) for y in (0.0, width - GAP) for z in (0.0, top(width - y) - 0.01)]))
    a.done()


def valhek(name, width, height, seed):
    rng = random.Random(seed)
    a = Asset(name)
    n = 9 if width < 3.9 else 10
    for k in range(n):
        y = -width / 2 + 0.12 + k * (width - 0.24) / (n - 1)
        w = 0.06 + rng.uniform(-0.005, 0.005)
        a.add("MI_Eiken", bm_box(-0.07, 0.07, y - w, y + w, 0.22, height))
        a.add("MI_IJzer", bm_hull([(dx, y + dy, 0.22) for dx in (-0.06, 0.06) for dy in (-0.055, 0.055)] + [(0.0, y, 0.0)]))
    zs = [0.55 + i * 0.62 for i in range(int((height - 0.8) / 0.62) + 1)]
    for z in zs:
        a.add("MI_Eiken", bm_box(-0.09, 0.09, -width / 2, width / 2, z, z + 0.13))
        for k in range(n):                         # ijzeren beslag op de kruisingen (veldzijde)
            y = -width / 2 + 0.12 + k * (width - 0.24) / (n - 1)
            a.add("MI_IJzer", bm_box(0.09, 0.1, y - 0.07, y + 0.07, z - 0.02, z + 0.15))
    a.ucx(bm_box(-0.1, 0.1, -width / 2, width / 2, 0.0, height))
    a.done()


def build():
    reset_scene()
    for name, rgb in (("MI_Eiken", (0.3, 0.22, 0.15)), ("MI_IJzer", (0.12, 0.12, 0.12))):
        hc.MATS[name] = material(name, rgb)
    half = PW / 2
    # Blender +Y = Unreal -Y (de FBX-import spiegelt Y): L moet in Unreal langs +Y lopen, dus hier langs -Y
    door("SM_Poort_Deur_Spits_L", half, lambda t: spits_top(t), -1, 11)
    door("SM_Poort_Deur_Spits_R", half, lambda t: spits_top(t), 1, 12)
    # Waterpoort (2026-11-15): smalle doorgang 2,0 m, spitsboog vanaf 3,0 m (zelfde getallen als GATES in hattem_gates_1535.py)
    door("SM_Poort_Deur_SpitsSmal_L", SW / 2, lambda t: spits_top(t, SW, SSPRING), -1, 13)
    door("SM_Poort_Deur_SpitsSmal_R", SW / 2, lambda t: spits_top(t, SW, SSPRING), 1, 14)
    door("SM_Poort_Deur_Recht_L", RW / 2, lambda t: RH, -1, 21)
    door("SM_Poort_Deur_Recht_R", RW / 2, lambda t: RH, 1, 22)
    valhek("SM_Poort_Valhek_Spits", PW + 0.5, 6.8, 31)
    valhek("SM_Poort_Valhek_Recht", RW + 0.4, 5.2, 32)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    print(f"[EW] poortdelen -> {OUT} ({len(bpy.data.collections)} assets)")


if __name__ == "__main__":
    build()
