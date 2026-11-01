"""
Alles voor de binnenstad van Hattem in één keer (editor): bouwmaterialen, huismodellen importeren, blokmodel
met echte huizen plaatsen. Volgorde: materialen eerst, zodat de materiaalslots bij het importeren gekoppeld worden.

Vooraf (buiten de editor): Tools/Textures/gen_materials_1535.py, Tools/Terrain/download_ground_textures.py --bouw,
Blender: Tools/Blender/generators/hattem_houses.py en hattem_church.py + Tools/Scripts/Export-BlenderAssets.ps1.
Gebruik:  py "<repo>/Tools/Unreal/setup_hattem_town.py"
"""
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for script, args in (("setup_building_materials.py", []), ("import_assets.py", ["--filter", "SM_Huis_"]),
                     ("import_assets.py", ["--filter", "SM_Kerk_"]),
                     ("import_assets.py", ["--filter", "SM_Poort_"]),
                     ("import_assets.py", ["--filter", "SM_Boerderij_"]),
                     ("import_assets.py", ["--filter", "SM_Watermolen_"]),
                     ("import_assets.py", ["--filter", "SM_Prop_"]),
                     ("setup_hattem_blockout.py", [])):
    saved = sys.argv
    sys.argv = [str(HERE / script)] + args
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
    finally:
        sys.argv = saved
