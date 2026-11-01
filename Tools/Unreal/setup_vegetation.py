"""
Begroeiing in Unreal: texturen van Poly Haven importeren (normal maps zijn OpenGL -> groen omdraaien), hoofdmateriaal
M_EW_Foliage (tweezijdig, Two Sided Foliage-shading, Nanite, kleurvariatie per instantie) met een instantie MI_Veg_<Naam>
per soort, en daarna de meshes SM_Veg_* importeren (materiaalslots koppelen op naam).

Vooraf: Tools/Terrain/download_vegetation.py, Blender: Tools/Blender/generators/vegetation_polyhaven.py,
Tools/Scripts/Export-BlenderAssets.ps1 -Path Art/Blender/Shared/Vegetation/Veg_PolyHaven.blend
Gebruik (editor):  py "<repo>/Tools/Unreal/setup_vegetation.py"
"""
import json
import runpy
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "Art/Vegetation/PolyHaven"
TEX_DIR = "/Game/Exoworld/Shared/Vegetation/Textures"
MAT_DIR = "/Game/Exoworld/Shared/Vegetation/Materials"
# tint per soort (de grassen van Poly Haven zijn droog/bruin; een Hollandse weide in de ochtend is groener)
TINT = {"grass_medium_01": (0.62, 1.05, 0.48), "grass_medium_02": (0.66, 1.05, 0.5), "fern_02": (0.85, 1.0, 0.75)}
SOLID = {"rock_moss_set_01", "stone_01", "tree_stump_01", "tree_stump_02", "dead_tree_trunk", "root_cluster_01"}

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
TS = unreal.TextureCompressionSettings


def camel(aid):
    return "".join(p.capitalize() for p in aid.split("_"))


def import_texture(path, dest, kind):
    task = unreal.AssetImportTask()
    task.filename = str(path); task.destination_path = dest
    task.automated = True; task.replace_existing = True; task.save = False
    tools.import_asset_tasks([task])
    tex = eal.load_asset(f"{dest}/{path.stem}")
    if kind == "normal":
        tex.set_editor_property("compression_settings", TS.TC_NORMALMAP)
        tex.set_editor_property("srgb", False)
        tex.set_editor_property("flip_green_channel", True)          # OpenGL -> DirectX
    elif kind == "masks":
        tex.set_editor_property("compression_settings", TS.TC_MASKS)
        tex.set_editor_property("srgb", False)
    eal.save_loaded_asset(tex)
    return tex


def recreate(name, factory, cls):
    path = f"{MAT_DIR}/{name}"
    if eal.does_asset_exist(path):
        return eal.load_asset(path)
    return tools.create_asset(name, MAT_DIR, cls, factory)


def master(defaults, solid=False):
    name = "M_EW_Rock" if solid else "M_EW_Foliage"
    mat = recreate(name, unreal.MaterialFactoryNew(), unreal.Material)
    mel.delete_all_material_expressions(mat)
    def ex(cls, x, y):
        return mel.create_material_expression(mat, cls, x, y)
    s = {}
    for i, (pn, st, key) in enumerate((("Kleur", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, "D"),
                                        ("Normal", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, "N"),
                                        ("ARM", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, "ARM"))):
        t = ex(unreal.MaterialExpressionTextureSampleParameter2D, -900, -300 + 300 * i)
        t.set_editor_property("parameter_name", pn); t.set_editor_property("sampler_type", st)
        t.set_editor_property("texture", defaults[key])
        s[pn] = t
    # kleurvariatie per instantie (PCG/ISM): iets lichter/donkerder en geler/groener
    pir = ex(unreal.MaterialExpressionPerInstanceRandom, -900, 600)
    var = ex(unreal.MaterialExpressionScalarParameter, -900, 680); var.set_editor_property("parameter_name", "Variatie"); var.set_editor_property("default_value", 0.15)
    tint = ex(unreal.MaterialExpressionVectorParameter, -900, 760); tint.set_editor_property("parameter_name", "Tint"); tint.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    cust = ex(unreal.MaterialExpressionCustom, -500, 400)
    cust.set_editor_property("code", "float3 k = float3(1.0 + (R - 0.5) * V * 1.2, 1.0 + (R - 0.5) * V * 0.6, 1.0 - (R - 0.5) * V * 0.4); return C * T * k;")
    cust.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ins = []
    for n in ("C", "R", "V", "T"):
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); ins.append(ci)
    cust.set_editor_property("inputs", ins)
    mel.connect_material_expressions(s["Kleur"], "RGB", cust, "C")
    mel.connect_material_expressions(pir, "", cust, "R")
    mel.connect_material_expressions(var, "", cust, "V")
    mel.connect_material_expressions(tint, "", cust, "T")
    mel.connect_material_property(cust, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(s["Normal"], "RGB", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(s["ARM"], "G", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(s["ARM"], "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    if not solid:
        # Two Sided Foliage: licht schijnt door bladeren en grassprieten (subsurface = donkerder, groener basiskleur)
        mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        mat.set_editor_property("two_sided", True)
        sss = ex(unreal.MaterialExpressionMultiply, -250, 500)
        k = ex(unreal.MaterialExpressionConstant3Vector, -500, 600); k.set_editor_property("constant", unreal.LinearColor(0.45, 0.55, 0.3, 1))
        mel.connect_material_expressions(cust, "", sss, "A"); mel.connect_material_expressions(k, "", sss, "B")
        mel.connect_material_property(sss, "", unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
    mat.set_editor_property("used_with_nanite", True)
    mat.set_editor_property("used_with_instanced_static_meshes", True)
    mel.recompile_material(mat); eal.save_loaded_asset(mat)
    return mat


def main():
    sources = json.loads((SRC / "sources.json").read_text(encoding="utf-8"))
    tex = {}
    for aid in sources:
        folder = SRC / aid / "textures"
        tex[aid] = {k: import_texture(folder / f"{aid}_{suf}_2k.jpg", f"{TEX_DIR}/{camel(aid)}", kind)
                    for k, suf, kind in (("D", "diff", "color"), ("N", "nor_gl", "normal"), ("ARM", "arm", "masks"))}
    first_f = next(a for a in sources if a not in SOLID)
    first_s = next(a for a in sources if a in SOLID)
    m_fol, m_rock = master(tex[first_f]), master(tex[first_s], solid=True)
    for aid in sources:
        mi = recreate(f"MI_Veg_{camel(aid)}", unreal.MaterialInstanceConstantFactoryNew(), unreal.MaterialInstanceConstant)
        mel.set_material_instance_parent(mi, m_rock if aid in SOLID else m_fol)
        for k, pn in (("D", "Kleur"), ("N", "Normal"), ("ARM", "ARM")):
            mel.set_material_instance_texture_parameter_value(mi, pn, tex[aid][k])
        if aid in TINT:
            mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*TINT[aid], 1))
        eal.save_loaded_asset(mi)
    unreal.log_warning(f"[EW] begroeiing: M_EW_Foliage, M_EW_Rock + {len(sources)} instanties")
    saved = sys.argv
    sys.argv = [str(Path(__file__).with_name("import_assets.py")), "--filter", "SM_Veg_"]
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
    finally:
        sys.argv = saved
    unreal.log_warning("[EW] begroeiing klaar")


main()
