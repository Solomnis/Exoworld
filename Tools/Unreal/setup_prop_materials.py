"""Houtmaterialen voor rekwisieten met sterkere gebruikssporen (rekwisieten v2 b, 2026-11-24).

MI_EikenProp en MI_EikenbalkProp zijn kinderen van MI_Eiken/MI_Eikenbalk (setup_building_materials.py) met
Verwering_Vuil = PROP_VUIL. Reden: de vertexkleur-verwering is voor gevels afgesteld (subtiel); op een kar of ton was bij
dezelfde waarden niets te zien. In de editor geijkt op de kar (vertexkleur R ~0,3): sterkte 1 = nauwelijks, 3 = geloofwaardig
grauw en vuil, 6 = te donker. De rekwisietengenerator (props_1535.py) gebruikt deze slotnamen.
Ook (rekwisieten v2 c, 2026-11-25) MI_Graan: kind van de ouder van MI_Leem met diens texturen, goudbruin getint en fijner
getegeld (graan in SM_Prop_ZakOpen). MI_Stro en MI_Pekel (hooi, water) komen uit setup_hattem_market.py.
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

# naam: (bron-instantie, tint, ruwheid, tegelfactor); zelfde opbouw als MATERIALS in setup_hattem_market.py
# MI_Graan: tegel 0,25 en oranjer (1,3/0,98/0,5) las in het spel als gladde pasta
AFGELEID = {"MI_Graan": ("MI_Leem", (1.15, 0.98, 0.62), 0.9, 0.12)}
# verfijnronde 5 (2026-11-25): MI_Graan op een eigen gegenereerde textuur (losse roggekorrels, gen_materials_1535.py
# Graan -> reimport_gen_textures.py Graan); de leemtextuur las als gladde pasta. Bestaat die textuur, dan wint hij.
GEN_TEX = {"MI_Graan": ("Graan", 0.2)}
for name, (base_name, tint, rough, tile) in AFGELEID.items():
    base = eal.load_asset(f"{MAT_DIR}/{base_name}")
    if not base:
        unreal.log_error(f"[EW] bron {base_name} ontbreekt; {name} overgeslagen")
        continue
    path = f"{MAT_DIR}/{name}"
    mi = eal.load_asset(path) if eal.does_asset_exist(path) else         tools.create_asset(name, MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, base.get_editor_property("parent"))
    for p in ("Kleur", "Normal", "ARM"):
        mel.set_material_instance_texture_parameter_value(mi, p, mel.get_material_instance_texture_parameter_value(base, p))
    for p in ("TegelX", "TegelY"):
        mel.set_material_instance_scalar_parameter_value(mi, p, mel.get_material_instance_scalar_parameter_value(base, p) * tile)
    for p in ("Natgevoeligheid", "NatGlans"):
        mel.set_material_instance_scalar_parameter_value(mi, p, mel.get_material_instance_scalar_parameter_value(base, p))
    mel.set_material_instance_scalar_parameter_value(mi, "ModuleX", 0.0)
    mel.set_material_instance_scalar_parameter_value(mi, "ModuleY", 0.0)
    mel.set_material_instance_scalar_parameter_value(mi, "Ruwheid", rough)
    mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint, 1.0))
    if name in GEN_TEX and eal.does_asset_exist(f"/Game/Exoworld/Era1500/Textures/Bouw/{GEN_TEX[name][0]}/T_{GEN_TEX[name][0]}_D"):
        gname, size = GEN_TEX[name]
        for p in ("D", "N", "ARM"):
            mel.set_material_instance_texture_parameter_value(
                mi, {"D": "Kleur", "N": "Normal", "ARM": "ARM"}[p],
                eal.load_asset(f"/Game/Exoworld/Era1500/Textures/Bouw/{gname}/T_{gname}_{p}"))
        for p in ("TegelX", "TegelY"):
            mel.set_material_instance_scalar_parameter_value(mi, p, size)
        mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(1.0, 1.0, 1.0, 1.0))
        mel.set_material_instance_scalar_parameter_value(mi, "Ruwheid", 1.0)
        base_name = f"textuur {gname}"
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi)
    unreal.log_warning(f"[EW] rekwisietmateriaal {name} (van {base_name})")
