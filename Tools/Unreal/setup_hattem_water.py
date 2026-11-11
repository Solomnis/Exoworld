"""Water in L_Hattem_1535: IJssel, uiterwaardplassen, oude rivierarm en de stukken stadsgracht die al in het terrein liggen.

Bron: Art/Terrain/Hattem_1535/water.json (Tools/Terrain/build_hattem_water.py): per waterlichaam een vereenvoudigde
contour (cm, Unreal-wereld, tegen de klok in), een peil en materiaalwaarden.
Aanpak (eigen vlakken, geen Water-plugin; zie de keuze in docs/DECISIONS.md / SESSION_LOG):
  - M_EW_Water (Shared/Materials/Water): Single Layer Water (Substrate zet het om naar een SLW-BSDF), twee schuivende
    normal-lagen in de stroomrichting, verstrooiing/absorptie als parameters;
  - per lichaam MI_EW_Water_<id> (stroomrichting, snelheid, troebelheid) en SM_EW_Water_<id>: een plat vlak, met
    GeometryScript (AppendTriangulatedPolygon, constrained Delaunay) uit de contour gemaakt, UV0 = meters (lokaal);
  - per lichaam een StaticMeshActor EWWater_<id> op het peil: geen botsing, geen schaduw, geen afstandsveld,
    niet ruimtelijk geladen (World Partition laadt ze altijd: 7 kleine meshes, en zo valt de rivier nooit weg).
Bestaande EWWater_*-actors worden eerst geladen (World Partition) en verwijderd; bestaande meshes worden overschreven.

Draaien (editor dicht):
    UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_hattem_water.py --quit"
Opties: --only <id>[,<id>]  alleen deze lichamen (andere EWWater_-actors blijven staan)
        --quit              editor sluiten als het klaar is
"""
import json
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
WATER = REPO / "Art/Terrain/Hattem_1535/water.json"
MAP = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
MAT_DIR = "/Game/Exoworld/Shared/Materials/Water"
MAT_PATH = f"{MAT_DIR}/M_EW_Water"
ASSET_DIR = "/Game/Exoworld/Era1500/Water/Hattem"
NORMAL_TEX = "/Water/Textures/Normals/T_Water_TilingNormal_Waves_02"     # uit de Water-plugin (staat aan in het project)
PREFIX = "EWWater_"

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
MP = unreal.MaterialProperty


# ------------------------------------------------------------------------------------------------ hulpjes
def log(msg):
    unreal.log_warning(f"[EW] water: {msg}")


def ensure_dir(path):
    if not eal.does_directory_exist(path):
        eal.make_directory(path)


def load_or_create(path, cls, factory):
    if eal.does_asset_exist(path):
        return eal.load_asset(path), False
    folder, name = path.rsplit("/", 1)
    return tools.create_asset(name, folder, cls, factory), True


def first(result):
    """UFUNCTIONs met een returnwaarde + uit-parameters geven in Python een tuple; neem de returnwaarde."""
    return result[0] if isinstance(result, tuple) else result


def connect(a, a_out, b, b_in, what=""):
    names = [b_in] if isinstance(b_in, str) else list(b_in)
    for n in names:
        if mel.connect_material_expressions(a, a_out, b, n):
            return True
    unreal.log_error(f"[EW] water: verbinding mislukt: {what or names[0]}")
    return False


def custom(mat, code, out_type, inputs, x, y, desc):
    c = mel.create_material_expression(mat, unreal.MaterialExpressionCustom, x, y)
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


def scalar(mat, name, value, x, y):
    p = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, x, y)
    p.set_editor_property("parameter_name", name)
    p.set_editor_property("default_value", value)
    p.set_editor_property("group", "Water")
    return p


def vector(mat, name, rgb, x, y):
    p = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, x, y)
    p.set_editor_property("parameter_name", name)
    p.set_editor_property("default_value", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    p.set_editor_property("group", "Water")
    return p


# ------------------------------------------------------------------------------------------------ materiaal
# Twee normal-lagen. UV = meters (lokaal per vlak). frac() houdt de verschuiving klein, ook na uren speeltijd.
UV_CODE = """
float l = length(Dir.xy);
float2 d = l > 1e-4 ? Dir.xy / l : float2(0.0, 0.0);
float2 w1 = float2(0.71, 0.71) * Drift;
float2 w2 = float2(-0.60, 0.80) * Drift;
float t2 = Tile * 0.37;
float2 a = UV / Tile - frac((d * Speed + w1) * T / Tile);
float2 q = d * (Speed * 0.6) + w2;
float2x2 R = float2x2(0.8, -0.6, 0.6, 0.8);
float2 b = mul(R, UV) / t2 - frac(mul(R, q) * T / t2);
return float4(a, b);
"""
# Combineren: xy optellen (vlakke "whiteout"-menging), sterkte schalen, normaliseren.
# Regenkringen (MPC_EW_Weer.Regen, R 0..1): per cel van 0,5 m een kring die uitdijt en uitdooft, twee verschoven lagen.
# UV = meters (planaire UV), T = tijd. Alleen ALU, alleen op waterpixels (2026-11-04).
RIPPLE_CODE = """
if (R > 0.01)
{
    for (int k = 0; k < 2; k++)
    {
        float2 p = UV * 2.0 + k * 0.5;
        float2 cell = floor(p);
        float2 f = frac(p) - 0.5;
        float h = frac(sin(dot(cell + k * 17.0, float2(12.9898, 78.233))) * 43758.5453);
        float ph = frac(T * (0.9 + 0.4 * h) + h);
        float2 o = (float2(frac(h * 7.13), frac(h * 3.71)) - 0.5) * 0.5;
        float2 dv = f - o;
        float r = length(dv);
        float rad = ph * 0.45;
        float ring = sin((r - rad) * 70.0) * saturate(1.0 - ph) * saturate(1.0 - abs(r - rad) * 14.0);
        xy += (r > 1e-3 ? dv / r : float2(0.0, 0.0)) * ring * 0.55 * saturate(R * 1.5) * step(h, 0.35 + 0.65 * R);
    }
}
return normalize(float3(xy, 1.0));
"""
NRM_CODE_NORMALMAP = "float2 xy = (A.xy + B.xy) * S;" + RIPPLE_CODE
NRM_CODE_COLOR = "float2 xy = ((A.xy * 2.0 - 1.0) + (B.xy * 2.0 - 1.0)) * S;" + RIPPLE_CODE
MPC_WEER = "/Game/Exoworld/Shared/Materials/Weer/MPC_EW_Weer"


def make_material():
    ensure_dir(MAT_DIR)
    # Altijd vers aanmaken: een al naar Substrate omgezet materiaal hergebruiken gaf een tweede SLW-node
    # ("only one Single Layer Water Material node", 2026-11-04). De MI's verwijzen via het pad, dus dat blijft kloppen.
    if eal.does_asset_exist(MAT_PATH):
        eal.delete_asset(MAT_PATH)
    mat, created = load_or_create(MAT_PATH, unreal.Material, unreal.MaterialFactoryNew())

    tc = mel.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -1600, -300)
    t = mel.create_material_expression(mat, unreal.MaterialExpressionTime, -1600, -200)
    flow = vector(mat, "Stroomrichting", (1.0, 0.0, 0.0), -1600, -100)
    speed = scalar(mat, "Stroomsnelheid", 0.0, -1600, 0)          # m/s
    drift = scalar(mat, "Wind", 0.03, -1600, 80)                  # m/s, rimpels die met de wind meedrijven
    tile = scalar(mat, "Golfschaal", 4.0, -1600, 160)             # m per tegel van de normal map
    strength = scalar(mat, "Golfsterkte", 0.3, -1000, 250)

    CT = unreal.CustomMaterialOutputType
    uvs = custom(mat, UV_CODE, CT.CMOT_FLOAT4, ["UV", "T", "Dir", "Speed", "Drift", "Tile"], -1300, -150, "twee stromende UV-lagen")
    for src, pin in ((tc, "UV"), (t, "T"), (flow, "Dir"), (speed, "Speed"), (drift, "Drift"), (tile, "Tile")):
        connect(src, "", uvs, pin, f"uv {pin}")
    # ComponentMask via Python gaf float4 door ("cannot cast float4 to float2", 2026-11-04): Custom-nodes met float2
    m1 = custom(mat, "return U.xy;", CT.CMOT_FLOAT2, ["U"], -1100, -250, "uv laag a")
    m2 = custom(mat, "return U.zw;", CT.CMOT_FLOAT2, ["U"], -1100, -50, "uv laag b")
    connect(uvs, "", m1, "U", "masker a"); connect(uvs, "", m2, "U", "masker b")

    tex = eal.load_asset(NORMAL_TEX) if eal.does_asset_exist(NORMAL_TEX) else None
    is_nm = False
    if tex:
        is_nm = tex.get_editor_property("compression_settings") == unreal.TextureCompressionSettings.TC_NORMALMAP
        samples = []
        for i, m in enumerate((m1, m2)):
            s = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -900, -300 + i * 250)
            s.set_editor_property("texture", tex)
            s.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if is_nm
                                  else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
            connect(m, "", s, "UVs", f"normal-laag {i}")
            samples.append(s)
        nrm = custom(mat, NRM_CODE_NORMALMAP if is_nm else NRM_CODE_COLOR, CT.CMOT_FLOAT3, ["A", "B", "S", "UV", "T", "R"],
                     -600, -150, "normal-lagen mengen + regenkringen")
        connect(samples[0], "RGB", nrm, "A"); connect(samples[1], "RGB", nrm, "B"); connect(strength, "", nrm, "S")
        connect(tc, "", nrm, "UV"); connect(t, "", nrm, "T")
        mpc = eal.load_asset(MPC_WEER) if eal.does_asset_exist(MPC_WEER) else None
        if mpc:
            rain = mel.create_material_expression(mat, unreal.MaterialExpressionCollectionParameter, -900, 250)
            rain.set_editor_property("collection", mpc)
            rain.set_editor_property("parameter_name", "Regen")
            connect(rain, "", nrm, "R", "regen")
        else:
            zero_r = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -900, 250)
            connect(zero_r, "", nrm, "R")
            log(f"{MPC_WEER} ontbreekt (setup_weather_assets.py): geen regenkringen")
        mel.connect_material_property(nrm, "", MP.MP_NORMAL)
    else:
        log(f"{NORMAL_TEX} ontbreekt (Water-plugin uit?): water zonder golfjes")

    rough = scalar(mat, "Ruwheid", 0.05, -400, 100)
    spec = scalar(mat, "Specular", 0.255, -400, 180)               # F0 ~ 0,02 (water)
    black = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 260)
    zero = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 340)   # Opacity = toplaag (schuim): geen
    zero.set_editor_property("r", 0.0)
    ok = mel.connect_material_property(rough, "", MP.MP_ROUGHNESS)
    ok &= mel.connect_material_property(spec, "", MP.MP_SPECULAR)
    ok &= mel.connect_material_property(black, "", MP.MP_BASE_COLOR)
    ok &= mel.connect_material_property(zero, "", MP.MP_OPACITY)

    # Single Layer Water-uitgang: coëfficiënten in 1/cm (water.json geeft ze per meter; de MI deelt door 100)
    slw = mel.create_material_expression(mat, unreal.MaterialExpressionSingleLayerWaterMaterialOutput, 0, 400)
    scat = vector(mat, "Verstrooiing", (0.0055, 0.0050, 0.0032), -400, 450)
    absb = vector(mat, "Absorptie", (0.0060, 0.0032, 0.0030), -400, 550)
    phase = scalar(mat, "PhaseG", 0.2, -400, 650)
    behind = scalar(mat, "KleurAchterWater", 1.0, -400, 720)
    ok &= connect(scat, "", slw, ("ScatteringCoefficients", "Scattering Coefficients"), "verstrooiing")
    ok &= connect(absb, "", slw, ("AbsorptionCoefficients", "Absorption Coefficients"), "absorptie")
    ok &= connect(phase, "", slw, ("PhaseG", "Phase G"), "phase g")
    ok &= connect(behind, "", slw, ("ColorScaleBehindWater", "Color Scale Behind Water"), "kleur achter water")
    if not ok:
        unreal.log_error("[EW] water: niet alle uitgangen van M_EW_Water verbonden")
    # Eigenschappen pas na de graaf zetten: PostEditChangeProperty kan meteen de Substrate-omzetting draaien
    # (Material.cpp, ConvertMaterialToSubstrateMaterial) en die moet de klassieke ingangen + SLW-uitgang al zien.
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
    mat.set_editor_property("two_sided", False)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_SINGLE_LAYER_WATER)
    errors = mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    log(f"M_EW_Water {'aangemaakt' if created else 'opnieuw opgebouwd'} (normal map: "
        f"{'ja, ' + ('normal' if is_nm else 'kleur') if tex else 'nee'}){' -- compileerfouten: ' + str(list(errors)) if errors else ''}")
    return mat


def make_instance(mat, body):
    path = f"{ASSET_DIR}/MI_EW_Water_{body['id']}"
    mi, _ = load_or_create(path, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, mat)
    look = body["look"]
    fx, fy = body["flow_dir"]
    # direct als parameterwaarden zetten (set_material_instance_*_parameter_value vond ze niet vlak na hercompileren,
    # zie setup_weather_assets.py)
    scalars = {"Stroomsnelheid": look["flow"], "Golfschaal": look["tile"], "Ruwheid": look["rough"],
               "Golfsterkte": 0.35 if look["flow"] > 0 else 0.18, "Wind": 0.03 if look["flow"] > 0 else 0.02}
    vectors = {"Stroomrichting": (fx, fy, 0.0),
               "Verstrooiing": tuple(v / 100.0 for v in look["scatter"]),     # 1/m -> 1/cm
               "Absorptie": tuple(v / 100.0 for v in look["absorb"])}
    sv = []
    for name, val in scalars.items():
        p = unreal.ScalarParameterValue()
        p.set_editor_property("parameter_info", unreal.MaterialParameterInfo(name))
        p.set_editor_property("parameter_value", float(val))
        sv.append(p)
    vv = []
    for name, (r, g, b) in vectors.items():
        p = unreal.VectorParameterValue()
        p.set_editor_property("parameter_info", unreal.MaterialParameterInfo(name))
        p.set_editor_property("parameter_value", unreal.LinearColor(r, g, b, 1.0))
        vv.append(p)
    mi.set_editor_property("scalar_parameter_values", sv)
    mi.set_editor_property("vector_parameter_values", vv)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi)
    return mi


# ------------------------------------------------------------------------------------------------ mesh
def make_mesh(body, mi):
    path = f"{ASSET_DIR}/SM_EW_Water_{body['id']}"
    px, py, _ = body["pivot_cm"]
    pts = [unreal.Vector2D(x - px, y - py) for x, y in body["points_cm"]]
    mesh = unreal.DynamicMesh()
    opts = unreal.GeometryScriptPrimitiveOptions()
    unreal.GeometryScript_Primitives.append_triangulated_polygon(mesh, opts, unreal.Transform(), pts, True)
    tris = mesh.get_triangle_count()
    if body.get("z_cm"):
        # lint met aflopend peil (beek): hoogte per hoekpunt op XY terugzoeken (triangulatie houdt de punten)
        zmap = {(round(x - px), round(y - py)): z for (x, y), z in zip(body["points_cm"], body["z_cm"])}
        for vid in range(mesh.get_vertex_count()):
            res = unreal.GeometryScript_MeshQueries.get_vertex_position(mesh, vid)
            pos = res[0] if isinstance(res, tuple) else res
            z = zmap.get((round(pos.x), round(pos.y)))
            if z is not None:
                unreal.GeometryScript_MeshEdits.set_vertex_position(mesh, vid, unreal.Vector(pos.x, pos.y, z))
    if tris == 0:
        unreal.log_error(f"[EW] water: {body['id']}: triangulatie mislukt ({len(pts)} punten)")
        return None
    # UV0 = meters (1 UV = 100 cm), lokaal; de normal-lagen schalen dat met Golfschaal
    plane = unreal.Transform(unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), unreal.Vector(100.0, 100.0, 100.0))
    # Python-naam van SetMeshUVsFromPlanarProjection: Unreal maakt van "UVs" "u_vs" (2026-11-04); beide proberen
    fn = (getattr(unreal.GeometryScript_UVs, "set_mesh_u_vs_from_planar_projection", None)
          or getattr(unreal.GeometryScript_UVs, "set_mesh_uvs_from_planar_projection"))
    fn(mesh, 0, plane, unreal.GeometryScriptMeshSelection())

    if eal.does_asset_exist(path):
        sm = eal.load_asset(path)
        copt = unreal.GeometryScriptCopyMeshToAssetOptions()
        copt.set_editor_property("enable_recompute_normals", False)
        copt.set_editor_property("enable_recompute_tangents", True)
        res = unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(
            mesh, sm, copt, unreal.GeometryScriptMeshWriteLOD(), True)
        outcome = res[-1] if isinstance(res, tuple) else None
        if outcome is not None and outcome != unreal.GeometryScriptOutcomePins.SUCCESS:
            unreal.log_error(f"[EW] water: {path} bijwerken mislukt ({outcome})")
            return None
    else:
        nopt = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        nopt.set_editor_property("enable_recompute_normals", False)
        nopt.set_editor_property("enable_recompute_tangents", True)
        nopt.set_editor_property("enable_nanite", False)            # Nanite + Single Layer Water: niet nodig, plat vlak
        nopt.set_editor_property("enable_collision", True)
        sm = first(unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, nopt))
        if not sm:
            unreal.log_error(f"[EW] water: {path} maken mislukt")
            return None
    sm.set_material(0, mi)
    # CPU-kopie van de driehoeken houden: UEWWaterSubsystem rastert hiermee de echte omtrek (ook in een gecookte build)
    sm.set_editor_property("allow_cpu_access", True)
    # botsing = het vlak zelf (complex als simpel), alleen voor de waad-trace
    bs = sm.get_editor_property("body_setup")
    if bs:
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    eal.save_loaded_asset(sm)
    return sm, tris


# ------------------------------------------------------------------------------------------------ kaart
def main():
    args = sys.argv[1:]
    only = None
    if "--only" in args:
        only = set(args[args.index("--only") + 1].split(","))
    data = json.loads(WATER.read_text(encoding="utf-8"))
    bodies = [b for b in data["bodies"] if not only or b["id"] in only]
    unreal.AssetRegistryHelpers.get_asset_registry().wait_for_completion()
    ensure_dir(ASSET_DIR)

    mat = make_material()
    built = []
    for b in bodies:
        mi = make_instance(mat, b)
        res = make_mesh(b, mi)
        if res:
            built.append((b, res[0], mi, res[1]))

    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.load_level(MAP)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    wpl = unreal.WorldPartitionBlueprintLibrary
    labels = {f"{PREFIX}{b['id']}" for b in bodies}
    guids = [d.guid for d in wpl.get_actor_descs()
             if str(d.label).startswith(PREFIX) and (not only or str(d.label) in labels)]
    if guids:
        wpl.load_actors(guids)
        log(f"{len(guids)} bestaande water-actors geladen om te vervangen")
    removed = 0
    for a in eas.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith(PREFIX) and (not only or lab in labels):
            eas.destroy_actor(a)
            removed += 1

    for b, sm, mi, tris in built:
        loc = unreal.Vector(*b["pivot_cm"])
        actor = eas.spawn_actor_from_class(unreal.StaticMeshActor, loc)
        actor.set_actor_location(loc, False, False)
        actor.set_actor_label(f"{PREFIX}{b['id']}")
        actor.set_folder_path("Water")
        actor.set_editor_property("is_spatially_loaded", False)
        smc = actor.static_mesh_component
        smc.set_static_mesh(sm)
        smc.set_material(0, mi)
        # geen botsing; AEWCharacter vindt het water via de tag EWWater + omtrek + peil (actor-Z). Collision via
        # GeometryScript-meshes werd niet gebouwd (trace raakte alleen het landschap, 2026-11-04).
        smc.set_collision_profile_name("NoCollision")
        actor.tags = ["EWWater"]
        smc.set_editor_property("cast_shadow", False)
        smc.set_editor_property("affect_distance_field_lighting", False)
        got = actor.get_actor_location()
        log(f"{b['id']}: {b['area_m2']} m2, {len(b['points_cm'])} punten, {tris} driehoeken, peil "
            f"{b['level_m']:+.2f} m NAP ({b['level_reason']}), actor op z {got.z / 100:+.2f} m")

    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"klaar: {len(built)}/{len(bodies)} waterlichamen geplaatst, {removed} oude actors verwijderd")

    # opruimen: SM_/MI_ van lichamen die niet meer in water.json staan (en nergens meer gebruikt worden)
    keep = {f"{pre}{b['id']}" for b in bodies for pre in ("SM_EW_Water_", "MI_EW_Water_")}
    gone = 0
    for path in sorted(eal.list_assets(ASSET_DIR, recursive=False), key=lambda p: not p.split("/")[-1].startswith("SM_")):
        name = path.split("/")[-1].split(".")[0]
        if name in keep:
            continue
        refs = [r for r in eal.find_package_referencers_for_asset(path, False) if not r.startswith(ASSET_DIR)]
        if refs:
            log(f"{name} niet opgeruimd: nog gebruikt door {refs[:3]}")
            continue
        if eal.delete_asset(path):
            gone += 1
    log(f"opgeruimd: {gone} oude watermeshes/-instanties")
    nav = [a.get_name() for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
           if a.get_class().get_name() in ("NavMeshBoundsVolume", "RecastNavMesh")]
    log(f"navmesh in de kaart: {nav if nav else 'geen'}")
    if "--quit" in args:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


main()
