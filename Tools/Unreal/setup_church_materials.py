"""Schone materialen voor de binnenkant van de kerk: MI_Kalk_Binnen en MI_Zandsteen_Binnen (2026-12-01).

  py "<pad>/setup_church_materials.py"      (voor het importeren van SM_Kerk_Hattem_Hol: de import koppelt op naam)

Het zijn kopieën van MI_Kalk en MI_Zandsteen zonder verwering (geen vuil, mos of vocht: dat is voor buiten) en met een
eigen tint. De gewone materialen en de andere gebouwen veranderen niet. Bestaan ze al, dan worden alleen de waarden
opnieuw gezet.
MI_Kalk_Binnen krijgt eigen texturen (Tools/Textures/gen_kalk_binnen.py): de gewone Kalk is een scan van kapotte
pleister. Zonder die texturen stopt het script voordat er iets verandert. Logregels: [EW] kerkmat: ...
"""
from pathlib import Path

import unreal

SRC = Path(__file__).resolve().parents[2] / "Art/Textures/Era1500/Kalk_Binnen"
TEX_DIR = "/Game/Exoworld/Era1500/Textures/Kalk_Binnen"
TILE_M = 3.0
DIR = "/Game/Exoworld/Era1500/Materials"
# naam -> (kopie van, tint-factor op de bestaande tint)
MATERIALS = {"MI_Kalk_Binnen": ("MI_Kalk", (1.0, 1.0, 1.0)), "MI_Zandsteen_Binnen": ("MI_Zandsteen", (1.0, 1.0, 1.0))}
OFF = ("Verwering", "Verwering_Vuil", "Verwering_Mos", "Verwering_Roet", "Verwering_Vocht")
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary


def log(m):
    unreal.log_warning(f"[EW] kerkmat: {m}")


def import_texture(key):
    """Textuur importeren met dezelfde instellingen als setup_building_materials.py."""
    task = unreal.AssetImportTask()
    task.filename, task.destination_path = str(SRC / f"T_Kalk_Binnen_{key}.png"), TEX_DIR
    task.automated, task.replace_existing, task.save = True, True, False
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex = eal.load_asset(f"{TEX_DIR}/T_Kalk_Binnen_{key}")
    if not tex:
        raise RuntimeError(f"textuur {key} niet geimporteerd")
    if key != "D":
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP if key == "N"
                                else unreal.TextureCompressionSettings.TC_MASKS)
        tex.set_editor_property("srgb", False)
    eal.save_loaded_asset(tex)
    return tex


def main():
    missing = [k for k in ("D", "N", "ARM") if not (SRC / f"T_Kalk_Binnen_{k}.png").exists()]
    if missing:
        raise RuntimeError(f"texturen {missing} ontbreken in {SRC}: eerst gen_kalk_binnen.py; niets veranderd")
    tex = {k: import_texture(k) for k in ("D", "N", "ARM")}
    for name, (source, tint) in MATERIALS.items():
        src = eal.load_asset(f"{DIR}/{source}")
        if not src:
            raise RuntimeError(f"{source} ontbreekt")
        path = f"{DIR}/{name}"
        mi = eal.load_asset(path) if eal.does_asset_exist(path) else eal.duplicate_asset(f"{DIR}/{source}", path)
        if not mi or mi.get_path_name() == src.get_path_name():
            raise RuntimeError(f"kopie {name} mislukt")
        mel.set_material_instance_static_switch_parameter_value(mi, "GebruikVerwering", False)
        for prm in OFF:
            mel.set_material_instance_scalar_parameter_value(mi, prm, 0.0)
        base = mel.get_material_instance_vector_parameter_value(src, "Tint")
        mel.set_material_instance_vector_parameter_value(
            mi, "Tint", unreal.LinearColor(base.r * tint[0], base.g * tint[1], base.b * tint[2], 1.0))
        mel.set_material_instance_scalar_parameter_value(mi, "Diepte", 0.0)          # geen reliëf van de oude textuur
        mel.set_material_instance_scalar_parameter_value(mi, "Variatie", 0.25)       # minder vlekken dan buiten
        if name == "MI_Kalk_Binnen":
            for prm, key in (("Kleur", "D"), ("Normal", "N"), ("ARM", "ARM")):
                mel.set_material_instance_texture_parameter_value(mi, prm, tex[key])
            for prm, value in (("TegelX", TILE_M), ("TegelY", TILE_M), ("Ruwheid", 1.0)):
                mel.set_material_instance_scalar_parameter_value(mi, prm, value)
            base = unreal.LinearColor(1.0, 1.0, 1.0, 1.0)                              # de kleur zit al in de textuur
            mel.set_material_instance_vector_parameter_value(mi, "Tint", base)
        mel.update_material_instance(mi)
        ok = eal.save_loaded_asset(mi, only_if_is_dirty=False)
        sw = mel.get_material_instance_static_switch_parameter_value(mi, "GebruikVerwering")
        log(f"{name}: verwering {sw}, tint {base.r:.2f} {base.g:.2f} {base.b:.2f}, opgeslagen {ok}; "
            f"{source} verwering {mel.get_material_instance_static_switch_parameter_value(src, 'GebruikVerwering')}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
