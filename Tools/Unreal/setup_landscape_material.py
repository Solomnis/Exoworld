"""
Landschapsmateriaal voor L_Hattem_1535: vijf bodemlagen (Poly Haven, CC0) gemengd met een maskerkaart.

Bronnen:  Art/Textures/Shared/Landscape/<id>/*  (Tools/Terrain/download_ground_textures.py)
          Art/Terrain/Hattem_1535/landmask_4096.png  (Tools/Terrain/build_hattem_landmask.py)
Masker:   R = modder, G = zand, B = bosgrond, A = pad; gras = de rest.
Masker 2: Art/Terrain/Hattem_1535/landmask2_4096.png: R = heide, G = akker (enk), B = ploegrichting, A = akkerrand
          (2026-11-07). Heide = bosgrond met een donkere paarsbruine tint; akker = eigen laag (forest_ground_06) met voren.
Masker 3: Art/Terrain/Hattem_1535/landmask3_4096.png: R = keien, G = karrenspoor, B = weg buiten de stad; plus
          landlat_4096.png (grijs): afstand tot de hartlijn van de weg met teken (build_hattem_groundmask3.py,
          grond v2, 2026-11-12). Keien = eigen textuur (Tools/Textures/gen_ground_1535.py).
Gras:     Landscape Grass Output met GT_Weide/Bloemen/Bosrand/Onkruid (meshes uit setup_vegetation.py), gewicht uit het masker.
Uitvoer:  /Game/Exoworld/Shared/Textures/Landscape/..., /Game/Exoworld/Era1500/Materials/M_Landscape_Hattem
          (parameters: Tegelmaat_<laag> in m, Natheid 0..1), toegewezen aan het landschap.
Weer:     bestaat MF_EW_Nat (setup_weather_assets.py), dan volgt de natheid MPC_EW_Weer.Nat (Natheid = extra, handmatig).

Gebruik (editor):  py "<repo>/Tools/Unreal/setup_landscape_material.py"
"""
import json
import runpy
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "Art/Textures/Shared/Landscape"
MASK = REPO / "Art/Terrain/Hattem_1535/landmask_4096.png"
MASK2 = REPO / "Art/Terrain/Hattem_1535/landmask2_4096.png"
MASK3 = REPO / "Art/Terrain/Hattem_1535/landmask3_4096.png"
LATERAL = REPO / "Art/Terrain/Hattem_1535/landlat_4096.png"
LATERAL_RANGE_M = 4.0            # zelfde als RANGE_M in build_hattem_groundmask3.py
MASK_PX = 4096
TEX_DIR = "/Game/Exoworld/Shared/Textures/Landscape"
MAT_DIR = "/Game/Exoworld/Era1500/Materials"
MAT_NAME = "M_Landscape_Hattem"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
LAND_SIZE_M = (2540.0, 2032.0)
ORDER = ["Gras", "Bosgrond", "Zand", "Pad", "Modder"]          # mengvolgorde (laatste ligt bovenop)
MASK_CHANNEL = {"Bosgrond": "B", "Zand": "G", "Pad": "A", "Modder": "R"}
# Heide/akker (masker 2) liggen direct op het gras, onder bos/zand/pad/modder
MASK2_CHANNEL = {"Heide": "R", "Akker": "G"}
# heidebodem in november: donker paarsbruin (uitgebloeide hei, strooisel), vlekken olijfbruin (mos/grassen).
# Vermenigvuldigd met de bosgrondtextuur (gemiddeld lineair 0.29/0.25/0.115) -> ~0.09/0.048/0.048 en ~0.076/0.068/0.034
TINT_HEIDE = (0.31, 0.19, 0.42)
TINT_HEIDE_MOS = (0.26, 0.27, 0.30)
TINT_HEIDE_VER = (0.075, 0.05, 0.055)   # donker paarsbruin = struikhei (M_EW_FoliageVC) gezien van ver; in het spel bijstellen
# voren op de akker: afstand tussen de ruggen (m)
VOOR_AFSTAND_M = 0.8
# 3D-grond (2026-11-24, gebruiker: "maak de grond 3d door diepte mapping zoals je met de bakstenen hebt gedaan"):
# Nanite-displacement op het landschap (alleen een Nanite-landschap tessellateert; SetLandscapeNanite in ExoworldEditor).
# Per laag: hoogte (cm) = (hoogtekaart - midden) * schaal. Midden ~ gemiddelde van de kaart (grond blijft gemiddeld op de
# collision, voeten zakken niet weg); keien: midden hoger, zodat de koppen op het maaiveld liggen en de voegen erin.
DISP_AAN = True
# Gras/zand/bosgrond weggelaten (eerste meting: +5,1 ms GPU op de Markt; daar onder het gras of nauwelijks te zien):
# lagen zonder hoogte tellen als 0 (vlak).
DISP_LAAG = {"Pad": (0.48, 5.0), "Modder": (0.58, 10.0), "Akker": (0.34, 6.0), "Keien": (0.62, 4.5)}
# Uitlopen op afstand: volle diepte zolang DISP_MAG_CM groter is dan START pixels in beeld, weg bij END pixels
# (1440p, 75 graden: 14 cm = 24 px op ~6 m, 10 px op ~14 m). Standaard 4/1 px = tot ~130 m: veel te duur.
DISP_FADE_PX = (24.0, 10.0)
DISP_VOOR_CM = 5.0        # ruggen/voren op de akker (+/-)
DISP_SPOOR_CM = 7.0       # karrensporen
DISP_GOOT_CM = 5.0        # middengoot
DISP_MAG_CM = 14.0        # bereik van de displacement-uitgang (0..1 -> -CENTER..1-CENTER maal dit)
DISP_CENTER_L = 0.68      # 0,68 * 14 = 9,5 cm omlaag, 4,5 cm omhoog
# De displacement werkt in de lokale ruimte van het landschap: die heeft Z-schaal 25 (build_hattem_heightmap.py ZSCALE),
# dus de grootte delen door 25 (eerste proef zonder: pieken van ~1-3 m, 2026-11-24)
LAND_ZSCALE = 25.0
PAD_EIGEN = False                # True als de rol 'Pad' de eigen textuur aangestampte_aarde is (gen_ground_1535.py)

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
TS = unreal.TextureCompressionSettings


def import_texture(path, dest, kind):
    name = path.stem
    asset_path = f"{dest}/{name}"
    # Het masker altijd opnieuw importeren: het wordt door build_hattem_landmask.py vaak opnieuw gemaakt, en een bestaande
    # textuur werd overgeslagen (nieuw masker kwam niet in Unreal, gevonden 2026-11-04). Bodemtexturen veranderen niet.
    if kind in ("mask_rgba", "gray", "lat_rgb") or not eal.does_asset_exist(asset_path):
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
    elif kind == "gray":
        tex.set_editor_property("compression_settings", TS.TC_GRAYSCALE)      # ongecomprimeerd, 8 bit
        tex.set_editor_property("srgb", False)
    elif kind == "lat_rgb":
        # landlat v2 (2026-11-25): R = afstand tot de hartlijn, G = onder een dak; ongecomprimeerd (BGRA8)
        tex.set_editor_property("compression_settings", TS.TC_VECTOR_DISPLACEMENTMAP)
        tex.set_editor_property("srgb", False)
    if kind in ("mask_rgba", "gray", "lat_rgb"):
        # maskers altijd volledig in het geheugen (2026-11-16): bij het laden werd het landschapsgras gemaakt met een lage
        # mip van het masker (vaag: de grachtmodder liep over de 4 m brede oprit bij de Dijkpoort -> riet door de keien) en
        # dat gras bleef in de cache staan. Eén masker dekt de hele kaart, dus streamen bespaart in het spel toch niets.
        tex.set_editor_property("never_stream", True)
    eal.save_loaded_asset(tex)
    return tex


def expr(mat, cls, x, y):
    return mel.create_material_expression(mat, cls, x, y)


def weer_lib():
    """Functies uit setup_weather_assets.py (nat_aansluiten, mf_bestaat); None als dat niet lukt."""
    try:
        return runpy.run_path(str(Path(__file__).with_name("setup_weather_assets.py")), run_name="ew_weer")
    except Exception as exc:  # noqa: BLE001
        unreal.log_warning(f"[EW] weer-bibliotheek niet geladen ({exc}); landschap zonder MPC-natheid")
        return None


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


VEG = "/Game/Exoworld/Shared/Vegetation"
GRASS_DIR = "/Game/Exoworld/Shared/Vegetation/Grass"
# Landscape Grass (alleen rond de camera, door Unreal zelf geplant): soort -> (meshes, dichtheid per variant,
# eindafstand cm, schaal min-max). Dichtheid = instanties per 10 x 10 m per variant. Gewicht komt uit het landmasker.
def _wild(soort):
    """Wilde flora uit Tools/Blender/generators/wildflowers_1535.py: drie varianten per soort."""
    return [f"SM_Veg_{soort}_{i:02d}" for i in (1, 2, 3)]


GRASS = {
    # Poly Haven-gras iets minder dicht (was 200): de wilde soorten hieronder zorgen voor de menging (2026-11-06)
    "Weide": ([f"SM_Veg_GrassMedium01_{i:02d}" for i in range(1, 12)] + [f"SM_Veg_GrassMedium02_{i:02d}" for i in (3, 4, 5)],
              120.0, 6500, (0.9, 1.7)),
    # biodiversiteit (gebruiker 2026-11-06): inheemse grassen, kruiden, akkerrand, heide, natte oever
    "WeideGras": (_wild("Raaigras") + _wild("Kropaar") + _wild("Struisgras"), 25.0, 5000, (0.8, 1.2)),
    "WeideKruiden": (_wild("Boterbloem") + _wild("RodeKlaver") + _wild("Weegbree") + _wild("Duizendblad") + _wild("Zuring"),
                     5.0, 4000, (0.85, 1.15)),
    "WeideLaag": (_wild("Madeliefje") + _wild("WitteKlaver"), 12.0, 2500, (0.9, 1.3)),
    "Akkerrand": (_wild("Klaproos") + _wild("Korenbloem") + _wild("Raaigras"), 14.0, 4500, (0.85, 1.15)),
    # heide (2026-11-07): was 45 per variant op alleen het stuifzand (te schaars); nu een eigen heidekanaal en ~2,5 brede pollen
    # per m2 van 38-52 cm (x 0,9-1,45; ~70% dekking, zoals op de Veluwe). Goedkoper dan weide (~2000 instanties per 100 m2), dus netto winst.
    "Heide": (_wild("Struikhei"), 85.0, 6000, (0.9, 1.45)),
    "HeideGras": (_wild("Struisgras"), 5.0, 4000, (0.7, 1.0)),          # bochtige smele/struisgras tussen de hei
    # jeneverbes staat sinds 2026-11-21 in groepjes in de scatter (build_hattem_scatter.py); hier alleen nog een enkele zaailing
    "Jeneverbes": (_wild("Jeneverbes"), 0.02, 15000, (0.5, 0.8)),
    # enk in november: ingezaaide winterrogge = kleine sprieten op donkere grond (Poly Haven-graspolletjes 12-17: 2-8 cm)
    "Akker": ([f"SM_Veg_GrassMedium01_{i:02d}" for i in range(12, 18)], 55.0, 3000, (0.9, 1.5)),
    # veldkeitjes (stone_01 is 15 cm): opgeploegd op de akker, in de akkerrand, op de heide en langs zandpaden
    "Steentjes": (["SM_Veg_Stone01_01"], 4.0, 3500, (0.6, 2.2)),
    "NatteRand": (_wild("Pitrus"), 6.0, 6000, (0.8, 1.3)),
    "Riet": (_wild("Riet"), 12.0, 9000, (0.85, 1.15)),
    "Bloemen": ([f"SM_Veg_Dandelion01_{i:02d}" for i in range(1, 6)] + [f"SM_Veg_Celandine01_{i:02d}" for i in range(1, 6)],
                6.0, 3500, (0.8, 1.3)),
    "Bosrand": ([f"SM_Veg_Fern02_{i:02d}" for i in range(1, 5)] + ["SM_Veg_DryBranchesMedium01_01", "SM_Veg_DryBranchesMedium01_02",
                 "SM_Veg_TreeStump01_01", "SM_Veg_TreeStump02_01"], 8.0, 9000, (0.8, 1.4)),
    "Onkruid": ([f"SM_Veg_NettlePlant_{i:02d}" for i in (1, 2, 5, 6)] + [f"SM_Veg_WeedPlant02_{i:02d}" for i in range(1, 6)],
                15.0, 4000, (2.5, 4.0)),   # was 25: overlapt nu met NatteRand
}
# gewicht per soort uit het masker (R modder, G zand, B bosgrond, A pad; gras = de rest)
G2 = "float g = (1 - M.r) * (1 - M.g) * (1 - M.b) * (1 - M.a) * (1 - N.r) * (1 - N.g); "   # gras zonder heide/akker
GRASS_WEIGHT = {
    # Pas gras vanaf 60% zuivere grasbodem, vol vanaf 100%: geen gras op/langs paden, modder (= ook water) en zand
    # (2026-11-04, gebruiker: "gras alleen op grasbodem"). Was saturate(g * 1.4 - 0.25): gras tot halverwege de padrand.
    "Weide": G2 + "return saturate((g - 0.6) * 2.5);",
    "Bloemen": G2 + "return saturate((g - 0.7) * 3.3);",
    "Bosrand": "return saturate(M.b * (1 - M.a) * (1 - M.g) * (1 - M.r) * 1.3 - 0.2);",
    # onkruid alleen in een smalle strook op de overgang gras -> modder (R ~0,15-0,45), niet in de hele oever/rivierbodem
    "Onkruid": "float p = 1 - M.a; return saturate(1 - abs(M.r - 0.3) / 0.15) * p * p;",
    # wilde flora (2026-11-06, voorstel tech-art-agent)
    "WeideGras": G2 + "return saturate((g - 0.55) * 2.5);",
    "WeideKruiden": G2 + "return saturate((g - 0.75) * 4.0);",
    "WeideLaag": G2 + "return saturate((g - 0.7) * 3.3);",
    # akkerrand: de stroken tussen de akkers en langs de enk (masker 2, A), plus wat langs paden en zandranden
    "Akkerrand": "float e = max(saturate(1 - abs(M.a - 0.25) / 0.15), saturate(1 - abs(M.g - 0.3) / 0.15)) * 0.4;"
                 " return max(saturate(N.a * 1.4 - 0.1), e * (1 - N.r)) * (1 - M.r) * (1 - M.b);",
    # heide: heidekanaal (masker 2, R) + een rand rond het stuifzand
    "Heide": "float s = saturate(1 - abs(M.g - 0.35) / 0.25) * 0.7;"
             " return saturate(max(N.r * 1.5 - 0.1, s)) * (1 - M.a) * (1 - M.r);",
    "HeideGras": "return saturate(N.r * 1.3 - 0.2) * (1 - M.a) * (1 - M.r);",
    "Jeneverbes": "return max(saturate((N.r - 0.55) * 2.5), saturate((M.g - 0.6) * 2.5)) * (1 - M.a) * (1 - M.r);",
    "Akker": "return saturate(N.g * 1.5 - 0.3) * (1 - M.a);",
    "Steentjes": "float pad = saturate(1 - abs(M.a - 0.3) / 0.2) * (1 - M.r);"
                 " return saturate(max(max(N.g * 0.8, N.a), max(N.r * 0.5, pad * 0.6)));",
    # natte rand = modderlaag R: pitrus op de overgang, riet verder de oever op
    "NatteRand": "return saturate(1 - abs(M.r - 0.25) / 0.12) * (1 - M.a) * (1 - M.g);",
    "Riet": "return saturate(1 - abs(M.r - 0.55) / 0.15) * (1 - M.a);",
}
# Geen gras op looppaden (gebruiker 2026-11-07, 'haal het gras weg op looppaden'): de padrand (A) is zacht (wegen in het
# masker zijn vervaagd), en op het bruine deel ervan (A ~0,3-0,6) groeiden nog WeideGras/Weide/Akkerrand (en heide/akker,
# die alleen lineair met (1 - A) afnamen). Nu gaat ELKE soort behalve Steentjes naar 0 tussen A = 0,15 en 0,35, precies
# waar de padtextuur gaat overheersen. Geldt ook voor de gevelstrook (ook kanaal A) en voor straten in de stad (A = 1).
PAD_VRIJ = "float pv = saturate(1 - (M.a - 0.15) / 0.2); "
for _k, _code in list(GRASS_WEIGHT.items()):
    if _k == "Steentjes":
        continue
    _head, _ret = _code.rsplit("return ", 1)
    GRASS_WEIGHT[_k] = PAD_VRIJ + _head + "return (" + _ret.rstrip().rstrip(";") + ") * pv;"
# akkerrandbloemen 'langs paden' op de uiterste rand, niet meer op het pad zelf
GRASS_WEIGHT["Akkerrand"] = GRASS_WEIGHT["Akkerrand"].replace("abs(M.a - 0.25) / 0.15", "abs(M.a - 0.1) / 0.1")


# Planten groeien recht omhoog, ook op een helling (feedback 8-11-2026: riet/gras/bloemen stonden haaks op het talud);
# alleen wat op de grond ligt volgt de helling.
SURFACE_ALIGNED = {"Steentjes"}


def make_grass_types():
    out = {}
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    for name, (meshes, dens, cull, (smin, smax)) in GRASS.items():
        path = f"{GRASS_DIR}/GT_{name}"
        gt = eal.load_asset(path) if eal.does_asset_exist(path) else tools.create_asset(f"GT_{name}", GRASS_DIR, unreal.LandscapeGrassType, None)
        varieties = []
        for m in meshes:
            mesh = eal.load_asset(f"{VEG}/{m}")
            if not mesh:
                unreal.log_warning(f"[EW] gras: {m} ontbreekt")
                continue
            v = unreal.GrassVariety()
            v.set_editor_property("grass_mesh", mesh)
            for prop, val in (("grass_density", unreal.PerPlatformFloat(default=dens)),
                              ("start_cull_distance", unreal.PerPlatformInt(default=int(cull * 0.55))),
                              ("end_cull_distance", unreal.PerPlatformInt(default=cull)),
                              ("random_rotation", True), ("align_to_surface", name in SURFACE_ALIGNED),
                              ("scaling", unreal.GrassScaling.UNIFORM),
                              ("scale_x", unreal.FloatInterval(min=smin, max=smax))):
                try:
                    v.set_editor_property(prop, val)
                except Exception as exc:  # noqa: BLE001
                    unreal.log_warning(f"[EW] gras {name}: {prop} niet gezet ({exc})")
            varieties.append(v)
        gt.set_editor_property("grass_varieties", varieties)
        eal.save_loaded_asset(gt)
        out[name] = gt
        unreal.log_warning(f"[EW] grassoort GT_{name}: {len(varieties)} varianten")
    return out


def add_grass_output(mat, mask, mask2, grass_types):
    node = expr(mat, unreal.MaterialExpressionLandscapeGrassOutput, 400, 1600)
    inputs = []
    for name, gt in grass_types.items():
        gi = unreal.GrassInput()
        gi.set_editor_property("name", name)
        gi.set_editor_property("grass_type", gt)
        inputs.append(gi)
    node.set_editor_property("grass_types", inputs)
    y = 1500
    for name in grass_types:
        c = expr(mat, unreal.MaterialExpressionCustom, 100, y)
        c.set_editor_property("code", GRASS_WEIGHT[name])
        c.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
        ins = []
        for n in ("M", "N"):
            ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); ins.append(ci)
        c.set_editor_property("inputs", ins)
        mel.connect_material_expressions(mask, "RGBA", c, "M")
        mel.connect_material_expressions(mask2, "RGBA" if isinstance(mask2, unreal.MaterialExpressionTextureSample) else "",
                                         c, "N")
        if not mel.connect_material_expressions(c, "", node, name):
            unreal.log_error(f"[EW] grasuitgang {name} niet verbonden")
        y += 120


def custom(mat, code, inputs, out_type, x, y):
    """Custom-HLSL-node; inputs = [(naam, expressie, uitgang)]."""
    c = expr(mat, unreal.MaterialExpressionCustom, x, y)
    c.set_editor_property("code", code)
    c.set_editor_property("output_type", out_type)
    cis = []
    for n, _, _ in inputs:
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); cis.append(ci)
    c.set_editor_property("inputs", cis)
    for n, e, o in inputs:
        mel.connect_material_expressions(e, o, c, n)
    return c


# voren: hoek van de akkerstrook in N.b (0..1 = 0..180 graden, RD: x oost, y noord); landschapscoördinaten U = oost,
# V = zuid (m) -> strookrichting (cos a, -sin a), dwars daarop (sin a, cos a). Vervaagt van 80 naar 280 m (geen moiré).
VOOR_CODE = ("float a = N.b * 3.14159265; float2 p = float2(sin(a), cos(a));"
             " float t = dot(UV, p) / %(d).3f;"
             " float k = saturate(N.g * 1.5) * saturate(1 - (D - 8000) / 20000);")
# sterkte verlaagd 2026-11-07 (opname: van dichtbij te sterk): kleur 0.72+0.42r -> 0.8+0.3r, reliëf 0.45 -> 0.2
VOOR_KLEUR = VOOR_CODE + " float r = 0.5 + 0.5 * sin(t * 6.2831853); return C * lerp(1.0, 0.8 + 0.3 * r, k);"
VOOR_NORMAAL = VOOR_CODE + " float s = 0.2 * cos(t * 6.2831853) * k; return normalize(float3(T.xy - p * s, T.z));"


# ---- grond v2 (2026-11-12) -------------------------------------------------------------------------------------------
# Rand van het pad: geen vage overgang van een meter maar een rafelige rand (ruis op 3,7 m verschuift de drempel).
PAD_RAND = "return saturate((A - 0.5) * 2.4 + 0.5 + (R - 0.5) * 0.8);"
# Aangestampte grond: minder oranje, en in vlekken donker en vochtig (ruis op 9 m).
PAD_KLEUR = "float v = saturate(R * 1.9 - 0.5); return C * T.rgb * lerp(0.6, 1.0, v);"
# Keien: waar de ruis (23 m) hoog is ligt er aarde overheen; de rest volgt het masker.
KEIEN_ALFA = "float cover = saturate((R - 0.62) * 4.0) * 0.9; return saturate(K * 1.15) * (1 - cover);"
GOOT_HALF_M = 0.40          # middengoot: halve breedte (m); alleen waar landmask3.A (goot) aan staat
# Karrenspoor. L = afstand tot de hartlijn (0..1, 0.5 = hartlijn), Lx/Ly = dezelfde kaart 1 texel verder (voor de
# richting dwars op de weg), M3 = masker 3, R = ruis op 7 m (slingert het spoor), D = diepte (vervaagt 60 -> 150 m).
SPOOR_CODE = ("float lat = (L - 0.5) * %(range).2f;"
              " float w = lat + (R.r - 0.5) * 0.30 + (R.g - 0.5) * 0.14;"
              " float a = abs(w);"
              " float k = saturate(M3.g * 1.2) * saturate(1 - (D - 6000) / 9000);"
              " float tri = saturate(1 - abs(a - 0.72) / 0.19);"
              " float g = tri * tri * (3 - 2 * tri);"
              " float mid = saturate(1 - a / 0.45) * saturate(M3.b * 1.3) * k * saturate(R.b * 2.4 - 0.35);"
              # middengoot op de keien (visuele review c, 2026-11-23): V-vormig, GOOT_HALF breed aan elke kant, ~4 cm diep,
              # donker en vuil (mest/aarde in vlekken via de ruis), vochtig; vervaagt 40 -> 120 m
              " float kg = saturate(M3.a * 1.2) * saturate(M3.r * 1.3 - 0.2) * saturate(1 - (D - 4000) / 8000);"
              " float wg = lat + (R.r - 0.5) * 0.08;"
              " float ag = abs(wg);"
              # vlakke bodem met een rand van 8 cm (geen lijn maar een strook)
              " float gt = saturate((%(goot).2f - ag) / 0.08) * kg;"
              " float gin = (ag < %(goot).2f && ag > %(goot).2f - 0.12) ? kg : 0.0;"
              " float vuil = saturate(R.b * 2.2 - 0.55);")
SPOOR_KLEUR = SPOOR_CODE + (" float3 c = lerp(C, C * float3(0.55, 0.52, 0.48), g * k * 0.85);"
                            " c = lerp(c, C * float3(0.36, 0.31, 0.24), gt * (0.7 + 0.3 * vuil));"
                            " return lerp(c, G, mid * 0.8);")
SPOOR_NORMAAL = SPOOR_CODE + (" float2 gr = float2((Lx - L) / %(mx).4f, (Ly - L) / %(my).4f);"
                              " float2 p = gr / max(length(gr), 1e-5);"
                              " float dg = (abs(a - 0.72) < 0.19) ? ((a < 0.72) ? 1.0 : -1.0) : 0.0;"
                              " float s = -0.07 * 6 * tri * (1 - tri) * dg / 0.19 * sign(w) * k;"
                              " s += 0.04 / 0.12 * sign(wg) * gin;"
                              " return normalize(float3(T.xy - p * s, T.z));")
SPOOR_RUW = SPOOR_CODE + " return lerp(lerp(Ro, 0.5, g * k * 0.45), 0.22, gt * (0.75 - 0.35 * vuil));"
SPOOR_HOOGTE = SPOOR_CODE + (" return H - %(spoor).1f * g * k - %(goot).1f * gt;")
SPOOR_PLAS = SPOOR_CODE + " return max(max(P, g * k), gt);"


def build_material(textures, mask_tex, sizes, avgs, grass_types=None, mask2_tex=None, mask3_tex=None, lat_tex=None,
                   disp_tex=None):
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
    mask2 = sampler(mat, mask2_tex, div, -2000, 250, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR) if mask2_tex is not None else None
    v2 = mask3_tex is not None and lat_tex is not None and "Keien" in textures
    mask3 = sampler(mat, mask3_tex, div, -2000, 1000, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR) if v2 else None

    # ruis (Tools/Textures/gen_materials_1535.py, geïmporteerd door setup_building_materials.py)
    ruis_tex = eal.load_asset("/Game/Exoworld/Era1500/Textures/Bouw/Ruis/T_Ruis")
    def ruis_at(meters, x, y_):
        k = expr(mat, unreal.MaterialExpressionConstant, x - 300, y_ + 60); k.set_editor_property("r", meters)
        d = expr(mat, unreal.MaterialExpressionDivide, x - 150, y_)
        mel.connect_material_expressions(coords, "", d, "A"); mel.connect_material_expressions(k, "", d, "B")
        return sampler(mat, ruis_tex, d, x, y_, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)   # T_Ruis is als masker (lineair) geïmporteerd
    mix_mask = ruis_at(23.0, -2000, 400)          # waar de tweede laag doorkomt
    macro_ruis = ruis_at(61.0, -2000, 600)        # vlekken op grote schaal
    rand_ruis = ruis_at(3.7, -2000, 1200) if v2 else None       # rafelrand van het pad
    vlek_ruis = ruis_at(9.0, -2000, 1400) if v2 else None       # vochtige plekken op aangestampte grond
    spoor_ruis = ruis_at(7.0, -2000, 1600) if v2 else None      # slingeren van het karrenspoor

    # vervaging op afstand voor alle lagen behalve gras (dat heeft een eigen, verdere overgang)
    depth_all = expr(mat, unreal.MaterialExpressionPixelDepth, -2400, 800)
    dk0 = expr(mat, unreal.MaterialExpressionConstant, -2400, 880); dk0.set_editor_property("r", 1500.0)
    dk1 = expr(mat, unreal.MaterialExpressionConstant, -2400, 940); dk1.set_editor_property("r", 7500.0)
    dsub = expr(mat, unreal.MaterialExpressionSubtract, -2250, 820)
    mel.connect_material_expressions(depth_all, "", dsub, "A"); mel.connect_material_expressions(dk0, "", dsub, "B")
    ddiv = expr(mat, unreal.MaterialExpressionDivide, -2150, 820)
    mel.connect_material_expressions(dsub, "", ddiv, "A"); mel.connect_material_expressions(dk1, "", ddiv, "B")
    far_fade = expr(mat, unreal.MaterialExpressionSaturate, -2050, 820)
    mel.connect_material_expressions(ddiv, "", far_fade, "")

    layers = {}
    heights = {}
    y = -1600
    for name in ORDER + (["Akker"] if mask2 is not None and "Akker" in textures else []) + (["Keien"] if v2 else []):
        tex = textures[name]
        tile = scalar(mat, f"Tegelmaat_{name}", sizes[name], -2400, y)
        uv = expr(mat, unreal.MaterialExpressionDivide, -2200, y)
        mel.connect_material_expressions(coords, "", uv, "A")
        mel.connect_material_expressions(tile, "", uv, "B")
        diff_a = sampler(mat, tex["diff"], uv, -1900, y, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
        # tegen herhaling: dezelfde texture gedraaid (40 graden) en 1,6x groter, gemengd via de ruis
        rot = expr(mat, unreal.MaterialExpressionCustom, -2050, y + 120)
        rot.set_editor_property("code", "return float2(UV.x * 0.766 - UV.y * 0.643, UV.x * 0.643 + UV.y * 0.766) * 0.62 + 0.37;")
        rot.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT2)
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", "UV"); rot.set_editor_property("inputs", [ci])
        mel.connect_material_expressions(uv, "", rot, "UV")
        diff_b = sampler(mat, tex["diff"], rot, -1900, y + 120, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
        # keien niet mengen met de gedraaide, grotere kopie: dat geeft keien van twee maten door elkaar (opname 2026-11-12)
        if name == "Keien":
            diff = diff_a
        elif name == "Pad" and PAD_EIGEN:
            # eigen textuur met stro en steentjes: half gemengd geeft doorschijnende halmen -> scherpe overgang
            alfa = custom(mat, "return saturate((R - 0.5) * 6.0 + 0.5);", [("R", mix_mask, "G")],
                          unreal.CustomMaterialOutputType.CMOT_FLOAT1, -1850, y + 60)
            diff = lerp(mat, diff_a, diff_b, alfa, -1750, y)
        else:
            diff = lerp(mat, diff_a, diff_b, mix_mask, -1750, y, alpha_out="G")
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
        if name != "Gras":
            # ver weg (15 -> 90 m) naar de gemiddelde kleur van de laag: geen zichtbaar herhalend patroon
            avg_c = expr(mat, unreal.MaterialExpressionConstant3Vector, -1500, y + 700)
            avg_c.set_editor_property("constant", unreal.LinearColor(*avgs[name], 1))
            color = lerp(mat, color, avg_c, far_fade, -1300, y + 50)
            # reliëf ook vervagen, anders tekent de normal map het patroon nog in licht en schaduw
            flat = expr(mat, unreal.MaterialExpressionConstant3Vector, -1500, y + 780)
            flat.set_editor_property("constant", unreal.LinearColor(0, 0, 1, 1))
            nor = lerp(mat, nor, flat, far_fade, -1300, y + 260)
        if name == "Zand":
            # heidezand was te fel in de lage ochtendzon (gebruiker 2026-11-04): albedo ~22% omlaag, iets minder geel
            # (texture gemiddeld lineair 0.39/0.31/0.16 -> ~0.30/0.24/0.13; stuifzand op de Veluwe ligt rond 0,25)
            tz = expr(mat, unreal.MaterialExpressionVectorParameter, -1150, y + 300)
            tz.set_editor_property("parameter_name", "Tint_Zand")
            tz.set_editor_property("default_value", unreal.LinearColor(0.78, 0.78, 0.82, 1))
            tz.set_editor_property("group", "Bodem")
            color = mul(mat, color, tz, -1000, y + 50)
        if name == "Keien":
            # keien in de zon bijna wit in smalle straten (visuele review opnieuw, 2026-11-23): de belichting stelt af op de
            # schaduw. Oude straatkeien zijn vuil en verweerd: ~28% donkerder, iets bruiner (texture gem. lineair 0.108/0.091/0.075)
            tk = expr(mat, unreal.MaterialExpressionVectorParameter, -1150, y + 300)
            tk.set_editor_property("parameter_name", "Tint_Keien")
            tk.set_editor_property("default_value", unreal.LinearColor(0.74, 0.72, 0.68, 1))
            tk.set_editor_property("group", "Bodem")
            color = mul(mat, color, tk, -1000, y + 50)
        if name == "Pad" and v2:
            tp = expr(mat, unreal.MaterialExpressionVectorParameter, -1150, y + 300)
            tp.set_editor_property("parameter_name", "Tint_Pad")
            # brown_mud_dry (Poly Haven) was te oranje; de eigen textuur heeft al de goede kleur (iets lichter)
            tp.set_editor_property("default_value", unreal.LinearColor(1.15, 1.15, 1.15, 1) if PAD_EIGEN
                                   else unreal.LinearColor(0.74, 0.80, 0.86, 1))
            tp.set_editor_property("group", "Bodem")
            color = custom(mat, PAD_KLEUR, [("C", color, ""), ("R", vlek_ruis, "G"), ("T", tp, "")],
                           unreal.CustomMaterialOutputType.CMOT_FLOAT3, -1000, y + 50)
        if name == "Akker":
            # voren in kleur (ruggen licht, voren donker) en reliëf, alleen op de geploegde stroken
            vd = expr(mat, unreal.MaterialExpressionPixelDepth, -1150, y + 500)
            d = {"d": VOOR_AFSTAND_M}
            color = custom(mat, VOOR_KLEUR % d, [("UV", coords, ""), ("N", mask2, "RGBA"), ("D", vd, ""), ("C", color, "")],
                           unreal.CustomMaterialOutputType.CMOT_FLOAT3, -1000, y + 50)
            nor = custom(mat, VOOR_NORMAAL % d, [("UV", coords, ""), ("N", mask2, "RGBA"), ("D", vd, ""), ("T", nor, "")],
                         unreal.CustomMaterialOutputType.CMOT_FLOAT3, -1000, y + 260)
        if disp_tex and name in disp_tex:
            # hoogte in cm (zie DISP_LAAG); voren op de akker als echte ruggen
            hs = sampler(mat, disp_tex[name], uv, -1900, y + 560, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
            mid_, sch_ = DISP_LAAG[name]
            code = f"return (T - {mid_:.3f}) * {sch_:.2f};"
            ins = [("T", hs, "R")]
            if name == "Akker":
                code = (VOOR_CODE % {"d": VOOR_AFSTAND_M}) + (f" return (T - {mid_:.3f}) * {sch_:.2f}"
                                                             f" + {DISP_VOOR_CM:.1f} * sin(t * 6.2831853) * k;")
                d0 = expr(mat, unreal.MaterialExpressionConstant, -1700, y + 640)    # geen PixelDepth in displacement
                ins += [("UV", coords, ""), ("N", mask2, "RGBA"), ("D", d0, "")]
            heights[name] = custom(mat, code, ins, unreal.CustomMaterialOutputType.CMOT_FLOAT1, -1750, y + 560)
        layers[name] = (color, nor, arm)
        y += 900

    if mask2 is not None:
        # heidebodem: bosgrondtextuur met een paarsbruine tint, in vlekken olijfbruin (mos/grassen)
        bc, bn, ba = layers["Bosgrond"]
        t1 = expr(mat, unreal.MaterialExpressionVectorParameter, -1150, y)
        t1.set_editor_property("parameter_name", "Tint_Heide")
        t1.set_editor_property("default_value", unreal.LinearColor(*TINT_HEIDE, 1))
        t1.set_editor_property("group", "Bodem")
        t2 = expr(mat, unreal.MaterialExpressionVectorParameter, -1150, y + 150)
        t2.set_editor_property("parameter_name", "Tint_HeideMos")
        t2.set_editor_property("default_value", unreal.LinearColor(*TINT_HEIDE_MOS, 1))
        t2.set_editor_property("group", "Bodem")
        # verder weg (heidestruikjes = landschapsgras, weg na 60 m) naar de donkere kleur van de hei zelf, anders oogt de
        # heide in de verte bleek (roadmap "Biodiversiteit", 2026-11-21): 35 -> 60 m overvloeien naar Tint_HeideVer
        t3 = expr(mat, unreal.MaterialExpressionVectorParameter, -1150, y + 300)
        t3.set_editor_property("parameter_name", "Tint_HeideVer")
        t3.set_editor_property("default_value", unreal.LinearColor(*TINT_HEIDE_VER, 1))
        t3.set_editor_property("group", "Bodem")
        hd = expr(mat, unreal.MaterialExpressionPixelDepth, -1150, y + 450)
        hc = custom(mat, "float3 c = C * lerp(T1.rgb, T2.rgb, saturate(R * 1.6 - 0.3));"
                         " float f = smoothstep(3500.0, 6000.0, D);"
                         " return lerp(c, T3.rgb * lerp(0.8, 1.1, R), f);",
                    [("C", bc, ""), ("R", macro_ruis, "R"), ("T1", t1, ""), ("T2", t2, ""), ("T3", t3, ""), ("D", hd, "")],
                    unreal.CustomMaterialOutputType.CMOT_FLOAT3, -1000, y)
        layers["Heide"] = (hc, bn, ba)
        if "Bosgrond" in heights:
            heights["Heide"] = heights["Bosgrond"]

    # mengen: gras -> bos -> zand -> pad -> modder
    base, normal, arm = layers["Gras"]
    rough_src, ao_src = (arm, "G"), (arm, "R")
    height = None
    if heights:
        height = expr(mat, unreal.MaterialExpressionConstant, -1300, 2900)      # gras: vlak
        zero_h = height
    x = -1200
    chain = [(n, mask2, MASK2_CHANNEL[n]) for n in ("Heide", "Akker") if n in layers]
    chain += [(n, mask, MASK_CHANNEL[n]) for n in ORDER[1:]]
    if v2:
        f1 = unreal.CustomMaterialOutputType.CMOT_FLOAT1
        pad_alfa = custom(mat, PAD_RAND, [("A", mask, "A"), ("R", rand_ruis, "R")], f1, -1500, -700)
        kei_alfa = custom(mat, KEIEN_ALFA, [("K", mask3, "R"), ("R", mix_mask, "R")], f1, -1500, -600)
        out = []
        for n, msk, ch in chain:
            out.append((n, pad_alfa, "") if n == "Pad" else (n, msk, ch))
            if n == "Pad":
                out.append(("Keien", kei_alfa, ""))        # keien liggen op het pad, modder (natte laagtes) eroverheen
        chain = out
    for name, msk, ch in chain:
        c, n, a = layers[name]
        base = lerp(mat, base, c, msk, x, -400, alpha_out=ch)
        normal = lerp(mat, normal, n, msk, x, 0, alpha_out=ch)
        rough = lerp(mat, rough_src[0], a, msk, x, 400, a_out=rough_src[1], b_out="G", alpha_out=ch)
        ao = lerp(mat, ao_src[0], a, msk, x, 700, a_out=ao_src[1], b_out="R", alpha_out=ch)
        rough_src, ao_src = (rough, ""), (ao, "")
        if height is not None:
            # lagen zonder hoogte (zand, bosgrond, heide) maken de grond eronder weer vlak
            height = lerp(mat, height, heights.get(name, zero_h), msk, x, 2900, alpha_out=ch)
        x += 220

    plas_extra = None
    dak_src = None
    if v2:
        # karrensporen: twee geulen op 0,72 m van de hartlijn, buiten de stad met een grasstrook ertussen
        def lat_at(du, dv, yy):
            k = expr(mat, unreal.MaterialExpressionConstant2Vector, -1700, yy + 60)
            k.set_editor_property("r", du); k.set_editor_property("g", dv)
            a = expr(mat, unreal.MaterialExpressionAdd, -1550, yy)
            mel.connect_material_expressions(div, "", a, "A"); mel.connect_material_expressions(k, "", a, "B")
            return sampler(mat, lat_tex, a, -1400, yy, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        l0 = lat_at(0.0, 0.0, 2000)
        dak_src = l0                                         # G = onder een dak (geen natheid/plassen)
        lx = lat_at(1.0 / MASK_PX, 0.0, 2200)
        ly = lat_at(0.0, 1.0 / MASK_PX, 2400)
        sd = expr(mat, unreal.MaterialExpressionPixelDepth, -1400, 2600)
        d = {"range": LATERAL_RANGE_M * 2, "goot": GOOT_HALF_M, "mx": LAND_SIZE_M[0] / MASK_PX / (LATERAL_RANGE_M * 2),
             "my": LAND_SIZE_M[1] / MASK_PX / (LATERAL_RANGE_M * 2)}
        common = [("L", l0, "R"), ("M3", mask3, "RGBA"), ("R", spoor_ruis, "RGB"), ("D", sd, "")]
        f3 = unreal.CustomMaterialOutputType.CMOT_FLOAT3
        f1 = unreal.CustomMaterialOutputType.CMOT_FLOAT1
        base = custom(mat, SPOOR_KLEUR % d, common + [("C", base, ""), ("G", layers["Gras"][0], "")], f3, -200, 2000)
        normal = custom(mat, SPOOR_NORMAAL % d, common + [("Lx", lx, "R"), ("Ly", ly, "R"), ("T", normal, "")], f3, -200, 2200)
        rough_src = (custom(mat, SPOOR_RUW % d, common + [("Ro", rough_src[0], rough_src[1])], f1, -200, 2400), "")
        plas_extra = common
        if height is not None:
            d0 = expr(mat, unreal.MaterialExpressionConstant, -400, 3150)        # geen PixelDepth in displacement
            common_h = [c for c in common if c[0] != "D"] + [("D", d0, "")]
            dh = dict(d, spoor=DISP_SPOOR_CM, goot=DISP_GOOT_CM)
            height = custom(mat, SPOOR_HOOGTE % dh, common_h + [("H", height, "")], f1, -200, 3100)

    # natheid: donkerder en gladder, vooral op modder en paden (plassen waar het masker sterk modder is)
    wet = scalar(mat, "Natheid", 0.0, -400, 1000, "Weer")      # handmatig; het weer zelf komt uit MPC_EW_Weer.Nat
    wet_w = expr(mat, unreal.MaterialExpressionAdd, -400, 1150)
    mel.connect_material_expressions(mask, "R", wet_w, "A")
    mel.connect_material_expressions(mask, "A", wet_w, "B")
    sat = expr(mat, unreal.MaterialExpressionSaturate, -250, 1150)
    mel.connect_material_expressions(wet_w, "", sat, "")
    plas = sat
    if plas_extra:
        plas = custom(mat, SPOOR_PLAS % d, plas_extra + [("P", sat, "")], unreal.CustomMaterialOutputType.CMOT_FLOAT1, -100, 1250)
    soak = expr(mat, unreal.MaterialExpressionLinearInterpolate, -100, 1100)
    k03 = expr(mat, unreal.MaterialExpressionConstant, -250, 1250); k03.set_editor_property("r", 0.3)
    k1 = expr(mat, unreal.MaterialExpressionConstant, -250, 1300); k1.set_editor_property("r", 1.0)
    mel.connect_material_expressions(k03, "", soak, "A"); mel.connect_material_expressions(k1, "", soak, "B")
    mel.connect_material_expressions(sat, "", soak, "Alpha")
    if dak_src is not None:                                  # onder een dak droog (2026-11-25)
        droog = expr(mat, unreal.MaterialExpressionOneMinus, -250, 1400)
        mel.connect_material_expressions(dak_src, "G", droog, "")
        soak = mul(mat, soak, droog, 0, 1150)
        plas = mul(mat, plas, droog, 0, 1300)
    vlek = expr(mat, unreal.MaterialExpressionLinearInterpolate, 50, -500)
    lo = expr(mat, unreal.MaterialExpressionConstant, -100, -560); lo.set_editor_property("r", 0.82)
    hi = expr(mat, unreal.MaterialExpressionConstant, -100, -500); hi.set_editor_property("r", 1.12)
    mel.connect_material_expressions(lo, "", vlek, "A"); mel.connect_material_expressions(hi, "", vlek, "B")
    mel.connect_material_expressions(macro_ruis, "B", vlek, "Alpha")
    base = mul(mat, base, vlek, 150, -450)

    weer = weer_lib()
    if weer and weer["mf_bestaat"]():
        # MF_EW_Nat (setup_weather_assets.py): droge waarden aansluiten, dan de functie ertussen. Gras wordt maar een
        # beetje donker/glad (soak 0,3), modder en paden helemaal; plassen alleen op modder/pad.
        mel.connect_material_property(base, "", unreal.MaterialProperty.MP_BASE_COLOR)
        mel.connect_material_property(normal, "", unreal.MaterialProperty.MP_NORMAL)
        mel.connect_material_property(rough_src[0], rough_src[1], unreal.MaterialProperty.MP_ROUGHNESS)
        weer["nat_aansluiten"](mat, {"Gevoeligheid": (soak, ""), "Glans": (soak, ""), "Plassen": (plas, ""),
                                     "NatExtra": (wet, "")}, 500, 0)
    else:
        # zonder weer-assets: alleen de handmatige parameter Natheid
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
    if height is not None:
        # cm -> 0..1 rond DISP_CENTER_L; ver weg vlak via displacement-fade (Nanite: kleine driehoeken kosten dan niets)
        dout = custom(mat, f"return saturate({DISP_CENTER_L:.3f} + H / {DISP_MAG_CM:.2f});", [("H", height, "")],
                      unreal.CustomMaterialOutputType.CMOT_FLOAT1, 100, 3100)
        if not unreal.EWEditorBlueprintLibrary.connect_material_displacement(mat, dout, 0):
            unreal.log_error("[EW] M_Landscape_Hattem: displacement niet aangesloten")
        mat.set_editor_property("enable_tessellation", True)
        sc = unreal.DisplacementScaling()
        sc.set_editor_property("magnitude", DISP_MAG_CM / LAND_ZSCALE)
        sc.set_editor_property("center", DISP_CENTER_L)
        mat.set_editor_property("displacement_scaling", sc)
        mat.set_editor_property("enable_displacement_fade", True)
        fr = unreal.DisplacementFadeRange()
        fr.set_editor_property("start_size_pixels", DISP_FADE_PX[0]); fr.set_editor_property("end_size_pixels", DISP_FADE_PX[1])
        mat.set_editor_property("displacement_fade_range", fr)
        mat.set_editor_property("used_with_nanite", True)
    if grass_types:
        if mask2 is None:      # zonder masker 2: een leeg masker (geen heide/akker) zodat de N-ingangen kloppen
            mask2 = expr(mat, unreal.MaterialExpressionConstant4Vector, -2000, 250)
            mask2.set_editor_property("constant", unreal.LinearColor(0, 0, 0, 0))
        add_grass_output(mat, mask, mask2, grass_types)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    return mat


def main():
    global PAD_EIGEN
    sources = json.loads((SRC / "sources.json").read_text(encoding="utf-8"))
    PAD_EIGEN = sources.get("Pad", {}).get("id") == "aangestampte_aarde"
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
    mask2_tex = import_texture(MASK2, "/Game/Exoworld/Era1500/Textures", "mask_rgba") if MASK2.exists() else None
    if mask2_tex is None:
        unreal.log_warning("[EW] landmask2_4096.png ontbreekt (build_hattem_landmask.py): geen heide/akker")
    mask3_tex = import_texture(MASK3, "/Game/Exoworld/Era1500/Textures", "mask_rgba") if MASK3.exists() else None
    lat_tex = import_texture(LATERAL, "/Game/Exoworld/Era1500/Textures", "lat_rgb") if LATERAL.exists() else None
    if mask3_tex is None or lat_tex is None:
        unreal.log_warning("[EW] landmask3/landlat ontbreekt (build_hattem_groundmask3.py): grond v1 (geen keien/sporen)")
    avgs = {layer: info.get("avg_lin", (0.2, 0.15, 0.1)) for layer, info in sources.items()}
    grass_types = make_grass_types() if eal.does_asset_exist(f"{VEG}/SM_Veg_GrassMedium01_01") else None
    disp_tex = None
    if DISP_AAN:
        # hoogtekaarten ongecomprimeerd grijs en altijd volledig geladen (alleen in de displacement gebruikt: anders
        # streamt Unreal ze naar een lage mip)
        disp_tex = {}
        for layer, info in sources.items():
            f = SRC / info["id"] / f"{info['id']}_disp_2k.jpg"
            # keien: zachtere hoogtekaart (ImageMagick -blur 0x4, 2026-11-24): de steile zijkanten rekten de van boven
            # geprojecteerde textuur uit; rondere stenen hebben dat minder
            soft = SRC / info["id"] / f"{info['id']}_dispsoft_2k.jpg"
            if layer == "Keien" and f.exists() and not soft.exists():
                import subprocess
                subprocess.run(["magick", str(f), "-blur", "0x4", "-quality", "95", str(soft)], check=False)
            if layer == "Keien" and soft.exists():
                f = soft
            if layer in DISP_LAAG and f.exists():
                disp_tex[layer] = import_texture(f, f"{TEX_DIR}/{info['id']}", "gray")
    mat = build_material(textures, mask_tex, sizes, avgs, grass_types, mask2_tex, mask3_tex, lat_tex, disp_tex)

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
    # gebakken grass maps opnieuw (2026-11-16: anders bleef in het spel het gras van het oude masker staan, bv. riet door de
    # oprit bij de Dijkpoort; pas na grass.FlushCache was het weg)
    # Nanite aan (nodig voor de displacement) of uit; bouwt de Nanite-meshes van alle proxies
    nn = unreal.EWEditorBlueprintLibrary.set_landscape_nanite(DISP_AAN)
    unreal.log_warning(f"[EW] landschap Nanite {'aan' if DISP_AAN else 'uit'} ({nn} proxies)")
    n = unreal.EWEditorBlueprintLibrary.rebuild_landscape_grass_maps()
    unreal.log_warning(f"[EW] grass maps opnieuw gebouwd ({n} proxies)")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log_warning(f"[EW] landschapsmateriaal {MAT_NAME} klaar en toegewezen aan {len(lands)} landschap(pen)")


main()
