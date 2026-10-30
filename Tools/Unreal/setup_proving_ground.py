"""Bouwt de testomgeving van fase 0: debug-materialen + testkaart L_Proving_Flat.

Gebruik in de editor (Output Log, Python):
    py "C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Tools/Unreal/setup_proving_ground.py"
    py "C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Tools/Unreal/setup_proving_ground.py" --rebuild-map
Of headless:
    UnrealEditor-Cmd.exe <Exoworld.uproject> -run=pythonscript -script="<dit script>"

Stappen:
1. Materialen M_Debug_Grid / _Neutral / _Brick / _Wood onder /Game/Exoworld/Shared/Debug/Materials.
   Elk materiaal tekent een wereld-uitgelijnd raster (1 m dun, 10 m dik) over de basiskleur, zodat
   maten in elk beeld af te lezen zijn. De namen zijn gelijk aan de slotnamen uit Blender.
2. import_assets.py, zodat de schaalreferenties hun materialen krijgen.
3. Kaart /Game/Exoworld/Maps/Debug/L_Proving_Flat: een vlakte van 2x2 km, zon + atmosfeer +
   wolken + mist + skylight, PlayerStart, en een rij schaalreferenties bij de oorsprong.
   Een bestaande kaart blijft staan, tenzij --rebuild-map is opgegeven.
Met --reimport worden alle assets opnieuw geimporteerd (import_assets.py --all), ook ongewijzigde.
"""

import runpy
import sys
from pathlib import Path

import unreal

MAT_DIR = "/Game/Exoworld/Shared/Debug/Materials"
MAP_PATH = "/Game/Exoworld/Maps/Debug/L_Proving_Flat"
DEBUG_MESH_DIR = "/Game/Exoworld/Shared/Debug"

# Naam -> lineaire basiskleur (gelijk aan de Blender-generator)
DEBUG_MATERIALS = {
    "M_Debug_Grid": (0.18, 0.18, 0.18),
    "M_Debug_Neutral": (0.5, 0.5, 0.5),
    "M_Debug_Brick": (0.45, 0.2, 0.15),
    "M_Debug_Wood": (0.35, 0.24, 0.14),
}

# Afstand tot de dichtstbijzijnde rasterlijn in pixels (fwidth), met de as langs de normaal
# uitgeschakeld zodat een vlak niet volledig 'lijn' wordt. Geeft 0..1 terug (1 = dikke lijn).
GRID_HLSL = """
float3 n = abs(normalize(N));
float3 off = step(0.7, n) * 1e4;
float3 p1 = Pos / 100.0;
float3 d1 = abs(frac(p1 - 0.5) - 0.5) / max(fwidth(p1), 1e-5) + off;
float3 p10 = Pos / 1000.0;
float3 d10 = abs(frac(p10 - 0.5) - 0.5) / max(fwidth(p10), 1e-5) + off;
float minor = 1.0 - saturate(min(d1.x, min(d1.y, d1.z)) - 0.5);
float major = 1.0 - saturate(min(d10.x, min(d10.y, d10.z)) - 1.0);
return max(minor * 0.5, major);
"""

mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def build_material(name, rgb):
    path = f"{MAT_DIR}/{name}"
    if eal.does_asset_exist(path):
        mat = eal.load_asset(path)
        mel.delete_all_material_expressions(mat)
    else:
        mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            name, MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())

    color = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -900, 0)
    color.set_editor_property("parameter_name", "BaseColor")
    color.set_editor_property("default_value", unreal.LinearColor(*rgb, 1.0))

    world_pos = mel.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, -900, 250)
    normal = mel.create_material_expression(mat, unreal.MaterialExpressionVertexNormalWS, -900, 350)

    grid = mel.create_material_expression(mat, unreal.MaterialExpressionCustom, -600, 300)
    grid.set_editor_property("code", GRID_HLSL)
    grid.set_editor_property("description", "EW world grid")
    grid.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    inputs = []
    for input_name in ("Pos", "N"):
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", input_name)
        inputs.append(ci)
    grid.set_editor_property("inputs", inputs)
    mel.connect_material_expressions(world_pos, "", grid, "Pos")
    mel.connect_material_expressions(normal, "", grid, "N")

    darken = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -600, 0)
    darken.set_editor_property("const_b", 0.3)
    mel.connect_material_expressions(color, "", darken, "A")

    lerp = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -300, 0)
    mel.connect_material_expressions(color, "", lerp, "A")
    mel.connect_material_expressions(darken, "", lerp, "B")
    mel.connect_material_expressions(grid, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", unreal.MaterialProperty.MP_BASE_COLOR)

    rough = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 200)
    rough.set_editor_property("r", 0.85)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)

    mel.layout_material_expressions(mat)
    # De schaalobjecten zijn Nanite-meshes; zonder deze vlag zet de editor hem later zelf (en markeert het asset als gewijzigd).
    mat.set_editor_property("used_with_nanite", True)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat, only_if_is_dirty=False)
    return mat


def run_import(force=False):
    script = Path(__file__).with_name("import_assets.py")
    saved = sys.argv
    sys.argv = [str(script)] + (["--all"] if force else [])   # standaard alleen gewijzigde assets
    try:
        runpy.run_path(str(script), run_name="__main__")
    finally:
        sys.argv = saved


def spawn(cls, location=(0, 0, 0), rotation=(0, 0, 0), label=None):
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actor = actors.spawn_actor_from_class(
        cls, unreal.Vector(*location), unreal.Rotator(roll=rotation[0], pitch=rotation[1], yaw=rotation[2]))
    if label:
        actor.set_actor_label(label)
    return actor


def spawn_mesh(mesh_path, location, label, scale=(1, 1, 1), material=None, rotation=(0, 0, 0)):
    mesh = eal.load_asset(mesh_path)
    if mesh is None:
        unreal.log_warning(f"[EW] mesh ontbreekt, overgeslagen: {mesh_path}")
        return None
    actor = spawn(unreal.StaticMeshActor, location, rotation, label=label)
    comp = actor.static_mesh_component
    comp.set_static_mesh(mesh)
    actor.set_actor_scale3d(unreal.Vector(*scale))
    if material:
        comp.set_material(0, material)
    actor.set_folder_path("ScaleRefs" if "ScaleRef" in mesh_path else "Ground")
    return actor


def open_empty_map():
    """Nieuwe kaart, of de bestaande leeggemaakt. Verwijderen is onbetrouwbaar (OneDrive houdt
    het .umap vast, waarna new_level weigert), dus een bestaande kaart wordt hergebruikt."""
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    # Ook op schijf kijken: na een mislukte delete kent de registry de kaart soms niet meer
    umap = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())) / (MAP_PATH[len("/Game/"):] + ".umap")
    if not eal.does_asset_exist(MAP_PATH) and not umap.exists():
        return levels.new_level(MAP_PATH)
    if not levels.load_level(MAP_PATH):
        return False
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    old = [a for a in actors.get_all_level_actors() if not isinstance(a, unreal.WorldSettings)]
    actors.destroy_actors(old)
    unreal.log(f"[EW] bestaande kaart leeggemaakt ({len(old)} actors)")
    return True


def build_map(grid_mat):
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not open_empty_map():
        unreal.log_error(f"[EW] kon kaart niet openen of aanmaken: {MAP_PATH}")
        return

    # Grond: Engine-plane is 100x100 cm -> schaal 2000 = 2x2 km
    spawn_mesh("/Engine/BasicShapes/Plane", (0, 0, 0), "Ground_2km", (2000, 2000, 1), grid_mat)

    # Licht en lucht (alles beweegbaar: Lumen, geen gebakken licht)
    sun = spawn(unreal.DirectionalLight, (0, 0, 1000), (0, -35, -40), "Sun")
    sun_comp = sun.get_component_by_class(unreal.DirectionalLightComponent)
    sun_comp.set_mobility(unreal.ComponentMobility.MOVABLE)
    sun_comp.set_editor_property("atmosphere_sun_light", True)
    sun_comp.set_editor_property("intensity", 100000.0)      # lux, zomerzon rond het middaguur
    spawn(unreal.SkyAtmosphere, label="SkyAtmosphere")
    spawn(unreal.VolumetricCloud, label="VolumetricCloud")
    fog = spawn(unreal.ExponentialHeightFog, label="HeightFog")
    fog.get_component_by_class(unreal.ExponentialHeightFogComponent).set_volumetric_fog(True)
    sky = spawn(unreal.SkyLight, (0, 0, 500), label="SkyLight")
    sky_comp = sky.get_component_by_class(unreal.SkyLightComponent)
    sky_comp.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky_comp.set_editor_property("real_time_capture", True)

    ppv = spawn(unreal.PostProcessVolume, label="PostProcess_Global")
    ppv.set_editor_property("unbound", True)
    # Vaste belichting volgens "sunny 16": f/16, 1/100 s, ISO 100 = EV100 ~14,6 (past bij 100.000 lux)
    pps = ppv.get_editor_property("settings")
    for prop, value in (("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
                        ("auto_exposure_apply_physical_camera_exposure", True),
                        ("camera_iso", 100.0), ("camera_shutter_speed", 100.0),
                        ("depth_of_field_fstop", 16.0), ("auto_exposure_bias", 0.0)):
        pps.set_editor_property("override_" + prop, True)
        pps.set_editor_property(prop, value)
    ppv.set_editor_property("settings", pps)

    spawn(unreal.PlayerStart, (-600, 0, 100), label="PlayerStart")

    # Schaalreferenties op een rij langs +Y, kijkrichting van de PlayerStart (+X)
    # De muur loopt in Blender langs X; 90 graden draaien zodat de PlayerStart door de deur kijkt.
    refs = (("SM_ScaleRef_Cube100", 0), ("SM_ScaleRef_Door1500", 90), ("SM_ScaleRef_Person170", 0))
    for i, (name, yaw) in enumerate(refs):
        spawn_mesh(f"{DEBUG_MESH_DIR}/{name}", (0, (i - 1) * 300, 0), name.replace("SM_", ""),
                   rotation=(0, 0, yaw))

    levels.save_current_level()
    unreal.log(f"[EW] kaart opgeslagen: {MAP_PATH}")


def main(argv):
    mats = {name: build_material(name, rgb) for name, rgb in DEBUG_MATERIALS.items()}
    unreal.log(f"[EW] materialen klaar: {', '.join(mats)}")
    run_import(force="--reimport" in argv)
    if "--rebuild-map" not in argv and eal.does_asset_exist(MAP_PATH):
        unreal.log(f"[EW] kaart bestaat al, niet aangeraakt: {MAP_PATH} (gebruik --rebuild-map)")
        return
    build_map(mats["M_Debug_Grid"])


main(sys.argv[1:])
