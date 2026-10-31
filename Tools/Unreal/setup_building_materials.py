"""
Bouwmaterialen 1535 in Unreal: hoofdmateriaal M_EW_Surface (kleur/normal/ARM, tegelmaat in m, tint) met een
instantie per oppervlak, en M_EW_GlasInLood (ruitjes van lood, procedureel).

Bronnen:  Art/Textures/Era1500/<naam>/T_<naam>_D/N/ARM.png + tile.json  (Tools/Textures/gen_materials_1535.py)
          Art/Textures/Shared/Bouw/<id>/...  (Tools/Terrain/download_ground_textures.py --bouw, Poly Haven CC0)
Instanties (namen = materiaalslots in Blender): MI_Baksteen_Klein, MI_Baksteen_Groot, MI_Riet, MI_Pannen,
MI_Eiken, MI_Leem, MI_GlasInLood.  Meshes hebben UV's op wereldmaat (1 UV = 1 m).

Gebruik (editor):  py "<repo>/Tools/Unreal/setup_building_materials.py"
"""
import json
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
GEN = REPO / "Art/Textures/Era1500"
BOUW = REPO / "Art/Textures/Shared/Bouw"
TEX_DIR = "/Game/Exoworld/Era1500/Textures/Bouw"
MAT_DIR = "/Game/Exoworld/Era1500/Materials"

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
TS = unreal.TextureCompressionSettings


def import_texture(path, dest, kind):
    asset_path = f"{dest}/{path.stem}"
    task = unreal.AssetImportTask()
    task.filename = str(path); task.destination_path = dest
    task.automated = True; task.replace_existing = True; task.save = False
    tools.import_asset_tasks([task])
    tex = eal.load_asset(asset_path)
    if kind == "normal":
        tex.set_editor_property("compression_settings", TS.TC_NORMALMAP); tex.set_editor_property("srgb", False)
    elif kind == "masks":
        tex.set_editor_property("compression_settings", TS.TC_MASKS); tex.set_editor_property("srgb", False)
    eal.save_loaded_asset(tex)
    return tex


def expr(mat, cls, x, y):
    return mel.create_material_expression(mat, cls, x, y)


def recreate(name, factory, cls):
    path = f"{MAT_DIR}/{name}"
    if eal.does_asset_exist(path):
        return eal.load_asset(path)
    return tools.create_asset(name, MAT_DIR, cls, factory)


def master_surface(defaults):
    mat = recreate("M_EW_Surface", unreal.MaterialFactoryNew(), unreal.Material)
    mel.delete_all_material_expressions(mat)
    uv = expr(mat, unreal.MaterialExpressionTextureCoordinate, -1400, 0)
    tx = expr(mat, unreal.MaterialExpressionScalarParameter, -1400, 120); tx.set_editor_property("parameter_name", "TegelX"); tx.set_editor_property("default_value", 1.0)
    ty = expr(mat, unreal.MaterialExpressionScalarParameter, -1400, 200); ty.set_editor_property("parameter_name", "TegelY"); ty.set_editor_property("default_value", 1.0)
    app = expr(mat, unreal.MaterialExpressionAppendVector, -1250, 150)
    mel.connect_material_expressions(tx, "", app, "A"); mel.connect_material_expressions(ty, "", app, "B")
    div = expr(mat, unreal.MaterialExpressionDivide, -1100, 50)
    mel.connect_material_expressions(uv, "", div, "A"); mel.connect_material_expressions(app, "", div, "B")
    samples = {}
    for i, (pname, stype) in enumerate((("Kleur", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),
                                         ("Normal", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL),
                                         ("ARM", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS))):
        s = expr(mat, unreal.MaterialExpressionTextureSampleParameter2D, -900, -300 + i * 300)
        s.set_editor_property("parameter_name", pname)
        s.set_editor_property("sampler_type", stype)
        # een parameter zonder standaardtexture compileert niet (dan valt alles terug op het raster)
        s.set_editor_property("texture", defaults[{"Kleur": "D", "Normal": "N", "ARM": "ARM"}[pname]])
        mel.connect_material_expressions(div, "", s, "UVs")
        samples[pname] = s
    tint = expr(mat, unreal.MaterialExpressionVectorParameter, -900, 600)
    tint.set_editor_property("parameter_name", "Tint"); tint.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    col = expr(mat, unreal.MaterialExpressionMultiply, -500, -300)
    mel.connect_material_expressions(samples["Kleur"], "RGB", col, "A"); mel.connect_material_expressions(tint, "", col, "B")
    rmul = expr(mat, unreal.MaterialExpressionScalarParameter, -900, 760); rmul.set_editor_property("parameter_name", "Ruwheid"); rmul.set_editor_property("default_value", 1.0)
    rough = expr(mat, unreal.MaterialExpressionMultiply, -500, 200)
    mel.connect_material_expressions(samples["ARM"], "G", rough, "A"); mel.connect_material_expressions(rmul, "", rough, "B")
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(samples["Normal"], "RGB", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(samples["ARM"], "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    mat.set_editor_property("used_with_nanite", True)
    mel.recompile_material(mat); eal.save_loaded_asset(mat)
    return mat


def glass_lead():
    """Glas-in-lood: ruitjes (ruiten op hun punt, ~9 cm) met loodstrips; glas groenig, licht doorschijnend-ogend."""
    mat = recreate("M_EW_GlasInLood", unreal.MaterialFactoryNew(), unreal.Material)
    mel.delete_all_material_expressions(mat)
    uv = expr(mat, unreal.MaterialExpressionTextureCoordinate, -1200, 0)
    rot = expr(mat, unreal.MaterialExpressionCustom, -900, 0)
    rot.set_editor_property("code",
        "float2 r = float2(UV.x + UV.y, UV.x - UV.y) * 0.7071 / 0.09;\n"
        "float2 f = abs(frac(r) - 0.5);\n"
        "float d = 0.5 - max(f.x, f.y);\n"
        "return saturate(1.0 - d / 0.035);")
    rot.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    ci = unreal.CustomInput(); ci.set_editor_property("input_name", "UV")
    rot.set_editor_property("inputs", [ci])
    mel.connect_material_expressions(uv, "", rot, "UV")
    glass = expr(mat, unreal.MaterialExpressionConstant3Vector, -700, -200); glass.set_editor_property("constant", unreal.LinearColor(0.05, 0.07, 0.06, 1))
    lead = expr(mat, unreal.MaterialExpressionConstant3Vector, -700, -100); lead.set_editor_property("constant", unreal.LinearColor(0.035, 0.035, 0.04, 1))
    col = expr(mat, unreal.MaterialExpressionLinearInterpolate, -400, -150)
    mel.connect_material_expressions(glass, "", col, "A"); mel.connect_material_expressions(lead, "", col, "B"); mel.connect_material_expressions(rot, "", col, "Alpha")
    r_g = expr(mat, unreal.MaterialExpressionConstant, -700, 100); r_g.set_editor_property("r", 0.05)
    r_l = expr(mat, unreal.MaterialExpressionConstant, -700, 180); r_l.set_editor_property("r", 0.55)
    rough = expr(mat, unreal.MaterialExpressionLinearInterpolate, -400, 120)
    mel.connect_material_expressions(r_g, "", rough, "A"); mel.connect_material_expressions(r_l, "", rough, "B"); mel.connect_material_expressions(rot, "", rough, "Alpha")
    spec = expr(mat, unreal.MaterialExpressionConstant, -400, 260); spec.set_editor_property("r", 0.9)
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(spec, "", unreal.MaterialProperty.MP_SPECULAR)
    mat.set_editor_property("used_with_nanite", True)
    mel.recompile_material(mat); eal.save_loaded_asset(mat)
    return mat


def instance(name, parent, tex, size, tint=(1, 1, 1), rough=1.0):
    mi = recreate(name, unreal.MaterialInstanceConstantFactoryNew(), unreal.MaterialInstanceConstant)
    mel.set_material_instance_parent(mi, parent)
    mel.set_material_instance_texture_parameter_value(mi, "Kleur", tex["D"])
    mel.set_material_instance_texture_parameter_value(mi, "Normal", tex["N"])
    mel.set_material_instance_texture_parameter_value(mi, "ARM", tex["ARM"])
    mel.set_material_instance_scalar_parameter_value(mi, "TegelX", size[0])
    mel.set_material_instance_scalar_parameter_value(mi, "TegelY", size[1])
    mel.set_material_instance_scalar_parameter_value(mi, "Ruwheid", rough)
    mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint, 1))
    eal.save_loaded_asset(mi)


def main():
    gen = {}
    for name in ("Baksteen_Klein", "Baksteen_Groot", "Riet", "Pannen"):
        folder = GEN / name
        tex = {k: import_texture(folder / f"T_{name}_{k}.png", f"{TEX_DIR}/{name}", kind)
               for k, kind in (("D", "color"), ("N", "normal"), ("ARM", "masks"))}
        gen[name] = (tex, json.loads((folder / "tile.json").read_text(encoding="utf-8"))["size_m"])
    master = master_surface(gen["Baksteen_Klein"][0])
    for name, (tex, size) in gen.items():
        instance(f"MI_{name}", master, tex, size)
    sources = json.loads((BOUW / "sources.json").read_text(encoding="utf-8"))
    for layer, tint in (("Eiken", (0.75, 0.7, 0.65)), ("Leem", (0.78, 0.68, 0.55))):   # eiken donkerder, leem okerkleurig
        info = sources[layer]; folder = BOUW / info["id"]
        tex = {k: import_texture(folder / f"{info['id']}_{short}_2k.jpg", f"{TEX_DIR}/{layer}", kind)
               for k, short, kind in (("D", "diff", "color"), ("N", "nor_dx", "normal"), ("ARM", "arm", "masks"))}
        instance(f"MI_{layer}", master, tex, (info["size_m"], info["size_m"]), tint)
    glass = glass_lead()
    gi = recreate("MI_GlasInLood", unreal.MaterialInstanceConstantFactoryNew(), unreal.MaterialInstanceConstant)
    mel.set_material_instance_parent(gi, glass); eal.save_loaded_asset(gi)
    unreal.log_warning("[EW] bouwmaterialen klaar: M_EW_Surface + 6 instanties, M_EW_GlasInLood")


main()
