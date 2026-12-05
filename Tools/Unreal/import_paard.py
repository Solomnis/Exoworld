"""Paard als skeletmesh in Unreal (roadmap 2.8, 2026-12-03). Leest Art/Export/Era1500/Animals/SK_Paard.fbx (gemaakt door
Tools/Blender/animals/paard_spel.py) en de textures in Art/Textures/Era1500/Animals/Paard/, maakt:

  /Game/Exoworld/Era1500/Animals/Paard/SK_Paard (+ skelet, physics asset)
  M_EW_Paard (huid: textuur x vachtkleur 'Kleur', ruwheid) + MI_Paard_Valk (de bronvacht)
  M_EW_PaardOog (donker, glanzend), MI_Paard_Haar (donker, voor de haarkaarten later)

  py "<repo>/Tools/Unreal/import_paard.py" [--anim] [--ezel] [--vacht]
     --anim: alleen de animaties AS_Paard_*; --vacht (v13): alleen M_EW_Paard + MI_Paard_<vacht> opnieuw (mesh blijft)
     --mesh (v15): alleen SK_Paard opnieuw (materialen blijven); --ezel: SK_Ezel (altijd alleen mesh + vakken)
  Vacht v13 heeft T_Paard_Haarkorrel nodig (python Tools/Textures/paard_korrel.py).
Logregels: [EW] paard-import: ...
"""
from pathlib import Path

import unreal

import sys

REPO = Path(__file__).resolve().parents[2]
DIER = "Ezel" if "--ezel" in sys.argv else "Paard"          # --ezel: SK_Ezel (ezel_spel.py), eigen skelet, ezelvacht
FBX = REPO / f"Art/Export/Era1500/Animals/SK_{DIER}.fbx"
TEX = REPO / "Art/Textures/Era1500/Animals/Paard"
PDEST = "/Game/Exoworld/Era1500/Animals/Paard"                 # materialen en textures (gedeeld)
DEST = f"/Game/Exoworld/Era1500/Animals/{DIER}"
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(m):
    unreal.log_warning(f"[EW] paard-import: {m}")


def import_texture(name, srgb=True, dest=None):
    dest = dest or DEST
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", str(TEX / f"{name}.png"))
    t.set_editor_property("destination_path", dest)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("automated", True)
    t.set_editor_property("save", True)
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{dest}/{name}")
    if tex and not srgb:
        tex.set_editor_property("srgb", False)
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        eal.save_loaded_asset(tex)
    return tex


def new_material(name):
    """Bestaand materiaal leegmaken en hergebruiken (v13): verwijderen brak de verwijzingen van instanties/kaart."""
    path = f"{DEST}/{name}"
    if eal.does_asset_exist(path):
        m = unreal.load_asset(path)
        if isinstance(m, unreal.Material):
            mel.delete_all_material_expressions(m)
            return m
        eal.delete_asset(path)
    return tools.create_asset(name, DEST, unreal.Material, unreal.MaterialFactoryNew())


def normal_texture():
    """T_Paard_Normaal (paard_normaal.py, v03): normal map; Blender = OpenGL -> groen omkeren voor Unreal."""
    tex = import_texture("T_Paard_Normaal", srgb=False)
    if tex:
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_editor_property("flip_green_channel", True)
        eal.save_loaded_asset(tex)
    return tex


def _expr(m, cls, x, y, **props):
    e = mel.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        e.set_editor_property(k, v)
    return e


def _param(m, name, val, x, y):
    if isinstance(val, tuple):
        return _expr(m, unreal.MaterialExpressionVectorParameter, x, y, parameter_name=name,
                     default_value=unreal.LinearColor(*val, 1))
    return _expr(m, unreal.MaterialExpressionScalarParameter, x, y, parameter_name=name, default_value=val)


# --- vacht v13 (2026-12-05, oordeel regisseur v12: P1 korrel zonder haarrichting, P2 ronde glansvlek = plastic,
# P7 vos te fel, geen stof). Eigen Substrate Slab i.p.v. Cloth-legacy: lage F0, ruwer, anisotrope glans langs de
# haarrichting, fuzz voor de zachte glans van kort haar. Alle ruimtelijke maskers in de rustpositie van het lijf
# (PreSkinnedPosition/-Normal via VertexInterpolators; lokaal: X opzij, +Y naar het hoofd, Z omhoog, grond z=0).

# zij-, boven- en voorprojectie met vaste haarrichting per vlak (geen draaiend assenstelsel -> geen kolken);
# zij: lijf naar achteren/omlaag, benen omlaag, hoofd naar de neus; boven: naar achteren; voor/achter: omlaag
_HLSL_FRAMES = r"""
float3 n = normalize(N);
float3 w = pow(abs(n), 3.0); w /= max(w.x + w.y + w.z, 1e-4);
float been = saturate((BeenZ - P.z) / 15.0);
float kop = saturate((P.y - KopY) / 15.0) * saturate((P.z - BeenZ) / 20.0);
float wk = kop, wb = been * (1.0 - kop), wl = 1.0 - wk - wb;
float2 dL = normalize(float2(-1.0, -0.35)), dB = normalize(float2(-0.12, -1.0)), dK = normalize(float2(0.55, -1.0));
"""

HLSL_KORREL = _HLSL_FRAMES + r"""
float3 pert = 0; float h = 0;
float2 ds[3] = {dL, dB, dK}; float ws[3] = {wl, wb, wk};
[unroll] for (int i = 0; i < 3; i++) {
    float2 d = ds[i]; float2 c = float2(-d.y, d.x);
    float4 t = Texture2DSample(Tex, TexSampler, float2(dot(P.yz, c), dot(P.yz, d)) / Schaal);
    pert += w.x * ws[i] * (t.r * 2.0 - 1.0) * float3(0.0, c.x, c.y);
    h += w.x * ws[i] * t.g;
}
float4 tz = Texture2DSample(Tex, TexSampler, float2(P.x, -P.y) / Schaal);       // boven/onder: haar naar achteren
pert += w.z * (tz.r * 2.0 - 1.0) * float3(1.0, 0.0, 0.0); h += w.z * tz.g;
float4 ty = Texture2DSample(Tex, TexSampler, float2(P.x, -P.z) / Schaal);       // voor/achter: haar omlaag
pert += w.y * (ty.r * 2.0 - 1.0) * float3(1.0, 0.0, 0.0); h += w.y * ty.g;
return float4(pert, h);
"""

HLSL_RICHTING = _HLSL_FRAMES + r"""
float2 ds2 = wl * dL + wb * dB + wk * dK;
float3 f = w.x * float3(0.0, ds2.x, ds2.y) + w.z * float3(0.0, -1.0, 0.0) + w.y * float3(0.0, 0.0, -1.0);
f -= n * dot(f, n);
return normalize(f + float3(0.0, -1e-3, -1e-3));
"""

HLSL_ZONES = r"""
float3 n = normalize(N);
float punten = saturate((PuntHoogte - P.z) / 12.0);
float romp = saturate((P.z - BeenZ + 5.0) / 15.0);
float buik = saturate(-n.z * 2.0 - 0.9) * romp;                 // alleen de onderkant
float rug = saturate(n.z * 1.6 - 0.6) * saturate((P.z - BeenZ - 50.0) / 20.0);
float ruis = Texture2DSample(Tex, TexSampler, float2(P.y + 0.7 * P.x, P.z) / 70.0).b;
float stof = saturate((StofHoogte - P.z) / StofOvergang) + buik * BuikStof;
stof = saturate(stof * lerp(0.2, 1.5, ruis));
return float4(punten, buik, rug, stof);
"""

HLSL_KLEUR = r"""
float3 c = C * (1.0 - RugDonker * Z.z);
// v14 ezel: aalstreep over de rug (staartwortel -> schoft) en schouderkruis over de schoft, schuin naar voren omlaag
float3 n = normalize(N);
float rugzijde = saturate(n.z * 2.5 + 0.2) * saturate((P.z - AalZ) / 10.0);
float aal = (1.0 - smoothstep(AalBreedte * 0.7, AalBreedte, abs(P.x))) * rugzijde   // v15: scherpere rand
          * saturate((P.y - AalAchterY) / 6.0) * saturate((AalVoorY - P.y) / 10.0);
float ky = KruisY + (KruisTopZ - P.z) * 0.4;
float kruis = (1.0 - smoothstep(KruisBreedte * 0.2, KruisBreedte, abs(P.y - ky))) * saturate((P.z - KruisOnderZ) / 18.0) * Kruis;
float streep = saturate(max(aal, kruis) * lerp(0.6, 1.2, H)) * Aal;
c = lerp(c, AalKleur, streep);
// v14 ezel: lichte snoet en oogring in de rustpositie (de vertexkleur 'Lichtheid' kwam in Unreal overal op 1 uit ->
// hele ezel licht/roze); posities in cm van SK_Ezel (botten DEF-nose/-jaw.001/-eye)
float3 q = float3(abs(P.x), P.y, P.z);
float ds = min(length(q - SnoetA), length(q - SnoetB));
float snoet = 1.0 - smoothstep(SnoetR, SnoetR + 9.0, ds);
// v15: zachte, brede lichte zone om het oog i.p.v. een harde ring (las als schietschijf)
float oog = (1.0 - smoothstep(OogR - 2.5, OogR + 3.5, length(q - OogPos))) * smoothstep(OogRandR, OogRandR + 2.0, length(q - OogPos));
c = lerp(c, LichtZone, saturate(max(snoet, oog * 0.45) * EzelLicht));
float l = dot(c, float3(0.3, 0.59, 0.11));
c = lerp(c, lerp(c, l.xxx, 0.35) * BuikLicht, Z.y);
c = lerp(c, PuntKleur, saturate(Z.x * Punten));
c *= lerp(1.0 - Korrel, 1.0 + Korrel, H);
c = lerp(c, StofKleur, saturate(Z.w * Stof));
// v15 hoofd (oordeel v14 P11 = 0: "geen oog, snoet witte vlek, geen neusgaten/lippen/oorhaar"); rustpositie, cm.
// oog: donkere rand (ooglid/wimpers) direct om de oogbol, zodat het oog als donkere amandel leest
float de = length(q - OogPos);
float rand = 1.0 - smoothstep(OogRandR, OogRandR + 1.6, de);
// neusgat: donkere holte (ellips, iets plat), daaromheen donkere, kale huid van snuit en lippen
float dn = length((q - NeusPos) * float3(1.0, 0.8, 1.35));
float neus = 1.0 - smoothstep(NeusR * 0.45, NeusR * 1.5, dn);
float3 ab = MondB - MondA;
float tm = saturate(dot(q - MondA, ab) / dot(ab, ab));
float dm = length(q - (MondA + tm * ab));
float mond = 1.0 - smoothstep(0.4, 1.5, dm);
float huid = (1.0 - smoothstep(2.5, 7.5, min(dn, dm))) * SnuitHuid;
c = lerp(c, HuidKleur * lerp(0.8, 1.2, H), huid);
c = lerp(c, RandKleur, saturate(max(rand * 0.95, max(neus, mond * 0.85))) * Kop);
// oor: binnenkant (normaal naar voren) lichte haren met korrel, punt en rand donker
float3 e = OorB - OorA;
float te = saturate(dot(q - OorA, e) / dot(e, e));
float dor = length(q - (OorA + te * e));
float oor = (1.0 - smoothstep(OorR, OorR + 2.0, dor)) * step(0.02, te);
float binnen = saturate(n.y * 2.5 - 0.2);
c = lerp(c, OorBinnen * lerp(0.55, 1.45, H), oor * binnen * (1.0 - smoothstep(0.7, 0.95, te)) * Kop);
c = lerp(c, RandKleur, oor * smoothstep(0.78, 0.97, te) * OorPunt * Kop);
return c;
"""

HLSL_RUWHEID = r"""
return saturate(RuwBasis + RuwBereik * R + (0.5 - H) * 0.08 + Z.w * Stof * 0.45);
"""

HLSL_NORMAAL = r"""
float3 nn = NM; nn.xy = nn.xy * NS + PT.xy * S;
return normalize(nn);
"""


def _custom(m, x, y, code, inputs, out=unreal.CustomMaterialOutputType.CMOT_FLOAT4, desc=""):
    """Custom-HLSL-node; inputs: {naam: (expressie, uitgang)}."""
    c = _expr(m, unreal.MaterialExpressionCustom, x, y, code=code, output_type=out, description=desc)
    ins = []
    for naam in inputs:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", naam)
        ins.append(ci)
    c.set_editor_property("inputs", ins)
    for naam, (e, uit) in inputs.items():
        mel.connect_material_expressions(e, uit, c, naam)
    return c


def vacht_v13(m, kleur, ruw_tex, normaal, korrel):
    """Bouwt de vacht en koppelt hem aan Front Material. kleur = huid x Kleur (+ Licht), ruw_tex = ruwheidsmap,
    normaal = gebakken normal map (sample), korrel = T_Paard_Haarkorrel (paard_korrel.py)."""
    P = lambda name, val, x, y: (_param(m, name, val, x, y), "")
    pos = _expr(m, unreal.MaterialExpressionPreSkinnedPosition, -2200, 1300)
    vip = _expr(m, unreal.MaterialExpressionVertexInterpolator, -2000, 1300)
    mel.connect_material_expressions(pos, "", vip, "")
    nor = _expr(m, unreal.MaterialExpressionPreSkinnedNormal, -2200, 1450)
    vin = _expr(m, unreal.MaterialExpressionVertexInterpolator, -2000, 1450)
    mel.connect_material_expressions(nor, "", vin, "")
    tex = _expr(m, unreal.MaterialExpressionTextureObjectParameter, -2200, 1600, parameter_name="KorrelTex",
                texture=korrel)
    lp, ln, lt = (vip, ""), (vin, ""), (tex, "")
    been, kopy = P("BeenZ", 95.0, -2200, 1750), P("KopY", 125.0, -2200, 1800)
    k = _custom(m, -1600, 1300, HLSL_KORREL, {"P": lp, "N": ln, "Tex": lt, "Schaal": P("KorrelSchaal", 25.0, -1800, 1750),
                                              "BeenZ": been, "KopY": kopy}, desc="haarkorrel langs de haarrichting")
    r = _custom(m, -1600, 1500, HLSL_RICHTING, {"P": lp, "N": ln, "BeenZ": been, "KopY": kopy},
                out=unreal.CustomMaterialOutputType.CMOT_FLOAT3, desc="haarrichting (lokaal, rust)")
    z = _custom(m, -1600, 1700, HLSL_ZONES, {
        "P": lp, "N": ln, "Tex": lt, "BeenZ": been,
        "PuntHoogte": P("PuntHoogte", 55.0, -1800, 1850), "StofHoogte": P("StofHoogte", 70.0, -1800, 1900),
        "StofOvergang": P("StofOvergang", 35.0, -1800, 1950), "BuikStof": P("BuikStof", 0.5, -1800, 2000)},
        desc="zones: punten, buik, rug, stof")
    kxyz = _expr(m, unreal.MaterialExpressionComponentMask, -1350, 1300, r=True, g=True, b=True, a=False)
    mel.connect_material_expressions(k, "", kxyz, "")
    kh = _expr(m, unreal.MaterialExpressionComponentMask, -1350, 1400, r=False, g=False, b=False, a=True)
    mel.connect_material_expressions(k, "", kh, "")
    stof = P("Stof", 0.38, -1350, 1900)
    kl = _custom(m, -1000, 100, HLSL_KLEUR, {
        "C": (kleur, ""), "Z": (z, ""), "H": (kh, ""), "P": lp, "N": ln,
        "Aal": P("Aal", 0.0, -1300, 500), "AalKleur": P("AalKleur", (0.032, 0.027, 0.022), -1300, 550),
        "AalBreedte": P("AalBreedte", 4.0, -1300, 600), "AalZ": P("AalZ", 95.0, -1300, 650),
        "AalAchterY": P("AalAchterY", -80.0, -1300, 700), "AalVoorY": P("AalVoorY", 70.0, -1300, 750),
        "KruisY": P("KruisY", 48.0, -1300, 800), "KruisTopZ": P("KruisTopZ", 120.0, -1300, 850),
        "KruisBreedte": P("KruisBreedte", 5.0, -1300, 900), "KruisOnderZ": P("KruisOnderZ", 90.0, -1300, 950),
        "Kruis": P("Kruis", 0.7, -1300, 1000), "EzelLicht": P("EzelLicht", 0.0, -1500, 500),
        "LichtZone": P("LichtZone", (0.3, 0.285, 0.255), -1500, 550), "SnoetA": P("SnoetA", (8.0, 143.0, 109.0), -1500, 600),
        "SnoetB": P("SnoetB", (0.0, 138.0, 100.0), -1500, 650), "SnoetR": P("SnoetR", 5.0, -1500, 700),
        "OogPos": P("OogPos", (11.1, 164.5, 195.9), -1500, 750), "OogR": P("OogR", 4.5, -1500, 800),
        # v15 hoofd; standaard = paard (SK_Paard), ezel in VACHT_PARAMS["Ezel"] (gemeten in Blender: botten en holle
        # punten van de snuit, snuit_probe)
        "Kop": P("Kop", 1.0, -1700, 500), "OogRandR": P("OogRandR", 3.6, -1700, 550),
        "RandKleur": P("RandKleur", (0.012, 0.009, 0.008), -1700, 600),
        "NeusPos": P("NeusPos", (5.8, 187.8, 155.8), -1700, 650), "NeusR": P("NeusR", 2.0, -1700, 700),
        "MondA": P("MondA", (0.0, 191.0, 150.4), -1700, 750), "MondB": P("MondB", (8.9, 182.0, 152.0), -1700, 800),
        "SnuitHuid": P("SnuitHuid", 0.55, -1700, 850), "HuidKleur": P("HuidKleur", (0.05, 0.042, 0.038), -1700, 900),
        "OorA": P("OorA", (7.4, 149.8, 209.9), -1700, 950), "OorB": P("OorB", (16.2, 151.2, 227.1), -1700, 1000),
        "OorR": P("OorR", 3.0, -1700, 1050), "OorBinnen": P("OorBinnen", (0.16, 0.15, 0.14), -1700, 1100),
        "OorPunt": P("OorPunt", 0.6, -1700, 1150),
        "PuntKleur": P("PuntKleur", (0.025, 0.02, 0.017), -1300, 200), "Punten": P("Punten", 0.0, -1300, 250),
        "BuikLicht": P("BuikLicht", 1.3, -1300, 300), "RugDonker": P("RugDonker", 0.15, -1300, 350),
        "Korrel": P("Korrel", 0.08, -1300, 400), "StofKleur": P("StofKleur", (0.305, 0.216, 0.138), -1300, 450),   # v19: korrel 0,18 -> 0,08 (oordeel v18: spikkels/korrelige vlekken)
        "Stof": stof}, out=unreal.CustomMaterialOutputType.CMOT_FLOAT3, desc="vachtkleur")
    rw = _custom(m, -1000, 600, HLSL_RUWHEID, {
        "R": (ruw_tex, "R"), "Z": (z, ""), "H": (kh, ""), "Stof": stof,
        "RuwBasis": P("RuwBasis", 0.56, -1300, 650), "RuwBereik": P("RuwBereik", 0.15, -1300, 700)},   # v19: was 0,34 -> vlekkerige glans (ruwheidstextuur)
        out=unreal.CustomMaterialOutputType.CMOT_FLOAT1, desc="ruwheid")
    # normaal: korrelverstoring (lokaal) en haarrichting naar raakruimte
    tp = _expr(m, unreal.MaterialExpressionTransform, -1200, 1300,
               transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,
               transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_TANGENT)
    mel.connect_material_expressions(kxyz, "", tp, "")
    tr = _expr(m, unreal.MaterialExpressionTransform, -1200, 1500,
               transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,
               transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_TANGENT)
    mel.connect_material_expressions(r, "", tr, "")
    trn = _expr(m, unreal.MaterialExpressionNormalize, -1000, 1500)
    mel.connect_material_expressions(tr, "", trn, "")
    nm = _custom(m, -1000, 1100, HLSL_NORMAAL, {"NM": (normaal, "RGB"), "PT": (tp, ""),
                                                "S": P("HaarDetail", 0.25, -1200, 1200),
                                                "NS": P("NormaalSterkte", 0.6, -1200, 1250)},
                 out=unreal.CustomMaterialOutputType.CMOT_FLOAT3, desc="normal map + haarkorrel")
    fz = _expr(m, unreal.MaterialExpressionMultiply, -700, 900)
    mel.connect_material_expressions(kl, "", fz, "A")
    mel.connect_material_expressions(_param(m, "FuzzHelderheid", 1.4, -900, 950), "", fz, "B")
    f0 = _param(m, "F0", 0.03, -700, 300)
    slab = _expr(m, unreal.MaterialExpressionSubstrateSlabBSDF, -300, 300)
    # F90 < 1: minder witte Fresnel-rand op rug/kruis bij scherende blik (v13: klonterige witte rand op het zwarte paard)
    for pin, (e, uit) in {"Diffuse Albedo": (kl, ""), "F0": (f0, ""), "F90": P("F90", 0.5, -700, 350),
                          "Roughness": (rw, ""),
                          "Anisotropy": P("Anisotropie", 0.35, -700, 500), "Normal": (nm, ""), "Tangent": (trn, ""),
                          "Fuzz Amount": P("Fuzz", 0.45, -700, 800), "Fuzz Color": (fz, ""),
                          "Fuzz Roughness": P("FuzzRuwheid", 0.55, -700, 1000)}.items():
        mel.connect_material_expressions(e, uit, slab, pin)
    mel.connect_material_property(slab, "", unreal.MaterialProperty.MP_FRONT_MATERIAL)
    # legacy-pinnen ook (voor een renderpad zonder Substrate)
    mel.connect_material_property(kl, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(rw, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(nm, "", unreal.MaterialProperty.MP_NORMAL)


def skin_material(huid, ruw, normaal):
    m = new_material("M_EW_Paard")
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    t = _expr(m, unreal.MaterialExpressionTextureSampleParameter2D, -2000, 0, parameter_name="Huid", texture=huid)
    kleur = _param(m, "Kleur", (1.0, 1.0, 1.0), -2000, 250)
    mul = _expr(m, unreal.MaterialExpressionMultiply, -1700, 50)
    mel.connect_material_expressions(t, "RGB", mul, "A")
    mel.connect_material_expressions(kleur, "", mul, "B")
    # lichte delen (ezel: snuit, oogringen, buik) via vertexkleur R x 'Lichtheid' (paarden 0), 2026-12-03
    vc = _expr(m, unreal.MaterialExpressionVertexColor, -2000, 650)
    am = _expr(m, unreal.MaterialExpressionMultiply, -1750, 700)
    mel.connect_material_expressions(vc, "R", am, "A")
    mel.connect_material_expressions(_param(m, "Lichtheid", 0.0, -2000, 800), "", am, "B")
    lp = _expr(m, unreal.MaterialExpressionLinearInterpolate, -1500, 150)
    mel.connect_material_expressions(mul, "", lp, "A")
    mel.connect_material_expressions(_param(m, "Licht", (0.55, 0.5, 0.44), -2000, 900), "", lp, "B")
    mel.connect_material_expressions(am, "", lp, "Alpha")
    r = _expr(m, unreal.MaterialExpressionTextureSampleParameter2D, -2000, 450, parameter_name="Ruwheid", texture=ruw,
              sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    # v13: normal map twee mips vager: spiervorm blijft, de fijne klonten van de multires (gehamerd metaal) gaan weg;
    # het fijne detail komt nu uit de haarkorrel
    nm = _expr(m, unreal.MaterialExpressionTextureSampleParameter2D, -2000, 1050, parameter_name="Normaal",
               texture=normaal, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL,
               mip_value_mode=unreal.TextureMipValueMode.TMVM_MIP_BIAS, const_mip_value=2)
    korrel = import_texture("T_Paard_Haarkorrel", srgb=False, dest=PDEST)
    korrel.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP)
    eal.save_loaded_asset(korrel)
    vacht_v13(m, lp, r, nm, korrel)
    m.set_editor_property("used_with_skeletal_mesh", True)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m



def flat_material(name, rgb, rough, spec=0.5):
    m = new_material(name)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(*rgb, 1))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200)
    r.set_editor_property("r", rough)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    s = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 300)
    s.set_editor_property("r", spec)
    mel.connect_material_property(s, "", unreal.MaterialProperty.MP_SPECULAR)
    m.set_editor_property("used_with_skeletal_mesh", True)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m


HALSTER = f"{PDEST}/M_EW_PaardHalster"


def halster_material():
    """v16 (oordeel v15: halster "licht, plat lint"): donker, versleten leer, ruw, weinig glans; korrel (T_Paard_Haarkorrel,
    wereldprojectie) voor vlekkerige slijtage. Vervangt MI_K_Leer (licht zadelleer van de kerk) op de halster."""
    m = new_material("M_EW_PaardHalster")
    korrel = unreal.load_asset(f"{PDEST}/T_Paard_Haarkorrel")
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(0.028, 0.017, 0.010, 1))
    kleur = c
    if korrel:
        wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1100, 200)
        mk = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, -950, 200)
        mk.set_editor_property("r", True); mk.set_editor_property("g", False); mk.set_editor_property("b", True)
        mel.connect_material_expressions(wp, "", mk, "")
        dv = mel.create_material_expression(m, unreal.MaterialExpressionDivide, -800, 200)
        dv.set_editor_property("const_b", 9.0)
        mel.connect_material_expressions(mk, "", dv, "A")
        t = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -650, 200)
        t.set_editor_property("texture", korrel)
        t.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        mel.connect_material_expressions(dv, "", t, "UVs")
        lp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 100)
        lp.set_editor_property("const_a", 0.7)
        lp.set_editor_property("const_b", 1.35)
        mel.connect_material_expressions(t, "B", lp, "Alpha")
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 0)
        mel.connect_material_expressions(c, "", mul, "A")
        mel.connect_material_expressions(lp, "", mul, "B")
        kleur = mul
    mel.connect_material_property(kleur, "", unreal.MaterialProperty.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 300)
    r.set_editor_property("r", 0.72)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    sp = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 400)
    sp.set_editor_property("r", 0.3)
    mel.connect_material_property(sp, "", unreal.MaterialProperty.MP_SPECULAR)
    m.set_editor_property("used_with_skeletal_mesh", True)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    log("M_EW_PaardHalster klaar")
    return m


def hair_material(tex):
    """Haarkaarten (2026-12-03): gemaskeerd, tweezijdig; kleur = textuur x 'Kleur' (donkerbruin), masker = alfa."""
    m = new_material("M_EW_PaardHaar")
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property("two_sided", True)
    m.set_editor_property("opacity_mask_clip_value", 0.33)
    t = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -700, 0)
    t.set_editor_property("parameter_name", "Haar")
    t.set_editor_property("texture", tex)
    kleur = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -700, 250)
    kleur.set_editor_property("parameter_name", "Kleur")
    kleur.set_editor_property("default_value", unreal.LinearColor(0.035, 0.024, 0.017, 1))
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, 50)
    mel.connect_material_expressions(t, "RGB", mul, "A")
    mel.connect_material_expressions(kleur, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
    # (DitherTemporalAA bestaat niet in de Python-API van 5.8; de zachtheid komt nu uit de fijnere textuur, v02)
    mel.connect_material_property(t, "A", unreal.MaterialProperty.MP_OPACITY_MASK)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -350, 300)
    r.set_editor_property("r", 0.5)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    m.set_editor_property("used_with_skeletal_mesh", True)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m


def instance(name, parent, kleur=None):
    """Bestaande instantie hergebruiken (v13: de kaart verwijst naar MI_Paard_<vacht>); oude parameters gewist."""
    path = f"{DEST}/{name}"
    mi = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if isinstance(mi, unreal.MaterialInstanceConstant):
        mel.clear_all_material_instance_parameters(mi)
    else:
        if mi:
            eal.delete_asset(path)
        mi = tools.create_asset(name, DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, parent)
    if kleur:
        mel.set_material_instance_vector_parameter_value(mi, "Kleur", unreal.LinearColor(*kleur, 1))
    eal.save_loaded_asset(mi)
    return mi


def legacy_fbx(on):
    """Oude FBX-importeur aan/uit (2026-12-03): via Interchange hield SK_Paard maar 2 van de 64 botten over."""
    unreal.SystemLibrary.execute_console_command(None, f"Interchange.FeatureFlags.Import.FBX {0 if on else 1}")


def import_mesh():
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", True)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("import_animations", False)
    ui.set_editor_property("create_physics_asset", True)
    sk = ui.get_editor_property("skeletal_mesh_import_data")
    sk.set_editor_property("import_morph_targets", True)
    sk.set_editor_property("import_uniform_scale", 100.0)          # FBX_SCALE_ALL schrijft meters; Unreal = cm
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", str(FBX))
    t.set_editor_property("destination_path", DEST)
    t.set_editor_property("destination_name", f"SK_{DIER}")
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("automated", True)
    t.set_editor_property("save", True)
    t.set_editor_property("options", ui)
    legacy_fbx(True)
    try:
        tools.import_asset_tasks([t])
    finally:
        legacy_fbx(False)
    return unreal.load_asset(f"{DEST}/SK_{DIER}")


# v13: per vacht de zones van vacht_v13 (zie de defaults daar). Punten = zwarte benen (bruin), BuikLicht = lichtere buik,
# RugDonker = donkerdere rug; ezel (v11: schoft 1,15 m) kleiner, stoffiger, doffer en minder glans langs het haar.
VACHT_PARAMS = {
    "Valk": {"Punten": 0.7, "PuntHoogte": 50.0, "BuikLicht": 1.3, "RugDonker": 0.15, "Kleur": (0.82, 0.9, 1.0)},
    # v17 (oordeel v16 P7: "bruin nog oranje, zwart grijsbruin, geen stof te zien"): bruin minder rood (Kleur), zwart
    # donkerder en minder fuzz (de fuzz-laag maakte het grijs), meer stof op onderbenen en buik
    # v19 (oordeel v18: "bruin paard heeft bruine i.p.v. zwarte benen"): het stof (v17: 0,6 tot 75 cm) bedekte de zwarte
    # punten -> stof lager en minder, punten sterker en hoger
    "Bruin": {"Punten": 1.0, "PuntHoogte": 60.0, "BuikLicht": 1.4, "RugDonker": 0.25, "Kleur": (0.7, 0.78, 0.9),   # v18: minder rood
              "Stof": 0.35, "StofHoogte": 38.0, "BuikStof": 0.5},
    # v19: vos minder oranje ("fel oranjerood")
    "Vos": {"Punten": 0.0, "BuikLicht": 1.35, "RugDonker": 0.18, "Stof": 0.45, "BuikStof": 0.6, "Kleur": (0.78, 0.82, 0.92)},
    "Zwart": {"Punten": 0.0, "BuikLicht": 1.15, "RugDonker": 0.1, "Kleur": (0.55, 0.55, 0.58), "Fuzz": 0.2,
              "FuzzHelderheid": 0.6, "Stof": 0.6, "StofHoogte": 75.0, "BuikStof": 0.8},
    "Schimmel": {"Punten": 0.35, "PuntHoogte": 40.0, "PuntKleur": (0.18, 0.17, 0.16), "BuikLicht": 1.0,
                 "RugDonker": 0.04, "Stof": 0.45},
    # v14 (v13_ezel: "te licht en roze-wit"): grijsbruin (paard_vachten.py), lichte delen minder roze en minder fel,
    # aalstreep + schouderkruis (Aal, zie HLSL_KLEUR; posities in cm in de rustpositie van SK_Ezel), donkere onderbenen
    # Kleur: in de BaseColor-buffer was de ezel middengrijs (~115) en koel -> donkerder en warmer (grijsbruin)
    "Ezel": {"Kleur": (0.64, 0.58, 0.5), "Lichtheid": 0.0, "EzelLicht": 0.85, "LichtZone": (0.30, 0.285, 0.255), "BuikLicht": 1.45,
             "Punten": 0.55, "PuntHoogte": 38.0,
             "PuntKleur": (0.045, 0.04, 0.034), "RugDonker": 0.08, "StofHoogte": 45.0,
             "StofOvergang": 25.0, "Stof": 0.55, "StofKleur": (0.26, 0.2, 0.14), "BeenZ": 73.0, "KopY": 92.0,
             "Fuzz": 0.4, "FuzzHelderheid": 0.9, "Anisotropie": 0.25, "RuwBasis": 0.64, "RuwBereik": 0.3,
             "F0": 0.022, "Aal": 1.0, "AalBreedte": 2.2, "AalZ": 95.0, "AalAchterY": -76.0, "AalVoorY": 72.0,
             "KruisY": 46.0, "KruisTopZ": 118.0, "KruisBreedte": 6.0, "KruisOnderZ": 100.0, "Kruis": 0.8,
             # v15 hoofd (SK_Ezel): oog, neusgat, mondlijn, oor; lichte snoet minder fel (las als witte vlek), lichte
             # ring verder van het oog (de donkere rand zit ertussen), smalle aalstreep (oordeel: "breed en vaag")
             "OogPos": (11.6, 122.9, 148.0), "OogRandR": 4.2, "OogR": 6.5, "NeusPos": (6.2, 145.0, 109.2), "NeusR": 1.9,
             "MondA": (0.0, 147.3, 104.6), "MondB": (9.4, 140.5, 106.6), "SnuitHuid": 0.45,
             "HuidKleur": (0.07, 0.062, 0.056), "LichtZone": (0.135, 0.125, 0.112), "SnoetR": 3.5,   # v16: minder wit
             "OorA": (7.8, 110.1, 162.0), "OorB": (29.5, 108.3, 197.5), "OorR": 4.5, "OorBinnen": (0.2, 0.19, 0.175),
             "OorPunt": 0.9},
}


def _zet(mi, params):
    for p, v in params.items():
        if isinstance(v, tuple):
            mel.set_material_instance_vector_parameter_value(mi, p, unreal.LinearColor(*v, 1))
        else:
            mel.set_material_instance_scalar_parameter_value(mi, p, v)


def coats(skin, haar):
    """Vachten (Tools/Textures/paard_vachten.py): per vacht een huid-instantie met eigen textuur en een haar-instantie."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("paard_vachten", REPO / "Tools/Textures/paard_vachten.py")
    pv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pv)
    made = []
    for naam, (_, _, hair_rgb, _) in pv.VACHTEN.items():
        tex = import_texture(f"T_Paard_Huid_{naam}")
        mi = instance(f"MI_Paard_{naam}", skin)
        mel.set_material_instance_texture_parameter_value(mi, "Huid", tex)
        eal.save_loaded_asset(mi)
        _zet(mi, VACHT_PARAMS.get(naam, {}))
        eal.save_loaded_asset(mi)
        if haar:
            instance(f"MI_Paard_Haar_{naam}", haar, hair_rgb)
        made.append(naam)
    log(f"vachten: {made}")


ANIMS = ("Staan", "Grazen", "Stappen")                     # Tools/Blender/animals/paard_anim.py


def import_anims():
    skel = unreal.load_asset(f"{DEST}/SK_{DIER}_Skeleton")
    for naam in ANIMS:
        ui = unreal.FbxImportUI()
        ui.set_editor_property("import_mesh", False)
        ui.set_editor_property("import_animations", True)
        ui.set_editor_property("import_materials", False)
        ui.set_editor_property("import_textures", False)
        ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION)
        ui.set_editor_property("skeleton", skel)
        ui.get_editor_property("anim_sequence_import_data").set_editor_property("import_uniform_scale", 100.0)
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", str(FBX.parent / f"AS_{DIER}_{naam}.fbx"))
        t.set_editor_property("destination_path", DEST)
        t.set_editor_property("destination_name", f"AS_{DIER}_{naam}")
        t.set_editor_property("replace_existing", True)
        t.set_editor_property("automated", True)
        t.set_editor_property("save", True)
        t.set_editor_property("options", ui)
        legacy_fbx(True)
        try:
            tools.import_asset_tasks([t])
        finally:
            legacy_fbx(False)
        a = unreal.load_asset(f"{DEST}/AS_{DIER}_{naam}")
        log(f"animatie {naam}: {type(a).__name__ if a else 'MISLUKT'}"
            + (f", {a.get_editor_property('sequence_length'):.1f} s" if isinstance(a, unreal.AnimSequence) else ""))


def main():
    import sys
    if "--anim" in sys.argv:
        import_anims()
        return
    if DIER == "Ezel":                                             # materialen van het paard, ezelvacht
        mesh = import_mesh()
        mi = unreal.load_asset(f"{PDEST}/MI_Paard_Ezel")
        hair = unreal.load_asset(f"{PDEST}/MI_Paard_Haar_Ezel")
        oog = unreal.load_asset(f"{PDEST}/M_EW_PaardOog")
        pick = {"horse_material": mi, "eyes": oog, "horse_hair": hair,
                "MI_K_Leer": unreal.load_asset(HALSTER) or unreal.load_asset("/Game/Exoworld/Era1500/Materials/MI_K_Leer")}
        mats = []
        for old in mesh.get_editor_property("materials"):
            slot = old.get_editor_property("material_slot_name")
            sm = unreal.SkeletalMaterial()
            sm.set_editor_property("material_interface", pick.get(str(slot).replace(" ", "_")))
            sm.set_editor_property("material_slot_name", slot)
            mats.append(sm)
        mesh.modify()
        mesh.set_editor_property("materials", mats)
        eal.save_loaded_asset(mesh, False)
        log(f"SK_Ezel: {len(mats)} vakken, maat {mesh.get_bounds().box_extent}")
        return
    if "--mesh" in sys.argv:                                        # v15: alleen SK_Paard opnieuw (halster.py)
        halster_material()
        mesh = import_mesh()
        pick = {"horse_material": unreal.load_asset(f"{DEST}/MI_Paard_Valk"),
                "eyes": unreal.load_asset(f"{PDEST}/M_EW_PaardOog"),
                "horse_hair": unreal.load_asset(f"{PDEST}/MI_Paard_Haar_Bruin"),
                "MI_K_Leer": unreal.load_asset(HALSTER)}
        mats = []
        for old in mesh.get_editor_property("materials"):
            slot = old.get_editor_property("material_slot_name")
            sm = unreal.SkeletalMaterial()
            sm.set_editor_property("material_interface", pick.get(str(slot).replace(" ", "_"))
                                   or old.get_editor_property("material_interface"))
            sm.set_editor_property("material_slot_name", slot)
            mats.append(sm)
        mesh.modify()
        mesh.set_editor_property("materials", mats)
        eal.save_loaded_asset(mesh, False)
        log(f"SK_Paard (alleen mesh): {len(mats)} vakken")
        return
    huid = import_texture("T_Paard_Huid")
    ruw = import_texture("T_Paard_Ruwheid", srgb=False)
    skin = skin_material(huid, ruw, normal_texture())
    if "--vacht" in sys.argv:                                       # v13: alleen vachtmateriaal + instanties
        valk = unreal.load_asset(f"{DEST}/MI_Paard_Valk")
        mel.clear_all_material_instance_parameters(valk)
        _zet(valk, VACHT_PARAMS["Valk"])
        eal.save_loaded_asset(valk)
        coats(skin, None)
        return
    valk = instance("MI_Paard_Valk", skin)                          # de bronvacht (valk/bruin)
    _zet(valk, VACHT_PARAMS["Valk"])
    eal.save_loaded_asset(valk)
    oog = flat_material("M_EW_PaardOog", (0.035, 0.022, 0.015), 0.08, 0.8)
    haar = hair_material(import_texture("T_Paard_Haar"))
    coats(skin, haar)
    mesh = import_mesh()
    if not isinstance(mesh, unreal.SkeletalMesh):
        log(f"FOUT: geen skeletmesh ({mesh})")
        return
    leer = unreal.load_asset("/Game/Exoworld/Era1500/Materials/MI_K_Leer")       # halster (v05)
    pick = {"horse_material": valk, "eyes": oog, "horse_hair": haar, "MI_K_Leer": leer}   # Unreal maakt van spaties _
    # nieuwe SkeletalMaterial-structs + modify(): de structs uit get_editor_property aanpassen werd niet bewaard
    # (2026-12-03: paard bleef grijs met WorldGridMaterial)
    mats = []
    for old in mesh.get_editor_property("materials"):
        slot = old.get_editor_property("material_slot_name")
        sm = unreal.SkeletalMaterial()
        key = str(slot).replace(" ", "_")                                       # oude importeur houdt spaties
        sm.set_editor_property("material_interface", pick.get(key) or old.get_editor_property("material_interface"))
        sm.set_editor_property("material_slot_name", slot)
        mats.append(sm)
    mesh.modify()
    mesh.set_editor_property("materials", mats)
    eal.save_loaded_asset(mesh, False)
    skel = mesh.get_editor_property("skeleton")
    b = mesh.get_bounds()
    log(f"SK_Paard: {len(mats)} vakken {[str(m.get_editor_property('material_slot_name')) for m in mats]}, "
        f"skelet {skel.get_name() if skel else None}, maat {b.box_extent}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
