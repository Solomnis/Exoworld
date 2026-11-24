"""Decal-materialen voor de huizen (roadmap fase 2, huizen v3 stap 4a: decals v1).

Vuil-vlakjes: dunne vlakjes uit de bouwset (SM_Kit_Decal_*, Tools/Blender/generators/kit_houses_1535.py) ~1,5 cm voor de
gevel, met een Modulate-materiaal (onverlicht, vermenigvuldigt wat erachter ligt: alleen donkerder). Per huis komen ze als
instanties mee in AEWModularBuilding. Echte decals (Deferred Decal) verschenen in dit project nergens, zie master().

Maakt:
  /Game/Exoworld/Era1500/Textures/Bouw/Decals/T_Decal_Regen  (uit Art/Textures/Shared/Bouw/decals/regen_atlas.png,
                                                              Tools/Textures/make_decals.py; sRGB, met alfa)
  /Game/Exoworld/Era1500/Materials/M_EW_MeshDecal            (Surface, Modulate, onverlicht; parameters Decal,
                                                              Sterkte, Kleur (vermenigvuldiger))
  /Game/Exoworld/Era1500/Materials/MI_Decal_Regen            (regenstrepen onder vensterdorpels)
Eerst dit draaien, daarna de bouwset importeren (de import zoekt het materiaal op slotnaam MI_Decal_Regen).
Draaien (editor dicht):
    UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_decals.py;QUIT_EDITOR"
"""
import shutil
import tempfile
from pathlib import Path

import unreal

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "Art/Textures/Shared/Bouw/decals"
TEX_DIR = "/Game/Exoworld/Era1500/Textures/Bouw/Decals"
MAT_DIR = "/Game/Exoworld/Era1500/Materials"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

# (instantie, texture-bestand, texture-naam, Sterkte, (ongebruikt))
DECALS = [("MI_Decal_Regen", "regen_atlas.png", "T_Decal_Regen", 1.0, 0.82),
          # decals v2 (2026-11-19, roadmap 4b): roet boven deuren, herstelplekken in baksteen
          ("MI_Decal_Roet", "roet_atlas.png", "T_Decal_Roet", 1.0, 0.0),
          ("MI_Decal_Herstel", "herstel_atlas.png", "T_Decal_Herstel", 1.0, 0.0),
          # set dressing (2026-11-19): vertrapte modder voor de deur (grondvlak, setup_hattem_deco.py)
          ("MI_Decal_Modder", "modder_atlas.png", "T_Decal_Modder", 1.0, 0.0),
          # straatvuil (2026-11-24, visuele review c2): paardenvijgen en vegen (setup_hattem_straatvuil.py)
          ("MI_Decal_Mest", "mest_atlas.png", "T_Decal_Mest", 1.0, 0.0)]
# Belichte, uitgesneden grondlagen (straatvuil): (materiaal, texture-bestand, texture-naam, plas?)
GRONDLAGEN = [("M_EW_GrondStro", "stro_atlas.png", "T_Grond_Stro", False),
              ("M_EW_GrondPlas", "plas_atlas.png", "T_Grond_Plas", True)]
MPC_WEER = "/Game/Exoworld/Shared/Materials/Weer/MPC_EW_Weer"
# Plas: zichtbaar waar de diepte (A) > 1 - (PLAS_MIN + (1 - PLAS_MIN) * Nat): droog alleen de diepste kern
PLAS_MIN = 0.6           # 0,35 gaf droog alleen een kernje dat als steentje leest (2026-11-24)


def import_texture(src, name):
    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp) / f"{name}.png"
        shutil.copyfile(src, dst)
        task = unreal.AssetImportTask()
        task.filename = str(dst); task.destination_path = TEX_DIR
        task.automated = True; task.replace_existing = True; task.save = False
        tools.import_asset_tasks([task])
    tex = eal.load_asset(f"{TEX_DIR}/{name}")
    # lineair: met sRGB kwam de alfa ~4x te zwak binnen (strepen onzichtbaar, 2026-11-19); de kleur rekent het materiaal om
    tex.set_editor_property("srgb", False)
    tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_DEFAULT)
    eal.save_loaded_asset(tex)
    return tex


def expr(mat, cls, x, y):
    return mel.create_material_expression(mat, cls, x, y)


def scalar(mat, name, val, x, y):
    e = expr(mat, unreal.MaterialExpressionScalarParameter, x, y)
    e.set_editor_property("parameter_name", name); e.set_editor_property("default_value", val)
    return e


def master(tex):
    """Vlakje dat de gevel erachter donkerder maakt (Modulate, onverlicht): kleur = lerp(1, Kleur * tex.rgb * 2, a * Sterkte)
    (tot 2: een herstelplek mag ook iets lichter/roder maken, 2026-11-19).
    Eerst als Deferred Decal gebouwd (mesh-decal), maar decals verschenen in dit project nergens (ook geen projectie-
    decal-actor; Substrate + Nanite, 2026-11-19). Modulate werkt altijd en past bij vuil: alleen donkerder, nooit lichter."""
    path = f"{MAT_DIR}/M_EW_MeshDecal"
    mat = eal.load_asset(path) if eal.does_asset_exist(path) else         tools.create_asset("M_EW_MeshDecal", MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(mat)
    mat.set_editor_property("material_domain", unreal.MaterialDomain.MD_SURFACE)
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MODULATE)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    for flag in ("used_with_instanced_static_meshes", "used_with_static_lighting"):
        try:
            mat.set_editor_property(flag, True)
        except Exception:
            pass
    ts = expr(mat, unreal.MaterialExpressionTextureSampleParameter2D, -900, 0)
    ts.set_editor_property("parameter_name", "Decal"); ts.set_editor_property("texture", tex)
    ts.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    kleur = expr(mat, unreal.MaterialExpressionVectorParameter, -900, -200)
    kleur.set_editor_property("parameter_name", "Kleur"); kleur.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    sterkte = scalar(mat, "Sterkte", 1.0, -900, 250)
    cu = expr(mat, unreal.MaterialExpressionCustom, -500, 0)
    cu.set_editor_property("code", "float a = saturate(A * S); float3 c = pow(saturate(T), 2.2); return lerp(float3(1, 1, 1), clamp(c * K * 2.0, 0.0, 2.0), a);")
    cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ins = []
    for n in ("T", "A", "K", "S"):
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); ins.append(ci)
    cu.set_editor_property("inputs", ins)
    # los RGB en A: een uitgang "RGBA" bestaat niet -> T werd RGB met alfa 0 en alles bleef onzichtbaar (2026-11-19)
    mel.connect_material_expressions(ts, "RGB", cu, "T")
    mel.connect_material_expressions(ts, "A", cu, "A")
    mel.connect_material_expressions(kleur, "RGB", cu, "K")
    mel.connect_material_expressions(sterkte, "", cu, "S")
    mel.connect_material_property(cu, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    # naar de camera toe schuiven langs de kijkrichting (beeldpositie blijft gelijk): 3D-baksteen (Nanite-displacement)
    # en de vervorming van de gevel staken op 1,5 cm door het vlakje heen -> roet/regen alleen tussen de stenen (2026-11-19)
    # (CameraVectorWS compileerde niet in de WPO: zelf richting = normalize(camera - punt))
    campos = expr(mat, unreal.MaterialExpressionCameraPositionWS, -800, 300)
    wpos = expr(mat, unreal.MaterialExpressionWorldPosition, -800, 380)
    dif = expr(mat, unreal.MaterialExpressionSubtract, -650, 300)
    mel.connect_material_expressions(campos, "", dif, "A")
    mel.connect_material_expressions(wpos, "", dif, "B")
    cam = expr(mat, unreal.MaterialExpressionNormalize, -500, 300)
    mel.connect_material_expressions(dif, "", cam, "")
    naar = scalar(mat, "NaarCamera", 6.0, -500, 400)
    wpo = expr(mat, unreal.MaterialExpressionMultiply, -250, 300)
    mel.connect_material_expressions(cam, "", wpo, "A")
    mel.connect_material_expressions(naar, "", wpo, "B")
    mel.connect_material_property(wpo, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    st = mel.get_statistics(mat)
    unreal.log_warning(f"[EW] decals: M_EW_MeshDecal Modulate, {st.num_pixel_shader_instructions} PS-instructies")
    return mat


def grondlaag(name, tex, plas):
    """Belicht, uitgesneden vlakje op de grond (stro, plas), 2026-11-24. Kleur = pow(T.rgb, 2.2) (texture lineair
    geïmporteerd, zie import_texture), uitsnede op A. Plas: bijna zwart en spiegelglad (Lumen-reflecties), de uitsnede
    groeit met MPC_EW_Weer.Nat. Ook hier een verschuiving naar de camera (keien steken met de 3D-grond tot ~2 cm uit)."""
    path = f"{MAT_DIR}/{name}"
    mat = eal.load_asset(path) if eal.does_asset_exist(path) else         tools.create_asset(name, MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(mat)
    mat.set_editor_property("material_domain", unreal.MaterialDomain.MD_SURFACE)
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    mat.set_editor_property("opacity_mask_clip_value", 0.5)
    for flag in ("used_with_instanced_static_meshes",):
        mat.set_editor_property(flag, True)
    ts = expr(mat, unreal.MaterialExpressionTextureSampleParameter2D, -900, 0)
    ts.set_editor_property("parameter_name", "Tex"); ts.set_editor_property("texture", tex)
    ts.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    col = expr(mat, unreal.MaterialExpressionCustom, -500, -100)
    col.set_editor_property("code", "return pow(saturate(T), 2.2);")
    col.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ci = unreal.CustomInput(); ci.set_editor_property("input_name", "T"); col.set_editor_property("inputs", [ci])
    mel.connect_material_expressions(ts, "RGB", col, "T")
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    rough = scalar(mat, "Ruwheid", 0.12 if plas else 0.75, -500, 150)   # plas 0,08 las als plastic (verfijnronde 3)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    if plas:
        # water: F0 ~0,02 (specular 0,25 in Unreal); met de standaard 0,5 en een bijna zwarte bodem spiegelde de plas van
        # boven fel blauw als plastic (verfijnronde 3)
        spec = scalar(mat, "Specular", 0.25, -500, 220)
        mel.connect_material_property(spec, "", unreal.MaterialProperty.MP_SPECULAR)
        mpc = eal.load_asset(MPC_WEER)
        nat = expr(mat, unreal.MaterialExpressionCollectionParameter, -900, 250)
        nat.set_editor_property("collection", mpc); nat.set_editor_property("parameter_name", "Nat")
        mask = expr(mat, unreal.MaterialExpressionCustom, -500, 300)
        mask.set_editor_property("code", f"float w = {PLAS_MIN:.2f} + {1 - PLAS_MIN:.2f} * saturate(N);"
                                         " float m = saturate((A - (1.0 - w)) * 5.0 + 0.5);"
                                         # zachte rand via dither (TSR maakt er een overgang van; DitherTemporalAA is in
                                         # Python niet beschikbaar): ruis op schermpositie + frame
                                         " float n = frac(sin(dot(Parameters.SvPosition.xy + View.StateFrameIndexMod8 * 7.13,"
                                         " float2(12.9898, 78.233))) * 43758.5453);"
                                         " return m > n ? 1.0 : 0.0;")
        mask.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
        ins = []
        for n in ("A", "N"):
            c = unreal.CustomInput(); c.set_editor_property("input_name", n); ins.append(c)
        mask.set_editor_property("inputs", ins)
        mel.connect_material_expressions(ts, "A", mask, "A")
        mel.connect_material_expressions(nat, "", mask, "N")
        mel.connect_material_property(mask, "", unreal.MaterialProperty.MP_OPACITY_MASK)
    else:
        mel.connect_material_property(ts, "A", unreal.MaterialProperty.MP_OPACITY_MASK)
    campos = expr(mat, unreal.MaterialExpressionCameraPositionWS, -800, 500)
    wpos = expr(mat, unreal.MaterialExpressionWorldPosition, -800, 580)
    dif = expr(mat, unreal.MaterialExpressionSubtract, -650, 500)
    mel.connect_material_expressions(campos, "", dif, "A"); mel.connect_material_expressions(wpos, "", dif, "B")
    cam = expr(mat, unreal.MaterialExpressionNormalize, -500, 500)
    mel.connect_material_expressions(dif, "", cam, "")
    naar = scalar(mat, "NaarCamera", 4.0, -500, 600)
    wpo = expr(mat, unreal.MaterialExpressionMultiply, -250, 500)
    mel.connect_material_expressions(cam, "", wpo, "A"); mel.connect_material_expressions(naar, "", wpo, "B")
    mel.connect_material_property(wpo, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    return mat


def instance(parent, name, tex, sterkte, ruw):
    path = f"{MAT_DIR}/{name}"
    mi = eal.load_asset(path) if eal.does_asset_exist(path) else \
        tools.create_asset(name, MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", parent)
    mel.set_material_instance_texture_parameter_value(mi, "Decal", tex)
    mel.set_material_instance_scalar_parameter_value(mi, "Sterkte", sterkte)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi)
    return mi


def remove_tests():
    """Proefobjecten van het decal-onderzoek (EW_DecalTest_*) uit L_Hattem_1535 halen (2026-11-19)."""
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.load_level("/Game/Exoworld/Maps/Era1500/L_Hattem_1535")
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("EW_DecalTest")]
    for a in gone:
        eas.destroy_actor(a)
    if gone:
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log_warning(f"[EW] decals: {len(gone)} proefobjecten verwijderd")


def main():
    remove_tests()
    texs = {name: import_texture(SRC / f, tname) for name, f, tname, _, _ in DECALS}
    mat = master(texs[DECALS[0][0]])
    for name, _, _, st, rw in DECALS:
        instance(mat, name, texs[name], st, rw)
    for name, f, tname, plas in GRONDLAGEN:
        grondlaag(name, import_texture(SRC / f, tname), plas)
    unreal.log_warning(f"[EW] decals klaar: M_EW_MeshDecal + {len(DECALS)} instantie(s) + {len(GRONDLAGEN)} grondlagen")


main()
