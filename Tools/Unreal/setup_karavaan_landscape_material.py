"""Landschapsmateriaal voor het blokmodel van karavaanland, gebied 1 (2026-12-02, roadmap 2.3, stap 2).

  python Tools/Terrain/download_ground_textures.py --karavaan     (eerst, buiten Unreal)
  py "<repo>/Tools/Unreal/setup_karavaan_landscape_material.py"   (in de editor; zet het ook op L_Karavaan_Gebied1)

Geen verfwerk en geen maskers: de laag volgt uit de vorm van het land (automatisch materiaal ❓ speelwaarden):
  - rots (marble_cliff_01) waar het steil is: normaal.z onder ~0,80 (steiler dan ~37 graden), zachte overgang;
  - duinzand (gravelly_sand) laag: wereldhoogte onder ~20 m, met ruis in de grens;
  - droge grond (dry_ground_rocks) overal daarboven.
Textuurschaal uit sources.json (meters per tegel). Kleur, normaal en ruwheid (ARM.g); rots van drie kanten
geprojecteerd (triplanair, normaal benaderd). Groen bij water komt later.
Logregels: [EW] karavaangrond: ...
"""
import json
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "Art/Textures/Shared/Landscape_Karavaan"
TEX_DIR = "/Game/Exoworld/Shared/Textures/Landscape_Karavaan"
MAT_PATH = "/Game/Exoworld/Era1500/Materials/M_Landscape_Karavaan"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1"
ORDER = ["DrogeGrond", "Duinzand", "Rots"]
# gemiddelde lineaire kleur van de kleurtexturen (gemeten 2026-12-03), voor de verte
AVG = {"dry_ground_rocks": (0.325, 0.19, 0.086), "gravelly_sand": (0.299, 0.165, 0.075)}
# lichtstudie v01 (2026-12-05, docs/lookdev/licht_versies/README.md): de bodemtexturen zijn te oranje en te donker voor het
# Iraanse plateau (lineair R/B ~4, luminantie ~0,21; refs Rayen/Meybod/Kharanaq: R/B ~1,5-2, albedo ~0,28). Dat gaf een
# oranje en te zwakke terugkaatsing in de schaduw. Droge grond en zand (niet de rots): verzadiging x0,58, helderheid x1,3.
DETAIL_CONTRAST = 0.55   # licht v13
HOF_VERZ = 0.65   # licht v12: verzadiging hofvloer serai t.o.v. de rest van de grond
GROND_VERZADIGING, GROND_HELDERHEID = 0.58, 1.3
# lichtstudie v02: de rots (marble_cliff, lineaire luminantie 0,32, bijna wit marmer) maakte de bergen grijswit; de heuvels
# rond Kharanaq (moodboard licht #13) zijn donker grijsbruin (sRGB ~82/79/83 op 1-2 km). Rots donkerder en grijzer.
ROTS_GEM = (0.33, 0.32, 0.30)   # gemiddelde van marble_cliff (lineair, luminantie ~0,32)
ROTS_VERZADIGING, ROTS_HELDERHEID = 0.6, 0.20   # licht v06 (was 0,32): donker gesteente onder dezelfde waas = donkerder en minder contrast; licht v05: met diepblauwe lucht waren de bergen lichter dan de lucht (0,97)
VERTE_DONKER, VERTE_VERZ = 0.45, 0.3   # licht v04c2: verz. 0,5 -> 0,3 en koel grijs (bergen tint 290-340, paarsig)
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
TS = unreal.TextureCompressionSettings


def log(m):
    unreal.log_warning(f"[EW] karavaangrond: {m}")


def import_texture(path, kind):
    asset_path = f"{TEX_DIR}/{path.stem}"
    if not eal.does_asset_exist(asset_path):
        t = unreal.AssetImportTask()
        t.filename, t.destination_path = str(path), TEX_DIR
        t.automated, t.save, t.replace_existing = True, False, True
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    tex = eal.load_asset(asset_path)
    if kind == "normal":
        tex.set_editor_property("compression_settings", TS.TC_NORMALMAP)
        tex.set_editor_property("srgb", False)
    elif kind == "masks":
        tex.set_editor_property("compression_settings", TS.TC_MASKS)
        tex.set_editor_property("srgb", False)
    eal.save_loaded_asset(tex)
    return tex


def expr(mat, cls, x, y):
    return mel.create_material_expression(mat, cls, x, y)


def custom(mat, code, inputs, out_type, x, y):
    c = expr(mat, unreal.MaterialExpressionCustom, x, y)
    c.set_editor_property("code", code)
    c.set_editor_property("output_type", out_type)
    cis = []
    for n, _, _ in inputs:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", n)
        cis.append(ci)
    c.set_editor_property("inputs", cis)
    for n, e, o in inputs:
        mel.connect_material_expressions(e, o, c, n)
    return c


def sampler(mat, tex, uv, x, y, stype):
    s = expr(mat, unreal.MaterialExpressionTextureSample, x, y)
    s.set_editor_property("texture", tex)
    s.set_editor_property("sampler_type", stype)
    s.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
    mel.connect_material_expressions(uv, "", s, "UVs")
    return s


# gewichten (x = droge grond, y = zand, z = rots); N = wereldnormaal van het landschap, P = wereldpositie (cm)
WEIGHTS = (
    "float n = sin(P.x * 0.00071) * sin(P.y * 0.00053) + 0.5 * sin(P.x * 0.0023 + P.y * 0.0017);"
    " float sand = saturate((2000.0 + n * 450.0 - P.z) / 600.0);"
    # licht v11 (oordeel v10, zaagtand cam 16): de smalle drempel (0,10) volgde de driehoeken van het 1-m-raster op de
    # kloofrand (tanden van rots/zand). Breder en met ruis: van 28° naar 52° helling.
    " float rock = saturate((0.88 + 0.04 * n - N.z) / 0.26);"
    # licht v09 (oordeel v08: donkere "tanden" op de lichte voorheuvels = steile kanten van de uitlopers als gesteente):
    # buiten het vierkant pas gesteente op steile hellingen boven ~50-130 m
    " float buiten0 = saturate((max(abs(P.x), abs(P.y)) - 27000.0) / 6000.0);"
    # licht v12 (oordeel v11: donkere vlammen en stippen op de bergvoet, cam 12): in de overgangszone dook rots gevlekt op
    # (steile geulwanden + het regelmatige sinusraster n gaf ronde stippen). Onregelmatige ruis n2, en een brede zachte
    # overgang: buiten pas vanaf ~90 m gesteente, volledig rond ~230 m. v13 (oordeel v12: beige zandgordijn): vanaf ~50 m, vol ~170 m.
    " float n2 = 0.5 * sin(P.x * 0.00043 + 1.7 * sin(P.y * 0.00031)) + 0.3 * sin(P.y * 0.00097 - 0.8 * sin(P.x * 0.00061)) + 0.2 * sin((P.x + P.y) * 0.0019);"
    " float voet = saturate((P.z - 5000.0 - 2500.0 * n2) / 12000.0); voet = voet * voet * (3.0 - 2.0 * voet);"
    " rock *= lerp(1.0, voet, buiten0);"
    # bergen boven ~150 m worden rotsiger (2026-12-02), met ruis zodat er nog vlakken droge grond tussen liggen.
    # 2026-12-03 (nieuwe bergen): rots al vanaf ~115 m (gebied max 111 m) en sneller, ook minder steile hellingen daar
    " float buiten = saturate((max(abs(P.x), abs(P.y)) - 27000.0) / 6000.0);"   # licht v06: alleen buiten het speelvierkant (+-250 m)
    " float high = max(saturate((P.z - 11500.0) / 9000.0) * (1.0 - buiten), buiten * voet);"   # licht v06: hele bergwand gesteente (lichte grondvlekken = duinribbels + contrast); v08: pas vanaf ~70-130 m (voet van de uitlopers licht puin, geen donkere tanden)
    " rock = max(rock, high);"   # licht v06: zachte berghellingen ook gesteente
    " rock = max(rock, high * saturate((0.93 - N.z) / 0.08));"
    " float3 w = float3((1 - sand) * (1 - rock), sand * (1 - rock), rock);"
    " return w / max(w.x + w.y + w.z, 0.0001);"
)
MIX3 = "return A * W.x + B * W.y + C * W.z;"


def main():
    sources = json.loads((SRC / "sources.json").read_text(encoding="utf-8"))
    mat = eal.load_asset(MAT_PATH) if eal.does_asset_exist(MAT_PATH) else \
        unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_Landscape_Karavaan", MAT_PATH.rsplit("/", 1)[0],
                                                                 unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(mat)

    wp = expr(mat, unreal.MaterialExpressionWorldPosition, -1600, 0)
    vnrm = expr(mat, unreal.MaterialExpressionVertexNormalWS, -1700, 150)
    cam = expr(mat, unreal.MaterialExpressionCameraPositionWS, -1600, 300)
    # muren v05 (speeltest: "vlakke bruine muur" bij het badhuis = steile terrasrand van het landschap): de
    # vertexnormaal wordt over een smalle wand uitgesmeerd en bleef "vlak", dus geen rots en uitgerekt zand. Per pixel
    # de echte stand van het vlak (uit de afgeleiden van de wereldpositie) en de steilste van de twee nemen.
    nrm = custom(mat, "float3 f = normalize(cross(ddy(P), ddx(P))); if (f.z < 0) f = -f;"
                      " return (f.z < V.z) ? f : normalize(V);",
                 [("P", wp, ""), ("V", vnrm, "")], unreal.CustomMaterialOutputType.CMOT_FLOAT3, -1600, 150)
    w = custom(mat, WEIGHTS, [("P", wp, ""), ("N", nrm, "")], unreal.CustomMaterialOutputType.CMOT_FLOAT3, -1200, 0)
    cols, nors, roughs = [], [], []
    for i, layer in enumerate(ORDER):
        info = sources[layer]
        folder = SRC / info["id"]
        size_cm = info["size_m"] * 100.0
        diff = import_texture(folder / f"{info['id']}_diff_2k.jpg", "color")
        nor = import_texture(folder / f"{info['id']}_nor_dx_2k.jpg", "normal")
        arm = import_texture(folder / f"{info['id']}_arm_2k.jpg", "masks")
        y = 400 + i * 600
        if layer != "Rots":
            # 2026-12-02: één schaal herhaalde zichtbaar om de 4 m (rijen gelijke vlekjes). Nu twee schalen (1x en 2,7x,
            # gedraaid) gemengd met grote ruis, plus een zachte kleurvariatie op ~60 m.
            uv1 = custom(mat, f"return P.xy / {size_cm:.1f};", [("P", wp, "")], unreal.CustomMaterialOutputType.CMOT_FLOAT2, -1200, y)
            uv2 = custom(mat, f"float2 q = P.xy / {size_cm * 5.3:.1f}; return float2(q.x * 0.8 - q.y * 0.6, q.x * 0.6 + q.y * 0.8) + 0.37;",
                         [("P", wp, "")], unreal.CustomMaterialOutputType.CMOT_FLOAT2, -1200, y + 100)
            # licht v12 (oordeel v11: regelmatige schuine strepen op de duin, cam 16): de golf b is nu gebogen
            # 2026-12-03: op afstand (30-90 m) alleen de grote schaal; de kleine herhaalde van grote hoogte als vlekkenraster
            m = custom(mat, "float a = sin(P.x * 0.00041 + sin(P.y * 0.00029) * 2.0) * sin(P.y * 0.00037 + 1.7);"
                            " float b = sin(P.x * 0.0013 - P.y * 0.0011 + 2.2 * sin(P.y * 0.00047 + P.x * 0.00023) + 1.3 * sin(P.x * 0.00071 - 0.4)) * 0.35; float mm = saturate(0.5 + 0.55 * (a + b));"
                            " float f = saturate((length(P - C) - 3000.0) / 6000.0); return lerp(mm, 1.0, f);",
                       [("P", wp, ""), ("C", cam, "")], unreal.CustomMaterialOutputType.CMOT_FLOAT1, -1200, y + 200)
            pair = {}
            for key, tex, st, dy in (("c", diff, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, 0),
                                     ("n", nor, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, 200),
                                     ("r", arm, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, 400)):
                pair[key] = (sampler(mat, tex, uv1, -1000, y + dy, st), sampler(mat, tex, uv2, -950, y + dy + 60, st))
            # 2026-12-03: hoe verder weg, hoe meer de gemiddelde kleur van de textuur (gemeten, lineair); de vlekken van de
            # textuur herhaalden anders als raster van grote hoogte. De grote kleurvariatie (macro) komt er later overheen.
            avg = AVG.get(info["id"], (0.3, 0.18, 0.08))
            cols.append(custom(mat, "float3 c = lerp(A, B, M) * (0.9 + 0.2 * M);"
                                    # licht v13 (oordeel v12: regelmatige strepen op de duin dichtbij, cam 16 = de rimpels
                                    # van de textuur zelf, ook in unlit): detailcontrast naar 55 %
                                    f" c = lerp(float3({avg[0]}, {avg[1]}, {avg[2]}), c, {DETAIL_CONTRAST});"
                                    # speeltest 2026-12-03 ("gerasterd gebied" van grote hoogte): helemaal naar de
                                    # gemiddelde kleur (was 80 %), al vanaf ~180 m
                                    " float f = saturate((length(P - C) - 4000.0) / 14000.0);"
                                    f" c = lerp(c, float3({avg[0]}, {avg[1]}, {avg[2]}), f);"
                                    " float y = dot(c, float3(0.2126, 0.7152, 0.0722));"
                                    # licht v12 (oordeel v11 L5): de zonnige hofvloer van de serai kaatste via Lumen
                                    # oranje licht in de N-bogen (cam 08 R/B 1,91); binnen de serai minder verzadigd
                                    " float2 hd = abs(P.xy - float2(2500.0, 500.0)) - 1900.0;"
                                    " float hof = 1.0 - saturate(max(hd.x, hd.y) / 400.0);"
                                    f" return lerp(float3(y, y, y), c, {GROND_VERZADIGING} * lerp(1.0, {HOF_VERZ}, hof)) * {GROND_HELDERHEID};",
                               [("A", pair["c"][0], "RGB"), ("B", pair["c"][1], "RGB"), ("M", m, ""), ("P", wp, ""), ("C", cam, "")],
                               unreal.CustomMaterialOutputType.CMOT_FLOAT3, -700, y))
            nors.append(custom(mat, "float f = saturate((length(P - C) - 4000.0) / 14000.0);"   # ver weg vlak (raster)
                                    " return normalize(lerp(normalize(lerp(A, B, M)), float3(0, 0, 1), f));",
                               [("A", pair["n"][0], "RGB"), ("B", pair["n"][1], "RGB"), ("M", m, ""), ("P", wp, ""), ("C", cam, "")],
                               unreal.CustomMaterialOutputType.CMOT_FLOAT3, -700, y + 200))
            roughs.append(custom(mat, "return lerp(A, B, M);", [("A", pair["r"][0], "G"), ("B", pair["r"][1], "G"), ("M", m, "")],
                                 unreal.CustomMaterialOutputType.CMOT_FLOAT1, -700, y + 400))
            continue
        # rots: van drie kanten geprojecteerd (2026-12-02: van boven geprojecteerd was de kloofwand verticaal uitgerekt)
        tri = custom(mat, "float3 a = pow(abs(N), 4.0); return a / (a.x + a.y + a.z);", [("N", nrm, "")],
                     unreal.CustomMaterialOutputType.CMOT_FLOAT3, -1200, y - 150)
        per = {"c": [], "n": [], "r": []}
        for k, sw in enumerate(("P.xy", "P.xz", "P.yz")):
            uv = custom(mat, f"return {sw} / {size_cm:.1f};", [("P", wp, "")], unreal.CustomMaterialOutputType.CMOT_FLOAT2,
                        -1200, y + k * 120)
            # 2026-12-03: tweede, 4,3x grotere en gedraaide schaal (honingraatpatroon op de berghellingen = herhaling
            # van deze rotstextuur); met ruis gemengd zoals de andere bodems
            uv2 = custom(mat, f"float2 q = {sw} / {size_cm * 4.3:.1f}; return float2(q.x * 0.6 - q.y * 0.8, q.x * 0.8 + q.y * 0.6) + 0.21;",
                         [("P", wp, "")], unreal.CustomMaterialOutputType.CMOT_FLOAT2, -1200, y + k * 120 + 60)
            mm = custom(mat, "return saturate(0.55 + 0.35 * sin(P.x * 0.0009 + sin(P.y * 0.0007) * 1.7) * sin(P.z * 0.0011 + P.y * 0.0003));",
                        [("P", wp, "")], unreal.CustomMaterialOutputType.CMOT_FLOAT1, -1200, y + k * 120 + 90)
            for key, tex, st, out, ot, dy in (("c", diff, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, "RGB", unreal.CustomMaterialOutputType.CMOT_FLOAT3, 0),
                                              ("n", nor, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, "RGB", unreal.CustomMaterialOutputType.CMOT_FLOAT3, 200),
                                              ("r", arm, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, "G", unreal.CustomMaterialOutputType.CMOT_FLOAT1, 400)):
                s1 = sampler(mat, tex, uv, -1000 + k * 60, y + dy + k * 50, st)
                s2 = sampler(mat, tex, uv2, -950 + k * 60, y + dy + k * 50, st)
                per[key].append(custom(mat, "return lerp(A, B, M);", [("A", s1, out), ("B", s2, out), ("M", mm, "")], ot,
                                       -850 + k * 60, y + dy + k * 50))
        code = "return A * T.z + B * T.y + C * T.x;"         # xy-vlak hoort bij N.z, xz bij N.y, yz bij N.x
        for key, out, ot, dest in (("c", "RGB", unreal.CustomMaterialOutputType.CMOT_FLOAT3, cols),
                                   ("n", "RGB", unreal.CustomMaterialOutputType.CMOT_FLOAT3, nors),
                                   ("r", "G", unreal.CustomMaterialOutputType.CMOT_FLOAT1, roughs)):
            a, b, c = per[key]
            kcode = code
            ins = [("A", a, ""), ("B", b, ""), ("C", c, ""), ("T", tri, "")]
            if key == "c":
                # licht v05 (oordeel v04 L8: textuurcontrast verte 0,75-1,04x de voorgrond): vanaf 0,6 km tot 2 km naar de
                # gemiddelde rotskleur (85 %); de vorm blijft leesbaar door de geometrie, de korrel van het marmer niet
                kcode = ("float3 c = A * T.z + B * T.y + C * T.x;"
                         f" float f = saturate((length(P - Q) - 60000.0) / 140000.0) * 0.85; c = lerp(c, float3{ROTS_GEM}, f);"
                         " float y = dot(c, float3(0.2126, 0.7152, 0.0722));"
                         f" return lerp(float3(y, y, y), c, {ROTS_VERZADIGING}) * {ROTS_HELDERHEID};")
                ins += [("P", wp, ""), ("Q", cam, "")]
            dest.append(custom(mat, kcode, ins, ot, -700, y))
        log(f"{layer}: {info['id']} ({info['size_m']} m)")

    def mix(items, out, out_type, x, y):
        outs = [("" if isinstance(it, unreal.MaterialExpressionCustom) else out) for it in items]
        return custom(mat, MIX3, [("A", items[0], outs[0]), ("B", items[1], outs[1]), ("C", items[2], outs[2]), ("W", w, "")],
                      out_type, x, y)

    base = mix(cols, "RGB", unreal.CustomMaterialOutputType.CMOT_FLOAT3, -400, 0)
    normal = mix(nors, "RGB", unreal.CustomMaterialOutputType.CMOT_FLOAT3, -400, 200)
    rough = mix(roughs, "G", unreal.CustomMaterialOutputType.CMOT_FLOAT1, -400, 400)
    # paden (2026-12-03): aangestampte aarde langs de routes uit het plan (Tools/Terrain/build_karavaan_paden.py); donkerder,
    # vlakker en wat gladder dan de droge grond. Alleen binnen het speelgebied (500 x 500 m), anders zou de textuur herhalen.
    pad_png = REPO / "Art/Terrain/Karavaan_Gebied1/T_Karavaan_Paden.png"
    if pad_png.exists():
        pad_tex = import_texture(pad_png, "masks")
        uvp = custom(mat, "return float2(P.x / 100.0 + 250.0, 250.0 - P.y / 100.0) / 500.0;", [("P", wp, "")],
                     unreal.CustomMaterialOutputType.CMOT_FLOAT2, -400, 700)
        ps = sampler(mat, pad_tex, uvp, -250, 700, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
        padm = custom(mat, "return S * step(0.0, U.x) * step(U.x, 1.0) * step(0.0, U.y) * step(U.y, 1.0);",
                      [("S", ps, "R"), ("U", uvp, "")], unreal.CustomMaterialOutputType.CMOT_FLOAT1, -100, 700)
        base = custom(mat, "return lerp(B, D * float3(0.62, 0.55, 0.48), M);", [("B", base, ""), ("D", cols[0], ""), ("M", padm, "")],
                      unreal.CustomMaterialOutputType.CMOT_FLOAT3, 100, 0)
        normal = custom(mat, "return normalize(lerp(N, float3(0, 0, 1), M * 0.6));", [("N", normal, ""), ("M", padm, "")],
                        unreal.CustomMaterialOutputType.CMOT_FLOAT3, 100, 200)
        rough = custom(mat, "return lerp(R, min(R, 0.8), M);", [("R", rough, ""), ("M", padm, "")],
                       unreal.CustomMaterialOutputType.CMOT_FLOAT1, 100, 400)
    # macro-variatie (2026-12-03): grote, langzame kleurverschillen over honderden meters, zodat de herhaling van de
    # texturen op afstand minder opvalt (honingraatpatroon op de hellingen)
    base = custom(mat, "float m = sin(P.x * 0.00011 + sin(P.y * 0.00007) * 2.3) * sin(P.y * 0.00013 + 0.8)"
                       " + 0.5 * sin(P.x * 0.00031 - P.y * 0.00023);"
                       " return B * (0.92 + 0.13 * m) * float3(1.0 + 0.03 * m, 1.0, 1.0 - 0.04 * m);",
                  [("B", base, ""), ("P", wp, "")], unreal.CustomMaterialOutputType.CMOT_FLOAT3, 300, 0)
    # lichtstudie v03 (oordeel v02, L8): de verre bergen waren lichter dan de lucht boven de rug; echte bergen op het plateau
    # zijn donker gesteente (refs #13/#14: rug 0,14-0,32 x de lucht). Vanaf ~0,8 km de albedo omlaag naar x VERTE_DONKER.
    # v04 (oordeel v03: rechte rand waar de vlakte ophoudt): veel geleidelijker, vanaf 300 m tot 3 km, en grijzer (gesteente)
    base = custom(mat, f"float f = saturate((length(P - C) - 30000.0) / 270000.0); float y = dot(B, float3(0.2126, 0.7152, 0.0722));"
                       f" return lerp(B, lerp(float3(0.96 * y, y, 1.04 * y), B, {VERTE_VERZ}) * {VERTE_DONKER}, f);",
                  [("B", base, ""), ("P", wp, ""), ("C", cam, "")], unreal.CustomMaterialOutputType.CMOT_FLOAT3, 450, 0)
    mel.connect_material_property(base, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(normal, "", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    log(f"materiaal {MAT_PATH} opgeslagen")

    # op de kaart zetten
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAP_PATH:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staat een onopgeslagen kaart open: materiaal wel gemaakt, niet op de kaart gezet")
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    wpl = unreal.WorldPartitionBlueprintLibrary
    res = wpl.get_intersecting_actor_descs(unreal.Box(unreal.Vector(-60000, -60000, -30000), unreal.Vector(60000, 60000, 40000)))
    descs = res[1] if isinstance(res, tuple) else res
    wpl.load_actors([d.guid for d in descs if "Landscape" in str(getattr(d, "native_class", ""))])
    proxies = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
               if isinstance(a, unreal.LandscapeProxy)]
    lands = [a for a in proxies if isinstance(a, unreal.Landscape)]
    if len(lands) != 1:
        raise RuntimeError(f"precies één landschap verwacht, gevonden {len(lands)}")
    lands[0].set_editor_property("landscape_material", mat)
    for proxy in proxies:                             # erven het materiaal (zoals setup_landscape_material.py)
        if not isinstance(proxy, unreal.Landscape):
            proxy.set_editor_property("landscape_material", None)
            # altijd geladen (2026-12-02, landschap van 4 km): anders laadt World Partition alleen de stukken dichtbij en
            # zie je achter de rand blauwe lucht in plaats van bergen (zelfde oplossing als setup_hattem_horizon.py)
            if proxy.get_editor_property("is_spatially_loaded"):
                proxy.set_editor_property("is_spatially_loaded", False)
    log(f"{len(proxies)} landschapsdelen")
    ok = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"op {MAP_PATH.split('/')[-1]} gezet, opgeslagen {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
