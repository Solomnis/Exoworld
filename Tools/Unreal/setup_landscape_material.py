"""
Landschapsmateriaal voor L_Hattem_1535: vijf bodemlagen (Poly Haven, CC0) gemengd met een maskerkaart.

Bronnen:  Art/Textures/Shared/Landscape/<id>/*  (Tools/Terrain/download_ground_textures.py)
          Art/Terrain/Hattem_1535/landmask_4096.png  (Tools/Terrain/build_hattem_landmask.py)
Masker:   R = modder, G = zand, B = bosgrond, A = pad; gras = de rest.
Uitvoer:  /Game/Exoworld/Shared/Textures/Landscape/..., /Game/Exoworld/Era1500/Materials/M_Landscape_Hattem
          (parameters: Tegelmaat_<laag> in m, Natheid 0..1), toegewezen aan het landschap.

Gebruik (editor):  py "<repo>/Tools/Unreal/setup_landscape_material.py"
"""
import json
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "Art/Textures/Shared/Landscape"
MASK = REPO / "Art/Terrain/Hattem_1535/landmask_4096.png"
TEX_DIR = "/Game/Exoworld/Shared/Textures/Landscape"
MAT_DIR = "/Game/Exoworld/Era1500/Materials"
MAT_NAME = "M_Landscape_Hattem"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
LAND_SIZE_M = (2540.0, 2032.0)
ORDER = ["Gras", "Bosgrond", "Zand", "Pad", "Modder"]          # mengvolgorde (laatste ligt bovenop)
MASK_CHANNEL = {"Bosgrond": "B", "Zand": "G", "Pad": "A", "Modder": "R"}

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
TS = unreal.TextureCompressionSettings


def import_texture(path, dest, kind):
    name = path.stem
    asset_path = f"{dest}/{name}"
    if not eal.does_asset_exist(asset_path):
        task = unreal.AssetImportTask()
        task.filename = str(path)
        task.destination_path = dest
        task.automated = True
        task.save = False
        task.replace_existing = True
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex = eal.load_asset(asset_path)
    if kind == "normal":
        tex.set_editor_property("compression_settings", TS.TC_NORMALMAP)
        tex.set_editor_property("srgb", False)
    elif kind == "masks":
        tex.set_editor_property("compression_settings", TS.TC_MASKS)
        tex.set_editor_property("srgb", False)
    elif kind == "mask_rgba":
        tex.set_editor_property("compression_settings", TS.TC_BC7)
        tex.set_editor_property("srgb", False)
    eal.save_loaded_asset(tex)
    return tex


def expr(mat, cls, x, y):
    return mel.create_material_expression(mat, cls, x, y)


def sampler(mat, tex, uv, x, y, stype):
    s = expr(mat, unreal.MaterialExpressionTextureSample, x, y)
    s.set_editor_property("texture", tex)
    s.set_editor_property("sampler_type", stype)
    s.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
    mel.connect_material_expressions(uv, "", s, "UVs")
    return s


def scalar(mat, name, value, x, y, group="Bodem"):
    p = expr(mat, unreal.MaterialExpressionScalarParameter, x, y)
    p.set_editor_property("parameter_name", name)
    p.set_editor_property("default_value", value)
    p.set_editor_property("group", group)
    return p


def mul(mat, a, b, x, y, a_out="", b_out=""):
    m = expr(mat, unreal.MaterialExpressionMultiply, x, y)
    mel.connect_material_expressions(a, a_out, m, "A")
    mel.connect_material_expressions(b, b_out, m, "B")
    return m


def lerp(mat, a, b, alpha, x, y, a_out="", b_out="", alpha_out=""):
    l = expr(mat, unreal.MaterialExpressionLinearInterpolate, x, y)
    mel.connect_material_expressions(a, a_out, l, "A")
    mel.connect_material_expressions(b, b_out, l, "B")
    mel.connect_material_expressions(alpha, alpha_out, l, "Alpha")
    return l


def build_material(textures, mask_tex, sizes):
    path = f"{MAT_DIR}/{MAT_NAME}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(MAT_NAME, MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())

    coords = expr(mat, unreal.MaterialExpressionLandscapeLayerCoords, -2400, 0)   # 1 eenheid = 1 quad = 1 m
    # masker over het hele landschap
    land = expr(mat, unreal.MaterialExpressionConstant2Vector, -2400, 200)
    land.set_editor_property("r", LAND_SIZE_M[0]); land.set_editor_property("g", LAND_SIZE_M[1])
    div = expr(mat, unreal.MaterialExpressionDivide, -2200, 100)
    mel.connect_material_expressions(coords, "", div, "A")
    mel.connect_material_expressions(land, "", div, "B")
    mask = sampler(mat, mask_tex, div, -2000, 100, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)

    layers = {}
    y = -1600
    for name in ORDER:
        tex = textures[name]
        tile = scalar(mat, f"Tegelmaat_{name}", sizes[name], -2400, y)
        uv = expr(mat, unreal.MaterialExpressionDivide, -2200, y)
        mel.connect_material_expressions(coords, "", uv, "A")
        mel.connect_material_expressions(tile, "", uv, "B")
        diff = sampler(mat, tex["diff"], uv, -1900, y, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
        nor = sampler(mat, tex["nor_dx"], uv, -1900, y + 220, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        arm = sampler(mat, tex["arm"], uv, -1900, y + 440, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
        color = diff
        if name == "Gras":
            # tegen herhaling: dezelfde texture 7,3x groter eroverheen (zachte vlekken in tint en helderheid)
            big = expr(mat, unreal.MaterialExpressionMultiply, -2100, y + 660)
            k = expr(mat, unreal.MaterialExpressionConstant, -2300, y + 700); k.set_editor_property("r", 1.0 / 7.3)
            mel.connect_material_expressions(uv, "", big, "A"); mel.connect_material_expressions(k, "", big, "B")
            macro = sampler(mat, tex["diff"], big, -1900, y + 660, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
            # macro / gemiddelde kleur (lineair 0.329, 0.243, 0.108) = schommeling rond 1; half meewegen
            inv = expr(mat, unreal.MaterialExpressionConstant3Vector, -1700, y + 760)
            inv.set_editor_property("constant", unreal.LinearColor(1 / 0.3294, 1 / 0.2425, 1 / 0.1076, 1))
            ratio = mul(mat, macro, inv, -1600, y + 700)
            varied = mul(mat, diff, ratio, -1500, y + 600)
            half = expr(mat, unreal.MaterialExpressionConstant, -1500, y + 800); half.set_editor_property("r", 0.5)
            color = lerp(mat, diff, varied, half, -1400, y)
            # tint naar een Hollandse weide (de texture is bruin door afgevallen blad)
            tint = expr(mat, unreal.MaterialExpressionVectorParameter, -1500, y + 900)
            tint.set_editor_property("parameter_name", "Tint_Gras")
            tint.set_editor_property("default_value", unreal.LinearColor(0.72, 1.12, 0.62, 1))
            tint.set_editor_property("group", "Bodem")
            tinted = mul(mat, color, tint, -1300, y + 100)
            # verte (50 -> 300 m): naar de gemiddelde kleur, zodat de herhaling verdwijnt
            avg = expr(mat, unreal.MaterialExpressionConstant3Vector, -1500, y + 1000)
            avg.set_editor_property("constant", unreal.LinearColor(0.3294, 0.2425, 0.1076, 1))
            far = mul(mat, avg, tint, -1300, y + 1000)
            depth = expr(mat, unreal.MaterialExpressionPixelDepth, -1500, y + 1100)
            near_c = expr(mat, unreal.MaterialExpressionConstant, -1500, y + 1180); near_c.set_editor_property("r", 5000.0)
            span_c = expr(mat, unreal.MaterialExpressionConstant, -1500, y + 1240); span_c.set_editor_property("r", 25000.0)
            sub = expr(mat, unreal.MaterialExpressionSubtract, -1350, y + 1120)
            mel.connect_material_expressions(depth, "", sub, "A"); mel.connect_material_expressions(near_c, "", sub, "B")
            fdiv = expr(mat, unreal.MaterialExpressionDivide, -1250, y + 1120)
            mel.connect_material_expressions(sub, "", fdiv, "A"); mel.connect_material_expressions(span_c, "", fdiv, "B")
            fade = expr(mat, unreal.MaterialExpressionSaturate, -1150, y + 1120)
            mel.connect_material_expressions(fdiv, "", fade, "")
            color = lerp(mat, tinted, far, fade, -1100, y + 100)
        layers[name] = (color, nor, arm)
        y += 900

    # mengen: gras -> bos -> zand -> pad -> modder
    base, normal, arm = layers["Gras"]
    rough_src, ao_src = (arm, "G"), (arm, "R")
    x = -1200
    for name in ORDER[1:]:
        c, n, a = layers[name]
        ch = MASK_CHANNEL[name]
        base = lerp(mat, base, c, mask, x, -400, alpha_out=ch)
        normal = lerp(mat, normal, n, mask, x, 0, alpha_out=ch)
        rough = lerp(mat, rough_src[0], a, mask, x, 400, a_out=rough_src[1], b_out="G", alpha_out=ch)
        ao = lerp(mat, ao_src[0], a, mask, x, 700, a_out=ao_src[1], b_out="R", alpha_out=ch)
        rough_src, ao_src = (rough, ""), (ao, "")
        x += 220

    # natheid: donkerder en gladder, vooral op modder en paden (plassen waar het masker sterk modder is)
    wet = scalar(mat, "Natheid", 0.0, -400, 1000, "Weer")
    wet_w = expr(mat, unreal.MaterialExpressionAdd, -400, 1150)
    mel.connect_material_expressions(mask, "R", wet_w, "A")
    mel.connect_material_expressions(mask, "A", wet_w, "B")
    sat = expr(mat, unreal.MaterialExpressionSaturate, -250, 1150)
    mel.connect_material_expressions(wet_w, "", sat, "")
    soak = expr(mat, unreal.MaterialExpressionLinearInterpolate, -100, 1100)
    k03 = expr(mat, unreal.MaterialExpressionConstant, -250, 1250); k03.set_editor_property("r", 0.3)
    k1 = expr(mat, unreal.MaterialExpressionConstant, -250, 1300); k1.set_editor_property("r", 1.0)
    mel.connect_material_expressions(k03, "", soak, "A"); mel.connect_material_expressions(k1, "", soak, "B")
    mel.connect_material_expressions(sat, "", soak, "Alpha")
    wet_amount = mul(mat, wet, soak, 50, 1050)
    dark = expr(mat, unreal.MaterialExpressionConstant3Vector, 50, 1250)
    dark.set_editor_property("constant", unreal.LinearColor(0.55, 0.55, 0.55, 1))
    base_wet = mul(mat, base, dark, 200, -300)
    base_final = lerp(mat, base, base_wet, wet_amount, 400, -400)
    smooth = expr(mat, unreal.MaterialExpressionConstant, 200, 500); smooth.set_editor_property("r", 0.12)
    rough_final = lerp(mat, rough_src[0], smooth, wet_amount, 400, 400, a_out=rough_src[1])

    mel.connect_material_property(base_final, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(normal, "", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(rough_final, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(ao_src[0], ao_src[1], unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    return mat


def main():
    sources = json.loads((SRC / "sources.json").read_text(encoding="utf-8"))
    textures, sizes = {}, {}
    for layer, info in sources.items():
        folder = SRC / info["id"]
        dest = f"{TEX_DIR}/{info['id']}"
        textures[layer] = {
            "diff": import_texture(folder / f"{info['id']}_diff_2k.jpg", dest, "color"),
            "nor_dx": import_texture(folder / f"{info['id']}_nor_dx_2k.jpg", dest, "normal"),
            "arm": import_texture(folder / f"{info['id']}_arm_2k.jpg", dest, "masks"),
        }
        sizes[layer] = float(info["size_m"]) * 1.5     # iets groter tegelen: minder herhaling, past bij de korrel
    mask_tex = import_texture(MASK, "/Game/Exoworld/Era1500/Textures", "mask_rgba")
    mat = build_material(textures, mask_tex, sizes)

    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world or world.get_path_name().split(".")[0] != MAP_PATH:
        levels.load_level(MAP_PATH)
    # Alle landschapsdelen (streaming-proxies) laden: anders houden niet-geladen delen materiaalinstanties van
    # het oude materiaal op schijf, en het spel crasht bij het omzetten (SetParentEditorOnly-assert).
    wpl = unreal.WorldPartitionBlueprintLibrary
    descs = wpl.get_actor_descs()
    guids = [d.guid for d in descs if "Landscape" in str(getattr(d, "native_class", ""))]
    if guids:
        wpl.load_actors(guids)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    proxies = [a for a in actors.get_all_level_actors() if isinstance(a, unreal.LandscapeProxy)]
    unreal.log_warning(f"[EW] {len(guids)} landschapsdelen geladen, {len(proxies)} proxies in de wereld")
    lands = [a for a in proxies if isinstance(a, unreal.Landscape)]
    for land in lands:
        land.set_editor_property("landscape_material", mat)
    # de proxies erven het materiaal; markeer ze zodat hun nieuwe materiaalinstanties mee opgeslagen worden
    for proxy in proxies:
        if not isinstance(proxy, unreal.Landscape):
            proxy.set_editor_property("landscape_material", None)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log_warning(f"[EW] landschapsmateriaal {MAT_NAME} klaar en toegewezen aan {len(lands)} landschap(pen)")


main()
