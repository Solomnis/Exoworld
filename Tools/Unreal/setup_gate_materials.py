"""Materiaalinstanties voor de poorten v4 (punt 4): MI_Graszode, MI_Straatkeien (oprit Dijkpoort) (aarden wal van het bolwerk met gras), als kind van
M_EW_Surface met de grastextuur van het landschap (Poly Haven leafy_grass, CC0). Bestaat de instantie al, dan worden
alleen de parameters bijgewerkt. Vereist: setup_building_materials.py en setup_landscape_material.py zijn ooit gedraaid.

Gebruik (editor):  py "<repo>/Tools/Unreal/setup_gate_materials.py"
"""
import unreal

MAT_DIR = "/Game/Exoworld/Era1500/Materials"
LAND = "/Game/Exoworld/Shared/Textures/Landscape"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

# naam -> (textuurmap, bestandsvoorvoegsel, tegelmaat m, tint lineair, ruwheid)
MATS = {"MI_Graszode": ("leafy_grass", "leafy_grass", 2.0, (0.78, 0.86, 0.62), 1.0),
        # 2026-11-16: bestrating van de oprit bij de Dijkpoort (SM_Poort_Dijkpoort_Oprit), eigen keientextuur van het landschap
        # 2026-11-27 (feedback 2026-11-26 (5) "de stenen bij de brug hebben geen 3d textuur als de rest van de grond"):
        # zelfde maat (3 m: landschap size_m 2 x 1,5), tint (~28 % donkerder, iets bruiner) en reliëf als de keien van het
        # landschap (setup_landscape_material.py DISP_LAAG "Keien": midden 0,62, 4,5 cm; hoogtekaart dispsoft)
        "MI_Straatkeien": ("straatkeien", "straatkeien", 3.0, (0.72, 0.70, 0.66), 1.0)}
# displacement per instantie: (hoogtekaart-achtervoegsel, DiepteMidden, diepte in cm) -> Diepte = cm / DISP_CM (1,6)
DISP = {"MI_Straatkeien": ("dispsoft", 0.62, 4.5)}


def main():
    parent = eal.load_asset(f"{MAT_DIR}/M_EW_Surface")
    if not parent:
        unreal.log_error("[EW] poortmaterialen: M_EW_Surface ontbreekt (setup_building_materials.py)")
        return
    for name, (folder, pre, size, tint, rough) in MATS.items():
        tex = {k: eal.load_asset(f"{LAND}/{folder}/{pre}_{suf}_2k") for k, suf in (("D", "diff"), ("N", "nor_dx"), ("ARM", "arm"))}
        if not all(tex.values()):
            unreal.log_error(f"[EW] poortmaterialen: texturen van {folder} ontbreken: {tex}")
            continue
        path = f"{MAT_DIR}/{name}"
        mi = eal.load_asset(path) if eal.does_asset_exist(path) else tools.create_asset(
            name, MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, parent)
        mel.set_material_instance_static_switch_parameter_value(mi, "GebruikVerwering", False)
        mel.set_material_instance_texture_parameter_value(mi, "Kleur", tex["D"])
        mel.set_material_instance_texture_parameter_value(mi, "Normal", tex["N"])
        mel.set_material_instance_texture_parameter_value(mi, "ARM", tex["ARM"])
        mel.set_material_instance_scalar_parameter_value(mi, "TegelX", size)
        mel.set_material_instance_scalar_parameter_value(mi, "TegelY", size)
        mel.set_material_instance_scalar_parameter_value(mi, "Ruwheid", rough)
        mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint, 1))
        if name in DISP:
            suf, mid, cm = DISP[name]
            h = eal.load_asset(f"{LAND}/{folder}/{pre}_{suf}_2k")
            if h:
                mel.set_material_instance_texture_parameter_value(mi, "Hoogte", h)
                mel.set_material_instance_scalar_parameter_value(mi, "DiepteMidden", mid)
                mel.set_material_instance_scalar_parameter_value(mi, "Diepte", cm / 1.6)
                mel.set_material_instance_scalar_parameter_value(mi, "DiepteMinNz", 0.7)     # alleen de vloer, niet de randen
                mel.set_material_instance_scalar_parameter_value(mi, "DiepteMaxNz", 2.0)
            else:
                unreal.log_error(f"[EW] poortmaterialen: hoogtekaart {folder}/{pre}_{suf}_2k ontbreekt")
        eal.save_loaded_asset(mi)
        unreal.log_warning(f"[EW] poortmaterialen: {name} klaar")


main()
