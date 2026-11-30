"""Leest de 3D-bewerkpunten (GetFaceLandmarks) en gezichtscoëfficiënten van MetaHumans uit; wijzigt en bewaart niets.

  py "<pad>/face_points3d.py" --base /Game/.../MHC_Y --chars Ada,Sunita,/Game/.../MHC_X --out "<map>"
     (losse naam = preset uit de Core Data; --base = NIET-gerigd character dat als vast model dient)
De puntnummers verschillen per character (2026-11-30: met de eigen punten per preset zat een controle met B5 er tot
31 mm naast). Daarom krijgt het vaste model tijdelijk de coëfficiënten van elk gezicht en lezen we steeds zijn punten;
er wordt niets vastgelegd (geen commit) of opgeslagen.
Schrijft <map>/<naam>.json: {"points": [[x, y, z], ...], "coeffs": [...]}. Logregels: [EW] punten3d: ...
"""
import json
import os
import sys

import unreal

ARGS = list(sys.argv)
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
out = ARGS[ARGS.index("--out") + 1]
os.makedirs(out, exist_ok=True)
faces = {}
for c in ARGS[ARGS.index("--chars") + 1].split(","):
    path = c if c.startswith("/") else f"/MetaHumanCharacter/Optional/Presets/{c}"
    char = unreal.load_asset(path)
    if not char or not sub.try_add_object_to_edit(char):
        unreal.log_warning(f"[EW] punten3d: {path} niet te openen")
        continue
    faces[path.rsplit("/", 1)[-1]] = list(sub.get_face_model_coefficients(char))
    sub.remove_object_to_edit(char)

base = unreal.load_asset(ARGS[ARGS.index("--base") + 1])
if base and sub.try_add_object_to_edit(base):
    try:
        own = list(sub.get_face_model_coefficients(base))
        for name, co in faces.items():
            sub.set_face_model_coefficients(base, co)
            back = list(sub.get_face_model_coefficients(base))
            diff = max(abs(a - b) for a, b in zip(co, back))
            pts = [[p.x, p.y, p.z] for p in sub.get_face_landmarks(base)]
            json.dump({"points": pts, "coeffs": co}, open(os.path.join(out, name + ".json"), "w"))
            unreal.log_warning(f"[EW] punten3d: {name}: {len(pts)} punten, coëfficiënten terug binnen {diff:.4f}")
        sub.set_face_model_coefficients(base, own)
    finally:
        sub.remove_object_to_edit(base)   # zonder commit: het asset houdt zijn eigen gezicht
else:
    unreal.log_warning("[EW] punten3d: vast model niet te openen")
unreal.log_warning("[EW] punten3d: klaar")
