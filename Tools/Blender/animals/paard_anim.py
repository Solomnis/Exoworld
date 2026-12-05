"""Animaties voor het paard (roadmap 2.8, 2026-12-03) op het spelskelet uit paard_spel.py. Herhalende lussen, met de
hand opgebouwd uit langzame golven (geen motion capture):

  AS_Paard_Staan   12 s: ademen, hals en hoofd bewegen licht, snuffelen (hals omlaag), hoofdschudden, oren draaien en
                   flikken, vijf staartzwiepen (v15)
  AS_Paard_Stappen 2,2 s (2 passen): viertakt, ter plekke, hoofd knikt mee
  AS_Paard_Grazen  12 s: hals omlaag (gevonden met een zoektocht: neus ~9 cm boven de grond), knabbelen, kauwen;
                   v15: tussendoor hoofd omhoog, rondkijken, schudden, weer omlaag; staartzwiepen, oren flikken

Botten draaien om wereldassen (X = knikken, Z = opzij), omgerekend naar het bot; zo hangt het niet af van de botrol.
Gebruik:  blender -b Art/Blender/Era1500/Animals/Paard_spel.blend -P Tools/Blender/animals/paard_anim.py
          blender -b Art/Blender/Era1500/Animals/Ezel_spel.blend -P Tools/Blender/animals/paard_anim.py -- --dier Ezel
Uit: Art/Export/Era1500/Animals/AS_Paard_<naam>.fbx
"""
import math
from pathlib import Path

import bpy
from mathutils import Matrix

import sys
ROOT = Path(__file__).resolve().parents[3]
DIER = sys.argv[sys.argv.index("--dier") + 1] if "--dier" in sys.argv else "Paard"     # Paard | Ezel (zelfde botten)
OUT = ROOT / "Art/Export/Era1500/Animals"
FPS = 30
GRAAS = {"DEF-spine.006": 35, "DEF-neck.001": 45, "DEF-neck.002": 8, "DEF-neck.003": 8, "DEF-neck.004": 8, "DEF-head": -60}


def golf(t, periode, fase=0.0):
    return math.sin(2 * math.pi * (t / periode + fase))


def zet(pb, naam, x=0.0, z=0.0, y=0.0):
    """Draai om wereld-X (knik, graden), wereld-Z (opzij) en wereld-Y (rollen om de lengteas, v15: hoofdschudden)."""
    b = pb[naam]
    b.rotation_mode = "QUATERNION"
    M = b.bone.matrix_local.to_3x3()
    R = Matrix.Rotation(math.radians(z), 3, "Z") @ Matrix.Rotation(math.radians(y), 3, "Y") @         Matrix.Rotation(math.radians(x), 3, "X")
    b.rotation_quaternion = (M.inverted() @ R @ M).to_quaternion()


def bult(t, t0, duur, periode):
    """0 -> 1 -> 0 (sinus) tussen t0 en t0 + duur, ook over het einde van de lus heen (periode = lusduur)."""
    u = ((t - t0) % periode) / duur
    return math.sin(math.pi * u) if u < 1.0 else 0.0


def overgang(t, t0, t1, op, af, periode):
    """Vloeiend 0 -> 1 in [t0, t0+op], 1 tot t1, vloeiend terug in [t1, t1+af] (smoothstep)."""
    u = (t - t0) % periode
    L = (t1 - t0) % periode
    if u < op:
        x = u / op
    elif u < L:
        x = 1.0
    elif u < L + af:
        x = 1.0 - (u - L) / af
    else:
        return 0.0
    return x * x * (3.0 - 2.0 * x)


# v15 (oordeel v14 P5 = 0): zichtbaar leven. Staart: vliegenzwiepen (snel opzij en terug, wortel eerst, punt later,
# wortel iets omhoog), op onregelmatige momenten en wisselende kanten; hoofd: schudden (rollen + opzij, 3,5 Hz,
# uitdempend); oren: snelle flikken; grazen: hoofd tussendoor omhoog, rondkijken en weer omlaag. Het groom-haar
# (simulatie aan, setup_paard_groom.py) volgt de wortel en zwiept na.
# v16 (oordeel v15: "staart zwiept door de achterbenen"): wortel tilt sterk naar achteren (-35 graden om X) en zwiept opzij,
# de onderste botten buigen iets terug (S-vorm), zodat de staart achter de benen blijft. Gemeten met een zoektocht over
# deze drie getallen (afstand staartbotten 2-4 tot dij/onderbeen/sprong, hele lus): ezel >= 15 cm, paard >= 20 cm
# (rust 16,7 / 22 cm; v15 was 1,6 / 3,6 cm = er doorheen). Eerst -35 graden: de staart stak in de clip als een vlag
# horizontaal uit -> -25 met iets minder zwaai (ezel 15,3 / paard 20,7 cm).
ZWIEP_AMP = (21.0, -3.4, -2.9, -2.5)       # graden opzij per staartbot bij sterkte 1
ZWIEP_TIL = -25.0                          # wortel tilt mee (graden om X; negatief = naar achteren/omhoog)
# v17 (oordeel v16: "middelste staart stijf als vlag"): de onderste botten buigen tijdens de zwiep terug omlaag (iets later
# dan de wortel), zodat de staart onder de opgetilde wortel hangt i.p.v. als een stok uit te steken. Afstand tot de benen
# blijft ezel 13 cm, paard 18 cm (tail_clear-meting; zonder: 15 / 21 cm).
ZWIEP_HANG = (0.0, -7.0, -6.0, -5.0)       # onderste botten buigen terug omlaag (graden om X, per bot)


def staart(p, t, duur, zwiepen):
    """zwiepen = [(tijd s, kant +1/-1, sterkte)]; elke zwiep 0,9 s, de golf loopt in 0,12 s per bot naar de punt."""
    for k in range(4):
        z = 0.0
        x = 2.0 * golf(t, duur / 2.0, 0.1 * k)
        for t0, kant, sterk in zwiepen:
            s = bult(t, t0 + 0.12 * k, 0.9, duur)
            z += kant * sterk * ZWIEP_AMP[k] * s
            if k == 0:
                x -= ZWIEP_TIL * sterk * s                            # wortel tilt mee bij het zwiepen
            x += ZWIEP_HANG[k] * sterk * s
        # v15: om wereld-Y, niet Z: de staartbotten hangen bijna loodrecht, draaien om Z was alleen tordéren
        # (daarom bewoog de staart in v07-v14 bijna niet opzij)
        p[f"DEF-tail.{k + 1:03d}"] = (x, 0.0, z)


def oren(p, t, duur, flikken, basis=None):
    """Oren draaien langzaam en flikken af en toe snel naar achteren (0,35 s)."""
    for kant, fase in (("L", 0.0), ("R", 0.4)):
        teken = 1.0 if kant == "L" else -1.0
        k = max(0.0, golf(t, duur / 2.0, fase)) ** 6
        z, x = teken * 25.0 * k, 0.0
        for t0, welk in flikken:
            if welk in (kant, "LR"):
                s = bult(t, t0, 0.35, duur)
                z += teken * 35.0 * s
                x += 20.0 * s
        p[f"DEF-ear.{kant}"] = (x, z)


def schud(t, t0, duur):
    """Hoofdschudden: (rollen, opzij) in graden, 3,5 Hz, 1,3 s, uitdempend."""
    u = (t - t0) % duur
    if u > 1.3:
        return 0.0, 0.0
    env = math.sin(math.pi * min(1.0, u / 0.15) / 2.0) * (1.0 - u / 1.3) ** 1.5
    w = math.sin(2 * math.pi * 3.5 * u)
    return 22.0 * env * w, 9.0 * env * math.sin(2 * math.pi * 3.5 * u + 0.6)


STAAN_DUUR = 12.0


def staan(t):
    d = STAAN_DUUR
    p = {}
    p["DEF-spine.004"] = (0.6 * golf(t, 4.0), 0.0)                                   # ademen
    # snuffelen: hals ~4,5 s omlaag (8-12,5 s in de lus) -> manen hangen mee
    sn = overgang(t, 7.6, 10.4, 1.2, 1.4, d)
    p["DEF-neck.001"] = (2.0 * golf(t, d / 2.0) + 24.0 * sn, 3.0 * golf(t, d, 0.25))
    p["DEF-neck.003"] = (1.5 * golf(t, 4.0, 0.1), 2.0 * golf(t, d, 0.3))
    rol, opzij = schud(t, 4.2, d)
    p["DEF-neck.004"] = (0.0, 0.4 * opzij, 0.4 * rol)
    p["DEF-head"] = (3.0 * golf(t, d / 2.0, 0.5) + 1.5 * golf(t, 2.0) - 18.0 * sn, 4.0 * golf(t, d, 0.35) + opzij, rol)
    staart(p, t, d, ((0.8, 1.0, 1.0), (3.1, -1.0, 0.7), (6.4, 1.0, 1.2), (7.3, -1.0, 0.9), (10.6, -1.0, 0.8)))
    p["DEF-spine.001"] = (0.0, 1.2 * golf(t, d, 0.6))                                # gewicht verplaatsen
    oren(p, t, d, ((1.6, "L"), (4.4, "LR"), (5.9, "R"), (8.8, "L"), (11.2, "R")))
    return p


GRAAS_DUUR = 12.0


def grazen(t):
    """12 s: grazen, op 5,5-9 s hoofd omhoog (rondkijken, oren flikken, schudden), daarna weer omlaag."""
    d = GRAAS_DUUR
    op = overgang(t, 5.0, 8.6, 1.3, 1.6, d)                  # 1 = hoofd omhoog
    g = 1.0 - op
    p = {n: (a * g, 0.0) for n, a in GRAAS.items()}
    p["DEF-neck.001"] = (GRAAS["DEF-neck.001"] * g + 2.0 * golf(t, 6.0), 5.0 * golf(t, 6.0, 0.2) + 10.0 * op * golf(t, d, 0.1))
    rol, opzij = schud(t, 7.0, d)
    p["DEF-neck.004"] = (GRAAS["DEF-neck.004"] * g, 0.4 * opzij, 0.4 * rol)
    p["DEF-head"] = (GRAAS["DEF-head"] * g + 4.0 * golf(t, 1.5) * g, 3.0 * golf(t, 3.0) + opzij, rol)
    p["DEF-jaw"] = (6.0 * max(0.0, golf(t, 0.6)), 0.0)                                # kauwen
    p["DEF-spine.004"] = (0.5 * golf(t, 3.0), 0.0)
    staart(p, t, d, ((1.2, -1.0, 1.1), (2.0, 1.0, 0.8), (4.6, 1.0, 1.0), (8.1, -1.0, 1.2), (10.4, 1.0, 0.9)))
    oren(p, t, d, ((0.7, "R"), (3.3, "L"), (6.2, "LR"), (7.9, "R"), (10.9, "L")))
    return p


# stap (2026-12-03): viertakt linksachter -> linksvoor -> rechtsachter -> rechtsvoor, elk been 60% op de grond.
# Wereld-X +: been zwaait naar achter (kop = -Y). Ter plekke (geen verplaatsing); het spel schuift de actor.
STAP_DUUR = 1.1
BENEN = {  # been: (fase, [(bot, soort)])
    "LA": (0.00, "L", "achter"), "LV": (0.25, "L", "voor"), "RA": (0.50, "R", "achter"), "RV": (0.75, "R", "voor")}


def been_hoeken(p, achter):
    """p = fase 0..1 in de cyclus; 0..0.6 op de grond (van voor naar achter), 0.6..1 zwaaien (naar voren, gebogen)."""
    if p < 0.6:
        zwaai = -16.0 + 32.0 * (p / 0.6)                       # van voren (-) naar achteren (+)
        buig = 0.0
    else:
        q = (p - 0.6) / 0.4
        zwaai = 16.0 - 32.0 * (0.5 - 0.5 * math.cos(math.pi * q))
        buig = math.sin(math.pi * q)
    if achter:
        return {"thigh": zwaai * 0.8, "lower_leg": -35.0 * buig, "hind_foot": 55.0 * buig, "r_toe": -25.0 * buig}
    return {"upper_arm": zwaai * 0.7, "forearm": 15.0 * buig, "forefoot": 70.0 * buig, "f_toe": 30.0 * buig}


def stappen(t):
    c = (t / STAP_DUUR) % 1.0
    p = {}
    for _, (fase, kant, soort) in BENEN.items():
        for deel, a in been_hoeken((c + fase) % 1.0, soort == "achter").items():
            p[f"DEF-{deel}.{kant}"] = (a, 0.0)
    p["DEF-neck.001"] = (3.0 * golf(t, STAP_DUUR / 2.0), 0.0)                       # hoofdknik: 2 per cyclus
    p["DEF-head"] = (-2.0 * golf(t, STAP_DUUR / 2.0, 0.15), 0.0)
    p["DEF-spine.003"] = (0.0, 1.5 * golf(t, STAP_DUUR))                              # romp wiegt mee
    return p


def maak(arm, naam, duur, fn):
    pb = arm.pose.bones
    act = bpy.data.actions.new(f"AS_{DIER}_{naam}")
    arm.animation_data_create()
    arm.animation_data.action = act
    n = int(duur * FPS)
    for f in range(0, n + 1):                                  # v15: elk beeld (schudden 3,5 Hz)
        for b in pb:
            b.rotation_mode = "QUATERNION"
            b.rotation_quaternion = (1, 0, 0, 0)
        for bn, v in fn(f / FPS).items():
            zet(pb, bn, *v)
        for b in pb:
            b.keyframe_insert("rotation_quaternion", frame=f)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, n
    OUT.mkdir(parents=True, exist_ok=True)
    # alleen het skelet (de "2 sporen" kwamen van een kring in het skelet, opgelost in paard_spel.py, 2026-12-03)
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=str(OUT / f"AS_{DIER}_{naam}.fbx"), use_selection=True, object_types={"ARMATURE"},
                             add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=False,
                             apply_scale_options="FBX_SCALE_ALL",   # botten in cm met schaal 1 (anders root x100 in de mesh, x1 in de animatie)
                             bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True,
                             armature_nodetype="NULL", primary_bone_axis="Y", secondary_bone_axis="X")
    print(f"[EW] paard-anim: {DIER} {naam}: {n} beelden")


arm = bpy.data.objects["Armature"]
maak(arm, "Staan", STAAN_DUUR, staan)
maak(arm, "Grazen", GRAAS_DUUR, grazen)
maak(arm, "Stappen", STAP_DUUR * 2, stappen)
