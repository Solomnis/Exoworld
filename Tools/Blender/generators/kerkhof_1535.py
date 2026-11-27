"""Kerkhof rond de Sint-Andreaskerk, Hattem 1535 (roadmap fase 2, huizen v3 stap 7d, 2026-11-20).

Achtergrond (docs/research/KERKHOF_1535.md): begraven rond de kerk, het hoofd naar het westen; buiten meestal een
houten teken (kruis of grafplank), af en toe een stenen kruis of zerk voor wie het kon betalen; verse graven als een
aarden heuvel, oude graven zijn gras. Afscheiding in 1535: een vlechthek (stenen kerkhofmuren pas ~1600 ⚠️) met
hekpoorten.

Assets (Art/Blender/Era1500/Props/Kerkhof_1535.blend -> Export-BlenderAssets.ps1 -> import_assets.py --filter SM_Kerkhof_):
  SM_Kerkhof_Kruis_A   eiken kruis (1,1 m), arm langs Y (het kruis kijkt langs X = over het graf)
  SM_Kerkhof_Kruis_B   kruis met een klein zadeldakje van twee plankjes
  SM_Kerkhof_Kruis_C   oud, grijs verweerd, scheef
  SM_Kerkhof_Plank     grafplank met ronde kop
  SM_Kerkhof_Steenkruis  zandstenen kruis op een voet
  SM_Kerkhof_Zerk      liggende zandstenen zerk (2,0 x 0,9 m)
  SM_Kerkhof_Heuvel_A/B  vers graf: aarden heuvel (2,0 x 0,85 m), MI_Graf
  SM_Kerkhof_Hek       vlechthek, stuk van 2,0 m langs X (staken + gevlochten tenen), 0,95 m hoog
  SM_Kerkhof_Poort     hekpoort: twee eiken stijlen met een dakje, een plankendeur half open; opening 2,0 m langs X
Plaatsing: Tools/Unreal/setup_hattem_kerkhof.py (vorm uit blockout.json "kerkhof").

Gebruik: blender -b --factory-startup -P Tools/Blender/generators/kerkhof_1535.py
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import market_1535 as mk  # noqa: E402
import organic_1535 as og  # noqa: E402
from scale_refs import reset_scene  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Props/Kerkhof_1535.blend"
TAU = 2 * math.pi
Asset, balk, stok, blob, xf, bm_box, revolve, rod = mk.Asset, mk.balk, mk.stok, mk.blob, mk.xf, mk.bm_box, mk.revolve, mk.rod
MAT_DEFS = {
    "MI_Eiken": mk.MAT_DEFS["MI_Eiken"], "MI_HoutGrijs": mk.MAT_DEFS["MI_HoutGrijs"],
    "MI_EikenbalkGrijs": mk.MAT_DEFS["MI_EikenbalkGrijs"], "MI_Eikenbalk": mk.MAT_DEFS["MI_Eikenbalk"],
    "MI_Vlechtwerk": mk.MAT_DEFS["MI_Vlechtwerk"], "MI_Zandsteen": mk.MAT_DEFS["MI_Zandsteen"],
    "MI_IJzer": mk.MAT_DEFS["MI_IJzer"],
    "MI_Graf": ((0.30, 0.24, 0.17), (0.40, 0.32, 0.23), (0.85, 0.95), 0.0, 14.0, 0.35),
}


def kruis(name, h, arm, z_arm, mat, lean=0.0, roof=False, seed=1):
    a = Asset(name)
    a.rng = random.Random(seed)
    w = 0.09
    top = (math.sin(lean) * h, 0.0, math.cos(lean) * h)
    balk(a, (0.0, 0.0, -0.25), top, w, w * 0.8, mat, wob=0.8, up=(1, 0, 0))                    # staander (25 cm in de grond)
    cz = z_arm * math.cos(lean)
    cx = z_arm * math.sin(lean)
    balk(a, (cx, -arm / 2, cz), (cx, arm / 2, cz + a.rng.uniform(-0.02, 0.02)), w * 0.85, w * 0.7, mat, wob=0.8,
         up=(0, 0, 1))
    a.add("MI_IJzer", og.nail(a.rng, (cx + w * 0.42, 0.0, cz)), "zacht", uv="keep")             # spijker in de kruising
    if roof:                                                                                    # zadeldakje
        for s in (-1, 1):
            balk(a, (top[0] - 0.02, 0.0, top[2] + 0.02), (top[0] - 0.02, s * 0.16, top[2] - 0.08), 0.22, 0.02, mat,
                 wob=0.3, up=(0, s * 0.6, 1))
    a.ucx_box(-0.06, 0.06 + max(0.0, top[0]), -arm / 2, arm / 2, 0.0, h)
    a.done()


def grafplank():
    a = Asset("SM_Kerkhof_Plank")
    a.rng = random.Random(5)
    w, t, h = 0.32, 0.04, 0.85
    prof = [(w / 2 * math.cos(math.pi * k / 10), h - 0.16 + 0.16 * math.sin(math.pi * k / 10)) for k in range(11)]
    pts = [(dx, y, z) for dx in (-t / 2, t / 2) for y, z in [(w / 2, -0.2), (-w / 2, -0.2)] + prof]
    a.add("MI_EikenbalkGrijs", mk.bm_hull(pts), uv="box")
    a.ucx_box(-0.03, 0.03, -w / 2, w / 2, 0.0, h)
    a.done()


def steenkruis():
    a = Asset("SM_Kerkhof_Steenkruis")
    a.add("MI_Zandsteen", bm_box(-0.22, 0.22, -0.3, 0.3, -0.05, 0.18))                       # voet
    a.add("MI_Zandsteen", bm_box(-0.08, 0.08, -0.09, 0.09, 0.18, 1.05))                      # schacht
    a.add("MI_Zandsteen", bm_box(-0.08, 0.08, -0.33, 0.33, 0.7, 0.86))                       # arm
    a.add("MI_Zandsteen", bm_box(-0.1, 0.1, -0.11, 0.11, 0.18, 0.24))                        # kraag
    a.ucx_box(-0.22, 0.22, -0.33, 0.33, 0.0, 1.05)
    a.done()


def zerk():
    a = Asset("SM_Kerkhof_Zerk")
    a.add("MI_Zandsteen", bm_box(-1.0, 1.0, -0.45, 0.45, -0.04, 0.1))
    # ingehakt kruis (licht verdiept: dun donker vlak) en een randlijst
    a.add("MI_Zandsteen", bm_box(-0.6, 0.55, -0.025, 0.025, 0.1, 0.106))
    a.add("MI_Zandsteen", bm_box(-0.35, -0.3, -0.25, 0.25, 0.1, 0.106))
    a.ucx_box(-1.0, 1.0, -0.45, 0.45, 0.0, 0.1)
    a.done()


def heuvel(name, seed):
    a = Asset(name)
    # v2 (2026-11-20): lager en gladder, kleine kluiten (v1 las als keien)
    m = blob((0, 0, 0), 1.0, 0.44, 0.12, seg=24, rings=10, amp=0.06, seed=seed, flat=0.0)
    a.add("MI_Graf", m, "zacht")
    rng = random.Random(seed)
    for _ in range(6):                                                                          # kluiten
        c = (rng.uniform(-0.75, 0.75), rng.uniform(-0.25, 0.25), 0.0)
        z = 0.12 * max(0.0, 1 - (c[0] / 1.0) ** 2 - (c[1] / 0.42) ** 2) ** 0.5 - 0.01
        a.add("MI_Graf", blob((c[0], c[1], z), 0.035, 0.03, 0.022, seg=6, rings=4, amp=0.4, seed=rng.random() * 9), "zacht")
    a.done()


def hek():
    """Vlechthek, 2,0 m langs X: 6 staken, 15 rijen dichte tenen om en om voor/achter de staken."""
    a = Asset("SM_Kerkhof_Hek")
    a.rng = random.Random(9)
    L, H = 2.0, 0.95
    xs = [-L / 2 + L * k / 5 for k in range(6)]
    for x in xs:
        stok(a, (x, 0.0, -0.15), (x + a.rng.uniform(-0.02, 0.02), a.rng.uniform(-0.02, 0.02), H + a.rng.uniform(0.0, 0.08)),
             0.028, 7, "MI_HoutGrijs")
    for r in range(15):
        z = 0.1 + r * (H - 0.16) / 14
        pts = []
        for k in range(41):
            x = -L / 2 - 0.04 + (L + 0.08) * k / 40
            ph = (x + L / 2) / (L / 5) * math.pi + r * math.pi
            pts.append(Vector((x, 0.035 * math.cos(ph), z + 0.01 * math.sin(k * 0.7 + r))))
        a.add("MI_Vlechtwerk", og.rope(pts, 0.026, strands=3, twist=40.0, sides=6), "zacht", uv="keep")
    a.ucx_box(-L / 2, L / 2, -0.06, 0.06, 0.0, H)
    a.done()


def poort():
    """Hekpoort: opening 2,0 m langs X; stijlen op x = +-1,08, dakje erboven, deur (planken) half open naar binnen (+Y)."""
    a = Asset("SM_Kerkhof_Poort")
    a.rng = random.Random(11)
    for s in (-1, 1):
        balk(a, (s * 1.08, 0.0, -0.4), (s * 1.08, 0.0, 2.05), 0.16, 0.16, "MI_Eikenbalk", wob=0.5, up=(1, 0, 0))
    balk(a, (-1.35, 0.0, 2.1), (1.35, 0.0, 2.1), 0.14, 0.12, "MI_Eikenbalk", wob=0.5, up=(0, 0, 1))         # bovenregel
    for s in (-1, 1):                                                                                     # dakje
        balk(a, (-1.45, s * 0.21, 2.2), (1.45, s * 0.21, 2.2), 0.46, 0.025, "MI_HoutGrijs", wob=0.3, up=(0, s * 0.5, 1))
    for s in (-1, 1):                                                                                     # schoren
        balk(a, (s * 1.08, 0.0, 1.75), (s * 0.75, 0.0, 2.06), 0.08, 0.08, "MI_Eikenbalk", wob=0.5, up=(0, 1, 0))
    # deur: 5 planken met twee regels, scharnier aan de stijl x = -1,0. 2026-11-27 (feedback "het hek sluit niet mooi aan
    # met het frame van het poortje"): 55 graden open zweefde schuin tussen de palen -> 90 graden, plat langs de
    # binnenkant, scharnier strak tegen de paal (x = -0,99, net binnen de paal: y = +0,09)
    ang = math.radians(90)
    hinge = Vector((-0.99, 0.09, 0.0))
    d = Vector((math.cos(ang), math.sin(ang), 0.0))
    n = Vector((-math.sin(ang), math.cos(ang), 0.0))
    for k in range(5):
        u0 = 0.05 + k * 0.39
        p0 = hinge + d * (u0 + 0.18)
        balk(a, (p0.x, p0.y, 0.08), (p0.x, p0.y, 1.1 + a.rng.uniform(-0.03, 0.03)), 0.37, 0.03, "MI_HoutGrijs",
             wob=0.4, up=(n.x, n.y, 0.0))
    for z in (0.3, 0.9):
        p0 = hinge + d * 0.05 + n * 0.03
        p1 = hinge + d * 1.95 + n * 0.03
        balk(a, (p0.x, p0.y, z), (p1.x, p1.y, z), 0.1, 0.03, "MI_HoutGrijs", wob=0.4, up=(0, 0, 1))
    for s in (-1, 1):
        a.ucx_box(s * 1.08 - 0.09, s * 1.08 + 0.09, -0.09, 0.09, 0.0, 2.1)
    a.done()


def build():
    reset_scene()
    for nm, dd in MAT_DEFS.items():
        mk.MATS[nm] = mk.pbr(nm, *dd)
    kruis("SM_Kerkhof_Kruis_A", 1.1, 0.5, 0.8, "MI_Eiken", seed=1)
    kruis("SM_Kerkhof_Kruis_B", 1.2, 0.48, 0.85, "MI_Eiken", roof=True, seed=2)
    kruis("SM_Kerkhof_Kruis_C", 0.95, 0.42, 0.7, "MI_HoutGrijs", lean=math.radians(11), seed=3)
    grafplank()
    steenkruis()
    zerk()
    heuvel("SM_Kerkhof_Heuvel_A", 1.7)
    heuvel("SM_Kerkhof_Heuvel_B", 5.3)
    hek()
    poort()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    print(f"[EW] kerkhof -> {OUT} ({len([c for c in bpy.data.collections if c.name.startswith('SM_')])} assets)")


if __name__ == "__main__":
    build()
