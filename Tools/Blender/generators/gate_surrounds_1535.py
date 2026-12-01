"""Genereert Art/Blender/Era1500/Architecture/Poortomgeving_1535.blend: wat er rond de stadspoorten van Hattem staat
(roadmap "Poorten v4", punt 4; docs/research/POORTEN_1535_VERGELIJKING.md §1.11 en A5).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/gate_surrounds_1535.py

Bronnen (stadsrekeningen 1460-1487 ✅ [P1]): een **waeckhuys** bij de Hoenwaardsche poort "getimmerd" (dus van hout) en
een "waeckhuis buten die Darppoirte"; een **hamei** ⚠️ (afsluitboom) bij de Dorppoort en een *ronneboem* bij de
Nieuwstadpoort; vier poortwachters. Vorm en maten zijn een keuze ❓.

Assets (lokaal: X = langs de weg, van de stad af; Y = dwars; draaipunt op maaiveld):
  SM_Poort_Waakhuis     houten wachthuisje 3,6 x 3,2 m, voorgevel (deur, bank, lantaarn) op y = 0, huis naar +Y
  SM_Poort_Slagboom     vaste palen van de draaiboom: draaipaal op (0, 0), rustpaal met gaffel op (0, 5,2)
  SM_Poort_Slagboom_Boom  draaiende boom (los, AEWTurnBar; setup_hattem_turnbars.py): open langs +X, as op (0, 0)
  SM_Poort_Schampsteen  zandstenen schampsteen (beschermt hoeken en leuningen tegen wielen)
De lantaarn van het waakhuis hangt op (0,2, -0,5, 1,95): daar zet setup_hattem_lights.py het licht.
Plaatsing: Tools/Terrain/build_hattem_bridges.py (OUTWORKS -> bridges.json) en setup_hattem_walls.py.
"""
import math
import random
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import church_kit_v1 as hc  # noqa: E402
from church_kit_v1 import bm_box, bm_hull, bm_prism, saddle_roof, gable_wall  # noqa: E402
from props_1535 import Asset  # noqa: E402
from scale_refs import reset_scene, material  # noqa: E402
from hattem_gates_1535 import weather_and_finish  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Poortomgeving_1535.blend"
LANTERN_AT = (0.2, -0.5, 1.95)


def waakhuis():
    rng = random.Random(1467)
    a = Asset("SM_Poort_Waakhuis")
    x0, x1, y0, y1, eave, ridge = -1.8, 1.8, 0.0, 3.2, 2.5, 4.6     # goot op 2,5 m: de overstek komt boven de deur
    # bakstenen voet (houten huizen stonden op een gemetselde neut), daarop een eiken stijl- en regelwerk met planken
    a.add("MI_Baksteen_Klein", bm_box(x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, -0.6, 0.35))
    a.add("MI_HoutGrijs", bm_box(x0 + 0.04, x1 - 0.04, y0 + 0.04, y1 - 0.04, 0.35, eave))
    for x in (x0, -0.95, 0.35, x1):                         # stijlen in de voor- en achtergevel
        for y in (y0, y1):
            a.add("MI_Eiken", bm_box(max(x - 0.09, x0 - 0.02), min(x + 0.09, x1 + 0.02), y - 0.04, y + 0.04, 0.35, eave))
    for y in (1.6,):                                        # middenstijl in de zijgevels
        for x in (x0, x1):
            a.add("MI_Eiken", bm_box(x - 0.04, x + 0.04, y - 0.09, y + 0.09, 0.35, eave))
    for z in (0.35, eave - 0.14):                           # onder- en bovenregel rondom
        a.add("MI_Eiken", bm_box(x0 - 0.04, x1 + 0.04, y0 - 0.05, y0 + 0.05, z, z + 0.14))
        a.add("MI_Eiken", bm_box(x0 - 0.04, x1 + 0.04, y1 - 0.05, y1 + 0.05, z, z + 0.14))
        for x in (x0, x1):
            a.add("MI_Eiken", bm_box(x - 0.05, x + 0.05, y0, y1, z, z + 0.14))
    # 2026-11-27 (feedback 2 "hout loopt door het raam"): de rechter schoor liep van x 1,4 naar 0,95 dwars door het
    # venster (x 0,65..1,3, z 1,15..1,7); alleen de linker (naast de deur)
    for x in (-1.4,):                                       # schoor (windverband) in de voorgevel
        s = 1 if x < 0 else -1
        a.add("MI_Eiken", bm_hull([(x + dx, y0 - 0.05 + dy, z) for dy in (0, 0.07) for dx, z in
                                   ((-0.05 * s, 0.5), (0.05 * s, 0.5), (0.45 * s - 0.05, 1.6), (0.45 * s + 0.05, 1.6))]))
    # topgevels en rieten dak (nok langs X)
    for xg in (x0, x1 - 0.06):
        gable_wall(g=a.g, u0=xg, u1=xg + 0.06, v0=y0, v1=y1, eave=eave, ridge=ridge - 0.1, mat="MI_HoutGrijs")
    saddle_roof(a.g, x0 - 0.3, x1 + 0.3, y0, y1, eave, ridge, over=0.25, gable_over=0.0, mat="MI_Riet")
    # deur, venster met luik, bank, lantaarn aan een ijzeren arm
    a.add("MI_Eiken", bm_box(-0.85, -0.05, y0 - 0.07, y0 + 0.02, 0.36, 2.0))
    a.add("MI_IJzer", bm_box(-0.2, -0.14, y0 - 0.1, y0 - 0.07, 1.05, 1.2))
    for z in (0.7, 1.6):
        a.add("MI_IJzer", bm_box(-0.85, -0.35, y0 - 0.085, y0 - 0.07, z, z + 0.05))
    a.add("MI_GlasInLood", bm_box(0.65, 1.3, y0 - 0.02, y0 + 0.03, 1.15, 1.7))
    a.add("MI_Eiken", bm_box(0.6, 1.35, y0 - 0.12, y0 - 0.02, 1.08, 1.15))
    a.add("MI_Eiken", bm_box(1.33, 1.38, y0 - 0.7, y0 - 0.04, 1.15, 1.72))       # luik open, haaks op de gevel
    a.add("MI_Eiken", bm_box(0.45, 1.65, y0 - 0.45, y0 - 0.12, 0.43, 0.5))       # bank
    for xb in (0.55, 1.55):
        a.add("MI_Eiken", bm_box(xb - 0.05, xb + 0.05, y0 - 0.42, y0 - 0.15, -0.1, 0.43))
    lx, ly, lz = LANTERN_AT
    a.add("MI_IJzer", bm_box(lx - 0.02, lx + 0.02, ly, y0, lz + 0.42, lz + 0.46))
    a.add("MI_IJzer", bm_hull([(lx + d, y0 - 0.02, z) for d in (-0.015, 0.015) for z in (lz + 0.1, lz + 0.44)] +
                              [(lx + d, ly + 0.25, lz + 0.44) for d in (-0.015, 0.015)]))
    a.add("MI_IJzer", bm_box(lx - 0.005, lx + 0.005, ly - 0.005, ly + 0.005, lz + 0.18, lz + 0.42))
    a.add("MI_IJzer", bm_hull([(lx + dx, ly + dy, lz + 0.18) for dx in (-0.1, 0.1) for dy in (-0.1, 0.1)] + [(lx, ly, lz + 0.26)]))
    for dx in (-0.09, 0.09):
        for dy in (-0.09, 0.09):
            a.add("MI_IJzer", bm_box(lx + dx - 0.01, lx + dx + 0.01, ly + dy - 0.01, ly + dy + 0.01, lz - 0.12, lz + 0.18))
    a.add("MI_Linnen", bm_box(lx - 0.085, lx + 0.085, ly - 0.085, ly + 0.085, lz - 0.1, lz + 0.16))   # hoornen ruitjes
    a.add("MI_IJzer", bm_box(lx - 0.1, lx + 0.1, ly - 0.1, ly + 0.1, lz - 0.14, lz - 0.1))
    # houtschuurtje tegen de zijgevel (2026-11-27, feedback 2026-11-26 (3) "de houtopslag aan de zijkant dient nergens voor
    # omdat daar geen deur staat"): lage aanbouw x1..x1+1,0, y 0,3..2,9 met een lessenaardakje (riet) en een plankendeurtje
    # aan de wegkant (-Y); binnen ligt het brandhout opgestapeld, een paar blokken liggen nog buiten.
    sx0, sx1, sy0, sy1, sh0, sh1 = x1, x1 + 1.0, 0.3, 2.9, 1.95, 1.45          # dak hoog tegen het huis, laag buiten
    a.add("MI_Baksteen_Klein", bm_box(sx0, sx1 + 0.05, sy0 - 0.05, sy1 + 0.05, -0.6, 0.15))   # voet
    dx0, dx1, dz1 = sx0 + 0.15, sx1 - 0.15, 1.4                                 # deuropening in de kopse wand aan de wegkant

    def roof_z(x):
        return sh0 + (sh1 - sh0) * (x - sx0) / (sx1 - sx0)
    a.add("MI_HoutGrijs", bm_hull([(x, y, z) for y in (sy1 - 0.06, sy1) for x, z in
                                    ((sx0, 0.15), (sx1, 0.15), (sx1, sh1), (sx0, sh0))]))      # achterste kopse wand
    for xa, xb in ((sx0, dx0), (dx1, sx1)):                                     # voorste: links/rechts van de opening
        a.add("MI_HoutGrijs", bm_hull([(x, y, z) for y in (sy0, sy0 + 0.06) for x in (xa, xb) for z in (0.15, roof_z(x))]))
    a.add("MI_HoutGrijs", bm_hull([(x, y, z) for y in (sy0, sy0 + 0.06) for x in (dx0, dx1) for z in (dz1, roof_z(x))]))
    a.add("MI_Eiken", bm_box(dx0 - 0.04, dx1 + 0.04, sy0 - 0.03, sy0 + 0.08, dz1, dz1 + 0.06))     # latei
    a.add("MI_HoutGrijs", bm_box(sx1 - 0.06, sx1, sy0, sy1, 0.15, sh1))          # buitenwand
    for yy in (sy0 + 0.03, sy1 - 0.03):                                          # hoekstijlen
        a.add("MI_Eiken", bm_box(sx1 - 0.09, sx1 + 0.01, yy - 0.05, yy + 0.05, 0.15, sh1))
    a.add("MI_Riet", bm_hull([(x, y, z) for y in (sy0 - 0.15, sy1 + 0.15) for x, z in
                              ((sx0, sh0 + 0.05), (sx1 + 0.25, sh1 - 0.08), (sx1 + 0.25, sh1 + 0.08), (sx0, sh0 + 0.25))]))
    # deurtje (2026-11-28): los blad SM_Poort_Schuurdeurtje (schuurdeurtje()), als AEWDoor geplaatst door
    # setup_hattem_gates.py (opening x dx0..dx1, z 0,2..1,4 op y = sy0; scharnier aan de huiskant x = dx0)
    # brandhout: binnen gestapeld (de losse blokken buiten zakten weg in de dijkhelling: weg, 2026-11-27)
    for k in range(6):
        r = 0.07 + rng.uniform(-0.015, 0.02)
        y = sy0 + 0.25 + (k % 2) * 1.0
        cx = sx0 + 0.25 + (k // 2) * 0.22
        a.add("MI_Eiken", bm_hull([(cx + r * math.cos(q), yy, 0.22 + r + r * math.sin(q))
                                   for q in [i * math.pi / 4 for i in range(8)] for yy in (y, y + 0.9)]))
    a.ucx(bm_box(sx0, sx1 + 0.05, sy0 - 0.05, sy1 + 0.05, -0.6, sh1))
    a.ucx(bm_box(x0 - 0.05, x1 + 0.05, y0, y1 + 0.05, -0.6, eave))
    # Dakbotsing alleen boven de muren, niet onder de overstek (2026-12-01): op de dijkhelling bij de Dorppoort is daar
    # maar ~1,66 m vrij. De navmesh rekent met 1,44 m, een NPC is 1,80 m: de boer van Zandkamp liep met zijn hoofd vast.
    a.ucx(bm_hull([(x, y, z) for x in (x0 - 0.05, x1 + 0.05) for y, z in ((y0, eave), (y1 + 0.05, eave),
                                                                       ((y0 + y1) / 2, ridge))]))
    a.done()
    return a


def schuurdeurtje():
    """Los deurblad van het houtschuurtje bij het waakhuis (2026-11-28): breedte langs Y (midden y = 0), dikte langs X
    (buitenkant -X: daar de klampen en de klink), onderkant z = 0 - de conventie van de AEWDoor-bladen."""
    a = Asset("SM_Poort_Schuurdeurtje")
    w, h = 0.68, 1.18
    a.add("MI_Eiken", bm_box(-0.025, 0.0, -w / 2, w / 2, 0.0, h))
    for z in (0.15, 1.0):
        a.add("MI_Eiken", bm_box(-0.055, -0.025, -w / 2 + 0.03, w / 2 - 0.03, z, z + 0.08))
    a.add("MI_IJzer", bm_box(-0.075, -0.055, w / 2 - 0.13, w / 2 - 0.06, 0.6, 0.66))
    for z in (0.2, 0.95):                                                      # hengsels aan de scharnierkant (-Y)
        a.add("MI_IJzer", bm_box(-0.07, -0.055, -w / 2, -w / 2 + 0.3, z, z + 0.035))
    a.ucx(bm_box(-0.06, 0.0, -w / 2, w / 2, 0.0, h))
    a.done()
    return a


def slagboom():
    """Draaiboom (hamei ⚠️): een liggende boom op een staande pen bovenop de draaipaal. Open ligt hij langs de berm
    (+X, van de stad af), dicht zwaait hij over de weg (+Y) in de gaffel van de rustpaal op (0, 5,2). Het korte eind
    (-X) draagt een tegengewicht. (Tot 2026-11-15 stond de boom schuin omhoog op een liggende as, als een ophaalboom,
    terwijl de rustpaal over de weg stond: dat paste niet bij elkaar.)"""
    a = Asset("SM_Poort_Slagboom")
    zb = 1.15                                                                    # hartlijn van de boom (gaffelhoogte)
    a.add("MI_Eiken", bm_box(-0.15, 0.15, -0.15, 0.15, -0.5, zb - 0.09))         # draaipaal
    a.add("MI_IJzer", bm_box(-0.16, 0.16, -0.16, 0.16, zb - 0.15, zb - 0.09))    # band
    a.add("MI_IJzer", bm_prism([(0.035 * math.cos(k * math.pi / 4), 0.035 * math.sin(k * math.pi / 4)) for k in range(8)],
                               zb - 0.12, zb + 0.16))                            # staande pen
    a.add("MI_Eiken", bm_box(-0.12, 0.12, 5.08, 5.32, -0.5, zb - 0.1))           # rustpaal met een gaffel
    for dy in (-0.1, 0.1):
        a.add("MI_Eiken", bm_box(-0.04, 0.04, 5.2 + dy - 0.03, 5.2 + dy + 0.03, zb - 0.1, zb + 0.15))
    a.ucx(bm_box(-0.15, 0.15, -0.15, 0.15, -0.5, zb + 0.1))
    a.ucx(bm_box(-0.12, 0.12, 5.08, 5.32, -0.5, zb + 0.15))
    a.done()
    return a


def slagboom_boom():
    """Het draaiende deel (2026-12-01): los van de palen, zodat AEWTurnBar het over de weg kan zwaaien."""
    a = Asset("SM_Poort_Slagboom_Boom")
    zb = 1.15
    a.add("MI_Eiken", bm_hull([(x, y, zb + dz) for x, h in ((-1.0, 0.09), (5.4, 0.06)) for y in (-h, h)
                               for dz in (-h, h)]))                             # boom, naar de punt dunner
    a.add("MI_IJzer", bm_box(-0.13, 0.13, -0.11, 0.11, zb - 0.1, zb + 0.1))      # beslag om de pen
    a.add("MI_Tufsteen", bm_box(-1.0, -0.6, -0.17, 0.17, zb - 0.32, zb + 0.08))  # tegengewicht onder het korte eind
    a.ucx(bm_hull([(x, y, zb + dz) for x, h in ((-1.0, 0.09), (5.4, 0.06)) for y in (-h, h) for dz in (-h, h)]))
    a.ucx(bm_box(-1.0, -0.6, -0.17, 0.17, zb - 0.32, zb + 0.08))
    a.done()
    return a


def schampsteen():
    rng = random.Random(77)
    a = Asset("SM_Poort_Schampsteen")
    pts = []
    for z, r in ((-0.3, 0.2), (0.0, 0.2), (0.45, 0.16), (0.62, 0.12), (0.7, 0.05)):
        for k in range(10):
            q = 2 * math.pi * k / 10
            rr = r * (1 + rng.uniform(-0.04, 0.04))
            pts.append((rr * math.cos(q) + 0.03 * z, rr * math.sin(q), z))
    a.add("MI_Zandsteen", bm_hull(pts))
    a.ucx(bm_hull(pts))
    a.done()
    return a


def build():
    reset_scene()
    for nm, rgb in (("MI_Baksteen_Klein", (0.5, 0.24, 0.17)), ("MI_HoutGrijs", (0.35, 0.33, 0.3)), ("MI_Eiken", (0.3, 0.22, 0.15)),
                    ("MI_Riet", (0.45, 0.38, 0.22)), ("MI_IJzer", (0.1, 0.1, 0.11)), ("MI_GlasInLood", (0.05, 0.07, 0.06)),
                    ("MI_Linnen", (0.7, 0.62, 0.45)), ("MI_Tufsteen", (0.55, 0.52, 0.45)), ("MI_Zandsteen", (0.7, 0.62, 0.45)),
                    ("MI_EikenProp", (0.3, 0.22, 0.15)), ("MI_EikenbalkProp", (0.36, 0.30, 0.23))):   # props_1535.Asset zet Eiken om naar *Prop
        hc.MATS[nm] = material(nm, rgb)
    for a, p in ((waakhuis(), dict(hx=-1.0, hy=1.8, top=2.2)), (slagboom(), dict(hx=-1.0, hy=1.0, top=1.2)),
                 (slagboom_boom(), dict(hx=-1.0, hy=1.0, top=1.2)),
                 (schampsteen(), dict(hx=-1.0, hy=0.3, top=0.7)), (schuurdeurtje(), dict(hx=0.1, hy=0.4, top=1.2))):
        weather_and_finish(a.coll, p, sum(map(ord, a.name)))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    print(f"[EW] poortomgeving -> {OUT}")


if __name__ == "__main__":
    build()
