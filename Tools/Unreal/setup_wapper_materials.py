"""Wapperend doek (roadmap "Wind op doek", 2026-11-25): per doekmateriaal een kind-instantie <naam>_W met de statische
schakelaar Wapperen aan (M_EW_Surface: golvende WPO, gewicht = UV1.x uit market_1535.sheet, sterkte = MPC_EW_Weer.Wind).
De generatoren (market_1535.py, erf_1535.py, doelen_1535.py) geven doekdelen met deze materialen de slotnaam <naam>_W.
Volgorde: setup_building_materials.py (schakelaar) -> setup_hattem_market.py-materialen bestaan -> dit script -> import.
Draaien (editor dicht):  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_wapper_materials.py;QUIT_EDITOR"
"""
import unreal

MAT_DIR = "/Game/Exoworld/Era1500/Materials"
DOEK = {"MI_Zeildoek": 5.0, "MI_Laken_Blauw": 4.0, "MI_Laken_Rood": 4.0, "MI_Linnen": 7.0}   # naam: WapperAmp (cm)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

for base_name, amp in DOEK.items():
    base = eal.load_asset(f"{MAT_DIR}/{base_name}")
    if not base:
        unreal.log_error(f"[EW] wapperen: {base_name} ontbreekt")
        continue
    name = base_name + "_W"
    path = f"{MAT_DIR}/{name}"
    mi = eal.load_asset(path) if eal.does_asset_exist(path) else \
        tools.create_asset(name, MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, base)
    mel.set_material_instance_static_switch_parameter_value(mi, "Wapperen", True)
    mel.set_material_instance_scalar_parameter_value(mi, "WapperAmp", amp)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi)
    ok = mel.get_material_instance_static_switch_parameter_value(mi, "Wapperen")
    unreal.log_warning(f"[EW] wapperen: {name} (ouder {base_name}, Wapperen {ok}, amp {amp} cm)")
