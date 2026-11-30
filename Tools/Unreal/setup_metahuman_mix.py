"""Eigen MetaHuman-gezicht door presets te mengen (face model coefficients) + huidtint en oogkleur.

Herbruikbaar voor de metgezel, Jeremy en NPC's. Het resultaat is een nieuw gezicht, geen kopie van een preset of van
een echt persoon. Draait in de editor (Core Data nodig):
  py "<pad>/setup_metahuman_mix.py" --name MHC_Talora_A --dir /Game/Exoworld/Shared/Characters/MetaHumans/Talora
     --mix Sunita:0.5,Jelena:0.3,Vivian:0.2 [--skin 0.42,0.38] [--eyes 0.85,0.35] [--base Sunita]
  --base   preset dat als begin wordt gekopieerd (lichaam, haar, wenkbrauwen); standaard de eerste van --mix
  --skin   huidtint u,v (0 = licht, 1 = donker / 0 = koel, 1 = rood); zie Epic's MetaHumanGenerator-voorbeelden
  --eyes   oogkleur u,v (0 = koel, 1 = warm / 0 = donker, 1 = licht)
Het bestaande asset wordt overschreven. Logregels: [EW] mix: ...
"""
import sys

import unreal

ARGS = list(sys.argv)
PRESETS = "/MetaHumanCharacter/Optional/Presets"


def arg(name, default=None):
    return ARGS[ARGS.index(name) + 1] if name in ARGS and ARGS.index(name) + 1 < len(ARGS) else default


def log(msg):
    unreal.log_warning(f"[EW] mix: {msg}")


sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
eal = unreal.EditorAssetLibrary
name, folder = arg("--name"), arg("--dir")
mix = [(k, float(v)) for k, v in (p.split(":") for p in arg("--mix").split(","))]
total = sum(w for _, w in mix)
mix = [(k, w / total) for k, w in mix]
base = arg("--base", mix[0][0])


def coeffs(preset):
    c = unreal.load_asset(f"{PRESETS}/{preset}")
    if not sub.try_add_object_to_edit(c):
        raise RuntimeError(f"preset {preset} niet te bewerken")
    try:
        return list(sub.get_face_model_coefficients(c))
    finally:
        sub.remove_object_to_edit(c)


try:
    vectors = [(coeffs(k), w) for k, w in mix]
    n = len(vectors[0][0])
    blended = [sum(v[i] * w for v, w in vectors) for i in range(n)]

    path = f"{folder}/{name}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    char = eal.duplicate_asset(f"{PRESETS}/{base}", path)
    if not char or not sub.try_add_object_to_edit(char):
        raise RuntimeError(f"{path} niet aan te maken/bewerken")
    sub.set_face_model_coefficients(char, blended)
    sub.commit_face_state(char)

    skin = arg("--skin")
    if skin:
        u, v = map(float, skin.split(","))
        s = char.skin_settings
        s.skin.u, s.skin.v = u, v
        sub.commit_skin_settings(char, s)
    eyes = arg("--eyes")
    if eyes:
        u, v = map(float, eyes.split(","))
        e = char.eyes_settings
        for eye in (e.eye_left, e.eye_right):
            eye.iris.primary_color_u = eye.iris.secondary_color_u = u
            eye.iris.primary_color_v = eye.iris.secondary_color_v = v
        sub.commit_eyes_settings(char, e)
    sub.remove_object_to_edit(char)
    eal.save_asset(path, False)
    log(f"{path}: {n} coëfficiënten, mix {', '.join(f'{k} {w:.2f}' for k, w in mix)}, basis {base}, huid {skin}, ogen {eyes}")
except Exception as ex:  # noqa: BLE001
    log(f"fout: {ex}")
