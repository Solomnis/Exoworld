"""Houtmaterialen voor rekwisieten met sterkere gebruikssporen (rekwisieten v2 b, 2026-11-24).

MI_EikenProp en MI_EikenbalkProp zijn kinderen van MI_Eiken/MI_Eikenbalk (setup_building_materials.py) met
Verwering_Vuil = PROP_VUIL. Reden: de vertexkleur-verwering is voor gevels afgesteld (subtiel); op een kar of ton was bij
dezelfde waarden niets te zien. In de editor geijkt op de kar (vertexkleur R ~0,3): sterkte 1 = nauwelijks, 3 = geloofwaardig
grauw en vuil, 6 = te donker. De rekwisietengenerator (props_1535.py) gebruikt deze slotnamen.
Eerst dit draaien, daarna `import_assets.py --filter SM_Prop_` (materiaal op slotnaam).
Draaien (editor dicht):  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_prop_materials.py;QUIT_EDITOR"
"""
import unreal

MAT_DIR = "/Game/Exoworld/Era1500/Materials"
PROP_VUIL = 3.0
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

for parent_name, name in (("MI_Eiken", "MI_EikenProp"), ("MI_Eikenbalk", "MI_EikenbalkProp")):
    path = f"{MAT_DIR}/{name}"
    mi = eal.load_asset(path) if eal.does_asset_exist(path) else \
        tools.create_asset(name, MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, eal.load_asset(f"{MAT_DIR}/{parent_name}"))
    mel.set_material_instance_scalar_parameter_value(mi, "Verwering_Vuil", PROP_VUIL)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi)
    unreal.log_warning(f"[EW] rekwisietmateriaal {name} (ouder {parent_name}, Verwering_Vuil {PROP_VUIL})")
