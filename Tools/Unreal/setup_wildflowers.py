"""Materiaal voor de wilde flora uit Tools/Blender/generators/wildflowers_1535.py (kleur in de vertexkleur, geen texturen).

Maakt M_EW_FoliageVC (Two Sided Foliage, BaseColor = VertexColor.RGB x kleurvariatie per instantie, subsurface,
wind via SimpleGrassWind met VertexColor.A als gewicht = relatieve hoogte, Nanite + ISM) en de instanties
MI_Veg_Wild_Blad en MI_Veg_Wild_Bloem (de materiaalslots van de Blender-assets). Daarna:
  UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script="Tools/Unreal/import_assets.py --filter SM_Veg_"
en setup_landscape_material.py (GRASS-ingangen voor de nieuwe soorten).

Gebruik (editor dicht):
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_wildflowers.py;QUIT_EDITOR"
"""
import unreal

MAT_DIR = "/Game/Exoworld/Shared/Vegetation/Materials"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def recreate(name, factory, cls):
    path = f"{MAT_DIR}/{name}"
    return eal.load_asset(path) if eal.does_asset_exist(path) else tools.create_asset(name, MAT_DIR, cls, factory)


def main():
    mat = recreate("M_EW_FoliageVC", unreal.MaterialFactoryNew(), unreal.Material)
    mel.delete_all_material_expressions(mat)

    def ex(cls, x, y):
        return mel.create_material_expression(mat, cls, x, y)

    vc = ex(unreal.MaterialExpressionVertexColor, -1000, 0)
    pir = ex(unreal.MaterialExpressionPerInstanceRandom, -1000, 200)
    var = ex(unreal.MaterialExpressionScalarParameter, -1000, 280)
    var.set_editor_property("parameter_name", "Variatie"); var.set_editor_property("default_value", 0.18)
    sss_k = ex(unreal.MaterialExpressionVectorParameter, -1000, 360)
    sss_k.set_editor_property("parameter_name", "Doorschijn"); sss_k.set_editor_property("default_value", unreal.LinearColor(0.45, 0.55, 0.3, 1))
    rough = ex(unreal.MaterialExpressionScalarParameter, -1000, 460)
    rough.set_editor_property("parameter_name", "Ruwheid"); rough.set_editor_property("default_value", 0.6)

    # vertexkleur: de generator schrijft sRGB-waarden en de import zet die NIET om naar lineair (gemeten 2026-11-07 met
    # GeometryScript: de waarden in de mesh zijn de sRGB-getallen uit Blender; unlit-opname: struikhei bleek lila).
    # Zonder omzetting werden donkere soorten pastel/wit (struikhei, jeneverbes); felle kleuren (klaproos) vielen minder op.
    # (De eerdere "met pow 2.2 werd struikhei zwart" kwam door de zelfschaduw van de echte normalen, sindsdien opgelost.)
    gam = ex(unreal.MaterialExpressionScalarParameter, -1000, 140)
    gam.set_editor_property("parameter_name", "Gamma"); gam.set_editor_property("default_value", 2.2)
    col = ex(unreal.MaterialExpressionCustom, -650, 100)
    col.set_editor_property("code",
        "float3 c = pow(saturate(VC.rgb), G);\n"
        "float3 k = float3(1.0 + (R - 0.5) * V * 1.2, 1.0 + (R - 0.5) * V * 0.6, 1.0 - (R - 0.5) * V * 0.4);\n"
        "return c * k;")
    col.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ins = []
    for n in ("VC", "R", "V", "G"):
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); ins.append(ci)
    col.set_editor_property("inputs", ins)
    mel.connect_material_expressions(vc, "", col, "VC")
    mel.connect_material_expressions(pir, "", col, "R")
    mel.connect_material_expressions(var, "", col, "V")
    mel.connect_material_expressions(gam, "", col, "G")

    # in een custom node: Multiply van float3 (kleur) met een VectorParameter (float4) compileerde niet
    sss = ex(unreal.MaterialExpressionCustom, -350, 300)
    sss.set_editor_property("code", "return C * K.rgb;")
    sss.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    sins = []
    for n in ("C", "K"):
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); sins.append(ci)
    sss.set_editor_property("inputs", sins)
    mel.connect_material_expressions(col, "", sss, "C"); mel.connect_material_expressions(sss_k, "", sss, "K")

    # wind: eigen wiegen (de SimpleGrassWind-functie gaf via Python een niet-compilerend materiaal: de ingangen van
    # een functieaanroep bestaan pas na het verversen); gewicht = vertex-alfa (0 aan de voet, 1 bovenin)
    wp = ex(unreal.MaterialExpressionWorldPosition, -650, 520)
    tm = ex(unreal.MaterialExpressionTime, -650, 580)
    wi = ex(unreal.MaterialExpressionScalarParameter, -650, 640)
    wi.set_editor_property("parameter_name", "WindSterkte"); wi.set_editor_property("default_value", 6.0)
    wind = ex(unreal.MaterialExpressionCustom, -350, 550)
    wind.set_editor_property("code",
        "float ph = dot(P.xy, float2(0.0021, 0.0017));\n"
        "float s = sin(T * 1.7 + ph) * 0.7 + sin(T * 3.1 + ph * 2.3) * 0.3;\n"
        "return float3(s, s * 0.6, 0) * W * W * K;")
    wind.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    wins = []
    for n in ("P", "T", "W", "K"):
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); wins.append(ci)
    wind.set_editor_property("inputs", wins)
    mel.connect_material_expressions(wp, "", wind, "P")
    mel.connect_material_expressions(tm, "", wind, "T")
    mel.connect_material_expressions(vc, "A", wind, "W")
    mel.connect_material_expressions(wi, "", wind, "K")

    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(sss, "", unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    # Spiegeling + occlusie (2026-11-07): met de normaal bijna omhoog werkt een pol als een horizontale spiegel; bij een
    # schuine blik weerkaatst de lucht en werden donkere soorten (struikhei, jeneverbes) wit/blauwwit in de opnames.
    # Lage spiegeling (F0 ~1%) en occlusie onderin de plant (vertex-alfa = relatieve hoogte) houden de kleur.
    spec = ex(unreal.MaterialExpressionScalarParameter, -1000, 820)
    spec.set_editor_property("parameter_name", "Spiegeling"); spec.set_editor_property("default_value", 0.12)
    mel.connect_material_property(spec, "", unreal.MaterialProperty.MP_SPECULAR)
    ao = ex(unreal.MaterialExpressionCustom, -350, 850)
    ao.set_editor_property("code", "return lerp(0.35, 1.0, saturate(A));")
    ao.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    ci = unreal.CustomInput(); ci.set_editor_property("input_name", "A")
    ao.set_editor_property("inputs", [ci])
    mel.connect_material_expressions(vc, "A", ao, "A")
    mel.connect_material_property(ao, "", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    mel.connect_material_property(wind, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    # Normaal grotendeels omhoog (wereldruimte): dunne takjes/sprieten met echte normalen werden zwart door
    # zelfschaduw en wegdraaiende normalen (struikhei, opname 2026-11-06); zo licht de plant als de bodem
    up = ex(unreal.MaterialExpressionCustom, -350, 700)
    up.set_editor_property("code", "return normalize(float3(0, 0, 1) + N * 0.35);")
    up.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ci = unreal.CustomInput(); ci.set_editor_property("input_name", "N")
    up.set_editor_property("inputs", [ci])
    vn = ex(unreal.MaterialExpressionVertexNormalWS, -650, 700)
    mel.connect_material_expressions(vn, "", up, "N")
    mel.connect_material_property(up, "", unreal.MaterialProperty.MP_NORMAL)
    mat.set_editor_property("tangent_space_normal", False)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    mat.set_editor_property("two_sided", True)
    mat.set_editor_property("used_with_nanite", True)
    mat.set_editor_property("used_with_instanced_static_meshes", True)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)

    # ruwheid 0.6/0.45 -> 0.8/0.7 (2026-11-07, zie Spiegeling): mat blad en bloei, geen glans van de lucht
    for name, r, k in (("MI_Veg_Wild_Blad", 0.8, (0.45, 0.55, 0.3)), ("MI_Veg_Wild_Bloem", 0.7, (0.7, 0.65, 0.55))):
        mi = recreate(name, unreal.MaterialInstanceConstantFactoryNew(), unreal.MaterialInstanceConstant)
        mel.set_material_instance_parent(mi, mat)
        mel.set_material_instance_scalar_parameter_value(mi, "Ruwheid", r)
        mel.set_material_instance_vector_parameter_value(mi, "Doorschijn", unreal.LinearColor(*k, 1))
        eal.save_loaded_asset(mi)
    unreal.log_warning("[EW] wilde flora: M_EW_FoliageVC + MI_Veg_Wild_Blad/Bloem klaar")


main()
