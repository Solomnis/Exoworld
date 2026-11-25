"""Importeert de gegenereerde texturen van één of meer materialen opnieuw (D, N, ARM; Disp als die bestaat), zonder de
hele materiaalopbouw van setup_building_materials.py (die maakt de master en alle instanties opnieuw = alle shaders).
Instellingen zoals in setup_building_materials.import_texture. Gebruik (editor dicht):
  python Tools/Textures/gen_materials_1535.py Aardewerk
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/reimport_gen_textures.py Aardewerk;QUIT_EDITOR"
(2026-11-25, aardewerk v2)
"""
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
GEN = REPO / "Art/Textures/Era1500"
TEX_DIR = "/Game/Exoworld/Era1500/Textures/Bouw"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
TS = unreal.TextureCompressionSettings
KINDS = {"D": None, "N": (TS.TC_NORMALMAP, False), "ARM": (TS.TC_MASKS, False), "Disp": (TS.TC_GRAYSCALE, False)}

for name in [a for a in sys.argv[1:] if not a.startswith("-")]:
    for k, setting in KINDS.items():
        path = GEN / name / f"T_{name}_{k}.png"
        if not path.exists():
            continue
        dest = f"{TEX_DIR}/{name}"
        task = unreal.AssetImportTask()
        task.filename = str(path); task.destination_path = dest
        task.automated = True; task.replace_existing = True; task.save = False
        tools.import_asset_tasks([task])
        tex = eal.load_asset(f"{dest}/{path.stem}")
        if setting:
            tex.set_editor_property("compression_settings", setting[0]); tex.set_editor_property("srgb", setting[1])
        eal.save_loaded_asset(tex)
        unreal.log_warning(f"[EW] textuur opnieuw: {dest}/{path.stem}")
