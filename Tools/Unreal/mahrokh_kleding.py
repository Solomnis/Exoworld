"""Kleding van Mahrokh in Unreal (tien versies, 2026-12-03). Na Tools/Blender/kleding/mahrokh_kleding.py.

  py "<repo>/Tools/Unreal/mahrokh_kleding.py" [--wie golnar]      (bewoners v02: per persoon, zie PERSONEN)
  Ronde 4: wie een slot "Zool" heeft, krijgt ook SK_<N>_Schoenen op het onderdeel Feet.
  Ronde 5: M_EW_Weefsel leest de vertexkleur "Slijtage" uit de FBX (stof/vuil = 1 - R, verbleking = 1 - G; wit =
  schoon, dus meshes zonder vertexkleur blijven zoals ze waren); weefsel_slijtage() bouwt het materiaal één keer om
  (als de parameter "Slijtage" nog ontbreekt). Tulbanden hebben een slot Kap (kalotje onder de wikkelslagen).

1. Materiaal M_EW_Stof (kleur + ruwheid, voor skeletal meshes) en MI_Mahrokh_Mantel.
2. SK_Mahrokh_Mantel importeren op het MetaHuman-skelet (oude FBX-importeur, schaal 100: Blender schrijft meters).
3. BP_Mahrokh (kopie van BP_Ada, mahrokh_basis.py): Torso = mantel + sjerp, Legs = hoofddoek, haar (groom) uit.
4. Uiterlijk "Mahrokh" op BP_ThirdPersonCharacter (en BP_EW_NPC als die een eigen lijst heeft), met dezelfde
   retarget-AnimBP als Ada (zelfde skelet). Bestaande nummers blijven gelijk.
Logregels: [EW] mahrokh-kleding: ...
"""
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
FBX = REPO / "Art/Export/Kleding"
WEEFSEL = "/Game/Exoworld/Shared/Materials/M_EW_Weefsel"     # v06: stof met kleurvariatie en fijn weefsel
BORDUUR = "/Game/Exoworld/Shared/Materials/M_EW_Borduur"     # v06: geborduurde band (ruitjes tussen twee randen)
SKEL = "/Game/MetaHumans/Common/Female/Medium/NormalWeight/Body/metahuman_base_skel"
STOF = "/Game/Exoworld/Shared/Materials/M_EW_Stof"
CHAR_BPS = ["/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter", "/Game/Exoworld/Shared/Characters/NPC/BP_EW_NPC"]
LEER = (WEEFSEL, (0.045, 0.026, 0.016), 0.62)
ZOOL = (WEEFSEL, (0.02, 0.015, 0.012), 0.70)              # ronde 4: zool van de eigen schoenen (slot Zool)
# bewoners v02 (2026-12-03): per persoon (zelfde namen als PERSONEN in Tools/Blender/kleding/mahrokh_kleding.py)
PERSONEN = {
    "mahrokh": {"Mantel": (WEEFSEL, (0.10, 0.012, 0.010), 0.88),   # meekraprood
                "Linnen": (WEEFSEL, (0.47, 0.42, 0.33), 0.92),     # ongebleekt linnen (hoofddoek; regisseur v10: niet helwit)
                "Borduur": (BORDUUR, (0.10, 0.012, 0.010), 0.80),  # grond = mantelkleur, draad = Draad (goudgeel)
                "IJzer": (WEEFSEL, (0.05, 0.045, 0.04), 0.45),     # v08: sleutelbos
                "Leer": LEER},                                      # v10: schoenen
    # mannen (bewoners v03): bron BP_Taro (zelfde skelet, eigen retarget), zie BRON
    "yadgar": {"Mantel": (WEEFSEL, (0.02, 0.03, 0.09), 0.88),      # donkerblauwe jas
               "Linnen": (WEEFSEL, (0.70, 0.67, 0.60), 0.92),      # witte sjerp
               "Hemd": (WEEFSEL, (0.66, 0.63, 0.55), 0.95),        # ronde 7: hemd (boord, bef, manchet)
               "Doek": (WEEFSEL, (0.55, 0.51, 0.43), 0.92),        # tulband, gebroken wit (regisseur v10)
               "Kap": (WEEFSEL, (0.03, 0.04, 0.09), 0.95),         # ronde 5: donkerblauw kalotje
               "Leer": (WEEFSEL, (0.03, 0.02, 0.015), 0.60), "Zool": ZOOL},     # ronde 4: donkere schoenen
    "golnar": {"Mantel": (WEEFSEL, (0.022, 0.035, 0.075), 0.88),   # indigo (regisseur v08: minder paars)
               "Linnen": (WEEFSEL, (0.32, 0.22, 0.07), 0.90),      # oker sjerp (gedempt)
               "Doek": (WEEFSEL, (0.46, 0.41, 0.31), 0.92),        # hoofddoek, ongebleekt (regisseur v10: niet helwit)
               "Lijfje": (WEEFSEL, (0.30, 0.20, 0.06), 0.85),      # oker lijfje (gedempt)
               "Leer": LEER},
    # ronde 3 (2026-12-04): de vijf andere mannen (bron Taro); nieuwe slots Riem, Touw, Broek, Streep, Bont
    "hovsep": {"Mantel": (WEEFSEL, (0.09, 0.048, 0.022), 0.90),    # bruine wollen jas (tot halverwege de kuit)
               "Hemd": (WEEFSEL, (0.24, 0.15, 0.05), 0.92),        # ronde 7: arkhalugh, donker oker wol
               "Riem": (WEEFSEL, (0.045, 0.024, 0.012), 0.55),     # leren riem
               "Doek": (WEEFSEL, (0.035, 0.028, 0.024), 0.95),     # arakhchi (ronde 8: gestikte banen)
               "Rand": (BORDUUR, (0.10, 0.012, 0.010), 0.80),      # ronde 8: geborduurde rand van de arakhchi
               "Broek": (WEEFSEL, (0.055, 0.045, 0.035), 0.90),    # donkere broek
               "Leer": (WEEFSEL, (0.06, 0.035, 0.018), 0.60), "Zool": ZOOL},    # ronde 4: bruine laarzen
    "kamran": {"Mantel": (WEEFSEL, (0.20, 0.055, 0.035), 0.92),    # ronde 8: korte nauwe jas, donker meekraprood (#8)
               "Hemd": (WEEFSEL, (0.66, 0.63, 0.55), 0.95),        # ronde 7: hemd
               "Linnen": (WEEFSEL, (0.16, 0.09, 0.04), 0.92),      # ronde 7: doekgordel (donker, verschil met jas, R11)
               "Doek": (WEEFSEL, (0.55, 0.50, 0.40), 0.95),        # ronde 8: lichte tulbanddoek
               "Kap": (WEEFSEL, (0.06, 0.04, 0.03), 0.95),         # ronde 8: donker kalotje
               "Broek": (WEEFSEL, (0.10, 0.085, 0.07), 0.92),      # ronde 8: smalle donkere broek
               "Leer": (WEEFSEL, (0.20, 0.13, 0.07), 0.70), "Zool": ZOOL},      # ronde 4: ongeverfde leren schoenen
    "salim": {"Mantel": (WEEFSEL, (0.62, 0.57, 0.46), 0.90),       # lichte mantel
              "Streep": (WEEFSEL, (0.30, 0.22, 0.13), 0.90),       # strepen (vlakken met eigen slot)
              "Hemd": (WEEFSEL, (0.66, 0.63, 0.55), 0.95),         # ronde 7: hemd
              "Linnen": (WEEFSEL, (0.22, 0.13, 0.06), 0.92),       # bruine reisdoek als sjerp
              "Doek": (WEEFSEL, (0.55, 0.51, 0.43), 0.92),         # tulband, gebroken wit (regisseur v10)
              "Kap": (WEEFSEL, (0.20, 0.11, 0.05), 0.95),          # ronde 5: bruin vilten kalotje
              "Leer": (WEEFSEL, (0.10, 0.045, 0.02), 0.62), "Zool": ZOOL},     # ronde 4: roodbruine schoenen
    "ahmed": {"Mantel": (WEEFSEL, (0.035, 0.058, 0.026), 0.70),    # groene zijden kaftan (dof, regisseur v10)
              "Hemd": (WEEFSEL, (0.70, 0.67, 0.60), 0.92),         # ronde 7: hemd
              "Bont": (WEEFSEL, (0.20, 0.035, 0.025), 0.66),       # ronde 8: mouwband van rode zijde (geen bont: geen bron)
              "Linnen": (WEEFSEL, (0.38, 0.27, 0.06), 0.85),       # gele sjerp (gedempt)
              "Doek": (WEEFSEL, (0.60, 0.57, 0.50), 0.92),         # hoge tulband, gebroken wit (regisseur v10)
              "Kap": (WEEFSEL, (0.22, 0.02, 0.02), 0.80),          # ronde 5: rood kalotje met ribben
              "Leer": (WEEFSEL, (0.42, 0.26, 0.05), 0.55), "Zool": ZOOL},      # ronde 4: gele zachte laarzen
    "jalal": {"Mantel": (WEEFSEL, (0.05, 0.08, 0.14), 0.92),       # indigo (regisseur v09: geen lavendel)
              "Hemd": (WEEFSEL, (0.66, 0.63, 0.55), 0.95),         # ronde 7: hemd
              "Linnen": (WEEFSEL, (0.30, 0.24, 0.14), 0.95),       # ronde 7: doekgordel
              "Doek": (WEEFSEL, (0.50, 0.47, 0.40), 0.92),         # eenvoudige tulband, gebroken wit
              "Kap": (WEEFSEL, (0.40, 0.34, 0.24), 0.95),          # ronde 5: kalotje (nauwelijks zichtbaar)
              "Broek": (WEEFSEL, (0.58, 0.56, 0.50), 0.92),        # wijde lichte broek
              "Leer": (WEEFSEL, (0.07, 0.045, 0.025), 0.65), "Zool": ZOOL},    # ronde 4: bruine schoenen
}
_A = list(__import__("sys").argv)
WIE = _A[_A.index("--wie") + 1] if "--wie" in _A else "mahrokh"
N = WIE.capitalize()
DEST = f"/Game/MetaHumans/{N}/Kleding"
BP = f"/Game/MetaHumans/{N}/BP_{N}"
BRON = "Taro" if WIE in ("yadgar", "hovsep", "kamran", "salim", "ahmed", "jalal") else "Ada"
BRON_BP = f"/Game/MetaHumans/{BRON}/BP_{BRON}"
KLEDING = {f"SK_{N}_Mantel": "Torso",                   # mantel + sjerp (v03)
           f"SK_{N}_Hoofddoek": "Legs"}                 # v03: Legs was vrij (broek valt onder de mantel)
if "Zool" in PERSONEN[WIE]:                             # ronde 4: eigen schoenen/laarzen i.p.v. Taro's sneakers
    KLEDING[f"SK_{N}_Schoenen"] = "Feet"                # (slots Leer + Zool; override van Feet gaat dan leeg)
MATS = {f"MI_{N}_{k}": v for k, v in PERSONEN[WIE].items()}
OVERRIDE = {"Feet": f"MI_{N}_Leer"}                     # v10: Ada's platte schoenen houden, grijs sneakermateriaal weg
LEEG = ()
GEEN_GROOM = ("Hair",)                                   # haar zit onder de hoofddoek
# bewoners v14 (regisseur, bron #14/#15): vrouwen tonen lokken voor het oor onder de doek -> kort haar van Ada.
# v15 in het spel: het krullende haar (Hair_S_Coil) steekt overal door de doek en verbergt hem -> weer uit (HAAR_AAN).
# Nodig: een plat kapsel of haarlokken als losse mesh onder de doek.
HAAR_AAN = False
HAAR = {"mahrokh": ("/Game/MetaHumans/Ada/FemaleHair/Hair/Hair_S_Coil",
                    "/Game/MetaHumans/Ada/FemaleHair/GroomBinding/Hair_S_Coil_f_head_Archetype_Binding"),
        "golnar": ("/Game/MetaHumans/Ada/FemaleHair/Hair/Hair_S_Coil",
                   "/Game/MetaHumans/Ada/FemaleHair/GroomBinding/Hair_S_Coil_f_head_Archetype_Binding")}
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary


def log(m):
    unreal.log_warning(f"[EW] mahrokh-kleding: {m}")


def stof():
    if eal.does_asset_exist(STOF):
        return unreal.load_asset(STOF)
    path, name = STOF.rsplit("/", 1)
    m = tools.create_asset(name, path, unreal.Material, unreal.MaterialFactoryNew())
    k = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -400, 0)
    k.set_editor_property("parameter_name", "Kleur")
    k.set_editor_property("default_value", unreal.LinearColor(0.5, 0.5, 0.5, 1))
    r = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -400, 200)
    r.set_editor_property("parameter_name", "Ruwheid")
    r.set_editor_property("default_value", 0.85)
    mel.connect_material_property(k, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    m.set_editor_property("used_with_skeletal_mesh", True)
    m.set_editor_property("two_sided", True)                 # mouwen en rok: binnenkant soms te zien
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m


# Stof (v06): kleur x zachte vlekken (waarde-ruis op UV), fijn weefsel als normal dat vervaagt waar het te fijn wordt
# (fwidth), zodat het op afstand niet flikkert. Schaal = draden per UV-eenheid (rok: 1 UV ~ 1,1 m omtrek).
CODE_WEEF_KLEUR = (
    "float2 p = uv * 7.0; float2 i = floor(p); float2 f = frac(p); f = f * f * (3.0 - 2.0 * f);"
    " float a = frac(sin(dot(i, float2(12.9898, 78.233))) * 43758.5453);"
    " float b = frac(sin(dot(i + float2(1, 0), float2(12.9898, 78.233))) * 43758.5453);"
    " float c = frac(sin(dot(i + float2(0, 1), float2(12.9898, 78.233))) * 43758.5453);"
    " float d = frac(sin(dot(i + float2(1, 1), float2(12.9898, 78.233))) * 43758.5453);"
    " float n = lerp(lerp(a, b, f.x), lerp(c, d, f.x), f.y);"
    " return kleur * (0.86 + 0.22 * n);")
CODE_WEEF_NORMAAL = (
    "float2 q = uv * schaal; float w = saturate(1.0 - max(fwidth(q.x), fwidth(q.y)) * 1.5);"
    " float sx = cos(q.x * 6.2832) * (0.5 + 0.5 * sin(q.y * 3.1416));"
    " float sy = cos(q.y * 6.2832) * (0.5 + 0.5 * sin(q.x * 3.1416));"
    " return normalize(float3(sx * 0.35 * w, sy * 0.35 * w, 1.0));")
CODE_BORDUUR = (
    "float x = frac(uv.x * 64.0); float y = saturate(uv.y);"
    " float rand = step(y, 0.14) + step(0.86, y);"
    " float d = abs(x - 0.5) * 1.6 + abs(y - 0.5);"
    " float ruit = step(d, 0.30) * step(0.17, d) + step(d, 0.07);"
    " float m = saturate(rand + ruit);"
    " return lerp(grond, draad, m);")


def custom(m, code, ins, out_type, x, y):
    c = mel.create_material_expression(m, unreal.MaterialExpressionCustom, x, y)
    c.set_editor_property("code", code)
    c.set_editor_property("output_type", out_type)
    lst = []
    for n in ins:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", n)
        lst.append(ci)
    c.set_editor_property("inputs", lst)
    return c


def nieuw_materiaal(path):
    if eal.does_asset_exist(path):
        return None
    d, name = path.rsplit("/", 1)
    m = tools.create_asset(name, d, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("used_with_skeletal_mesh", True)
    m.set_editor_property("two_sided", True)
    return m


def param(m, cls, name, val, x, y):
    p = mel.create_material_expression(m, cls, x, y)
    p.set_editor_property("parameter_name", name)
    p.set_editor_property("default_value", val)
    return p


def weefsel_materialen():
    m = nieuw_materiaal(WEEFSEL)
    if m:
        uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 0)
        k = param(m, unreal.MaterialExpressionVectorParameter, "Kleur", unreal.LinearColor(0.5, 0.5, 0.5, 1), -900, 150)
        sc = param(m, unreal.MaterialExpressionScalarParameter, "Schaal", 900.0, -900, 300)
        r = param(m, unreal.MaterialExpressionScalarParameter, "Ruwheid", 0.88, -900, 450)
        ck = custom(m, CODE_WEEF_KLEUR, ("uv", "kleur"), unreal.CustomMaterialOutputType.CMOT_FLOAT3, -500, 0)
        mel.connect_material_expressions(uv, "", ck, "uv")
        mel.connect_material_expressions(k, "", ck, "kleur")
        cn = custom(m, CODE_WEEF_NORMAAL, ("uv", "schaal"), unreal.CustomMaterialOutputType.CMOT_FLOAT3, -500, 250)
        mel.connect_material_expressions(uv, "", cn, "uv")
        mel.connect_material_expressions(sc, "", cn, "schaal")
        mel.connect_material_property(ck, "", unreal.MaterialProperty.MP_BASE_COLOR)
        mel.connect_material_property(cn, "", unreal.MaterialProperty.MP_NORMAL)
        mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
        mel.recompile_material(m)
        eal.save_loaded_asset(m)
        log("M_EW_Weefsel gemaakt")
    m = nieuw_materiaal(BORDUUR)
    if m:
        uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 0)
        g = param(m, unreal.MaterialExpressionVectorParameter, "Kleur", unreal.LinearColor(0.1, 0.012, 0.01, 1), -900, 150)
        dr = param(m, unreal.MaterialExpressionVectorParameter, "Draad", unreal.LinearColor(0.55, 0.36, 0.08, 1), -900, 300)
        r = param(m, unreal.MaterialExpressionScalarParameter, "Ruwheid", 0.8, -900, 450)
        cb = custom(m, CODE_BORDUUR, ("uv", "grond", "draad"), unreal.CustomMaterialOutputType.CMOT_FLOAT3, -500, 0)
        mel.connect_material_expressions(uv, "", cb, "uv")
        mel.connect_material_expressions(g, "", cb, "grond")
        mel.connect_material_expressions(dr, "", cb, "draad")
        mel.connect_material_property(cb, "", unreal.MaterialProperty.MP_BASE_COLOR)
        mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
        mel.recompile_material(m)
        eal.save_loaded_asset(m)
        log("M_EW_Borduur gemaakt")


# Ronde 5 (R9 slijtage): vertexkleur "Slijtage" uit Blender (Tools/Blender/kleding/mahrokh_kleding.py, slijtage()).
# Zelfde formule als slijtage_kleur() daar: eerst verbleken (lichter, minder verzadigd), dan stof (Stofkleur) erover.
CODE_SLIJTAGE = (
    "float stof = saturate((1.0 - vc.r) * sterkte); float verbl = saturate((1.0 - vc.g) * sterkte);"
    " float lum = dot(kleur, float3(0.3, 0.59, 0.11));"
    " float3 vb = lerp(kleur, lum * 1.15 + 0.05, 0.6 * verbl);"
    " return lerp(vb, stofkleur, 0.9 * stof);")
CODE_SLIJTAGE_RUW = "return saturate(ruw + 0.08 * saturate((1.0 - vc.r) * sterkte));"


def weefsel_slijtage(forceer=False):
    """M_EW_Weefsel omzetten naar de versie met slijtage (vertexkleur). Eenmalig: alleen als de parameter "Slijtage"
    nog ontbreekt (of forceer). Alle expressies weg en opnieuw opgebouwd met dezelfde parameternamen (Kleur, Schaal,
    Ruwheid), zodat de bestaande instanties (MI_<Naam>_*) hun waarden houden; nieuw: Stofkleur, Slijtage (sterkte, 1)."""
    m = unreal.load_asset(WEEFSEL)
    if m is None:
        return
    namen = [str(n) for n in mel.get_scalar_parameter_names(m)]
    if "Slijtage" in namen and not forceer:
        return
    mel.delete_all_material_expressions(m)
    uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1200, 0)
    k = param(m, unreal.MaterialExpressionVectorParameter, "Kleur", unreal.LinearColor(0.5, 0.5, 0.5, 1), -1200, 150)
    sc = param(m, unreal.MaterialExpressionScalarParameter, "Schaal", 900.0, -1200, 300)
    r = param(m, unreal.MaterialExpressionScalarParameter, "Ruwheid", 0.88, -1200, 450)
    sk = param(m, unreal.MaterialExpressionVectorParameter, "Stofkleur", unreal.LinearColor(0.36, 0.24, 0.12, 1), -1200, 600)
    st = param(m, unreal.MaterialExpressionScalarParameter, "Slijtage", 1.0, -1200, 750)
    vc = mel.create_material_expression(m, unreal.MaterialExpressionVertexColor, -1200, 900)
    ck = custom(m, CODE_WEEF_KLEUR, ("uv", "kleur"), unreal.CustomMaterialOutputType.CMOT_FLOAT3, -800, 0)
    mel.connect_material_expressions(uv, "", ck, "uv")
    mel.connect_material_expressions(k, "", ck, "kleur")
    cs = custom(m, CODE_SLIJTAGE, ("kleur", "vc", "stofkleur", "sterkte"), unreal.CustomMaterialOutputType.CMOT_FLOAT3,
                -450, 0)
    mel.connect_material_expressions(ck, "", cs, "kleur")
    mel.connect_material_expressions(vc, "", cs, "vc")
    mel.connect_material_expressions(sk, "", cs, "stofkleur")
    mel.connect_material_expressions(st, "", cs, "sterkte")
    cn = custom(m, CODE_WEEF_NORMAAL, ("uv", "schaal"), unreal.CustomMaterialOutputType.CMOT_FLOAT3, -450, 250)
    mel.connect_material_expressions(uv, "", cn, "uv")
    mel.connect_material_expressions(sc, "", cn, "schaal")
    cr = custom(m, CODE_SLIJTAGE_RUW, ("ruw", "vc", "sterkte"), unreal.CustomMaterialOutputType.CMOT_FLOAT1, -450, 450)
    mel.connect_material_expressions(r, "", cr, "ruw")
    mel.connect_material_expressions(vc, "", cr, "vc")
    mel.connect_material_expressions(st, "", cr, "sterkte")
    mel.connect_material_property(cs, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(cn, "", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(cr, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    log("M_EW_Weefsel: slijtage (vertexkleur) toegevoegd")


def instance(name, parent, rgb, rough):
    path = f"{DEST}/{name}"
    if eal.does_asset_exist(path):
        mi = unreal.load_asset(path)
    else:
        mi = tools.create_asset(name, DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, parent)
    mel.set_material_instance_vector_parameter_value(mi, "Kleur", unreal.LinearColor(*rgb, 1))
    mel.set_material_instance_scalar_parameter_value(mi, "Ruwheid", rough)
    eal.save_loaded_asset(mi)
    return mi


def import_mesh(name):
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", True)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("import_animations", False)
    ui.set_editor_property("create_physics_asset", False)
    ui.set_editor_property("skeleton", unreal.load_asset(SKEL))
    sk = ui.get_editor_property("skeletal_mesh_import_data")
    sk.set_editor_property("import_uniform_scale", 1.0)           # Blender schrijft getallen in cm, zonder schaal
    sk.set_editor_property("convert_scene_unit", False)
    sk.set_editor_property("import_morph_targets", False)
    # ronde 5: vertexkleur "Slijtage" uit de FBX overnemen (standaard al zo; expliciet, zodat het zeker meegaat)
    sk.set_editor_property("vertex_color_import_option", unreal.VertexColorImportOption.REPLACE)
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", str(FBX / f"{name}.fbx"))
    t.set_editor_property("destination_path", DEST)
    t.set_editor_property("destination_name", name)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("automated", True)
    t.set_editor_property("save", True)
    t.set_editor_property("options", ui)
    if eal.does_asset_exist(f"{DEST}/{name}"):                    # vervangen hield oude botschaal en slots vast
        eal.delete_asset(f"{DEST}/{name}")
    if eal.does_asset_exist(f"{DEST}/{name}"):
        # ronde 7: wissen lukt niet als de BP de mesh nog gebruikt; dan hield de import de oude slots vast
        # (Kamran/Jalal: nieuw slot Hemd kwam in het oude slot Touw). Oude mesh opzij zetten.
        import time
        oud = f"{DEST}/Oud/{name}_{int(time.time())}"
        eal.rename_asset(f"{DEST}/{name}", oud)
        log(f"{name}: oude mesh opzij gezet ({oud})")
    unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
    try:
        tools.import_asset_tasks([t])
    finally:
        unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 1")
    return unreal.load_asset(f"{DEST}/{name}")


def zet_materiaal(mesh, mis):
    """Per slot het materiaal met dezelfde naam (Blender-materiaalnaam = slotnaam)."""
    mats = []
    for sm in mesh.get_editor_property("materials"):
        slot = str(sm.get_editor_property("material_slot_name"))
        mi = next((m for k, m in mis.items() if k in slot), next(iter(mis.values())))
        n = unreal.SkeletalMaterial()
        n.set_editor_property("material_interface", mi)
        n.set_editor_property("material_slot_name", sm.get_editor_property("material_slot_name"))
        mats.append(n)
    mesh.modify()
    mesh.set_editor_property("materials", mats)
    eal.save_loaded_asset(mesh)


def blueprint(meshes, mis=None):
    if not eal.does_asset_exist(BP):                   # eigen uiterlijk: kopie van Ada (zoals mahrokh_basis.py)
        eal.duplicate_asset(BRON_BP, BP)
        log(f"kopie gemaakt: {BP}")
    bp = unreal.load_asset(BP)
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sdl.get_data(h)
        naam = str(sdl.get_variable_name(d))
        obj = sdl.get_object(d)
        if naam == "Hair" and WIE in HAAR and HAAR_AAN and isinstance(obj, unreal.GroomComponent):
            g, b = HAAR[WIE]
            obj.set_editor_property("groom_asset", unreal.load_asset(g))
            obj.set_editor_property("binding_asset", unreal.load_asset(b))
            log(f"BP_{N}: haar aan ({g.rsplit('/', 1)[1]})")
            continue
        if naam in GEEN_GROOM and isinstance(obj, unreal.GroomComponent):
            obj.set_editor_property("groom_asset", None)
            obj.set_editor_property("binding_asset", None)
            log(f"BP_{N}: groom {naam} uit")
            continue
        if not isinstance(obj, unreal.SkeletalMeshComponent):
            continue
        if mis and naam in OVERRIDE:
            m = obj.get_editor_property("skeletal_mesh_asset")
            k = len(m.get_editor_property("materials")) if m else 1
            obj.set_editor_property("override_materials", [mis[OVERRIDE[naam]]] * k)
            log(f"BP_{N}: {naam} materiaal {OVERRIDE[naam]} ({k} slots)")
        if naam in meshes:
            obj.set_editor_property("skeletal_mesh_asset", meshes[naam])
            # bewoners v02: de kopie van BP_Ada had vaste materialen (blouse/broek) op Torso en Legs; die gingen voor
            # de eigen stof (Golnar werd magenta en grijs). Leeg maken: de mesh brengt zijn eigen materialen mee.
            obj.set_editor_property("override_materials", [])
            log(f"BP_{N}: {naam} = {meshes[naam].get_name()}")
        elif naam in LEEG:
            obj.set_editor_property("skeletal_mesh_asset", None)
            log(f"BP_{N}: {naam} leeg")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    return bp


def uiterlijk(bp):
    for path in CHAR_BPS:
        cbp = unreal.load_asset(path)
        if not cbp:
            continue
        comp = unreal.get_default_object(cbp.generated_class()).get_editor_property("appearance")
        lijst = list(comp.get_editor_property("appearances"))
        namen = [str(a.get_editor_property("name")) for a in lijst]
        if BRON not in namen:
            log(f"{path}: geen {BRON} in de lijst, overgeslagen")
            continue
        ada = lijst[namen.index(BRON)]                 # zelfde retarget-AnimBP als de bron (Ada of Taro)
        a = unreal.EWAppearance()
        a.set_editor_property("name", N)
        a.set_editor_property("actor_class", bp.generated_class())
        a.set_editor_property("body_anim_class", ada.get_editor_property("body_anim_class"))
        a.set_editor_property("body_component_name", ada.get_editor_property("body_component_name"))
        if N in namen:
            lijst[namen.index(N)] = a
        else:
            lijst.append(a)
        comp.set_editor_property("appearances", lijst)
        unreal.BlueprintEditorLibrary.compile_blueprint(cbp)
        eal.save_loaded_asset(cbp, only_if_is_dirty=False)
        log(f"{path.rsplit('/', 1)[1]}: uiterlijk {N} op plek {[str(x.get_editor_property('name')) for x in lijst].index(N)}")


def main():
    weefsel_materialen()
    weefsel_slijtage("--slijtage-opnieuw" in _A)
    mis = {k: instance(k, unreal.load_asset(par), rgb, rough) for k, (par, rgb, rough) in MATS.items()}
    meshes = {}
    for name, slot in KLEDING.items():
        mesh = import_mesh(name)
        if not mesh:
            raise RuntimeError(f"{name}: import mislukt")
        zet_materiaal(mesh, mis)
        n = mesh.get_editor_property("skeleton")
        log(f"{name}: {n.get_name() if n else None}, slots {[str(m.get_editor_property('material_slot_name')) for m in mesh.get_editor_property('materials')]}")
        meshes[slot] = mesh
    uiterlijk(blueprint(meshes, mis))


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
