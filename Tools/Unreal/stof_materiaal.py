"""Echte stof per stofsoort (regisseur bewoners v08: R7 = 0, "alles dezelfde gladde, rubberachtige laag").

M_EW_Weefsel wordt opnieuw opgebouwd met drie textuurparameters (Detail = kleurkaart, alleen de helderheid telt;
Normaal; RuwKaart) uit vrije CC0-scans (ambientCG, `Art/Textures/Shared/Stof/<id>`, niet in git), plus de slijtage
uit ronde 5 (vertexkleur). Dezelfde parameternamen als eerst (Kleur, Schaal, Ruwheid, Stofkleur, Slijtage), zodat
`mahrokh_kleding.py` (die alleen Kleur en Ruwheid zet) de textuurinstellingen van de instanties laat staan.
Daarna krijgt elke MI_<Naam>_<Slot> de juiste stofsoort (wol, linnen, katoen, vilt, zijde, bont, leer).

Gebruik (editor open): py "<repo>/Tools/Unreal/stof_materiaal.py" [--alleen-mi]
"""
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
BRON = REPO / "Art/Textures/Shared/Stof"
TEX = "/Game/Exoworld/Shared/Textures/Stof"
WEEFSEL = "/Game/Exoworld/Shared/Materials/M_EW_Weefsel"
MENSEN = "/Game/MetaHumans"
NAMEN = ["Mahrokh", "Golnar", "Yadgar", "Hovsep", "Kamran", "Salim", "Ahmed", "Jalal"]

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

# soort: (ambientCG-id, tegels per UV (1 UV ~ 1,1 m), detailsterkte, normaalsterkte, ruwheidsfactor)
SOORT = {
    "wol":    ("Fabric031", 4.0, 0.35, 0.45, 1.00),  # v13: zwakker (regisseur: "veren"-lichtstrepen op de zoom)
      # gevlekte grove wol: jassen, mantels
    "linnen": ("Fabric036", 7.0, 0.40, 0.5, 1.00),   # linnenbinding: tunieken, hemden, broeken, sjerpen
    "katoen": ("Fabric001", 3.0, 0.40, 1.2, 1.00),   # gekreukt dun katoen: tulbanden, hoofddoeken
    "vilt":   ("Fabric034", 3.0, 0.50, 0.7, 1.00),   # vilt: kalotjes, muts
    "zijde":  ("Fabric035", 9.0, 0.30, 0.5, 0.55),   # fijn weefsel, lager ruw = lichte glans: Ahmeds kaftan
    "bont":   ("Fabric084", 2.0, 0.60, 1.5, 1.10),   # kort haar: bontrand
    "leer":   ("Leather014", 6.0, 0.80, 2.2, 0.95),  # oud leer met krassen; v12: fijnere, diepere korrel (regisseur: "geen korrel")
}

# kleuren gedempt (regisseur: "Ahmeds groen bijna neon", "Golnar verzadigde blokken")
KLEUR = {("Ahmed", "Mantel"): (0.035, 0.058, 0.026),     # wouw + indigo: dof groen (regisseur v10: "nog fel")
         ("Golnar", "Mantel"): (0.022, 0.035, 0.075),    # indigo, minder paars
         ("Golnar", "Lijfje"): (0.30, 0.20, 0.06),       # oker, minder fel
         ("Golnar", "Linnen"): (0.32, 0.22, 0.07),
         ("Ahmed", "Linnen"): (0.38, 0.27, 0.06)}        # sjerp: gedempt geel


def soort(naam, slot):
    if slot in ("Leer", "Riem", "Zool"):
        return "leer"
    if slot == "Bont":
        return "zijde"                                    # ronde 8: mouwband van zijde (bont geschrapt)
    if slot == "Kap" or (naam == "Hovsep" and slot == "Doek"):
        return "vilt"
    if slot == "Doek" or (slot == "Hemd" and naam != "Hovsep"):
        return "katoen"                                   # v12: hemd ook gekreukt katoen (regisseur: "linnen zonder kreukels")
    if naam == "Hovsep" and slot == "Hemd":
        return "wol"
    if slot in ("Mantel", "Lijfje"):
        if naam == "Ahmed":
            return "zijde"
        if naam in ("Kamran", "Jalal", "Salim"):
            return "linnen"
        return "wol"
    return "linnen"                                       # Linnen, Broek, Streep, Touw, Borduur-grond, IJzer


def log(m):
    unreal.log(f"[EW] stof: {m}")


def importeer(id_, kind):
    """kind: C (kleur, sRGB), N (normaal DX), R (ruwheid, lineair)."""
    naam = f"T_Stof_{id_}_{kind}"
    pad = f"{TEX}/{naam}"
    if eal.does_asset_exist(pad):
        return unreal.load_asset(pad)
    bestand = {"C": "Color", "N": "NormalDX", "R": "Roughness"}[kind]
    f = next((BRON / id_).glob(f"*_{bestand}.jpg"))
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", str(f))
    t.set_editor_property("destination_path", TEX)
    t.set_editor_property("destination_name", naam)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", False)
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(pad)
    if kind == "N":
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_editor_property("srgb", False)
    elif kind == "R":
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        tex.set_editor_property("srgb", False)
    eal.save_loaded_asset(tex)
    return tex


# Gemiddelde helderheid (lineair, zoals de shader de sRGB-kaart leest) van elke kleurkaart, vooraf berekend met PIL
# (de Python van Unreal heeft geen PIL): Detail maakt de kleur dan gemiddeld niet lichter of donkerder.
GEM = {"Fabric001": 0.541, "Fabric019": 0.879, "Fabric031": 0.172, "Fabric034": 0.362, "Fabric035": 0.473,
       "Fabric036": 0.5, "Fabric084": 0.252, "Leather014": 0.046}


def gemiddelde_helderheid(id_):
    return GEM.get(id_, 0.5)


CODE_PATROON = (       # regisseur v10: "Ahmed: zijdepatroon" -> damast toon-op-toon (ruit met binnenruit, ~8 cm)
    "float2 p = frac(uv * float2(14.0, 10.0)); float2 q = abs(p - 0.5);"
    " float d = q.x + q.y * 0.8;"
    " float m = saturate((0.34 - d) * 40.0) - saturate((0.27 - d) * 40.0) + saturate((0.12 - d) * 40.0);"
    " return kleur * (1.0 + 0.28 * sterkte * saturate(m));")
CODE_KLEUR = (
    "float l = dot(detail, float3(0.299, 0.587, 0.114)) / max(gem, 0.02);"
    " return kleur * lerp(1.0, clamp(l, 0.3, 1.8), sterkte);")
CODE_NORMAAL = (
    "float3 n = normaal * 2.0 - 1.0; n.xy *= sterkte; return normalize(n);")
# slijtage (ronde 5): R = 1 - stof, G = 1 - verbleking
CODE_SLIJTAGE = (       # zelfde als ronde 5 (mahrokh_kleding.py), verbleking iets zwakker (0,45 i.p.v. 0,6)
    "float stof = saturate((1.0 - vc.r) * sterkte); float verbl = saturate((1.0 - vc.g) * sterkte);"
    " float lum = dot(kleur, float3(0.3, 0.59, 0.11));"
    " float3 vb = lerp(kleur, kleur * 1.3 + lum * 0.1 + 0.02, 0.45 * verbl);"   # v10: zelfde tint lichter (rood werd roze)
    " return lerp(vb, stofkleur, 0.9 * stof);")
CODE_RUW = (
    "float stof = saturate((1.0 - vc.r) * sterkte); return saturate(ruw * (0.85 + 0.3 * kaart) + 0.08 * stof);")


def custom(m, code, ins, out, x, y):
    c = mel.create_material_expression(m, unreal.MaterialExpressionCustom, x, y)
    c.set_editor_property("code", code)
    c.set_editor_property("output_type", out)
    lst = []
    for n in ins:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", n)
        lst.append(ci)
    c.set_editor_property("inputs", lst)
    return c


def param(m, cls, name, val, x, y):
    p = mel.create_material_expression(m, cls, x, y)
    p.set_editor_property("parameter_name", name)
    p.set_editor_property("default_value", val)
    return p


def tex_param(m, name, tex, sampler, uv, x, y):
    p = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, x, y)
    p.set_editor_property("parameter_name", name)
    p.set_editor_property("texture", tex)
    p.set_editor_property("sampler_type", sampler)
    mel.connect_material_expressions(uv, "", p, "UVs")
    return p


def bouw_weefsel():
    m = unreal.load_asset(WEEFSEL)
    std = SOORT["linnen"][0]
    tc, tn, tr = importeer(std, "C"), importeer(std, "N"), importeer(std, "R")
    mel.delete_all_material_expressions(m)
    F3, F1 = unreal.CustomMaterialOutputType.CMOT_FLOAT3, unreal.CustomMaterialOutputType.CMOT_FLOAT1
    S, V = unreal.MaterialExpressionScalarParameter, unreal.MaterialExpressionVectorParameter
    uv0 = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1600, 0)
    tegel = param(m, S, "Tegel", SOORT["linnen"][1], -1600, 120)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -1400, 60)
    mel.connect_material_expressions(uv0, "", mul, "A")
    mel.connect_material_expressions(tegel, "", mul, "B")
    detail = tex_param(m, "Detail", tc, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, mul, -1150, -200)
    normaal = tex_param(m, "Normaal", tn, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, mul, -1150, 150)
    ruwk = tex_param(m, "RuwKaart", tr, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, mul, -1150, 500)
    k = param(m, V, "Kleur", unreal.LinearColor(0.5, 0.5, 0.5, 1), -1150, -450)
    gem = param(m, S, "DetailGem", 0.5, -1150, -350)
    dst = param(m, S, "DetailSterkte", SOORT["linnen"][2], -1150, -300)
    nst = param(m, S, "NormaalSterkte", SOORT["linnen"][3], -1150, 350)
    r = param(m, S, "Ruwheid", 0.88, -1150, 700)
    sk = param(m, V, "Stofkleur", unreal.LinearColor(0.36, 0.24, 0.12, 1), -1150, 800)
    st = param(m, S, "Slijtage", 1.0, -1150, 900)
    vc = mel.create_material_expression(m, unreal.MaterialExpressionVertexColor, -1150, 1000)
    ck = custom(m, CODE_KLEUR, ("kleur", "detail", "gem", "sterkte"), F3, -800, -300)
    for a, b in ((k, "kleur"), (detail, "detail"), (gem, "gem"), (dst, "sterkte")):
        mel.connect_material_expressions(a, "RGB" if a is detail else "", ck, b)
    pat = param(m, S, "Patroon", 0.0, -800, -450)
    cp = custom(m, CODE_PATROON, ("kleur", "uv", "sterkte"), F3, -620, -300)
    mel.connect_material_expressions(ck, "", cp, "kleur")
    mel.connect_material_expressions(uv0, "", cp, "uv")
    mel.connect_material_expressions(pat, "", cp, "sterkte")
    cs = custom(m, CODE_SLIJTAGE, ("kleur", "vc", "stofkleur", "sterkte"), F3, -450, -300)
    mel.connect_material_expressions(cp, "", cs, "kleur")
    mel.connect_material_expressions(vc, "", cs, "vc")
    mel.connect_material_expressions(sk, "", cs, "stofkleur")
    mel.connect_material_expressions(st, "", cs, "sterkte")
    cn = custom(m, CODE_NORMAAL, ("normaal", "sterkte"), F3, -450, 150)
    mel.connect_material_expressions(normaal, "RGB", cn, "normaal")
    mel.connect_material_expressions(nst, "", cn, "sterkte")
    cr = custom(m, CODE_RUW, ("ruw", "kaart", "vc", "sterkte"), F1, -450, 500)
    mel.connect_material_expressions(r, "", cr, "ruw")
    mel.connect_material_expressions(ruwk, "R", cr, "kaart")
    mel.connect_material_expressions(vc, "", cr, "vc")
    mel.connect_material_expressions(st, "", cr, "sterkte")
    mel.connect_material_property(cs, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(cn, "", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(cr, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    log("M_EW_Weefsel opnieuw gebouwd met Detail/Normaal/RuwKaart (+ slijtage)")


def zet_instanties():
    gem = {}
    teller = 0
    for naam in NAMEN:
        pad = f"{MENSEN}/{naam}/Kleding"
        for a in eal.list_assets(pad, recursive=False):
            a = a.split(".")[0]
            kort = a.rsplit("/", 1)[1]
            if not kort.startswith(f"MI_{naam}_"):
                continue
            mi = unreal.load_asset(a)
            if not isinstance(mi, unreal.MaterialInstanceConstant):
                continue
            ouder = mi.get_editor_property("parent")
            if ouder is None or ouder.get_path_name().split(".")[0] != WEEFSEL:
                continue                                  # Borduur e.d. niet
            slot = kort[len(f"MI_{naam}_"):]
            s = soort(naam, slot)
            id_, tegel, dst, nst, rf = SOORT[s]
            if id_ not in gem:
                gem[id_] = gemiddelde_helderheid(id_)
            mel.set_material_instance_texture_parameter_value(mi, "Detail", importeer(id_, "C"))
            mel.set_material_instance_texture_parameter_value(mi, "Normaal", importeer(id_, "N"))
            mel.set_material_instance_texture_parameter_value(mi, "RuwKaart", importeer(id_, "R"))
            mel.set_material_instance_scalar_parameter_value(mi, "Tegel", tegel * (3.0 if slot == "Touw" else 1.0))
            mel.set_material_instance_scalar_parameter_value(mi, "DetailGem", gem[id_])
            mel.set_material_instance_scalar_parameter_value(mi, "DetailSterkte", dst)
            mel.set_material_instance_scalar_parameter_value(mi, "NormaalSterkte", nst)
            ruw = mel.get_material_instance_scalar_parameter_value(mi, "Ruwheid")
            mel.set_material_instance_scalar_parameter_value(mi, "Patroon", 1.0 if s == "zijde" and slot == "Mantel" else 0.0)
            if s == "zijde":
                ruw = 0.80                                # v13: nog matter (glansvlek borst/schouder)
            mel.set_material_instance_scalar_parameter_value(mi, "Ruwheid", min(1.0, ruw * rf))
            if (naam, slot) in KLEUR:
                mel.set_material_instance_vector_parameter_value(mi, "Kleur", unreal.LinearColor(*KLEUR[(naam, slot)], 1))
            eal.save_loaded_asset(mi)
            teller += 1
            log(f"{kort}: {s}")
    log(f"{teller} instanties ingesteld")


def main():
    if "--alleen-mi" not in sys.argv:
        bouw_weefsel()
    zet_instanties()
    log("klaar")


main()
