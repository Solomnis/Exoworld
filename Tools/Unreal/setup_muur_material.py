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
MI = {"MI_K_Leem": ("MI_Leem", 2.5, 1.25),   # muren v18 (v18a 1,8/1,6: korrel ja, maar liggende rijen op 10-25 m) (regisseur v17 M6/M2: "glad als stucwerk", geen korrel op 1 m; was 3,2 / 1,0)
         # v09: grotere maat, zachter reliëf (Kharanaq #10: glad handwerk, geen rotsnoppen)
       "MI_K_Kalksteen": ("MI_Zandsteen", 0.5, 1.2),   # v14: nu alleen keien (fijnere maat)
      "MI_K_Baksteen": ("MI_Baksteen_Klein", 1.2, 1.5), "MI_K_Pleister": ("MI_Leem", 2.6, 0.9),
      "MI_K_Rollaag": ("MI_Leem", 0.8, 1.2),
      "MI_K_LeemBinnen": ("MI_Leem", 1.6, 1.4)}   # lichtstudie v10: binnenwanden/-vloer kamers (kahgel), fijnere textuur   # muren v07: gemodelleerde baksteen (bogen, dakrand): geen baksteenpatroon
# tint vast (zelfde als setup_karavaan_materials.py): het opnieuw maken van M_EW_Muur wist de eigen waarden van de
# instanties (muren v03: tint werd 0 en de muren grijs/zwart)
VERZ = {"MI_K_Leem": 0.12,   # lichtstudie v04c5 (v04c4 0,18, was 0,24; v04 0,27): poortleem verz. 0,44 > refs 0,28-0,38
        "MI_K_Pleister": 0.20, "MI_K_Rollaag": 0.55, "MI_K_Baksteen": 0.5,   # muren v18d: pleister 0,34 -> 0,20 (regisseur v17 M7: "oranje ronde vlekken als stickers")
        "MI_K_Kalksteen": 0.22, "MI_K_LeemBinnen": 0.18}   # licht v13c (v13b 0,21: verz. 08/15 0,54-0,56) (oordeel v12: x1,15 te veel); v12e 0,18 (v12c 0,15: cam 06 0,97; v12b 0,22: cam 08 1,85; v10-v11 0,26)   # v09/v10: voet grijs-beige (#10), warm genoeg om bij de muur te passen
TINT = {"MI_K_Leem": (2.62, 2.46, 2.10),   # muren v19f (regisseur v18 M8: ~17 % lichter en okergeler; was 2,22/2,12/1,94)   # muren v17-proef x1,2 lichter: auto-belichting maakte het weer donker en cam 06 schaduw R/B 0,89; terug. lichtstudie v04c4 (v04c 2,26/2,12/1,86; was 2,30/2,12/1,78 uit muren v09): poortleem verz. 0,41 > 0,38
         "MI_K_Kalksteen": (0.74, 0.69, 0.61),   # muren v19b (regisseur v18 M4: voet op 25 m een grauwe strook): koeler en donkerder dan de leem, zodat de stenen op afstand lezen. muren v18f (regisseur v17 M10: kleur dichter bij de leem; was 0,92/0,88/0,80)   # muren v17 (open v16: keien grijswit -> grijs-beige, donkerder; was 1,15/1,03/0,88, verz. 0,35)
         "MI_K_Baksteen": (1.65, 1.32, 1.00),   # v14: poortkader/pijler bleek; v10: voet bijna de tint van de muur
        "MI_K_Pleister": (2.76, 2.58, 2.18), "MI_K_Rollaag": (1.35, 1.02, 0.76),   # v18d: pleister dichter bij de leem (was 2,40/2,20/1,82)
        "MI_K_LeemBinnen": (2.70, 2.63, 2.30)}   # v13c: x1,18 en geler (v13b 2,62/2,53/2,22: kamer 08 0,54, tint 14 24)   # licht v12: x1,15 lichter (kamer 08 0,52 < 0,55; v10-v11 2,30/2,18/1,88)   # lichtstudie v10 (oordeel v09: pleister te rood): leemkleur, iets lichter   # v09: baksteen bleek geel-roze (#8, #9)
# muren v07: baksteen roder (regisseur: "baksteen bijna niet te zien"), pleisterplekken lichter = nieuwer (eigen tint)
# muren v18d: binnenwanden van de kamers liggen onder het dak: geen regensporen, kroonwas of spatzone
KRIMP = {"MI_K_Leem": 1.0, "MI_K_Pleister": 0.8, "MI_K_LeemBinnen": 0.5}   # muren v19: krimpscheurtjes + stro
STREPEN = {"MI_K_LeemBinnen": 0.0,
           "MI_K_Baksteen": 2.8, "MI_K_Rollaag": 2.8}   # muren v19: >= 2 = baksteen, alleen lichte was (gewicht - 2)
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

# muren v19 (regisseur v18 M1/M3: liggende rijen op extra cam 9, stippelraster cam 3): elke richting twee keer
# bemonsterd, tweede keer op 0,71x de maat met een verschuiving, overvloeiend met grove wereldruis (~5 m)
TRI = (
    "float3 n = normalize(N); float3 w = pow(abs(n), 4.0); w /= (w.x + w.y + w.z);"
    " float2 ux = P.yz / S; float2 uy = P.xz / S; float2 uz = P.xy / S;"
    " float mb = sin(P.x / 530.0 + 1.7 * sin(P.z / 310.0)) * sin(P.y / 470.0 + P.z / 690.0); mb = smoothstep(-0.35, 0.35, mb);"
    " float2 o2 = float2(0.37, 0.61);"
    " float3 cx = lerp(Texture2DSample(T, TSampler, ux).rgb, Texture2DSample(T, TSampler, ux * 1.41 + o2).rgb, mb);"
    " float3 cy = lerp(Texture2DSample(T, TSampler, uy).rgb, Texture2DSample(T, TSampler, uy * 1.41 + o2).rgb, mb);"
    " float3 cz = lerp(Texture2DSample(T, TSampler, uz).rgb, Texture2DSample(T, TSampler, uz * 1.41 + o2).rgb, mb);"
    " return cx * w.x + cy * w.y + cz * w.z;")
TRI_N = (
    "float3 n = normalize(N); float3 w = pow(abs(n), 4.0); w /= (w.x + w.y + w.z);"
    " float2 ux = P.yz / S; float2 uy = P.xz / S; float2 uz = P.xy / S;"
    " float mb = sin(P.x / 530.0 + 1.7 * sin(P.z / 310.0)) * sin(P.y / 470.0 + P.z / 690.0); mb = smoothstep(-0.35, 0.35, mb);"
    " float2 o2 = float2(0.37, 0.61);"
    " float3 tx = lerp(Texture2DSample(T, TSampler, ux).xyz, Texture2DSample(T, TSampler, ux * 1.41 + o2).xyz, mb) * 2.0 - 1.0;"
    " float3 ty = lerp(Texture2DSample(T, TSampler, uy).xyz, Texture2DSample(T, TSampler, uy * 1.41 + o2).xyz, mb) * 2.0 - 1.0;"
    " float3 tz = lerp(Texture2DSample(T, TSampler, uz).xyz, Texture2DSample(T, TSampler, uz * 1.41 + o2).xyz, mb) * 2.0 - 1.0;"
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
    # muren v17 (open punt v16 "banen"; cam 5 verticale lijn): de strepen waren blokruis in cellen van 22 cm x 7 m en lazen
    # als harde balken. Nu smalle, slingerende regensporen (5-20 cm), schaars, vanaf net onder de dakrand naar beneden
    # uitlopend (1,5-5,5 m lang); per spoor eigen breedte, lengte en sterkte.
    " float uu = (P.x + P.y) + 7.0 * sin(P.z / 63.0 + (P.x - P.y) * 0.011) + 2.5 * sin(P.z / 19.0 + P.x * 0.03);"
    # muren v19 (regisseur v18 M7/M3: dunne, even dikke draden in een vast ritme = "kam", ook zwart over baksteen):
    # (1) groepjes: grove ruis langs de muur (~3,2 m) laat ~60 % leeg; (2) brede zachte banen (cel 70 cm, 10-40 cm
    # breed, gauss-rand); (3) ~1/4 licht (kalkwas) i.p.v. donker; (4) Strepen >= 2 = baksteenmodus: alleen lichte, vale
    # was (gewicht Strepen - 2). Kroonwas los van de sporen.
    " float bm = step(1.5, W); float Ww = W - 2.0 * bm;"
    " float gq = uu / 320.0; float g = lerp(frac(sin(floor(gq) * 45.13) * 43758.5), frac(sin((floor(gq) + 1.0) * 45.13) * 43758.5), smoothstep(0.0, 1.0, frac(gq)));"
    " float groep = smoothstep(0.52, 0.72, g);"
    " float ci = floor(uu / 70.0); float cf = frac(uu / 70.0);"
    " float rh = frac(sin(ci * 12.9898 + 1.7) * 43758.5453); float rw = frac(sin(ci * 78.233 + 0.3) * 43758.5453);"
    " float rl = frac(sin(ci * 37.719 + 2.9) * 43758.5453);"
    " float breed = 0.07 + 0.22 * rw;"
    " float dd = (cf - 0.5 - 0.15 * (rh - 0.5)) / breed; float lijn = exp(-2.0 * dd * dd);"
    " float licht = max(step(0.74, rh), bm);"
    " float hz = P.z - B.z; float top = max(2.0 * (O.z - B.z) - 68.0, 250.0);"
    # v18d: ObjectPositionWS is het MIDDEN van de bounds, niet het draaipunt (Serai_Muur_W0: draaipunt 4400, midden
    # 4723,7): hz liep vanaf halve hoogte, dus de regensporen (top 590) begonnen boven de muur en waren "bijna
    # onzichtbaar" (regisseur v17). Nu hz vanaf het draaipunt (ActorPositionWS = voet, in B) en de dakrand per object:
    # bovenkant mesh = 2 x (midden - voet) + 12 cm (voet ligt 12 cm in de grond), dakrand 80 cm lager (muur ~591,
    # toren ~833, poort ~931). ObjectBounds gaf in de shader onbruikbare waarden.
    " float lang = 150.0 + 400.0 * rl;"
    " float af = saturate(1.0 - (top - hz) / lang) * saturate((top + 30.0 - hz) / 30.0);"
    " float streep = lijn * af * groep * step(0.2, rh) * (0.55 + 0.45 * rl) * Ww;"
    # muren v18d (regisseur v17 M7 "verwering zichtbaar"): (1) kroonwas: direct onder de afdekrand een donkere,
    # vochtige strook (regen spat en loopt af) met een rafelige onderrand; (2) uitgespoelde voet: spatzone tot
    # ~0,5 m met een golvende bovenrand, donkerder en iets grauwer. Beide alleen op verticale vlakken.
    # v18d2: de rand was een regelmatige zaagtand (sinussen) en de band hard: nu 1D-waardenruis op twee schalen en een
    # zachte overgang (~70 cm), sterkste direct onder de rand. v18d4: met de sporen vermenigvuldigen, niet max()
    # (max gaf per spoorcel van 41 cm een driehoek onder de strook: regelmatige zaagtand)
    " float q1 = uu / 160.0; float q2 = uu / 55.0;"   # v18d3: fijne ruis (13 cm, 30 cm uitslag) gaf tanden
    " float n1 = lerp(frac(sin(floor(q1) * 91.7) * 43758.5), frac(sin((floor(q1) + 1.0) * 91.7) * 43758.5), smoothstep(0.0, 1.0, frac(q1)));"
    " float n2 = lerp(frac(sin(floor(q2) * 57.3) * 43758.5), frac(sin((floor(q2) + 1.0) * 57.3) * 43758.5), smoothstep(0.0, 1.0, frac(q2)));"
    " float kd = 30.0 + 70.0 * n1 + 12.0 * n2;"
    " float kroon = smoothstep(top - 60.0 - kd, top + 10.0, hz) * saturate((top + 30.0 - hz) / 30.0) * Ww;"
    " float vh = 28.0 + 26.0 * (0.5 + 0.5 * sin(uu / 31.0 + 2.0 * sin(uu / 13.0)));"
    " float spat = saturate((vh - hz) / 18.0) * saturate((hz + 15.0) / 10.0) * Ww;"
    " float vert = saturate(1.0 - abs(normalize(N).z) * 1.6);"
    " streep *= vert; kroon *= vert; spat *= vert;"
    # muren v05: holtes (AO uit de textuur) ook in de kleur, anders is een muur in de schaduw vlak (badhuis, speeltest)
    " float ao = lerp(1.0, saturate(A), 0.85);"
    # muren v08 (regisseur v07: schaduwmuur "vlakke bruine plaat", licht testen hielp niet): holte-donkering uit het
    # verschil tussen de normal map en de vlakke normaal -> reliëf zichtbaar los van het licht, ook in de schaduw
    " float holte = saturate(dot(normalize(D), normalize(N)));"
    " float cav = lerp(1.0 - 0.30 * H, 1.0, pow(holte, 6.0));"
    " float sd = 1.0 - 0.42 * streep * (1.0 - licht); float sl = 1.0 + 0.18 * streep * licht;"
    # muren v19 (regisseur v18 M6/M2: "glad als stucwerk", geen krimpscheurtjes op 2-5 m, geen stro op 1 m):
    # (1) krimpscheurtjes: randen van een voronoi-net (cel ~30 cm) op het muurvlak, alleen in plekken (~40 %), dunne
    # donkere lijn die met fwidth uitdooft (geen stippelraster op afstand); (2) stro: korte lichte haalmpjes (3-7 cm,
    # 2 mm) in cellen van 7 cm, schuine willekeurige richting, alleen van dichtbij (fwidth).
    # v19e: v19d gaf getekende lijnen in cellen van ~1 m (uu = x+y rekt uit op de toren): nu de as langs de muur
    # volgens de normaal, cellen 11 cm met kromming (domeinvervorming), haarfijn, onderbroken, alleen in plekken
    " float3 nn = normalize(N); float hu = abs(nn.x) > abs(nn.y) ? P.y : P.x;"
    " float2 q0 = float2(hu, P.z); q0 += 3.0 * float2(sin(q0.y / 7.0 + sin(q0.x / 11.0)), sin(q0.x / 9.0 + sin(q0.y / 13.0)));"
    " float2 q = q0 / 11.0; float2 qi = floor(q); float2 qf = frac(q); float d1 = 9.0, d2 = 9.0;"
    " for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { float2 gg = float2(i, j);"
    "  float2 h = frac(sin(float2(dot(qi + gg, float2(127.1, 311.7)), dot(qi + gg, float2(269.5, 183.3)))) * 43758.5453);"
    "  float dd2 = length(gg + h - qf); if (dd2 < d1) { d2 = d1; d1 = dd2; } else if (dd2 < d2) { d2 = dd2; } }"
    " float ed = (d2 - d1) * 11.0; float fw = max(fwidth(ed), 0.001);"
    " float kw = 0.12 + 0.10 * frac(sin(dot(qi, float2(7.1, 3.3))) * 43758.5);"
    " float kr = saturate((kw - ed) / fw + 0.5) * saturate(kw / fw);"
    " kr *= smoothstep(0.35, 0.6, 0.5 + 0.5 * sin(q0.x / 4.0 + 2.0 * sin(q0.y / 5.0)) * sin(q0.y / 3.0 + q0.x / 6.0) + 0.2);"
    " float kp = smoothstep(0.55, 0.75, 0.5 + 0.5 * sin(uu / 97.0 + 1.3 * sin(P.z / 61.0)) * sin(P.z / 83.0 + uu / 140.0) + 0.3 * a);"
    " float krimp = kr * kp * R * vert;"
    " float2 s = q0 / 5.0; float2 si = floor(s); float2 sf = frac(s) - 0.5;"
    " float sh = frac(sin(dot(si, float2(41.3, 289.1))) * 43758.5453); float sa = sh * 6.2832;"
    " float2 sd2 = float2(cos(sa) * sf.x + sin(sa) * sf.y, -sin(sa) * sf.x + cos(sa) * sf.y);"
    " float sl2 = 0.15 + 0.25 * frac(sh * 7.13); float sw2 = 0.022; float sfw = max(fwidth(sd2.y), 0.0005);"
    " float stro = saturate((sw2 - abs(sd2.y)) / sfw + 0.5) * saturate(sw2 / sfw) * step(abs(sd2.x), sl2) * step(0.80, sh) * R * vert;"
    " C = lerp(C, C * float3(1.18, 1.12, 0.92), stro * 0.6);"
    " float3 r = C * T * eigen * (0.88 + 0.24 * a) * (1.0 - 0.32 * vuil) * sd * sl * (1.0 - 0.28 * kroon) * ao * cav;"
    " float rl2 = dot(r, float3(0.3, 0.59, 0.11)); r = lerp(r, float3(rl2, rl2, rl2) * float3(1.0, 0.97, 0.93), 0.35 * spat);"
    " r *= 1.0 - 0.32 * krimp;"
    " return r * (1.0 - 0.28 * spat);")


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
    vlek = custom(m, VLEK, ("C", "T", "P", "V", "A", "O", "W", "D", "N", "H", "Z", "B", "R"), f3, -600, -300)
    kp_ = e(m, unreal.MaterialExpressionScalarParameter, -1400, 1550)
    kp_.set_editor_property("parameter_name", "Krimp")
    kp_.set_editor_property("default_value", 0.0)
    mel.connect_material_expressions(kp_, "", vlek, "R")
    ob = e(m, unreal.MaterialExpressionActorPositionWS, -1600, 750)       # v18d: draaipunt = voet van het object
    mel.connect_material_expressions(ob, "", vlek, "B")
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
            mel.set_material_instance_scalar_parameter_value(mi, "Strepen", STREPEN.get(name, 1.0))
            mel.set_material_instance_scalar_parameter_value(mi, "Krimp", KRIMP.get(name, 0.0))
            log(f"{name}: M_EW_Muur, texturen {[t.get_name() if t else None for t in waarden.values()]}, maat {maat} m")
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi, only_if_is_dirty=False)


try:
    main()
except Exception as ex:  # noqa: BLE001
    log(f"FOUT: {type(ex).__name__} {ex}")
log("klaar")
