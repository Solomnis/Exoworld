"""Animaties voor het paard (roadmap 2.8, 2026-12-03) op het spelskelet uit paard_spel.py. Herhalende lussen, met de
hand opgebouwd uit langzame golven (geen motion capture):

  AS_Paard_Staan   8 s: ademen, hals en hoofd bewegen licht, hoofd soms opzij, oren draaien
  AS_Paard_Stappen 2,2 s (2 passen): viertakt, ter plekke, hoofd knikt mee
  AS_Paard_Grazen  6 s: hals omlaag (gevonden met een zoektocht: neus ~9 cm boven de grond), knabbelen, kauwen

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


def zet(pb, naam, x=0.0, z=0.0):
    """Draai om wereld-X (knik, graden) en wereld-Z (opzij)."""
    b = pb[naam]
    b.rotation_mode = "QUATERNION"
    M = b.bone.matrix_local.to_3x3()
    R = Matrix.Rotation(math.radians(z), 3, "Z") @ Matrix.Rotation(math.radians(x), 3, "X")
    b.rotation_quaternion = (M.inverted() @ R @ M).to_quaternion()


def staart(p, t, duur):
    """Staart zwaait (v07): twee keer per lus een zwiep opzij, de punt volgt later (golf door de keten)."""
    for k in range(4):
        z = 0.0
        for start, kant in ((0.18, 1.0), (0.62, -1.0)):
            u = (t / duur - start - 0.04 * k) % 1.0
            if u < 0.12:
                z += kant * (14.0 + 6.0 * k) * math.sin(math.pi * u / 0.12)
        p[f"DEF-tail.{k + 1:03d}"] = (3.0 * golf(t, duur / 2.0, 0.1 * k), z)


def staan(t):
    p = {}
    p["DEF-spine.004"] = (0.6 * golf(t, 4.0), 0.0)                                   # ademen
    p["DEF-neck.001"] = (2.0 * golf(t, 8.0), 3.0 * golf(t, 8.0, 0.25))
    p["DEF-neck.003"] = (1.5 * golf(t, 4.0, 0.1), 2.0 * golf(t, 8.0, 0.3))
    p["DEF-head"] = (3.0 * golf(t, 8.0, 0.5) + 1.5 * golf(t, 2.0), 4.0 * golf(t, 8.0, 0.35))
    staart(p, t, 8.0)
    p["DEF-spine.001"] = (0.0, 1.2 * golf(t, 8.0, 0.6))                              # gewicht verplaatsen
    for kant, fase in (("L", 0.0), ("R", 0.4)):                                       # oren: af en toe draaien
        k = max(0.0, golf(t, 4.0, fase)) ** 6
        p[f"DEF-ear.{kant}"] = (0.0, (25.0 if kant == "L" else -25.0) * k)
    return p


def grazen(t):
    p = {n: (a, 0.0) for n, a in GRAAS.items()}
    p["DEF-neck.001"] = (GRAAS["DEF-neck.001"] + 2.0 * golf(t, 6.0), 5.0 * golf(t, 6.0, 0.2))
    p["DEF-head"] = (GRAAS["DEF-head"] + 4.0 * golf(t, 1.5), 3.0 * golf(t, 3.0))
    p["DEF-jaw"] = (6.0 * max(0.0, golf(t, 0.6)), 0.0)                                # kauwen
    p["DEF-spine.004"] = (0.5 * golf(t, 3.0), 0.0)
    staart(p, t, 6.0)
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
    for f in range(0, n + 1, 3):
        for b in pb:
            b.rotation_mode = "QUATERNION"
            b.rotation_quaternion = (1, 0, 0, 0)
        for bn, (x, z) in fn(f / FPS).items():
            zet(pb, bn, x, z)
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
maak(arm, "Staan", 8.0, staan)
maak(arm, "Grazen", 6.0, grazen)
maak(arm, "Stappen", STAP_DUUR * 2, stappen)
