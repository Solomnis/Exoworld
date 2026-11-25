"""
Weer-assets: Material Parameter Collection, natte oppervlakken en zichtbare regen rond de camera.

Maakt (idempotent):
  /Game/Exoworld/Shared/Materials/Weer/MPC_EW_Weer      scalars Nat, Regen, Sneeuw, Daglicht (gezet door UEWTimeWeatherSubsystem)
  /Game/Exoworld/Shared/Materials/Weer/MF_EW_Nat        natte oppervlakken: donkerder albedo, lagere ruwheid, plassen op
                                                        horizontale vlakken (ingangen Kleur/Ruwheid/Normal/Gevoeligheid/Glans/
                                                        Plassen/NatExtra, uitgangen Kleur/Ruwheid/Normal)
  /Game/Exoworld/Shared/VFX/Weer/M_EW_Regen             doorschijnend (unlit) materiaal met vallende regenstrepen, procedureel
  /Game/Exoworld/Shared/VFX/Weer/MI_EW_Regen_Dichtbij   binnenste koker (r = 3 m), dikke strepen
  /Game/Exoworld/Shared/VFX/Weer/MI_EW_Regen_Ver        buitenste koker (r = 9 m), fijne strepen
  /Game/Exoworld/Shared/VFX/Weer/SM_EW_RegenKoker       kopie van /Engine/BasicShapes/Cylinder (de "regenkoker")
De C++ (UEWTimeWeatherSubsystem) hangt twee kokers om de camera, kantelt ze met de wind en zet de MPC-waarden.

Waarom geen Niagara: het maken/aanpassen van emitters, modules en user parameters is in UE 5.8 niet vanuit Python te
doen (zie het verslag in SESSION_LOG / DECISIONS); de regenkoker is volledig uit dit script te maken.

Natte oppervlakken in onze materialen: setup_building_materials.py (M_EW_Surface) en setup_landscape_material.py
(M_Landscape_Hattem) roepen nat_aansluiten() uit dit script aan wanneer MF_EW_Nat bestaat. Met --materials draait dit
script die twee daarna opnieuw (laadt L_Hattem_1535; duurt even).

Draaien (editor dicht):
    UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_weather_assets.py --materials --quit"
Opties:
    --materials   bouw- en landschapsmateriaal opnieuw maken (met MF_EW_Nat erin)
    --rebuild     MF_EW_Nat opnieuw opbouwen (nieuwe ingang-id's: gebruik dan ook --materials, anders verliezen
                  bestaande aanroepen hun verbindingen)
    --quit        editor sluiten als het klaar is
Als bibliotheek (andere scripts): runpy.run_path(<dit bestand>, run_name="ew_weer")["nat_aansluiten"](mat, {...})
"""
import runpy
import sys
from pathlib import Path

import unreal

HERE = Path(__file__).resolve().parent
MAT_DIR = "/Game/Exoworld/Shared/Materials/Weer"
VFX_DIR = "/Game/Exoworld/Shared/VFX/Weer"
MPC_PATH = f"{MAT_DIR}/MPC_EW_Weer"
MF_PATH = f"{MAT_DIR}/MF_EW_Nat"
RUIS = "/Game/Exoworld/Era1500/Textures/Bouw/Ruis/T_Ruis"     # R/G/B = fijne/middel/grove ruis (setup_building_materials.py)
CYLINDER = "/Engine/BasicShapes/Cylinder"
# MPC-scalars en hun standaardwaarde (bestaande blijven staan; hun id's veranderen dan niet)
MPC_SCALARS = {"Nat": 0.0, "Regen": 0.0, "Sneeuw": 0.0, "Daglicht": 1.0, "Wind": 0.2}   # Wind: 2026-11-25 (doek)

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
MP = unreal.MaterialProperty


# ------------------------------------------------------------------------------------------------ hulpjes
def ensure_dir(path):
    if not eal.does_directory_exist(path):
        eal.make_directory(path)


def load_or_create(path, cls, factory):
    if eal.does_asset_exist(path):
        return eal.load_asset(path), False
    folder, name = path.rsplit("/", 1)
    return tools.create_asset(name, folder, cls, factory), True


def custom(owner, code, out_type, inputs, x, y, desc="", in_function=False):
    """Custom-HLSL-knoop; inputs = lijst namen (verbinden doet de aanroeper)."""
    if in_function:
        c = mel.create_material_expression_in_function(owner, unreal.MaterialExpressionCustom, x, y)
    else:
        c = mel.create_material_expression(owner, unreal.MaterialExpressionCustom, x, y)
    c.set_editor_property("code", code)
    c.set_editor_property("output_type", out_type)
    c.set_editor_property("description", desc)
    ins = []
    for n in inputs:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", n)
        ins.append(ci)
    c.set_editor_property("inputs", ins)
    return c


def connect(a, a_out, b, b_in, what=""):
    if not mel.connect_material_expressions(a, a_out, b, b_in):
        unreal.log_error(f"[EW] weer: verbinding mislukt: {what or b_in}")


def collection_param(owner, mpc, name, x, y, in_function=False):
    if in_function:
        e = mel.create_material_expression_in_function(owner, unreal.MaterialExpressionCollectionParameter, x, y)
    else:
        e = mel.create_material_expression(owner, unreal.MaterialExpressionCollectionParameter, x, y)
    # eerst de collectie, dan de naam: PostEditChangeProperty zoekt daarmee het parameter-id op
    e.set_editor_property("collection", mpc)
    e.set_editor_property("parameter_name", name)
    return e


# ------------------------------------------------------------------------------------------------ MPC
def make_mpc():
    mpc, created = load_or_create(MPC_PATH, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    current = list(mpc.get_editor_property("scalar_parameters"))
    have = {str(p.get_editor_property("parameter_name")) for p in current}
    added = []
    for name, default in MPC_SCALARS.items():
        if name in have:
            continue
        p = unreal.CollectionScalarParameter()          # nieuwe struct krijgt in C++ zelf een nieuw id
        p.set_editor_property("parameter_name", name)
        p.set_editor_property("default_value", default)
        current.append(p)
        added.append(name)
    if added:
        mpc.set_editor_property("scalar_parameters", current)
    eal.save_loaded_asset(mpc)
    unreal.log_warning(f"[EW] weer: MPC_EW_Weer {'aangemaakt' if created else 'bestond'}; toegevoegd: {added or 'niets'}; "
                       f"scalars nu: {[str(n) for n in mpc.get_scalar_parameter_names()]}")
    return mpc


# ------------------------------------------------------------------------------------------------ MF_EW_Nat
# masker: x = natheid, y = natheid * gevoeligheid (donker worden), z = plas (0..1)
NAT_MASK = "\n".join([
    "// Dk = 1 buiten, 0 onder een dak (landlat G/B, 2026-11-25): daar geen natheid, glans of plassen",
    "float n = saturate(max(N, E)) * Dk;",
    "// alleen (bijna) horizontale vlakken krijgen plassen; daken van 45-50 graden niet",
    "float up = saturate((V.z - 0.82) / 0.13);",
    "float h = Ru.g * 0.75 + Ru.r * 0.25;",
    "// plassen groeien met de natheid vanuit de laagste plekken (ruis); pas vanaf ~30% nat",
    "float plas = saturate((h - (1.0 - 0.45 * n)) * 8.0) * up * saturate(P) * saturate(n * 1.6 - 0.45);",
    "return float3(n, n * saturate(G), plas);",
])
# landlat_4096 dekt de hoogtekaart (heightmap.json: RD linksboven 200000, 499732; 2541 x 2033 m); Unreal X = (RD x - 201330)
# * 100, Y = (498760 - RD y) * 100 (cm)
LANDLAT = "/Game/Exoworld/Era1500/Textures/landlat_4096"
DAK_UV = "return float2((W.x * 0.01 + 1330.0) / 2541.0, (W.y * 0.01 + 972.0) / 2033.0);"
DAK_DROOG = "\n".join([
    "float inside = saturate(D.g * 1.5 - 0.25);",
    "float ground = D.b * 2550.0;                       // cm NAP",
    "float up = step(0.3, V.z);",
    "float low = 1.0 - saturate((W.z - ground - 120.0) / 60.0);",
    "return 1.0 - inside * lerp(1.0, low, up);",
])
NAT_COLOR = "\n".join([
    "// natte poreuze oppervlakken worden donkerder (water vult de poriën, Lagarde 2013)",
    "float3 c = C * lerp(1.0, 0.5, M.y);",
    "// in een plas komt het meeste licht uit de spiegeling: de ondergrond is nog donkerder",
    "return lerp(c, C * 0.3, M.z);",
])
NAT_ROUGH = "\n".join([
    "float r = lerp(R, min(R, 0.15), saturate(M.x * Gl));",
    "return lerp(r, 0.03, M.z);",
])
NAT_NORMAL = "return normalize(lerp(Nm, float3(0.0, 0.0, 1.0), M.z));"


def make_nat_function(mpc, rebuild=False):
    mf, created = load_or_create(MF_PATH, unreal.MaterialFunction, unreal.MaterialFunctionFactoryNew())
    if not created and not rebuild:
        unreal.log_warning("[EW] weer: MF_EW_Nat bestaat al (ongewijzigd; --rebuild om opnieuw op te bouwen)")
        return mf
    mel.delete_all_material_expressions_in_function(mf)
    mf.set_editor_property("description", "Exoworld: natte oppervlakken (MPC_EW_Weer.Nat). Donkerder, gladder, plassen op vlakke delen.")
    mf.set_editor_property("expose_to_library", True)

    def fn_input(name, kind, preview, prio, y):
        i = mel.create_material_expression_in_function(mf, unreal.MaterialExpressionFunctionInput, -1400, y)
        i.set_editor_property("input_name", name)
        i.set_editor_property("input_type", kind)
        # Alleen voor de voorvertoning in de editor: nat_aansluiten() verbindt altijd alle ingangen (desnoods met een
        # constante), want FVector4f heeft geen script-velden en de standaardwaarde is via Python niet zeker te zetten.
        try:
            v = unreal.Vector4f()
            for comp, val in zip("xyzw", preview):
                v.set_editor_property(comp, val)
            i.set_editor_property("preview_value", v)
            i.set_editor_property("use_preview_value_as_default", True)
        except Exception as exc:  # noqa: BLE001
            unreal.log(f"[EW] weer: voorbeeldwaarde {name} niet gezet ({exc})")
        i.set_editor_property("sort_priority", prio)
        return i

    FIT = unreal.FunctionInputType
    kleur = fn_input("Kleur", FIT.FUNCTION_INPUT_VECTOR3, (0.5, 0.5, 0.5, 0), 0, -400)
    ruw = fn_input("Ruwheid", FIT.FUNCTION_INPUT_SCALAR, (0.6, 0, 0, 0), 1, -250)
    nrm = fn_input("Normal", FIT.FUNCTION_INPUT_VECTOR3, (0, 0, 1, 0), 2, -100)
    gev = fn_input("Gevoeligheid", FIT.FUNCTION_INPUT_SCALAR, (1, 0, 0, 0), 3, 50)
    glans = fn_input("Glans", FIT.FUNCTION_INPUT_SCALAR, (1, 0, 0, 0), 4, 200)
    plas = fn_input("Plassen", FIT.FUNCTION_INPUT_SCALAR, (1, 0, 0, 0), 5, 350)
    extra = fn_input("NatExtra", FIT.FUNCTION_INPUT_SCALAR, (0, 0, 0, 0), 6, 500)

    nat = collection_param(mf, mpc, "Nat", -1400, 650, in_function=True)
    vn = mel.create_material_expression_in_function(mf, unreal.MaterialExpressionVertexNormalWS, -1400, 750)
    # ruis op ~5 m (wereld-XY); zonder T_Ruis overal 0,5 (dan alleen plassen bij doorweekt)
    ruis_tex = eal.load_asset(RUIS) if eal.does_asset_exist(RUIS) else None
    if ruis_tex:
        wpos = mel.create_material_expression_in_function(mf, unreal.MaterialExpressionWorldPosition, -1400, 850)
        mask = mel.create_material_expression_in_function(mf, unreal.MaterialExpressionComponentMask, -1250, 850)
        mask.set_editor_property("r", True); mask.set_editor_property("g", True)
        k = mel.create_material_expression_in_function(mf, unreal.MaterialExpressionConstant, -1250, 930)
        k.set_editor_property("r", 1.0 / 500.0)
        uv = mel.create_material_expression_in_function(mf, unreal.MaterialExpressionMultiply, -1100, 850)
        connect(wpos, "", mask, "", "ruis wereldpositie")
        connect(mask, "", uv, "A"); connect(k, "", uv, "B")
        ruis = mel.create_material_expression_in_function(mf, unreal.MaterialExpressionTextureSample, -950, 850)
        ruis.set_editor_property("texture", ruis_tex)
        ruis.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
        ruis.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
        connect(uv, "", ruis, "UVs")
        ruis_out = (ruis, "RGB")
    else:
        unreal.log_warning(f"[EW] weer: {RUIS} ontbreekt (eerst setup_building_materials.py); plassen zonder ruis")
        c = mel.create_material_expression_in_function(mf, unreal.MaterialExpressionConstant3Vector, -950, 850)
        c.set_editor_property("constant", unreal.LinearColor(0.5, 0.5, 0.5, 1))
        ruis_out = (c, "")

    CT = unreal.CustomMaterialOutputType
    # onder een dak droog (2026-11-25, regen in een boerderij): landlat (setup_landscape_material.py) G = binnen een
    # gebouwvoetprint, B = maaiveld; wanden en onderkanten binnen droog, naar boven gerichte vlakken alleen laag (vloer)
    lat_tex = eal.load_asset(LANDLAT) if eal.does_asset_exist(LANDLAT) else None
    if lat_tex:
        wp2 = mel.create_material_expression_in_function(mf, unreal.MaterialExpressionWorldPosition, -1400, 1000)
        dak_uv = custom(mf, DAK_UV, CT.CMOT_FLOAT2, ["W"], -1250, 1000, "landlat-uv", in_function=True)
        connect(wp2, "", dak_uv, "W", "dak wereldpositie")
        dak = mel.create_material_expression_in_function(mf, unreal.MaterialExpressionTextureSample, -1100, 1000)
        dak.set_editor_property("texture", lat_tex)
        dak.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        connect(dak_uv, "", dak, "UVs")
        droog = custom(mf, DAK_DROOG, CT.CMOT_FLOAT1, ["D", "W", "V"], -900, 1000, "onder een dak", in_function=True)
        connect(dak, "RGB", droog, "D"); connect(wp2, "", droog, "W"); connect(vn, "", droog, "V")
    else:
        unreal.log_warning(f"[EW] weer: {LANDLAT} ontbreekt (eerst setup_landscape_material.py); geen droogte onder daken")
        droog = mel.create_material_expression_in_function(mf, unreal.MaterialExpressionConstant, -900, 1000)
        droog.set_editor_property("r", 1.0)
    m = custom(mf, NAT_MASK, CT.CMOT_FLOAT3, ["N", "E", "G", "P", "V", "Ru", "Dk"], -700, 400, "nat/donker/plas",
               in_function=True)
    for src, pin in ((nat, "N"), (extra, "E"), (gev, "G"), (plas, "P"), (vn, "V"), (droog, "Dk")):
        connect(src, "", m, pin, f"masker {pin}")
    connect(ruis_out[0], ruis_out[1], m, "Ru", "masker Ru")

    c_col = custom(mf, NAT_COLOR, CT.CMOT_FLOAT3, ["C", "M"], -350, -400, "natte kleur", in_function=True)
    connect(kleur, "", c_col, "C"); connect(m, "", c_col, "M")
    c_rough = custom(mf, NAT_ROUGH, CT.CMOT_FLOAT1, ["R", "M", "Gl"], -350, -200, "natte ruwheid", in_function=True)
    connect(ruw, "", c_rough, "R"); connect(m, "", c_rough, "M"); connect(glans, "", c_rough, "Gl")
    c_nrm = custom(mf, NAT_NORMAL, CT.CMOT_FLOAT3, ["Nm", "M"], -350, 0, "plas = vlak", in_function=True)
    connect(nrm, "", c_nrm, "Nm"); connect(m, "", c_nrm, "M")

    for i, (name, src) in enumerate((("Kleur", c_col), ("Ruwheid", c_rough), ("Normal", c_nrm))):
        o = mel.create_material_expression_in_function(mf, unreal.MaterialExpressionFunctionOutput, 0, -400 + i * 200)
        o.set_editor_property("output_name", name)
        o.set_editor_property("sort_priority", i)
        connect(src, "", o, "", f"uitgang {name}")
    mel.update_material_function(mf)
    eal.save_loaded_asset(mf)
    unreal.log_warning(f"[EW] weer: MF_EW_Nat {'aangemaakt' if created else 'opnieuw opgebouwd'} (ruis: {'T_Ruis' if ruis_tex else 'geen'})")
    return mf


def mf_bestaat():
    return eal.does_asset_exist(MF_PATH)


def nat_aansluiten(mat, extra_inputs=None, x=500, y=0):
    """Zet MF_EW_Nat tussen de bestaande BaseColor/Roughness/Normal-ingangen van `mat`.

    extra_inputs: {"Gevoeligheid"|"Glans"|"Plassen"|"NatExtra": (expressie, uitgangsnaam)}.
    Idempotent: hangt de functie er al in, dan gebeurt er niets. Hercompileren/opslaan doet de aanroeper.
    Geeft True als de functie (nu) in het materiaal hangt.
    """
    if not mf_bestaat():
        unreal.log_warning(f"[EW] weer: MF_EW_Nat ontbreekt; {mat.get_name()} blijft droog (eerst setup_weather_assets.py)")
        return False
    mf = eal.load_asset(MF_PATH)
    base = mel.get_material_property_input_node(mat, MP.MP_BASE_COLOR)
    if isinstance(base, unreal.MaterialExpressionMaterialFunctionCall):
        f = base.get_editor_property("material_function")
        if f and f.get_path_name() == mf.get_path_name():
            unreal.log(f"[EW] weer: {mat.get_name()} heeft MF_EW_Nat al")
            return True
    if base is None:
        unreal.log_warning(f"[EW] weer: {mat.get_name()} heeft geen BaseColor-ingang; niet aangesloten")
        return False
    pins = {}
    for prop, pin in ((MP.MP_BASE_COLOR, "Kleur"), (MP.MP_ROUGHNESS, "Ruwheid"), (MP.MP_NORMAL, "Normal")):
        node = mel.get_material_property_input_node(mat, prop)
        if node is not None:
            pins[pin] = (node, mel.get_material_property_input_node_output_name(mat, prop))
    call = mel.create_material_expression(mat, unreal.MaterialExpressionMaterialFunctionCall, x, y)
    call.set_editor_property("material_function", mf)        # PostEditChange maakt de pinnen aan
    inputs = dict(pins)
    inputs.update(extra_inputs or {})
    # lege ingangen krijgen een constante (niet vertrouwen op de voorbeeldwaarde van de functie-ingang)
    for i, (pin, value) in enumerate((("Ruwheid", 0.6), ("Gevoeligheid", 1.0), ("Glans", 1.0), ("Plassen", 1.0), ("NatExtra", 0.0))):
        if pin not in inputs:
            c = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, x - 200, y + 300 + i * 60)
            c.set_editor_property("r", value)
            inputs[pin] = (c, "")
    if "Normal" not in inputs:
        c = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, x - 200, y + 620)
        c.set_editor_property("constant", unreal.LinearColor(0, 0, 1, 1))
        inputs["Normal"] = (c, "")
    for pin, (node, out) in inputs.items():
        connect(node, out, call, pin, f"{mat.get_name()}: {pin} -> MF_EW_Nat")
    ok = True
    for pin, prop in (("Kleur", MP.MP_BASE_COLOR), ("Ruwheid", MP.MP_ROUGHNESS), ("Normal", MP.MP_NORMAL)):
        ok &= mel.connect_material_property(call, pin, prop)
    unreal.log_warning(f"[EW] weer: MF_EW_Nat in {mat.get_name()} gehangen (ingangen: {sorted(pins)} + "
                       f"{sorted((extra_inputs or {}).keys())}){'' if ok else ' -- NIET alle uitgangen verbonden'}")
    return ok


# ------------------------------------------------------------------------------------------------ regen
# Vallende strepen op de mantel van een cilinder (lokale ruimte, dus onafhankelijk van de schaal).
# P = lokale positie, Mn/Mx = lokale bounds, T = tijd (s), K = kolommen rondom, Rr = rijen over de hoogte,
# L = streeplengte (deel van een rij), S = snelheid (rijen/s), W = halve streepbreedte (deel van een kolom),
# D = dichtheid 0..1 (deel van de kolommen dat regent).
RAIN_CODE = "\n".join([
    "float3 Q = (P - Mn) / max(Mx - Mn, 0.001);",
    "float2 c = Q.xy * 2.0 - 1.0;",
    "float a = atan2(c.y, c.x) * 0.15915494 + 0.5;",
    "float wand = saturate((length(c) - 0.93) * 20.0);      // alleen de mantel, niet de deksels",
    "float rand = saturate(min(Q.z, 1.0 - Q.z) * 6.0);      // boven en onder zacht weg",
    "float som = 0.0;",
    "[unroll] for (int i = 0; i < 3; i++)",
    "{",
    "    float k = floor(K * (1.0 + 0.37 * i));",
    "    float x = a * k + 0.31 * i;",
    "    float kol = fmod(floor(x), k);                        // naadloos rondom",
    "    float fx = frac(x);",
    "    float h1 = frac(sin(kol * 12.9898 + i * 78.233) * 43758.5453);",
    "    float h2 = frac(sin(kol * 39.3468 + i * 11.135) * 24634.6345);",
    "    float h3 = frac(sin(kol * 73.1560 + i * 52.235) * 12345.6789);",
    "    float aan = step(h1, D);",
    "    float y = Q.z * Rr * (0.85 + 0.3 * h3) + T * S * (0.8 + 0.4 * h2) + h3 * 17.0;",
    "    float fy = frac(y);",
    "    float lijn = saturate(1.0 - fy / max(L, 0.01)) * step(fy, L);   // onderkant (voorkant van de druppel) het helderst",
    "    float breed = saturate(1.0 - abs(fx - 0.5) / max(W, 0.001));",
    "    som += aan * lijn * breed * (0.55 + 0.45 * h2);",
    "}",
    "return saturate(som) * wand * rand;",
])
# naam -> (kolommen, rijen, lengte, snelheid, breedte, dekking, helderheid, dichtheid)
RAIN_LAYERS = {
    "MI_EW_Regen_Dichtbij": (260.0, 10.0, 0.22, 4.0, 0.10, 0.35, 0.55, 1.0),
    # Ver: donkerder en dekkender, zodat de strepen ook tegen een lichte lucht te zien zijn (anders leek de regen pas
    # halverwege het scherm te beginnen, gebruiker 2026-11-04). Was (..., 0.25, 0.45, 1.0).
    "MI_EW_Regen_Ver": (520.0, 16.0, 0.30, 6.0, 0.08, 0.45, 0.22, 1.0),
}


def make_rain_material(mpc):
    path = f"{VFX_DIR}/M_EW_Regen"
    mat, _ = load_or_create(path, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(mat)
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property("two_sided", True)        # de camera staat binnen in de koker

    def sp(name, value, x, y):
        p = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, x, y)
        p.set_editor_property("parameter_name", name)
        p.set_editor_property("default_value", value)
        p.set_editor_property("group", "Regen")
        return p

    lp = mel.create_material_expression(mat, unreal.MaterialExpressionLocalPosition, -1400, -300)
    bounds = mel.create_material_expression(mat, unreal.MaterialExpressionObjectLocalBounds, -1400, -150)
    t = mel.create_material_expression(mat, unreal.MaterialExpressionTime, -1400, 0)
    regen = collection_param(mat, mpc, "Regen", -1400, 650)
    dag = collection_param(mat, mpc, "Daglicht", -1400, 750)
    k = sp("Kolommen", 260.0, -1400, 80)
    r = sp("Rijen", 10.0, -1400, 160)
    ln = sp("Lengte", 0.22, -1400, 240)
    s = sp("Snelheid", 4.0, -1400, 320)
    w = sp("Breedte", 0.10, -1400, 400)
    dicht = sp("Dichtheid", 1.0, -1400, 480)
    d = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -1150, 560)
    connect(regen, "", d, "A"); connect(dicht, "", d, "B")

    CT = unreal.CustomMaterialOutputType
    streak = custom(mat, RAIN_CODE, CT.CMOT_FLOAT1, ["P", "Mn", "Mx", "T", "K", "Rr", "L", "S", "W", "D"], -800, 0, "regenstrepen")
    for src, out, pin in ((lp, "XYZ", "P"), (bounds, "Min", "Mn"), (bounds, "Max", "Mx"), (t, "", "T"), (k, "", "K"),
                          (r, "", "Rr"), (ln, "", "L"), (s, "", "S"), (w, "", "W"), (d, "", "D")):
        connect(src, out, streak, pin, f"regen {pin}")

    # dekking: streep * Dekking, zacht weg waar de koker door muren/grond gaat
    dek = sp("Dekking", 0.35, -800, 250)
    op = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -550, 150)
    connect(streak, "", op, "A"); connect(dek, "", op, "B")
    fade = mel.create_material_expression(mat, unreal.MaterialExpressionDepthFade, -350, 150)
    fade.set_editor_property("fade_distance_default", 150.0)
    connect(op, "", fade, "", "dieptevervaging")          # eerste ingang = Opacity

    # kleur: licht blauwgrijs, helderheid t.o.v. het belichte beeld (EyeAdaptationInverse), 's nachts zwak (Daglicht)
    kleur = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -800, -350)
    kleur.set_editor_property("parameter_name", "Kleur")
    kleur.set_editor_property("default_value", unreal.LinearColor(0.72, 0.77, 0.82, 1))
    kleur.set_editor_property("group", "Regen")
    hel = sp("Helderheid", 0.55, -800, -200)
    m1 = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -550, -300)
    connect(kleur, "", m1, "A"); connect(hel, "", m1, "B")
    m2 = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -400, -300)
    connect(m1, "", m2, "A"); connect(dag, "", m2, "B")
    eye = mel.create_material_expression(mat, unreal.MaterialExpressionEyeAdaptationInverse, -200, -300)
    connect(m2, "", eye, "", "belichting")                 # eerste ingang = LightValue

    ok = mel.connect_material_property(eye, "", MP.MP_EMISSIVE_COLOR)
    ok &= mel.connect_material_property(fade, "", MP.MP_OPACITY)
    if not ok:
        unreal.log_error("[EW] weer: M_EW_Regen uitgangen niet verbonden")
    errors = mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    unreal.log_warning(f"[EW] weer: M_EW_Regen klaar{'' if not errors else ' -- compileerfouten: ' + str(list(errors))}")

    for name, (kol, rij, lengte, snel, breed, dekking, helder, dichtheid) in RAIN_LAYERS.items():
        mi, _ = load_or_create(f"{VFX_DIR}/{name}", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, mat)
        # Direct als ScalarParameterValues zetten: set_material_instance_scalar_parameter_value vond de parameters
        # niet vlak na het hercompileren van het moedermateriaal (2026-11-04, alle 16 "niet gezet").
        values = []
        for pname, val in (("Kolommen", kol), ("Rijen", rij), ("Lengte", lengte), ("Snelheid", snel), ("Breedte", breed),
                           ("Dekking", dekking), ("Helderheid", helder), ("Dichtheid", dichtheid)):
            spv = unreal.ScalarParameterValue()
            spv.set_editor_property("parameter_info", unreal.MaterialParameterInfo(pname))
            spv.set_editor_property("parameter_value", val)
            values.append(spv)
        mi.set_editor_property("scalar_parameter_values", values)
        mel.update_material_instance(mi)
        got = {pn: round(mel.get_material_instance_scalar_parameter_value(mi, pn), 3) for pn in ("Kolommen", "Snelheid", "Dichtheid")}
        unreal.log_warning(f"[EW] weer: {name} parameters gezet, controle {got}; materiaal heeft {[str(n) for n in mel.get_scalar_parameter_names(mat)]}")
        eal.save_loaded_asset(mi)
    unreal.log_warning(f"[EW] weer: regeninstanties {list(RAIN_LAYERS)} klaar")
    return mat


def make_rain_mesh():
    dst = f"{VFX_DIR}/SM_EW_RegenKoker"
    if eal.does_asset_exist(dst):
        unreal.log(f"[EW] weer: {dst} bestaat al")
        return eal.load_asset(dst)
    sm = eal.duplicate_asset(CYLINDER, dst)
    if not sm:
        unreal.log_error(f"[EW] weer: kopie {CYLINDER} -> {dst} mislukt")
        return None
    eal.save_loaded_asset(sm)
    unreal.log_warning(f"[EW] weer: {dst} gemaakt (kopie van {CYLINDER}, 100 x 100 cm; de C++ schaalt hem)")
    return sm


# ------------------------------------------------------------------------------------------------ main
def main():
    args = sys.argv[1:]
    unreal.AssetRegistryHelpers.get_asset_registry().wait_for_completion()
    for d in (MAT_DIR, VFX_DIR):
        ensure_dir(d)
    mpc = make_mpc()
    make_nat_function(mpc, rebuild="--rebuild" in args)
    make_rain_material(mpc)
    make_rain_mesh()
    if "--materials" in args:
        # de generatoren bouwen hun materialen opnieuw op en roepen daarbij nat_aansluiten() aan
        for script in ("setup_building_materials.py", "setup_landscape_material.py"):
            unreal.log_warning(f"[EW] weer: {script} opnieuw draaien")
            saved = sys.argv
            sys.argv = [str(HERE / script)]
            try:
                runpy.run_path(str(HERE / script), run_name="__main__")
            finally:
                sys.argv = saved
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log_warning("[EW] weer: setup_weather_assets klaar")
    if "--quit" in args:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


if __name__ != "ew_weer":      # als bibliotheek geladen (run_name="ew_weer") alleen de functies
    main()
