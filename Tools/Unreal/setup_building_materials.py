"""
Bouwmaterialen 1535 in Unreal: hoofdmateriaal M_EW_Surface (kleur/normal/ARM, tegelmaat in m, tint) met een
instantie per oppervlak, en M_EW_GlasInLood (ruitjes van lood, procedureel).

Bronnen:  Art/Textures/Era1500/<naam>/T_<naam>_D/N/ARM.png + tile.json  (Tools/Textures/gen_materials_1535.py)
          Art/Textures/Shared/Bouw/<id>/...  (Tools/Terrain/download_ground_textures.py --bouw, Poly Haven CC0)
Instanties (namen = materiaalslots in Blender): MI_Baksteen_Klein, MI_Baksteen_Groot, MI_Riet, MI_Pannen,
MI_Tufsteen, MI_Leien, MI_Zandsteen, MI_Eiken, MI_Leem, MI_GlasInLood.  Meshes hebben UV's op wereldmaat (1 UV = 1 m).
Weer: bestaat MF_EW_Nat (setup_weather_assets.py), dan hangt die in M_EW_Surface (parameters Natgevoeligheid, NatGlans).

Gebruik (editor):  py "<repo>/Tools/Unreal/setup_building_materials.py"
"""
import json
import runpy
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


# vaste willekeur per huis uit de objectpositie (HLSL, één regel; r = drie getallen 0..1)
HASH = ("float3 r = frac(sin(float3(dot(P.xy, float2(12.9898, 78.233)), dot(P.xy, float2(39.346, 11.135)), "
        "dot(P.xy, float2(73.156, 52.235))) * 0.01) * 43758.5453);")


def expr(mat, cls, x, y):
    return mel.create_material_expression(mat, cls, x, y)


def weer_lib():
    """Functies uit setup_weather_assets.py (nat_aansluiten, mf_bestaat); None als dat niet lukt."""
    try:
        return runpy.run_path(str(Path(__file__).with_name("setup_weather_assets.py")), run_name="ew_weer")
    except Exception as exc:  # noqa: BLE001
        unreal.log_warning(f"[EW] weer-bibliotheek niet geladen ({exc}); materialen blijven droog")
        return None


# natheid per oppervlak: (gevoeligheid = hoeveel donkerder, glans = hoeveel gladder); standaard (1, 1)
NAT = {"Riet": (1.0, 0.25), "Linnen": (0.9, 0.15), "IJzer": (0.15, 0.9), "Leien": (0.6, 1.0), "Pannen": (0.9, 0.9),
       "Eiken": (0.9, 0.6), "Leem": (1.0, 0.5)}


def recreate(name, factory, cls):
    path = f"{MAT_DIR}/{name}"
    if eal.does_asset_exist(path):
        return eal.load_asset(path)
    return tools.create_asset(name, MAT_DIR, cls, factory)


def master_surface(defaults, ruis):
    mat = recreate("M_EW_Surface", unreal.MaterialFactoryNew(), unreal.Material)
    mel.delete_all_material_expressions(mat)
    uv = expr(mat, unreal.MaterialExpressionTextureCoordinate, -1400, 0)
    tx = expr(mat, unreal.MaterialExpressionScalarParameter, -1400, 120); tx.set_editor_property("parameter_name", "TegelX"); tx.set_editor_property("default_value", 1.0)
    ty = expr(mat, unreal.MaterialExpressionScalarParameter, -1400, 200); ty.set_editor_property("parameter_name", "TegelY"); ty.set_editor_property("default_value", 1.0)
    app = expr(mat, unreal.MaterialExpressionAppendVector, -1250, 150)
    mel.connect_material_expressions(tx, "", app, "A"); mel.connect_material_expressions(ty, "", app, "B")
    div0 = expr(mat, unreal.MaterialExpressionDivide, -1100, 50)
    mel.connect_material_expressions(uv, "", div0, "A"); mel.connect_material_expressions(app, "", div0, "B")
    # per huis (objectpositie) een vaste willekeurige verschuiving: bij baksteen/pannen in hele stenen (Module, m),
    # anders vrij; zo heeft elk huis een ander deel van de texture
    obj = expr(mat, unreal.MaterialExpressionObjectPositionWS, -1400, 300)
    mx = expr(mat, unreal.MaterialExpressionScalarParameter, -1400, 380); mx.set_editor_property("parameter_name", "ModuleX"); mx.set_editor_property("default_value", 0.0)
    my = expr(mat, unreal.MaterialExpressionScalarParameter, -1400, 450); my.set_editor_property("parameter_name", "ModuleY"); my.set_editor_property("default_value", 0.0)
    shift = expr(mat, unreal.MaterialExpressionCustom, -950, 150)
    shift.set_editor_property("code", " ".join([
        HASH,
        "float2 off;",
        "off.x = MX > 0 ? floor(r.x * 16.0) * MX / TX : r.x * 7.0;",
        "off.y = MY > 0 ? floor(r.y * 16.0) * MY / TY : r.y * 7.0;",
        "return UV + off;"]))
    shift.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT2)
    ins = []
    for n in ("UV", "P", "MX", "MY", "TX", "TY"):
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); ins.append(ci)
    shift.set_editor_property("inputs", ins)
    for src, n in ((div0, "UV"), (obj, "P"), (mx, "MX"), (my, "MY"), (tx, "TX"), (ty, "TY")):
        mel.connect_material_expressions(src, "", shift, n)
    div = shift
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
    col0 = expr(mat, unreal.MaterialExpressionMultiply, -500, -300)
    mel.connect_material_expressions(samples["Kleur"], "RGB", col0, "A"); mel.connect_material_expressions(tint, "", col0, "B")
    # variatie: tint per huis (+-), vlekken op grote schaal (wereldruis 9 m en 31 m), vuil onderaan de muur
    wpos = expr(mat, unreal.MaterialExpressionWorldPosition, -1400, 900)
    ruis_a = expr(mat, unreal.MaterialExpressionTextureSample, -900, 900); ruis_b = expr(mat, unreal.MaterialExpressionTextureSample, -900, 1100)
    for smp, scale in ((ruis_a, 900.0), (ruis_b, 3100.0)):
        smp.set_editor_property("texture", ruis); smp.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
        smp.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
        m = expr(mat, unreal.MaterialExpressionComponentMask, -1250, 900 if scale < 1000 else 1100)
        m.set_editor_property("r", True); m.set_editor_property("g", True)
        k = expr(mat, unreal.MaterialExpressionConstant, -1250, 980 if scale < 1000 else 1180); k.set_editor_property("r", 1.0 / scale)
        mm = expr(mat, unreal.MaterialExpressionMultiply, -1100, 900 if scale < 1000 else 1100)
        mel.connect_material_expressions(wpos, "", m, ""); mel.connect_material_expressions(m, "", mm, "A"); mel.connect_material_expressions(k, "", mm, "B")
        mel.connect_material_expressions(mm, "", smp, "UVs")
    var_amt = expr(mat, unreal.MaterialExpressionScalarParameter, -900, 1300); var_amt.set_editor_property("parameter_name", "Variatie"); var_amt.set_editor_property("default_value", 1.0)
    vary = expr(mat, unreal.MaterialExpressionCustom, -500, 900)
    vary.set_editor_property("code", " ".join([
        HASH,
        "float3 huis = 1.0 + (r - 0.5) * float3(0.16, 0.12, 0.10) * V;",
        "float vlek = lerp(0.82, 1.12, A.g * 0.5 + B.b * 0.5);",
        "float vuil = 1.0 - 0.28 * saturate(1.0 - (W.z - P.z) / 110.0) * (0.6 + 0.4 * A.r);",
        "return C * huis * lerp(1.0, vlek * vuil, V);"]))
    vary.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ins = []
    for n in ("C", "P", "W", "A", "B", "V"):
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); ins.append(ci)
    vary.set_editor_property("inputs", ins)
    for src, n in ((col0, "C"), (obj, "P"), (wpos, "W"), (ruis_a, "A"), (ruis_b, "B"), (var_amt, "V")):
        mel.connect_material_expressions(src, "", vary, n)
    col = vary
    rmul = expr(mat, unreal.MaterialExpressionScalarParameter, -900, 760); rmul.set_editor_property("parameter_name", "Ruwheid"); rmul.set_editor_property("default_value", 1.0)
    rough = expr(mat, unreal.MaterialExpressionMultiply, -500, 200)
    mel.connect_material_expressions(samples["ARM"], "G", rough, "A"); mel.connect_material_expressions(rmul, "", rough, "B")
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(samples["Normal"], "RGB", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(samples["ARM"], "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    mel.connect_material_property(samples["ARM"], "B", unreal.MaterialProperty.MP_METALLIC)     # metaal (ijzer); anders 0
    # natte oppervlakken (MPC_EW_Weer.Nat): MF_EW_Nat tussen kleur/ruwheid/normal en de uitgangen
    weer = weer_lib()
    if weer and weer["mf_bestaat"]():
        gev = expr(mat, unreal.MaterialExpressionScalarParameter, -200, 1300)
        gev.set_editor_property("parameter_name", "Natgevoeligheid"); gev.set_editor_property("default_value", 1.0)
        gev.set_editor_property("group", "Weer")
        glans = expr(mat, unreal.MaterialExpressionScalarParameter, -200, 1380)
        glans.set_editor_property("parameter_name", "NatGlans"); glans.set_editor_property("default_value", 1.0)
        glans.set_editor_property("group", "Weer")
        weer["nat_aansluiten"](mat, {"Gevoeligheid": (gev, ""), "Glans": (glans, "")}, 0, 0)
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
    # 's nachts kaarslicht achter een deel van de vensters (per cel van 2,5 m willekeurig aan/uit), licht flikkerend.
    # MPC_EW_Weer.Daglicht: 0,06 's nachts .. 1 overdag (UEWTimeWeatherSubsystem).
    mpc = unreal.load_asset("/Game/Exoworld/Shared/Materials/Weer/MPC_EW_Weer")
    day = expr(mat, unreal.MaterialExpressionCollectionParameter, -900, 400)
    day.set_editor_property("collection", mpc); day.set_editor_property("parameter_name", "Daglicht")
    wp = expr(mat, unreal.MaterialExpressionWorldPosition, -900, 500)
    tm = expr(mat, unreal.MaterialExpressionTime, -900, 580)
    chance = expr(mat, unreal.MaterialExpressionScalarParameter, -900, 660)
    chance.set_editor_property("parameter_name", "KansVerlicht"); chance.set_editor_property("default_value", 0.35)
    glow = expr(mat, unreal.MaterialExpressionCustom, -600, 450)
    glow.set_editor_property("code",
        "float night = saturate((0.35 - Day) / 0.25);\n"
        "float2 cell = floor(P.xy / 250.0);\n"
        "float h = frac(sin(dot(cell, float2(12.9898, 78.233))) * 43758.5453);\n"
        "float lit = step(1.0 - Chance, h);\n"
        "float f = 0.85 + 0.15 * sin(T * (5.0 + h * 4.0) + h * 30.0);\n"
        "return float3(1.0, 0.5, 0.16) * (1.0 - Lead) * night * lit * f * 3.0;")
    glow.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    gins = []
    for n in ("Day", "P", "T", "Chance", "Lead"):
        ci2 = unreal.CustomInput(); ci2.set_editor_property("input_name", n); gins.append(ci2)
    glow.set_editor_property("inputs", gins)
    mel.connect_material_expressions(day, "", glow, "Day")
    mel.connect_material_expressions(wp, "", glow, "P")
    mel.connect_material_expressions(tm, "", glow, "T")
    mel.connect_material_expressions(chance, "", glow, "Chance")
    mel.connect_material_expressions(rot, "", glow, "Lead")
    mel.connect_material_property(glow, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(spec, "", unreal.MaterialProperty.MP_SPECULAR)
    mat.set_editor_property("used_with_nanite", True)
    mel.recompile_material(mat); eal.save_loaded_asset(mat)
    return mat


def flame():
    """Vlam van fakkels/kaarsen: onbelicht, additief, gloeiend; onderaan geel-wit, naar boven oranje en doorzichtig,
    met flikkering in de tijd (los van het licht, dat flikkert in UEWFlickerLightComponent)."""
    mat = recreate("M_EW_Vlam", unreal.MaterialFactoryNew(), unreal.Material)
    mel.delete_all_material_expressions(mat)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_ADDITIVE)
    mat.set_editor_property("two_sided", True)
    uv = expr(mat, unreal.MaterialExpressionTextureCoordinate, -900, 0)
    t = expr(mat, unreal.MaterialExpressionTime, -900, 120)
    wp = expr(mat, unreal.MaterialExpressionWorldPosition, -900, 220)
    code = expr(mat, unreal.MaterialExpressionCustom, -600, 0)
    # UV.y = hoogte in m vanaf de voet van het draaiprofiel (props_1535.lathe); vlam van z 2,56 tot 2,92
    code.set_editor_property("code",
        # FBX-import keert V om: 1 - V = hoogte in m
        "float h = saturate(((1.0 - UV.y) - 2.56) / 0.36);\n"
        "float f = 0.8 + 0.2 * sin(T * 13.0 + P.x * 0.05) * sin(T * 7.3 + P.y * 0.05);\n"
        "float3 c = lerp(float3(1.0, 0.6, 0.18), float3(0.9, 0.22, 0.02), h);\n"
        "return c * (1.0 - h * 0.85) * f * Strength;")
    code.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ins = []
    for n in ("UV", "T", "P", "Strength"):
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); ins.append(ci)
    code.set_editor_property("inputs", ins)
    strength = expr(mat, unreal.MaterialExpressionScalarParameter, -900, 320)
    strength.set_editor_property("parameter_name", "Sterkte"); strength.set_editor_property("default_value", 2.5)
    mel.connect_material_expressions(uv, "", code, "UV")
    mel.connect_material_expressions(t, "", code, "T")
    mel.connect_material_expressions(wp, "", code, "P")
    mel.connect_material_expressions(strength, "", code, "Strength")
    mel.connect_material_property(code, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat); eal.save_loaded_asset(mat)
    mi = recreate("MI_Vlam", unreal.MaterialInstanceConstantFactoryNew(), unreal.MaterialInstanceConstant)
    mel.set_material_instance_parent(mi, mat); eal.save_loaded_asset(mi)
    return mat


def world_brick(gen_entry):
    """Baksteen (groot) in wereldprojectie (triplanar) voor geschaalde blokmodel-vormen (muren, poorten, torens,
    kasteel) die nog geen eigen Blender-model hebben; vervangt het roze M_Debug_Brick (visuele review 2026-11-06)."""
    tex, size = gen_entry
    mat = recreate("M_EW_BaksteenWereld", unreal.MaterialFactoryNew(), unreal.Material)
    mel.delete_all_material_expressions(mat)
    wp = expr(mat, unreal.MaterialExpressionWorldPosition, -1200, 0)
    nrm = expr(mat, unreal.MaterialExpressionVertexNormalWS, -1200, 100)
    outs = []
    for i, (key, kind) in enumerate((("D", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),
                                      ("ARM", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS))):
        to = expr(mat, unreal.MaterialExpressionTextureObject, -1200, 220 + i * 120)
        to.set_editor_property("texture", tex[key])
        to.set_editor_property("sampler_type", kind)
        c = expr(mat, unreal.MaterialExpressionCustom, -800, i * 200)
        c.set_editor_property("code",
            "float3 n = abs(N); n /= (n.x + n.y + n.z);\n"
            "float s = 1.0 / (Size * 100.0);\n"
            "float3 a = Tex.Sample(TexSampler, P.yz * s).rgb;\n"
            "float3 b = Tex.Sample(TexSampler, P.xz * s).rgb;\n"
            "float3 c = Tex.Sample(TexSampler, P.xy * s).rgb;\n"
            + ("return a * n.x + b * n.y + c * n.z;" if key == "D" else "return (a * n.x + b * n.y + c * n.z).g;"))
        c.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3 if key == "D"
                              else unreal.CustomMaterialOutputType.CMOT_FLOAT1)
        ins = []
        for n in ("Tex", "P", "N", "Size"):
            ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); ins.append(ci)
        c.set_editor_property("inputs", ins)
        sz = expr(mat, unreal.MaterialExpressionConstant, -1000, 400 + i * 60); sz.set_editor_property("r", float(size[0]))
        mel.connect_material_expressions(to, "", c, "Tex")
        mel.connect_material_expressions(wp, "", c, "P")
        mel.connect_material_expressions(nrm, "", c, "N")
        mel.connect_material_expressions(sz, "", c, "Size")
        outs.append(c)
    mel.connect_material_property(outs[0], "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(outs[1], "", unreal.MaterialProperty.MP_ROUGHNESS)
    mat.set_editor_property("used_with_nanite", True)
    mel.recompile_material(mat); eal.save_loaded_asset(mat)
    return mat


def instance(name, parent, tex, size, tint=(1, 1, 1), rough=1.0, module=(0.0, 0.0), nat=(1.0, 1.0)):
    mi = recreate(name, unreal.MaterialInstanceConstantFactoryNew(), unreal.MaterialInstanceConstant)
    mel.set_material_instance_parent(mi, parent)
    mel.set_material_instance_texture_parameter_value(mi, "Kleur", tex["D"])
    mel.set_material_instance_texture_parameter_value(mi, "Normal", tex["N"])
    mel.set_material_instance_texture_parameter_value(mi, "ARM", tex["ARM"])
    mel.set_material_instance_scalar_parameter_value(mi, "TegelX", size[0])
    mel.set_material_instance_scalar_parameter_value(mi, "TegelY", size[1])
    mel.set_material_instance_scalar_parameter_value(mi, "Ruwheid", rough)
    mel.set_material_instance_scalar_parameter_value(mi, "ModuleX", module[0])
    mel.set_material_instance_scalar_parameter_value(mi, "ModuleY", module[1])
    mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint, 1))
    # bestaan alleen als MF_EW_Nat in het hoofdmateriaal hangt; anders geeft dit stil False
    mel.set_material_instance_scalar_parameter_value(mi, "Natgevoeligheid", nat[0])
    mel.set_material_instance_scalar_parameter_value(mi, "NatGlans", nat[1])
    eal.save_loaded_asset(mi)


def main():
    gen = {}
    for name in ("Baksteen_Klein", "Baksteen_Groot", "Riet", "Pannen", "Tufsteen", "Leien", "Zandsteen", "IJzer", "Aardewerk", "Linnen"):
        folder = GEN / name
        tex = {k: import_texture(folder / f"T_{name}_{k}.png", f"{TEX_DIR}/{name}", kind)
               for k, kind in (("D", "color"), ("N", "normal"), ("ARM", "masks"))}
        gen[name] = (tex, json.loads((folder / "tile.json").read_text(encoding="utf-8"))["size_m"])
    ruis = import_texture(GEN / "Ruis" / "T_Ruis.png", f"{TEX_DIR}/Ruis", "masks")
    master = master_surface(gen["Baksteen_Klein"][0], ruis)
    # verschuiving per huis in hele stenen/pannen (m): strek + voeg, twee lagen; pannen: dekbreedte, latafstand
    modules = {"Baksteen_Klein": (0.24, 0.12), "Baksteen_Groot": (0.30, 0.18), "Pannen": (0.20, 0.28), "Riet": (0.0, 0.0),
               "Tufsteen": (0.0, 0.0), "Leien": (0.0, 2.0 / 14), "Zandsteen": (0.0, 0.0),
               "IJzer": (0.0, 0.0), "Aardewerk": (0.0, 0.0), "Linnen": (0.0, 0.0)}
    for name, (tex, size) in gen.items():
        instance(f"MI_{name}", master, tex, size, module=modules[name], nat=NAT.get(name, (1.0, 1.0)))
    sources = json.loads((BOUW / "sources.json").read_text(encoding="utf-8"))
    for layer, tint in (("Eiken", (0.75, 0.7, 0.65)), ("Leem", (0.78, 0.68, 0.55))):   # eiken donkerder, leem okerkleurig
        info = sources[layer]; folder = BOUW / info["id"]
        tex = {k: import_texture(folder / f"{info['id']}_{short}_2k.jpg", f"{TEX_DIR}/{layer}", kind)
               for k, short, kind in (("D", "diff", "color"), ("N", "nor_dx", "normal"), ("ARM", "arm", "masks"))}
        instance(f"MI_{layer}", master, tex, (info["size_m"], info["size_m"]), tint, nat=NAT.get(layer, (1.0, 1.0)))
    flame()
    world_brick(gen["Baksteen_Groot"])
    glass = glass_lead()
    gi = recreate("MI_GlasInLood", unreal.MaterialInstanceConstantFactoryNew(), unreal.MaterialInstanceConstant)
    mel.set_material_instance_parent(gi, glass); eal.save_loaded_asset(gi)
    unreal.log_warning("[EW] bouwmaterialen klaar: M_EW_Surface + 12 instanties, M_EW_GlasInLood, M_EW_Vlam")


main()
