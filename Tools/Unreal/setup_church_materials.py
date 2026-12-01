"""Schone materialen voor de binnenkant van de kerk: kalk, zandsteen, plavuizen en zerken (2026-12-01).

  py "<pad>/setup_church_materials.py"      (voor het importeren van SM_Kerk_Hattem_Hol: de import koppelt op naam)

Het zijn kopieën van MI_Kalk of MI_Zandsteen zonder verwering (geen vuil, mos of vocht: dat is voor buiten), met eigen
texturen en een eigen tint. De gewone materialen en de andere gebouwen veranderen niet. Bestaan ze al, dan worden alleen
de waarden opnieuw gezet. Texturen: Tools/Textures/gen_kalk_binnen.py en gen_kerk_binnen.py; ontbreekt er een, dan stopt
het script voordat er iets verandert. Logregels: [EW] kerkmat: ...
"""
from pathlib import Path

import unreal

SRC = Path(__file__).resolve().parents[2] / "Art/Textures/Era1500"
TEX_DIR = "/Game/Exoworld/Era1500/Textures"
DIR = "/Game/Exoworld/Era1500/Materials"
# naam -> (kopie van, texturen, tegelmaat in m, tint (de kleur zit al in de textuur))
MATERIALS = {"MI_Kalk_Binnen": ("MI_Kalk", "Kalk_Binnen", 3.0, (1.0, 1.0, 1.0)),
             "MI_Zandsteen_Binnen": ("MI_Zandsteen", "Steen_Binnen", 2.0, (1.0, 1.0, 1.0)),
             "MI_Plavuizen_Binnen": ("MI_Zandsteen", "Plavuizen_Binnen", 2.2, (1.0, 1.0, 1.0)),
             "MI_Zerk_Binnen": ("MI_Zandsteen", "Steen_Binnen", 2.0, (0.52, 0.51, 0.50)),
             "MI_Zerk_Teken_Binnen": ("MI_Zandsteen", "Steen_Binnen", 2.0, (0.20, 0.195, 0.19))}
OFF = ("Verwering", "Verwering_Vuil", "Verwering_Mos", "Verwering_Roet", "Verwering_Vocht")
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary


def log(m):
    unreal.log_warning(f"[EW] kerkmat: {m}")


def import_texture(folder, key):
    """Textuur importeren met dezelfde instellingen als setup_building_materials.py."""
    task = unreal.AssetImportTask()
    task.filename, task.destination_path = str(SRC / folder / f"T_{folder}_{key}.png"), f"{TEX_DIR}/{folder}"
    task.automated, task.replace_existing, task.save = True, True, False
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex = eal.load_asset(f"{TEX_DIR}/{folder}/T_{folder}_{key}")
    if not tex:
        raise RuntimeError(f"textuur {folder} {key} niet geimporteerd")
    if key != "D":
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP if key == "N"
                                else unreal.TextureCompressionSettings.TC_MASKS)
        tex.set_editor_property("srgb", False)
    eal.save_loaded_asset(tex)
    return tex


def main():
    folders = sorted({f for _, f, _, _ in MATERIALS.values()})
    missing = [f"{f}_{k}" for f in folders for k in ("D", "N", "ARM") if not (SRC / f / f"T_{f}_{k}.png").exists()]
    if missing:
        raise RuntimeError(f"texturen {missing} ontbreken in {SRC}: eerst de gen-scripts; niets veranderd")
    tex = {f: {k: import_texture(f, k) for k in ("D", "N", "ARM")} for f in folders}
    for name, (source, folder, tile, tint) in MATERIALS.items():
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
        base = unreal.LinearColor(*tint, 1.0)
        mel.set_material_instance_vector_parameter_value(mi, "Tint", base)
        mel.set_material_instance_scalar_parameter_value(mi, "Diepte", 0.0)          # geen reliëf van de oude textuur
        mel.set_material_instance_scalar_parameter_value(mi, "Variatie", 0.25)       # minder vlekken dan buiten
        for prm, key in (("Kleur", "D"), ("Normal", "N"), ("ARM", "ARM")):
            mel.set_material_instance_texture_parameter_value(mi, prm, tex[folder][key])
        for prm, value in (("TegelX", tile), ("TegelY", tile), ("Ruwheid", 1.0)):
            mel.set_material_instance_scalar_parameter_value(mi, prm, value)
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
