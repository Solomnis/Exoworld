"""Draait in het Game Animation Sample-project (headless): migreert de Motion Matching-AnimBP + afhankelijkheden naar Exoworld.

  UnrealEditor-Cmd.exe <GASP>.uproject -run=pythonscript -script="<repo>/Tools/Unreal/migrate_gasp.py" -nullrhi -unattended
"""
import os

import unreal

# doel: de Content-map van Exoworld (twee mappen boven dit script), of EW_REPO
REPO = os.environ.get("EW_REPO") or os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DEST = os.path.join(REPO, "Content")
PACKAGES = [
    "/Game/Blueprints/SandboxCharacter_CMC_ABP",
    "/Game/Characters/UEFN_Mannequin/Meshes/SKM_UEFN_Mannequin",
]

tools = unreal.AssetToolsHelpers.get_asset_tools()
for p in PACKAGES:
    if not unreal.EditorAssetLibrary.does_asset_exist(p):
        unreal.log_warning(f"[EW] bestaat niet: {p}")

opts = unreal.MigrationOptions()
opts.set_editor_property("prompt", False)
opts.set_editor_property("ignore_dependencies", False)
tools.migrate_packages([unreal.Name(p) for p in PACKAGES], DEST, opts)
unreal.log("[EW] migratie klaar")
