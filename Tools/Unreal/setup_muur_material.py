"""Muurmateriaal met wereldgebonden projectie voor karavaanland (muren v02, speeltest 2026-12-03, groep B).

  py "<repo>/Tools/Unreal/setup_muur_material.py" [--terug]

Waarom: M_EW_Surface legt de textuur via de UV's van elk los stuk met per stuk een willekeurige verschuiving. Op de
karavanserai gaf dat naden tussen muurdelen ("textures lopen in elkaar"), kleurverschil, en uitgerekte strepen op ronde
vormen (torens). M_EW_Muur legt de textuur **vanuit drie richtingen in echte wereldmaat** (triplanar, overvloeiend op
de normaal), dus naadloos over alle stukken en nergens uitgerekt; de normal map gaat mee (whiteout-menging, in
wereldruimte). Extra: grote vlekken (wereldruis 7 en 23 m) tegen herhaling, vuil onderaan via vertexkleur R
(props_1535.weather_props), sterkere normal (NormaalSterkte) voor meer diepte.

MI_K_Leem, MI_K_Kalksteen en MI_K_Baksteen krijgen M_EW_Muur als ouder; hun texturen en tint worden eerst uitgelezen
en daarna als eigen waarde gezet. --terug zet de ouder terug naar MI_Leem / MI_Zandsteen / MI_Baksteen_Klein.
Logregels: [EW] muurmat: ...
"""
import sys

import unreal

DIR = "/Game/Exoworld/Era1500/Materials"
MUUR = "/Game/Exoworld/Shared/Materials/M_EW_Muur"
# naam -> (oude ouder, tegelmaat in m, normaalsterkte)
MI = {"MI_K_Leem": ("MI_Leem", 3.2, 1.0),   # v09: grotere maat, zachter reliëf (Kharanaq #10: glad handwerk, geen rotsnoppen)
       "MI_K_Kalksteen": ("MI_Zandsteen", 0.5, 1.2),   # v14: nu alleen keien (fijnere maat)
      "MI_K_Baksteen": ("MI_Baksteen_Klein", 1.2, 1.5), "MI_K_Pleister": ("MI_Leem", 2.6, 0.9),
      "MI_K_Rollaag": ("MI_Leem", 0.8, 1.2),
      "MI_K_LeemBinnen": ("MI_Leem", 1.6, 1.4)}   # lichtstudie v10: binnenwanden/-vloer kamers (kahgel), fijnere textuur   # muren v07: gemodelleerde baksteen (bogen, dakrand): geen baksteenpatroon
# tint vast (zelfde als setup_karavaan_materials.py): het opnieuw maken van M_EW_Muur wist de eigen waarden van de
# instanties (muren v03: tint werd 0 en de muren grijs/zwart)
VERZ = {"MI_K_Leem": 0.12,   # lichtstudie v04c5 (v04c4 0,18, was 0,24; v04 0,27): poortleem verz. 0,44 > refs 0,28-0,38
        "MI_K_Pleister": 0.34, "MI_K_Rollaag": 0.55, "MI_K_Baksteen": 0.5,
        "MI_K_Kalksteen": 0.35, "MI_K_LeemBinnen": 0.18}   # licht v13c (v13b 0,21: verz. 08/15 0,54-0,56) (oordeel v12: x1,15 te veel); v12e 0,18 (v12c 0,15: cam 06 0,97; v12b 0,22: cam 08 1,85; v10-v11 0,26)   # v09/v10: voet grijs-beige (#10), warm genoeg om bij de muur te passen
TINT = {"MI_K_Leem": (2.22, 2.12, 1.94),   # lichtstudie v04c4 (v04c 2,26/2,12/1,86; was 2,30/2,12/1,78 uit muren v09): poortleem verz. 0,41 > 0,38
         "MI_K_Kalksteen": (1.15, 1.03, 0.88), "MI_K_Baksteen": (1.65, 1.32, 1.00),   # v14: poortkader/pijler bleek; v10: voet bijna de tint van de muur
        "MI_K_Pleister": (2.40, 2.20, 1.82), "MI_K_Rollaag": (1.35, 1.02, 0.76),
        "MI_K_LeemBinnen": (2.70, 2.63, 2.30)}   # v13c: x1,18 en geler (v13b 2,62/2,53/2,22: kamer 08 0,54, tint 14 24)   # licht v12: x1,15 lichter (kamer 08 0,52 < 0,55; v10-v11 2,30/2,18/1,88)   # lichtstudie v10 (oordeel v09: pleister te rood): leemkleur, iets lichter   # v09: baksteen bleek geel-roze (#8, #9)
# muren v07: baksteen roder (regisseur: "baksteen bijna niet te zien"), pleisterplekken lichter = nieuwer (eigen tint)
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

TRI = (
    "float3 n = normalize(N); float3 w = pow(abs(n), 4.0); w /= (w.x + w.y + w.z);"
    " float2 ux = P.yz / S; float2 uy = P.xz / S; float2 uz = P.xy / S;"
    " return Texture2DSample(T, TSampler, ux).rgb * w.x + Texture2DSample(T, TSampler, uy).rgb * w.y"
    " + Texture2DSample(T, TSampler, uz).rgb * w.z;")
TRI_N = (
    "float3 n = normalize(N); float3 w = pow(abs(n), 4.0); w /= (w.x + w.y + w.z);"
    " float2 ux = P.yz / S; float2 uy = P.xz / S; float2 uz = P.xy / S;"
    " float3 tx = Texture2DSample(T, TSampler, ux).xyz * 2.0 - 1.0;"
    " float3 ty = Texture2DSample(T, TSampler, uy).xyz * 2.0 - 1.0;"
    " float3 tz = Texture2DSample(T, TSampler, uz).xyz * 2.0 - 1.0;"
    " tx.xy *= K; ty.xy *= K; tz.xy *= K;"
    " float3 nx = float3(tx.xy + n.zy, abs(tx.z) * n.x);"
    " float3 ny = float3(ty.xy + n.xz, abs(ty.z) * n.y);"
    " float3 nz = float3(tz.xy + n.xy, abs(tz.z) * n.z);"
    " return normalize(nx.zyx * w.x + ny.xzy * w.y + nz.xyz * w.z);")
VLEK = (
    "float3 p = P / 700.0; float3 i = floor(p); float3 f = frac(p); f = f * f * (3.0 - 2.0 * f);"
    " float h000 = frac(sin(dot(i, float3(12.9898, 78.233, 37.719))) * 43758.5453);"
    " float h100 = frac(sin(dot(i + float3(1,0,0), float3(12.9898, 78.233, 37.719))) * 43758.5453);"
    " float h010 = frac(sin(dot(i + float3(0,1,0), float3(12.9898, 78.233, 37.719))) * 43758.5453);"
    " float h110 = frac(sin(dot(i + float3(1,1,0), float3(12.9898, 78.233, 37.719))) * 43758.5453);"
    " float h001 = frac(sin(dot(i + float3(0,0,1), float3(12.9898, 78.233, 37.719))) * 43758.5453);"
    " float h101 = frac(sin(dot(i + float3(1,0,1), float3(12.9898, 78.233, 37.719))) * 43758.5453);"
    " float h011 = frac(sin(dot(i + float3(0,1,1), float3(12.9898, 78.233, 37.719))) * 43758.5453);"
    " float h111 = frac(sin(dot(i + float3(1,1,1), float3(12.9898, 78.233, 37.719))) * 43758.5453);"
    " float a = lerp(lerp(lerp(h000, h100, f.x), lerp(h010, h110, f.x), f.y),"
    "                lerp(lerp(h001, h101, f.x), lerp(h011, h111, f.x), f.y), f.z);"
    " float vuil = saturate(V);"
    # muren v09: verzadiging (de leemtextuur is oranje; een hogere tint werd boven 1 afgekapt en bleef oranje)
    " float lc = dot(C, float3(0.3, 0.59, 0.11)); C = lerp(float3(lc, lc, lc), C, Z);"
    # muren v07 (regisseur v06: "elke muur even schoon, alle muren hetzelfde bruin"): eigen tint per muurdeel (hash van
    # de plek van het object) en regenstrepen (ruis lang in de hoogte, smal in de breedte) die naar onder vervagen
    " float3 o = floor(O / 50.0); float hs = frac(sin(dot(o, float3(127.1, 311.7, 74.7))) * 43758.5453);"
    " float3 eigen = lerp(float3(0.985, 0.99, 0.995), float3(1.015, 1.01, 1.0), hs);"   # v12: klein (regisseur v11: verticale banen per muurdeel)
    " float3 q = float3(P.x / 22.0, P.y / 22.0, P.z / 700.0); float3 qi = floor(q); float3 qf = frac(q);"
    " qf = qf * qf * (3.0 - 2.0 * qf);"
    " float r0 = frac(sin(dot(qi, float3(12.9898, 78.233, 37.719))) * 43758.5453);"
    " float r1 = frac(sin(dot(qi + float3(1,0,0), float3(12.9898, 78.233, 37.719))) * 43758.5453);"
    " float r2 = frac(sin(dot(qi + float3(0,1,0), float3(12.9898, 78.233, 37.719))) * 43758.5453);"
    " float r3 = frac(sin(dot(qi + float3(1,1,0), float3(12.9898, 78.233, 37.719))) * 43758.5453);"
    " float st = lerp(lerp(r0, r1, qf.x), lerp(r2, r3, qf.x), qf.y);"
    # v12: onregelmatig (regisseur v11: "streeppatroon om de 1-2 m"): tweede, grove ruis bepaalt waar strepen mogen
    " float3 g = float3(P.x / 140.0 + 3.7, P.y / 140.0 + 1.3, P.z / 1600.0); float3 gi = floor(g); float3 gf = frac(g);"
    " gf = gf * gf * (3.0 - 2.0 * gf);"
    " float g0 = frac(sin(dot(gi, float3(39.346, 11.135, 83.155))) * 43758.5453);"
    " float g1 = frac(sin(dot(gi + float3(1,0,0), float3(39.346, 11.135, 83.155))) * 43758.5453);"
    " float g2 = frac(sin(dot(gi + float3(0,1,0), float3(39.346, 11.135, 83.155))) * 43758.5453);"
    " float g3 = frac(sin(dot(gi + float3(1,1,0), float3(39.346, 11.135, 83.155))) * 43758.5453);"
    " float gr = lerp(lerp(g0, g1, gf.x), lerp(g2, g3, gf.x), gf.y);"
    " float streep = saturate((st - 0.45) * 1.6) * saturate((gr - 0.25) * 2.5) * W;"
    # muren v05: holtes (AO uit de textuur) ook in de kleur, anders is een muur in de schaduw vlak (badhuis, speeltest)
    " float ao = lerp(1.0, saturate(A), 0.85);"
    # muren v08 (regisseur v07: schaduwmuur "vlakke bruine plaat", licht testen hielp niet): holte-donkering uit het
    # verschil tussen de normal map en de vlakke normaal -> reliëf zichtbaar los van het licht, ook in de schaduw
    " float holte = saturate(dot(normalize(D), normalize(N)));"
    " float cav = lerp(1.0 - 0.30 * H, 1.0, pow(holte, 6.0));"
    " return C * T * eigen * (0.88 + 0.24 * a) * (1.0 - 0.32 * vuil) * (1.0 - 0.40 * streep) * ao * cav;")


def log(m):
    unreal.log_warning(f"[EW] muurmat: {m}")


def e(m, cls, x, y):
    return mel.create_material_expression(m, cls, x, y)


def custom(m, code, ins, typ, x, y):
    c = e(m, unreal.MaterialExpressionCustom, x, y)
    c.set_editor_property("code", code)
    c.set_editor_property("output_type", typ)
    lst = []
    for n in ins:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", n)
        lst.append(ci)
    c.set_editor_property("inputs", lst)
    return c


def maak_materiaal():
    if eal.does_asset_exist(MUUR):
        eal.delete_asset(MUUR)
    d, name = MUUR.rsplit("/", 1)
    m = tools.create_asset(name, d, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("tangent_space_normal", False)          # normal in wereldruimte (triplanar)
    wp = e(m, unreal.MaterialExpressionWorldPosition, -1600, 0)
    vn = e(m, unreal.MaterialExpressionVertexNormalWS, -1600, 150)
    vc = e(m, unreal.MaterialExpressionVertexColor, -1600, 300)
    maat = e(m, unreal.MaterialExpressionScalarParameter, -1600, 450)
    maat.set_editor_property("parameter_name", "TegelMaat")
    maat.set_editor_property("default_value", 2.0)
    cm = e(m, unreal.MaterialExpressionMultiply, -1400, 450)
    mel.connect_material_expressions(maat, "", cm, "A")
    cm.set_editor_property("const_b", 100.0)                          # m -> cm
    tex = {}
    for k, (pn, y) in enumerate((("Kleur", -300), ("Normal", 0), ("ARM", 300))):
        t = e(m, unreal.MaterialExpressionTextureObjectParameter, -1400, y)
        t.set_editor_property("parameter_name", pn)
        tex[pn] = t
    ns = e(m, unreal.MaterialExpressionScalarParameter, -1400, 650)
    ns.set_editor_property("parameter_name", "NormaalSterkte")
    ns.set_editor_property("default_value", 1.5)
    tint = e(m, unreal.MaterialExpressionVectorParameter, -1400, 800)
    tint.set_editor_property("parameter_name", "Tint")
    tint.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    rk = e(m, unreal.MaterialExpressionScalarParameter, -1400, 950)
    rk.set_editor_property("parameter_name", "Ruwheidsfactor")
    rk.set_editor_property("default_value", 1.0)
    f3 = unreal.CustomMaterialOutputType.CMOT_FLOAT3
    kleur = custom(m, TRI, ("P", "N", "S", "T"), f3, -1000, -300)
    norm = custom(m, TRI_N, ("P", "N", "S", "T", "K"), f3, -1000, 0)
    arm = custom(m, TRI, ("P", "N", "S", "T"), f3, -1000, 300)
    for c, t in ((kleur, "Kleur"), (norm, "Normal"), (arm, "ARM")):
        mel.connect_material_expressions(wp, "", c, "P")
        mel.connect_material_expressions(vn, "", c, "N")
        mel.connect_material_expressions(cm, "", c, "S")
        mel.connect_material_expressions(tex[t], "", c, "T")
    mel.connect_material_expressions(ns, "", norm, "K")
    ow = e(m, unreal.MaterialExpressionObjectPositionWS, -1600, 600)
    sw = e(m, unreal.MaterialExpressionScalarParameter, -1400, 1100)
    sw.set_editor_property("parameter_name", "Strepen")
    sw.set_editor_property("default_value", 1.0)
    hp = e(m, unreal.MaterialExpressionScalarParameter, -1400, 1250)
    hp.set_editor_property("parameter_name", "Holte")
    hp.set_editor_property("default_value", 1.0)
    zp = e(m, unreal.MaterialExpressionScalarParameter, -1400, 1400)
    zp.set_editor_property("parameter_name", "Verzadiging")
    zp.set_editor_property("default_value", 1.0)
    vlek = custom(m, VLEK, ("C", "T", "P", "V", "A", "O", "W", "D", "N", "H", "Z"), f3, -600, -300)
    mel.connect_material_expressions(zp, "", vlek, "Z")
    mel.connect_material_expressions(norm, "", vlek, "D")
    mel.connect_material_expressions(vn, "", vlek, "N")
    mel.connect_material_expressions(hp, "", vlek, "H")
    mel.connect_material_expressions(ow, "", vlek, "O")
    mel.connect_material_expressions(sw, "", vlek, "W")
    mel.connect_material_expressions(kleur, "", vlek, "C")
    mel.connect_material_expressions(tint, "", vlek, "T")
    mel.connect_material_expressions(wp, "", vlek, "P")
    mel.connect_material_expressions(vc, "R", vlek, "V")
    ao_k = e(m, unreal.MaterialExpressionComponentMask, -800, 150)
    ao_k.set_editor_property("r", True)
    mel.connect_material_expressions(arm, "", ao_k, "")
    mel.connect_material_expressions(ao_k, "", vlek, "A")
    ao = e(m, unreal.MaterialExpressionComponentMask, -600, 250)
    ao.set_editor_property("r", True)
    ruw = e(m, unreal.MaterialExpressionComponentMask, -600, 350)
    ruw.set_editor_property("g", True)
    mel.connect_material_expressions(arm, "", ao, "")
    mel.connect_material_expressions(arm, "", ruw, "")
    ruw2 = e(m, unreal.MaterialExpressionMultiply, -400, 350)
    mel.connect_material_expressions(ruw, "", ruw2, "A")
    mel.connect_material_expressions(rk, "", ruw2, "B")
    mel.connect_material_property(vlek, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(norm, "", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(ao, "", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    mel.connect_material_property(ruw2, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    log("M_EW_Muur gemaakt")
    return m


def main():
    terug = "--terug" in sys.argv
    m = None if terug else maak_materiaal()
    for name, (oud, maat, sterkte) in MI.items():
        if not eal.does_asset_exist(f"{DIR}/{name}") and eal.does_asset_exist(f"{DIR}/MI_K_Pleister"):
            eal.duplicate_asset(f"{DIR}/MI_K_Pleister", f"{DIR}/{name}")
            log(f"{name}: nieuw (kopie van MI_K_Pleister)")
        mi = unreal.load_asset(f"{DIR}/{name}")
        if not mi:
            log(f"FOUT: {name} bestaat niet")
            continue
        if terug:
            mel.set_material_instance_parent(mi, unreal.load_asset(f"{DIR}/{oud}"))
            log(f"{name}: terug naar {oud}")
        else:
            # texturen altijd uit de oude ouder (onveranderd): na een eerdere run hangt mi al onder M_EW_Muur en gaf
            # het uitlezen niets terug (muren werden zwart, muren v03)
            bron = unreal.load_asset(f"{DIR}/{oud}")
            waarden = {p: mel.get_material_instance_texture_parameter_value(bron, p) for p in ("Kleur", "Normal", "ARM")}
            tint = unreal.LinearColor(*TINT[name], 1.0)
            mel.set_material_instance_parent(mi, m)
            for p, t in waarden.items():
                if t:
                    mel.set_material_instance_texture_parameter_value(mi, p, t)
            mel.set_material_instance_vector_parameter_value(mi, "Tint", tint)
            mel.set_material_instance_scalar_parameter_value(mi, "TegelMaat", maat)
            mel.set_material_instance_scalar_parameter_value(mi, "NormaalSterkte", sterkte)
            mel.set_material_instance_scalar_parameter_value(mi, "Verzadiging", VERZ.get(name, 1.0))
            log(f"{name}: M_EW_Muur, texturen {[t.get_name() if t else None for t in waarden.values()]}, maat {maat} m")
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi, only_if_is_dirty=False)


try:
    main()
except Exception as ex:  # noqa: BLE001
    log(f"FOUT: {type(ex).__name__} {ex}")
log("klaar")
