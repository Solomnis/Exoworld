"""
Bouwmaterialen 1535 in Unreal: hoofdmateriaal M_EW_Surface (kleur/normal/ARM, tegelmaat in m, tint) met een
instantie per oppervlak, en M_EW_GlasInLood (ruitjes van lood, procedureel).

Bronnen:  Art/Textures/Era1500/<naam>/T_<naam>_D/N/ARM.png + tile.json  (Tools/Textures/gen_materials_1535.py)
          Art/Textures/Shared/Bouw/<id>/... + sources.json  (Tools/Textures/download_building_textures.py, Poly Haven CC0)
Instanties (namen = materiaalslots in Blender): MI_Baksteen_Klein, MI_Baksteen_Groot, MI_Riet, MI_Pannen,
MI_Tufsteen, MI_Leien, MI_Zandsteen, MI_Eiken, MI_Leem, MI_GlasInLood, en sinds v3 MI_Eikenbalk en MI_Kalk
(texturen: Tools/Textures/gen_trim_1535.py).  Meshes hebben UV's op wereldmaat (1 UV = 1 m).
Weer: bestaat MF_EW_Nat (setup_weather_assets.py), dan hangt die in M_EW_Surface (parameters Natgevoeligheid, NatGlans).

Texturen v2 (2026-11-07): fotoscans (Poly Haven, 2K) voor eiken, leem, riet, pannen, leien en zandsteen (sources.json,
rol -> id); baksteen blijft ons eigen staand verband (gen_materials_1535.py) met het steenoppervlak uit een fotoscan.
Ontbreekt een fotoscan, dan valt de instantie terug op de gegenereerde texture.

Verwering v2 (2026-11-07), afspraak met hattem_houses.py: vertexkleur (lineair geschreven in Blender)
    R = vuil/vocht onderaan + regenstrepen, G = mos/algen, B = roet, A = ouderdom per huis.
  - Static switch `GebruikVerwering` (groep Verwering): standaard UIT in M_EW_Surface; dit script zet hem AAN op de
    gebouwinstanties (niet op IJzer/Aardewerk/Linnen). Uit = exact het oude materiaal (geen extra shaderkosten).
  - Wit-regel: alle vier kanalen >= 0,985 (een mesh zonder vertexkleur levert in Unreal (1,1,1,1)) = géén verwering.
    Een huis haalt die waarde nooit: A (ouderdom) is 0,2-0,9. Zo worden kerk, poort, boerderij en rekwisieten (zonder
    vertexkleur) nooit vies, ook als iemand de switch per ongeluk aanzet.
  - `VerweringGamma` (standaard 2,2): ew_pipeline.py exporteert FBX met Blenders standaard colors_type='SRGB'; Unreal
    zet de 8-bitswaarde ongewijzigd in de vertexbuffer, dus het materiaal krijgt sRGB-gecodeerde getallen. 2,2 maakt ze
    weer lineair (zoals in Blender geschreven). Exporteert de pipeline ooit LINEAR, zet dan VerweringGamma op 1.
  - Vuil = donkerder/bruiner + ruwer (opgebroken met verticale strepen), mos = groenbruin, begint in de holtes (lage AO
    van de texture: voegen, tussen pannen) en op naar boven gerichte vlakken, roet = zwart en mat, ouderdom = ontkleuring
    en vlekkerigheid. Natte delen: de natgevoeligheid stijgt met vuil/mos (MF_EW_Nat blijft gewoon werken).
  - Werkt met Nanite (alleen pixelshader, geen WPO).

Gebruik (editor):  py "<repo>/Tools/Unreal/setup_building_materials.py"
"""
import json
import runpy
from pathlib import Path

import sys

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
    elif kind == "disp":                       # displacement: grijs zonder blokcompressie (geen traptreden)
        tex.set_editor_property("compression_settings", TS.TC_GRAYSCALE); tex.set_editor_property("srgb", False)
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
       "Eiken": (0.9, 0.6), "Leem": (1.0, 0.5), "Eikenbalk": (0.9, 0.6), "Kalk": (1.0, 0.4),
       "Schors": (1.0, 0.4), "Kopshout": (1.0, 0.5)}


# --- verwering (HLSL voor Custom-knopen; ingangen zie verwering()) -------------------------------------------------
# VC = vertexkleur RGB, VA = alfa, AO = texture-AO, Nw = normaal (wereld), Nf = ruis in UV (~1,7 m; r/g/b = fijn/middel/grof),
# Ns = ruis in verticale strepen (UV x 0,45 m, y 5 m), S/Kv/Km/Kr = sterktes, Gam = gamma van de vertexkleur.
VERWERING_BASIS = "\n".join([
    "float4 v = float4(VC.rgb, VA);",
    "// wit-regel: geen vertexkleur in de mesh = (1,1,1,1) = geen verwering",
    "float wit = step(0.985, min(min(v.r, v.g), min(v.b, v.a)));",
    "float k = (1.0 - wit) * S;",
    "v = exp2(Gam * log2(max(saturate(v), 1e-5)));",
    "// shaders v2 (2026-11-19): holte uit de displacement-hoogtekaart (voegen, pannendalen): alleen waar Diepte > 0",
    "float cavh = Hd > 0.01 ? saturate((Hm - Hh) * 3.5) : 0.0;",
    "float cav = max(saturate((1.0 - AO) * 2.5), cavh);",
    "float up = saturate(Nw.z);",
    "float vuil = saturate((v.r * (0.7 + 0.6 * Ns.r) - (1.0 - Nf.g) * 0.2) * 1.5 + cavh * (0.25 + 0.35 * v.a)) * k * Kv;",
    "// mos vlekkerig en hooguit ~60%: eerste versie maakte hele noordelijke dakvlakken helgroen (opname 2026-11-07)",
    "float mos = saturate((v.g * (0.25 + 0.9 * cav + 0.15 * up) - (1.0 - Nf.r) * 0.75) * 1.8) * 0.6 * k * Km;",
    "float roet = saturate((v.b * (0.75 + 0.5 * Nf.g) - 0.08) * 1.5) * k * Kr;",
    "float oud = saturate(v.a) * k;",
])
VERWERING_KLEUR = VERWERING_BASIS + "\n" + "\n".join([
    "float3 c = C;",
    "float l = dot(c, float3(0.3, 0.59, 0.11));",
    "c = lerp(c, l * float3(1.04, 1.0, 0.92), saturate(oud * 0.4));      // ontkleuring",
    "c *= 1.0 + (Nf.b - 0.5) * 0.4 * oud;                                   // vlekkerig",
    "c = lerp(c, c * float3(0.40, 0.34, 0.27) + float3(0.020, 0.016, 0.011), vuil);   // donkerder, bruiner (modder)",
    "c *= 1.0 - 0.22 * cavh * (1.0 - wit);                                  // diepe voegen vangen minder licht",
    "c = lerp(c, MK.rgb * (0.65 + 0.7 * Nf.g), mos);",
    "c = lerp(c, RK.rgb * (0.75 + 0.5 * Nf.r), roet);",
    "// vochtrand (roadmap 4b, 2026-11-19): opstijgend vocht tot een grillige lijn (vuil-kanaal R van de voet; strepen",
    "// onder vensters komen niet boven 0,45), daaronder donkerder, net erboven een vlekkerige witte zoutrand. Alleen muren.",
    "float muur = saturate(1.0 - abs(Nw.z) * 3.0) * k * Kd;",
    "float lijn = 0.6 + (Nf.r - 0.5) * 0.3 + (Ns.b - 0.5) * 0.08;",
    "float dv = v.r - lijn;",
    "float nat = saturate(dv * 14.0) * muur;",
    "float zout = saturate(1.0 - abs(dv + 0.035) * 22.0) * saturate((Ns.g - 0.3) * 1.5) * muur;",
    "c *= 1.0 - 0.3 * nat;",
    "c = lerp(c, float3(0.42, 0.41, 0.38), zout * 0.3);   // v2: 0,55 was van dichtbij witte krabbels (spel)",
    "return max(c, 0.0);",
])
VERWERING_RUWHEID = VERWERING_BASIS + "\n" + "\n".join([
    "float r = R;",
    "r = lerp(r, saturate(r * 1.1 + 0.08), vuil);",
    "r = lerp(r, 0.96, mos);",
    "r = lerp(r, 0.93, roet);",
    "return saturate(r + 0.04 * oud);",
])
VERWERING_NAT = VERWERING_BASIS + "\nreturn G * (1.0 + 0.6 * vuil + 0.4 * mos + 0.5 * Kd * k * saturate((v.r - 0.6) * 10.0));"
VERWERING_INGANGEN = ("VC", "VA", "AO", "Nw", "Nf", "Ns", "S", "Kv", "Km", "Kr", "Gam", "MK", "RK", "Hh", "Hm", "Hd", "Kd")
# AO met de holtes uit de hoogtekaart (zonder verwering-switch: geldt ook voor rekwisieten met een hoogtekaart)
AO_HOLTE = "return AO * (Hd > 0.01 ? 1.0 - 0.35 * saturate((Hm - Hh) * 3.5) : 1.0);"


def custom_node(mat, code, out_type, inputs, x, y, desc=""):
    """Custom-HLSL-knoop; inputs = [(naam, expressie, uitgang)]. Meldt mislukte verbindingen."""
    c = expr(mat, unreal.MaterialExpressionCustom, x, y)
    c.set_editor_property("code", code)
    c.set_editor_property("output_type", out_type)
    c.set_editor_property("description", desc)
    cis = []
    for n, _, _ in inputs:
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); cis.append(ci)
    c.set_editor_property("inputs", cis)
    for n, e, o in inputs:
        if not mel.connect_material_expressions(e, o, c, n):
            unreal.log_error(f"[EW] verwering: verbinding {desc}.{n} mislukt")
    return c


def static_switch(mat, true_src, false_src, x, y, true_out="", false_out=""):
    """StaticSwitchParameter 'GebruikVerwering' (alle knopen met deze naam delen één waarde per instantie)."""
    sw = expr(mat, unreal.MaterialExpressionStaticSwitchParameter, x, y)
    sw.set_editor_property("parameter_name", "GebruikVerwering")
    sw.set_editor_property("default_value", False)
    sw.set_editor_property("group", "Verwering")
    ok = mel.connect_material_expressions(true_src, true_out, sw, "True")
    ok &= mel.connect_material_expressions(false_src, false_out, sw, "False")
    if not ok:
        unreal.log_error("[EW] verwering: static switch niet (helemaal) verbonden")
    return sw


def verwering(mat, uv, ao_src, ruis):
    """Maakt de gedeelde ingangen voor de verwering. Geeft een lijst [(naam, expressie, uitgang)] voor custom_node()."""
    def sp(name, value, y, group="Verwering"):
        e = expr(mat, unreal.MaterialExpressionScalarParameter, -900, y)
        e.set_editor_property("parameter_name", name); e.set_editor_property("default_value", value)
        e.set_editor_property("group", group)
        return e

    def vp(name, rgb, y):
        e = expr(mat, unreal.MaterialExpressionVectorParameter, -900, y)
        e.set_editor_property("parameter_name", name)
        e.set_editor_property("default_value", unreal.LinearColor(*rgb, 1))
        e.set_editor_property("group", "Verwering")
        return e

    def ruis_uv(sx, sy, y):
        k = expr(mat, unreal.MaterialExpressionConstant2Vector, -1250, y + 60)
        k.set_editor_property("r", 1.0 / sx); k.set_editor_property("g", 1.0 / sy)
        m = expr(mat, unreal.MaterialExpressionMultiply, -1100, y)
        mel.connect_material_expressions(uv, "", m, "A"); mel.connect_material_expressions(k, "", m, "B")
        s = expr(mat, unreal.MaterialExpressionTextureSample, -950, y)
        s.set_editor_property("texture", ruis)
        s.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
        s.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
        mel.connect_material_expressions(m, "", s, "UVs")
        return s

    vc = expr(mat, unreal.MaterialExpressionVertexColor, -900, 1600)
    nw = expr(mat, unreal.MaterialExpressionVertexNormalWS, -900, 1700)
    nf = ruis_uv(1.7, 1.7, 1800)            # vlekken (mos, vuil, ouderdom)
    ns = ruis_uv(0.45, 5.0, 1950)           # verticale strepen (regen langs de gevel)
    # mos (lineair): donker groenbruin; roet: bijna zwart
    return [("VC", vc, ""), ("VA", vc, "A"), ("AO", ao_src[0], ao_src[1]), ("Nw", nw, ""), ("Nf", nf, "RGB"),
            ("Ns", ns, "RGB"), ("S", sp("Verwering", 1.0, 2100), ""), ("Kv", sp("Verwering_Vuil", 1.0, 2170), ""),
            ("Km", sp("Verwering_Mos", 1.0, 2240), ""), ("Kr", sp("Verwering_Roet", 1.0, 2310), ""),
            ("Gam", sp("VerweringGamma", 2.2, 2380), ""), ("MK", vp("MosKleur", (0.045, 0.062, 0.022), 2450), ""),
            ("RK", vp("RoetKleur", (0.018, 0.016, 0.015), 2550), ""),
            # vochtrand: standaard uit, aan op de muurinstanties (VOCHT)
            ("Kd", sp("Verwering_Vocht", 0.0, 2650), "")]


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
        "return UV + off + float2(0.0, SV);"]))
    shift.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT2)
    ins = []
    # VerschuifV (in UV-eenheden): de FBX-import keert V om als 1 - v in meters, dus een trim sheet van 2 m schuift een
    # half blad; MI_ZandsteenTrim zet 0,5 terug (2026-11-19, roadmap 4c)
    sv = expr(mat, unreal.MaterialExpressionScalarParameter, -1400, 520); sv.set_editor_property("parameter_name", "VerschuifV"); sv.set_editor_property("default_value", 0.0)
    for n in ("UV", "P", "MX", "MY", "TX", "TY", "SV"):
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); ins.append(ci)
    shift.set_editor_property("inputs", ins)
    for src, n in ((div0, "UV"), (obj, "P"), (mx, "MX"), (my, "MY"), (tx, "TX"), (ty, "TY"), (sv, "SV")):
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
    # verwering uit de vertexkleur (zie de kop van dit bestand); achter een static switch, zodat instanties zonder
    # verwering (rekwisieten) precies het oude, goedkopere materiaal houden
    CT = unreal.CustomMaterialOutputType
    # 3D-oppervlak (2026-11-18, gebruiker: bakstenen "meer 3d ... alsof iedere steen een eigen mesh is"): Nanite-
    # tessellation met displacement uit 'Hoogte' (T_<naam>_Disp, Tools/Textures/make_displacement.py). 'Diepte' 0 = plat
    # (standaard; alle instanties zonder hoogtekaart blijven zoals ze waren), 1 = volle diepte. Center DISP_CENTER ligt op de
    # steenkop: stenen blijven op de muur, alleen de voegen en putjes gaan naar binnen (tot ~DISP_CM).
    hs = expr(mat, unreal.MaterialExpressionTextureSampleParameter2D, -900, 2300)
    hs.set_editor_property("parameter_name", "Hoogte")
    hs.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
    hs.set_editor_property("texture", defaults["H"])                     # grijswaarde-texture (sampler moet passen)
    mel.connect_material_expressions(div, "", hs, "UVs")
    diepte = expr(mat, unreal.MaterialExpressionScalarParameter, -900, 2550)
    diepte.set_editor_property("parameter_name", "Diepte"); diepte.set_editor_property("default_value", 0.0)
    # uit = DISP_CENTER + (Hoogte - Midden) * Diepte: 'Midden' = de waarde in de hoogtekaart die op het muurvlak blijft
    # (per materiaal anders: steenkop bij baksteen, gemiddelde bij zandsteen, pannenrug bij pannen)
    mid = expr(mat, unreal.MaterialExpressionScalarParameter, -900, 2650)
    mid.set_editor_property("parameter_name", "DiepteMidden"); mid.set_editor_property("default_value", DISP_CENTER)
    w_in = verwering(mat, uv, (samples["ARM"], "R"), ruis) + [("Hh", hs, "R"), ("Hm", mid, ""), ("Hd", diepte, "")]
    w_col = custom_node(mat, VERWERING_KLEUR, CT.CMOT_FLOAT3, [("C", col, "")] + w_in, -300, 1600, "verwering kleur")
    w_rough = custom_node(mat, VERWERING_RUWHEID, CT.CMOT_FLOAT1, [("R", rough, "")] + w_in, -300, 1800,
                          "verwering ruwheid")
    col = static_switch(mat, w_col, col, -100, -300)
    rough = static_switch(mat, w_rough, rough, -100, 200)
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(samples["Normal"], "RGB", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    ao = custom_node(mat, AO_HOLTE, CT.CMOT_FLOAT1, [("AO", samples["ARM"], "R"), ("Hh", hs, "R"), ("Hm", mid, ""),
                                                      ("Hd", diepte, "")], -300, 2200, "AO met holtes")
    mel.connect_material_property(ao, "", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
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
        # met verwering: vuile/bemoste delen worden sneller nat (alleen als GebruikVerwering aan staat)
        w_gev = custom_node(mat, VERWERING_NAT, CT.CMOT_FLOAT1, [("G", gev, "")] + w_in, -300, 2000, "verwering nat")
        gev_sw = static_switch(mat, w_gev, gev, -100, 1300)
        weer["nat_aansluiten"](mat, {"Gevoeligheid": (gev_sw, ""), "Glans": (glans, "")}, 200, 0)
    # DiepteMinNz: alleen verplaatsen waar de normaal minstens zo veel omhoog wijst (daken: niet de zijkanten van het
    # pakket, anders golft de dakrand; gezien 2026-11-19 bij de pannen). -1 = overal (muren).
    minnz = expr(mat, unreal.MaterialExpressionScalarParameter, -900, 2750)
    minnz.set_editor_property("parameter_name", "DiepteMinNz"); minnz.set_editor_property("default_value", -1.0)
    # DiepteMaxNz: alleen waar de normaal hoogstens zo veel omhoog/omlaag wijst (muren: niet de bovenkant van een
    # topgevel of muur, daar golfde de uitgerekte baksteenkaart als een wit lint; gezien 2026-11-19). 2 = overal.
    maxnz = expr(mat, unreal.MaterialExpressionScalarParameter, -900, 2950)
    maxnz.set_editor_property("parameter_name", "DiepteMaxNz"); maxnz.set_editor_property("default_value", 2.0)
    nrm = expr(mat, unreal.MaterialExpressionVertexNormalWS, -900, 2850)
    disp = custom_node(mat, " ".join([
        "float m = MinNz <= -0.99 ? 1.0 : saturate((N.z - MinNz) * 20.0);",
        "m *= MaxNz >= 1.5 ? 1.0 : saturate((MaxNz - abs(N.z)) * 20.0);",
        f"return {DISP_CENTER} + (H - Mid) * D * m;"]), unreal.CustomMaterialOutputType.CMOT_FLOAT1,
        [("H", hs, "R"), ("Mid", mid, ""), ("D", diepte, ""), ("N", nrm, ""), ("MinNz", minnz, ""),
         ("MaxNz", maxnz, "")], -550, 2450, "displacement")
    # MP_Displacement is in Python verborgen -> C++-hulp in ExoworldEditor
    if not unreal.EWEditorBlueprintLibrary.connect_material_displacement(mat, disp, 0):
        unreal.log_error("[EW] M_EW_Surface: displacement niet aangesloten")
    # Wapperen (2026-11-25, roadmap "Wind op doek"): golvende World Position Offset voor doek (luifels, laken, was). Statische
    # schakelaar, standaard uit (andere instanties: geen WPO, geen kosten). Gewicht = UV1.x ("Wapper" uit market_1535.sheet:
    # 0 aan de vaste randen, 1 in het midden), sterkte uit MPC_EW_Weer.Wind.
    wmpc = eal.load_asset("/Game/Exoworld/Shared/Materials/Weer/MPC_EW_Weer")
    tc1 = expr(mat, unreal.MaterialExpressionTextureCoordinate, -900, 3200)
    tc1.set_editor_property("coordinate_index", 1)
    wp = expr(mat, unreal.MaterialExpressionWorldPosition, -900, 3300)
    tijd = expr(mat, unreal.MaterialExpressionTime, -900, 3400)
    amp = expr(mat, unreal.MaterialExpressionScalarParameter, -900, 3500)
    amp.set_editor_property("parameter_name", "WapperAmp"); amp.set_editor_property("default_value", 6.0)
    amp.set_editor_property("group", "Wapperen")
    wind_in = [("M", tc1, ""), ("WP", wp, ""), ("T", tijd, ""), ("A", amp, "")]
    if wmpc:
        wnd = expr(mat, unreal.MaterialExpressionCollectionParameter, -900, 3600)
        wnd.set_editor_property("collection", wmpc); wnd.set_editor_property("parameter_name", "Wind")
        wind_in.append(("W", wnd, ""))
    else:
        wnd = expr(mat, unreal.MaterialExpressionConstant, -900, 3600); wnd.set_editor_property("r", 0.2)
        wind_in.append(("W", wnd, ""))
    wpo = custom_node(mat, " ".join([
        "float3 p = WP * 0.01;",
        "float f = 1.6 + 3.0 * W;",
        "float s = sin(T * f + dot(p.xy, float2(1.3, 0.9))) + 0.5 * sin(T * f * 2.3 + dot(p.xy, float2(-2.1, 1.7)));",
        "float k = 0.6 * sin(T * f * 1.4 + dot(p.xy, float2(0.7, -1.9)));",
        "return float3(k, 0.5 * k, s) * saturate(M.x) * A * (0.25 + 1.5 * W);"]),
        unreal.CustomMaterialOutputType.CMOT_FLOAT3, wind_in, -550, 3300, "wapperen")
    nul = expr(mat, unreal.MaterialExpressionConstant3Vector, -550, 3500)
    wsw = expr(mat, unreal.MaterialExpressionStaticSwitchParameter, -300, 3300)
    wsw.set_editor_property("parameter_name", "Wapperen"); wsw.set_editor_property("default_value", False)
    wsw.set_editor_property("group", "Wapperen")
    if not (mel.connect_material_expressions(wpo, "", wsw, "True") and mel.connect_material_expressions(nul, "", wsw, "False")):
        unreal.log_error("[EW] M_EW_Surface: schakelaar Wapperen niet verbonden")
    mel.connect_material_property(wsw, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    mat.set_editor_property("enable_tessellation", True)
    sc = unreal.DisplacementScaling(); sc.set_editor_property("magnitude", DISP_CM); sc.set_editor_property("center", DISP_CENTER)
    mat.set_editor_property("displacement_scaling", sc)
    mat.set_editor_property("enable_displacement_fade", True)   # ver weg (klein in beeld) plat: kost dan niets
    mat.set_editor_property("used_with_nanite", True)
    # 2026-11-22: knotwilgen (MI_Schors) staan als instanties in de strooicellen; zonder deze vlag toont het spel het
    # standaardmateriaal (dambord, log: "missing usage flag InstancedStaticMeshes")
    mat.set_editor_property("used_with_instanced_static_meshes", True)
    mel.recompile_material(mat); eal.save_loaded_asset(mat)
    return mat


DISP_CM = 1.6          # cm: volle diepte van displacement (voeg ~1,2 cm diep)
DISP_CENTER = 0.85     # waarde in de hoogtekaart die op het muurvlak blijft (steenkop)
# 3D-oppervlak per instantie: naam -> (Midden, Diepte). Uitslag = (hoogte - Midden) * Diepte * DISP_CM.
# Baksteen (2026-11-18, getest in het spel: Diepte 1 = voegen 1,4 cm, nauwelijks te zien; 8 = 11 cm, veel te veel;
# 2 = voegen ~2,7 cm diep, steenkop ~0,5 cm oneffen). Tufsteen/zandsteen/pannen/leien: verdeling van de hoogtekaart
# (zie SESSION_LOG sessie 32). Gegenereerde texturen: T_<naam>_Disp.png (make_displacement.py); fotoscans: <id>_disp_2k.jpg.
DISP = {"Baksteen_Klein": (0.85, 2.0), "Baksteen_Groot": (0.85, 2.0), "Tufsteen": (0.88, 2.0),
        "Zandsteen": (0.64, 0.8), "ZandsteenTrim": (0.64, 0.8), "Pannen": (0.65, 2.0), "Leien": (0.55, 0.8)}
# daken: alleen de dakvlakken (normaal-z >= MinNz + 0,05; dakhelling 46-60 graden -> 0,5-0,69), niet de afschuining en de
# zijkant van het pakket (met 0,3 golfde de dakrand mee, 2026-11-19)
DISP_MIN_NZ = {"Pannen": 0.45, "Leien": 0.45}
# muren: alleen (bijna) verticale vlakken (|normaal-z| <= MaxNz - 0,05), niet de bovenkant van muren en topgevels
DISP_MAX_NZ = {"Baksteen_Klein": 0.4, "Baksteen_Groot": 0.4, "Tufsteen": 0.4}
DISP_NAMES = tuple(DISP)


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
    # shaders v2 (2026-11-19): per ruit (cel van ~9 cm in wereldruimte) een eigen kleurzweem (groen/geel/grijs) en glans
    # (0,03-0,2): de weerspiegeling breekt vlekkerig zoals bij handgeblazen glas. h.x/h.y = toeval per cel.
    gwp = expr(mat, unreal.MaterialExpressionWorldPosition, -1200, -350)
    gvar = expr(mat, unreal.MaterialExpressionCustom, -950, -330)
    gvar.set_editor_property("code", " ".join([
        "float3 cell = floor(P / 9.0);",
        "float2 h = frac(sin(float2(dot(cell, float3(12.9898, 78.233, 37.719)), dot(cell, float3(39.346, 11.135, 83.155))))"
        " * 43758.5453);",
        "float3 tint = lerp(float3(0.85, 1.05, 0.9), float3(1.12, 1.08, 0.82), h.x) * lerp(0.8, 1.2, h.y);",
        "return float4(G * tint, lerp(0.03, 0.2, h.y * h.y));"]))
    gvar.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT4)
    gins = []
    for n in ("P", "G"):
        ci0 = unreal.CustomInput(); ci0.set_editor_property("input_name", n); gins.append(ci0)
    gvar.set_editor_property("inputs", gins)
    mel.connect_material_expressions(gwp, "", gvar, "P"); mel.connect_material_expressions(glass, "", gvar, "G")
    gcol = expr(mat, unreal.MaterialExpressionComponentMask, -780, -330)
    gcol.set_editor_property("r", True); gcol.set_editor_property("g", True); gcol.set_editor_property("b", True)
    mel.connect_material_expressions(gvar, "", gcol, "")
    grgh = expr(mat, unreal.MaterialExpressionComponentMask, -780, 60)
    grgh.set_editor_property("a", True)
    mel.connect_material_expressions(gvar, "", grgh, "")
    lead = expr(mat, unreal.MaterialExpressionConstant3Vector, -700, -100); lead.set_editor_property("constant", unreal.LinearColor(0.035, 0.035, 0.04, 1))
    col = expr(mat, unreal.MaterialExpressionLinearInterpolate, -400, -150)
    mel.connect_material_expressions(gcol, "", col, "A"); mel.connect_material_expressions(lead, "", col, "B"); mel.connect_material_expressions(rot, "", col, "Alpha")
    r_g = expr(mat, unreal.MaterialExpressionConstant, -700, 100); r_g.set_editor_property("r", 0.05)
    r_l = expr(mat, unreal.MaterialExpressionConstant, -700, 180); r_l.set_editor_property("r", 0.55)
    rough = expr(mat, unreal.MaterialExpressionLinearInterpolate, -400, 120)
    mel.connect_material_expressions(grgh, "", rough, "A"); mel.connect_material_expressions(r_l, "", rough, "B"); mel.connect_material_expressions(rot, "", rough, "Alpha")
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
    # Doorzicht (2026-11-27, feedback 7 "ik kan nog niet door de ramen naar buiten kijken"): de ramen zitten in Nanite-
    # meshes, en Nanite kent geen translucent; wel Masked. Het glas valt met een tijdelijk dithermasker (TSR middelt dat
    # tot halfdoorzichtig) voor een deel weg, het lood blijft dicht. Doorzicht 0 = dicht glas, 1 = alleen lood.
    see = expr(mat, unreal.MaterialExpressionScalarParameter, -700, 760)
    see.set_editor_property("parameter_name", "Doorzicht"); see.set_editor_property("default_value", 0.5)
    keep = expr(mat, unreal.MaterialExpressionOneMinus, -550, 760)
    mel.connect_material_expressions(see, "", keep, "")
    # eigen tijdelijke dither (MaterialExpressionDitherTemporalAA zit niet in Python): interleaved gradient noise op de
    # schermpositie, elke frame verschoven -> TSR middelt het tot een egale halfdoorzichtigheid
    dith = expr(mat, unreal.MaterialExpressionCustom, -400, 760)
    dith.set_editor_property("code",
        "float2 p = Parameters.SvPosition.xy;\n"
        "float n = frac(52.9829189 * frac(dot(p, float2(0.06711056, 0.00583715))) + View.StateFrameIndexMod8 * 0.61803);\n"
        "return n < A ? 1.0 : 0.0;")
    dith.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    cia = unreal.CustomInput(); cia.set_editor_property("input_name", "A")
    dith.set_editor_property("inputs", [cia])
    mel.connect_material_expressions(keep, "", dith, "A")
    one = expr(mat, unreal.MaterialExpressionConstant, -400, 860); one.set_editor_property("r", 1.0)
    mask = expr(mat, unreal.MaterialExpressionLinearInterpolate, -200, 780)
    mel.connect_material_expressions(dith, "", mask, "A"); mel.connect_material_expressions(one, "", mask, "B")
    mel.connect_material_expressions(rot, "", mask, "Alpha")
    mel.connect_material_property(mask, "", unreal.MaterialProperty.MP_OPACITY_MASK)
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    mat.set_editor_property("two_sided", True)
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
        # zachte randen (2026-12-03, verfijnen kampvuur "kegels"): waar je langs het oppervlak kijkt, vervaagt de vlam
        "float e = saturate(abs(dot(normalize(N), normalize(V))));\n"
        "return c * (1.0 - h * 0.85) * f * Strength * (0.15 + 0.85 * e * e);")
    code.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ins = []
    for n in ("UV", "T", "P", "Strength", "N", "V"):
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); ins.append(ci)
    code.set_editor_property("inputs", ins)
    nrm = expr(mat, unreal.MaterialExpressionVertexNormalWS, -900, 420)
    cv = expr(mat, unreal.MaterialExpressionCameraVectorWS, -900, 520)
    mel.connect_material_expressions(nrm, "", code, "N")
    mel.connect_material_expressions(cv, "", code, "V")
    # beweging (2026-12-03): de punt van de vlam zwaait en danst (World Position Offset, in cm; de voet staat stil)
    wpo = expr(mat, unreal.MaterialExpressionCustom, -600, 300)
    wpo.set_editor_property("code",
        "float h = saturate(((1.0 - UV.y) - 2.56) / 0.36); float w = h * h;\n"
        "float3 o = float3(sin(T * 6.1 + P.y * 0.031) + 0.5 * sin(T * 11.7 + P.x * 0.05),\n"
        "                  cos(T * 5.3 + P.x * 0.029) + 0.5 * sin(T * 13.1 + P.y * 0.04),\n"
        "                  0.8 * sin(T * 9.0 + P.x * 0.05 + P.y * 0.05));\n"
        "return o * w * Amp;")
    wpo.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    wins = []
    for n in ("UV", "T", "P", "Amp"):
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); wins.append(ci)
    wpo.set_editor_property("inputs", wins)
    amp = expr(mat, unreal.MaterialExpressionScalarParameter, -900, 620)
    amp.set_editor_property("parameter_name", "Beweging"); amp.set_editor_property("default_value", 3.0)
    mel.connect_material_expressions(uv, "", wpo, "UV")
    mel.connect_material_expressions(t, "", wpo, "T")
    mel.connect_material_expressions(wp, "", wpo, "P")
    mel.connect_material_expressions(amp, "", wpo, "Amp")
    mel.connect_material_property(wpo, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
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


def instance(name, parent, tex, size, tint=(1, 1, 1), rough=1.0, module=(0.0, 0.0), nat=(1.0, 1.0), verwering=True):
    """tex: D/N/ARM (+ 'H' = displacement-kaart: dan 3D-oppervlak via Nanite-tessellation met DISP[naam])."""
    mi = recreate(name, unreal.MaterialInstanceConstantFactoryNew(), unreal.MaterialInstanceConstant)
    mel.set_material_instance_parent(mi, parent)
    # static switch: verwering uit de vertexkleur (gebouwen aan, rekwisieten uit); werkt de instantie zelf bij
    # let op: de setter geeft in UE 5.8 altijd False terug (bResult wordt nooit gezet) -> de waarde nalezen
    mel.set_material_instance_static_switch_parameter_value(mi, "GebruikVerwering", bool(verwering))
    if mel.get_material_instance_static_switch_parameter_value(mi, "GebruikVerwering") != bool(verwering):
        unreal.log_warning(f"[EW] {name}: GebruikVerwering niet gezet")
    mel.set_material_instance_texture_parameter_value(mi, "Kleur", tex["D"])
    mel.set_material_instance_texture_parameter_value(mi, "Normal", tex["N"])
    mel.set_material_instance_texture_parameter_value(mi, "ARM", tex["ARM"])
    mel.set_material_instance_scalar_parameter_value(mi, "TegelX", size[0])
    mel.set_material_instance_scalar_parameter_value(mi, "TegelY", size[1])
    mel.set_material_instance_scalar_parameter_value(mi, "Ruwheid", rough)
    mel.set_material_instance_scalar_parameter_value(mi, "ModuleX", module[0])
    mel.set_material_instance_scalar_parameter_value(mi, "ModuleY", module[1])
    mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint, 1))
    if "H" in tex:
        mel.set_material_instance_texture_parameter_value(mi, "Hoogte", tex["H"])
        mid_v, diepte_v = DISP[name[3:]]
        mel.set_material_instance_scalar_parameter_value(mi, "DiepteMidden", mid_v)
        mel.set_material_instance_scalar_parameter_value(mi, "Diepte", diepte_v)
        mel.set_material_instance_scalar_parameter_value(mi, "DiepteMinNz", DISP_MIN_NZ.get(name[3:], -1.0))
        mel.set_material_instance_scalar_parameter_value(mi, "DiepteMaxNz", DISP_MAX_NZ.get(name[3:], 2.0))
    mel.set_material_instance_scalar_parameter_value(mi, "Verwering_Vocht", VOCHT.get(name[3:], 0.0))
    mel.set_material_instance_scalar_parameter_value(mi, "VerschuifV", 0.5 if name == "MI_ZandsteenTrim" else 0.0)
    # bestaan alleen als MF_EW_Nat in het hoofdmateriaal hangt; anders geeft dit stil False
    mel.set_material_instance_scalar_parameter_value(mi, "Natgevoeligheid", nat[0])
    mel.set_material_instance_scalar_parameter_value(mi, "NatGlans", nat[1])
    eal.save_loaded_asset(mi)


# Fotoscans (download_building_textures.py): rol -> (tint lineair, tegelmaat in m of None = maat van Poly Haven).
# Tints brengen de gemiddelde kleur van de scan (sources.json avg_lin) naar de 1535-kleur van het referentieboek:
#   eiken   0.12/0.09/0.06 -> grijzer verweerd eiken          leem  0.17/0.10/0.04 -> lichter, minder oranje (~0.22/0.16/0.09)
#   riet    al grijsbruin verweerd (bijna neutraal)            pannen roof_09 -> roder, minder zalm (~0.25/0.12/0.07)
#   leien   warm grijs -> donker blauwgrijs (~0.07/0.075/0.085) zandsteen geel -> grijs-crème Bentheimer (~0.33/0.29/0.21)
# Pannen: roof_09 is 4 m met ~12 pannen per rij (33 cm); op 2,6 m geschaald -> ~22 cm, de maat van een oud-Hollandse pan.
PHOTO = {
    "Eiken": ((0.9, 0.98, 1.1), None),
    "Leem": ((1.3, 1.6, 2.2), None),
    "Riet": ((1.05, 1.0, 0.95), None),
    "Pannen": ((0.95, 0.65, 0.55), 2.6),
    "Leien": ((0.24, 0.30, 0.45), None),
    "Zandsteen": ((0.82, 1.03, 1.45), None),
    # 4c (2026-11-19, Tools/Textures/gen_trim_steen.py): trim sheet uit dezelfde scan voor dorpels/lijsten/plinten
    "ZandsteenTrim": ((0.82, 1.03, 1.45), None),
    # v3 (Tools/Textures/gen_trim_1535.py, ImageMagick): balken met de nerf in de lengte, witgekalkt leem
    "Eikenbalk": ((1.0, 1.14, 1.34), None),          # grijzer: onbehandeld eiken verweert zilvergrijs (referentie)
    "Kalk": ((0.95, 0.93, 0.88), None),
    # brandhout/hakblok (set dressing, 2026-11-20): eikenschors (Schors-map, sources 'dir') en de kopshout-atlas
    # (Tools/Textures/gen_kopshout.py; UV per blok, verschuiving alleen in hele bladen)
    # eerste versie in het spel (2026-11-20): kopse kanten te licht/zalm, schors te bleek en groen -> donkerder, grijzer
    "Schors": ((0.5, 0.47, 0.44), None),
    "Kopshout": ((0.9, 0.85, 0.72), None),         # minder blauw: tegen de roze zweem van de hemel
}
GEN_NAMES = ("Baksteen_Klein", "Baksteen_Groot", "Riet", "Pannen", "Tufsteen", "Leien", "Zandsteen", "IJzer", "Aardewerk",
             "Linnen", "Lood")
# vochtrand aan de voet (roadmap 4b): alleen gemetselde/gepleisterde muren (niet hout of daken)
VOCHT = {"Baksteen_Klein": 1.0, "Baksteen_Groot": 1.0, "Tufsteen": 0.8, "Zandsteen": 0.7, "ZandsteenTrim": 0.7, "Leem": 0.8, "Kalk": 1.0}
# rekwisieten: geen verwering (static switch uit)
ZONDER_VERWERING = {"IJzer", "Aardewerk", "Linnen", "Lood"}


def photo_textures(sources):
    """Rol -> (texturen, tegelmaat) voor de fotoscans die op schijf staan."""
    out = {}
    for layer, (tint, size_override) in PHOTO.items():
        info = sources.get(layer)
        if not info:
            unreal.log_warning(f"[EW] fotoscan {layer} niet in sources.json (download_building_textures.py); gegenereerd")
            continue
        folder = (BOUW / info["dir"]).resolve() if "dir" in info else BOUW / info["id"]
        files = {k: folder / f"{info['id']}_{short}_2k.jpg" for k, short in (("D", "diff"), ("N", "nor_dx"), ("ARM", "arm"))}
        if not all(f.exists() for f in files.values()):
            unreal.log_warning(f"[EW] fotoscan {info['id']} ontbreekt op schijf; {layer} gegenereerd")
            continue
        tex = {k: import_texture(files[k], f"{TEX_DIR}/{layer}", kind)
               for k, kind in (("D", "color"), ("N", "normal"), ("ARM", "masks"))}
        disp = folder / f"{info['id']}_disp_2k.jpg"
        if layer in DISP and disp.exists():
            tex["H"] = import_texture(disp, f"{TEX_DIR}/{layer}", "disp")
        size = float(size_override or info["size_m"])
        out[layer] = (tex, (size, size), tint)
    return out


def main():
    if "--glas" in sys.argv:                      # alleen het glas opnieuw (2026-11-27)
        glass = glass_lead()
        gi = recreate("MI_GlasInLood", unreal.MaterialInstanceConstantFactoryNew(), unreal.MaterialInstanceConstant)
        mel.set_material_instance_parent(gi, glass); eal.save_loaded_asset(gi)
        unreal.log_warning("[EW] bouwmaterialen: alleen M_EW_GlasInLood/MI_GlasInLood")
        return
    sources_file = BOUW / "sources.json"
    sources = json.loads(sources_file.read_text(encoding="utf-8")) if sources_file.exists() else {}
    photo = photo_textures(sources)
    gen = {}
    for name in GEN_NAMES:
        if name in photo:
            continue
        folder = GEN / name
        tex = {k: import_texture(folder / f"T_{name}_{k}.png", f"{TEX_DIR}/{name}", kind)
               for k, kind in (("D", "color"), ("N", "normal"), ("ARM", "masks"))}
        if name in DISP_NAMES and (folder / f"T_{name}_Disp.png").exists():
            tex["H"] = import_texture(folder / f"T_{name}_Disp.png", f"{TEX_DIR}/{name}", "disp")
        gen[name] = (tex, json.loads((folder / "tile.json").read_text(encoding="utf-8"))["size_m"])
    ruis = import_texture(GEN / "Ruis" / "T_Ruis.png", f"{TEX_DIR}/Ruis", "masks")
    master = master_surface(gen["Baksteen_Klein"][0], ruis)
    # verschuiving per huis in hele stenen/pannen (m): strek + voeg, twee lagen; pannen: dekbreedte, latafstand
    # (alleen voor de gegenereerde texturen; fotoscans schuiven vrij)
    modules = {"Baksteen_Klein": (0.24, 0.12), "Baksteen_Groot": (0.30, 0.18), "Pannen": (0.20, 0.28), "Riet": (0.0, 0.0),
               "Tufsteen": (0.0, 0.0), "Leien": (0.0, 2.0 / 14), "Zandsteen": (0.0, 0.0),
               "IJzer": (0.0, 0.0), "Aardewerk": (0.0, 0.0), "Linnen": (0.0, 0.0), "Lood": (0.0, 0.0)}
    for name, (tex, size) in gen.items():
        instance(f"MI_{name}", master, tex, size, module=modules[name], nat=NAT.get(name, (1.0, 1.0)),
                 verwering=name not in ZONDER_VERWERING)
    for layer, (tex, size, tint) in photo.items():
        # trim sheet: verschuiving per huis alleen in hele bladen (Module = blad), anders schuiven de stroken
        instance(f"MI_{layer}", master, tex, size, tint, nat=NAT.get(layer, (1.0, 1.0)),
                 module=size if layer in ("ZandsteenTrim", "Kopshout") else (0.0, 0.0))
    if "Eiken" not in photo or "Leem" not in photo:
        unreal.log_error("[EW] MI_Eiken/MI_Leem hebben geen texture: draai Tools/Textures/download_building_textures.py")
    unreal.log_warning(f"[EW] fotoscans: {sorted(photo)}; gegenereerd: {sorted(gen)}")
    flame()
    world_brick(gen["Baksteen_Groot"])
    glass = glass_lead()
    gi = recreate("MI_GlasInLood", unreal.MaterialInstanceConstantFactoryNew(), unreal.MaterialInstanceConstant)
    mel.set_material_instance_parent(gi, glass); eal.save_loaded_asset(gi)
    unreal.log_warning("[EW] bouwmaterialen klaar: M_EW_Surface + 12 instanties, M_EW_GlasInLood, M_EW_Vlam")


if "--alleen-vlam" in sys.argv:          # alleen M_EW_Vlam/MI_Vlam opnieuw (2026-12-03)
    flame()
    unreal.log_warning("[EW] bouwmaterialen: alleen vlam klaar")
else:
    main()
