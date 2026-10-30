"""Draait in het Game Animation Sample-project (headless): migreert de traversal-montages
(mantle, vault, hurdle, climb) met afhankelijkheden naar Exoworld.

  UnrealEditor-Cmd.exe <GASP>.uproject -run=pythonscript -script="<repo>/Tools/Unreal/migrate_gasp_traversal.py" -nullrhi -unattended
"""
import os

import unreal

REPO = os.environ.get("EW_REPO") or os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DEST = os.path.join(REPO, "Content")
ROOT = "/Game/Characters/UEFN_Mannequin/Animations/Traversal"

packages = []
for folder in ("Mantle", "Vault", "Hurdle", "Climb"):
    for path in unreal.EditorAssetLibrary.list_assets(f"{ROOT}/{folder}", recursive=False):
        name = path.split("/")[-1].split(".")[0]
        if name.startswith("AM_M_Neutral_Traversal_"):
            packages.append(path.split(".")[0])

unreal.log(f"[EW] traversal-montages: {len(packages)}")
opts = unreal.MigrationOptions()
opts.set_editor_property("prompt", False)
opts.set_editor_property("ignore_dependencies", False)
unreal.AssetToolsHelpers.get_asset_tools().migrate_packages([unreal.Name(p) for p in packages], DEST, opts)
unreal.log("[EW] migratie klaar")
