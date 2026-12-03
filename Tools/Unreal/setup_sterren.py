"""Sterrenhemel (2026-12-03, verfijnen karavaanland: heldere nachten zonder sterren). Een grote bol om de kaart met een
additief, onbelicht materiaal M_EW_Sterren: sterren uit een vaste hash op de kijkrichting (geen textuur), verschillend van
helderheid, alleen boven de horizon, en alleen als de zon onder de horizon staat (atmosfeerlicht 0). Werkt met
UEWTimeWeatherSubsystem zonder extra code. Opnieuw draaien vervangt de bol (label EWSterren).

  py "<repo>/Tools/Unreal/setup_sterren.py" [--map karavaan|hattem]
"""
import sys

import unreal

MAPS = {"karavaan": "/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1", "hattem": "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"}
MAT = "/Game/Exoworld/Shared/Materials/M_EW_Sterren"
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

CODE = (
    "float3 d = normalize(P - C);"
    " float3 q = d * 420.0; float3 g = floor(q); float3 f = frac(q) - 0.5;"
    " float h = frac(sin(dot(g, float3(12.9898, 78.233, 37.719))) * 43758.5453);"
    " float star = step(0.9962, h);"
    " float tw = frac(h * 917.13);"
    " float b = star * (0.25 + 3.0 * tw * tw * tw) * saturate(1.0 - length(f) * 2.2);"
    " b *= saturate(d.z * 6.0);"                                   # alleen boven de horizon, zacht naar de rand
    " float night = saturate((-L.z - 0.06) / 0.14);"              # zon onder de horizon (licht 0 = zon)
    " float3 tint = lerp(float3(1.0, 0.85, 0.7), float3(0.75, 0.85, 1.0), frac(h * 53.1));"
    " return b * night * tint * 8.0;"
)


def log(m):
    unreal.log_warning(f"[EW] sterren: {m}")


def material():
    if eal.does_asset_exist(MAT):
        eal.delete_asset(MAT)
    path, name = MAT.rsplit("/", 1)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, path, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_ADDITIVE)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("apply_fogging", False), ("translucency_pass", unreal.MaterialTranslucencyPass.MTP_BEFORE_DOF)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log(f"{prop} niet te zetten: {e}")
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -800, 0)
    cam = mel.create_material_expression(m, unreal.MaterialExpressionCameraPositionWS, -800, 150)
    sun = mel.create_material_expression(m, unreal.MaterialExpressionSkyAtmosphereLightDirection, -800, 300)
    c = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -400, 0)
    c.set_editor_property("code", CODE)
    c.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ins = []
    for n in ("P", "C", "L"):
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", n)
        ins.append(ci)
    c.set_editor_property("inputs", ins)
    mel.connect_material_expressions(wp, "", c, "P")
    mel.connect_material_expressions(cam, "", c, "C")
    mel.connect_material_expressions(sun, "", c, "L")
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m


def main():
    key = sys.argv[sys.argv.index("--map") + 1] if "--map" in sys.argv else "karavaan"
    m = material()
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAPS[key]:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAPS[key])
    wpl = unreal.WorldPartitionBlueprintLibrary
    wpl.load_actors([d.guid for d in wpl.get_actor_descs()])
    old = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "EWSterren"]
    pk = [a.get_package() for a in old]
    if old:
        eas.destroy_actors(old)
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0))
    a.set_actor_label("EWSterren")
    a.set_folder_path("Lighting")
    smc = a.static_mesh_component
    smc.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Sphere"))
    smc.set_material(0, m)
    a.set_actor_scale3d(unreal.Vector(30000.0, 30000.0, 30000.0))           # bol van 15 km straal (basisvorm 50 cm)
    # GEEN botsing (2026-12-03): set_collision_enabled bleef in de editor niet bewaard; de bol had nog zijn eenvoudige
    # bolvorm als botsing en duwde alle NPC's (binnen de bol) met grote snelheid naar buiten. Profiel NoCollision houdt wel.
    smc.set_collision_profile_name("NoCollision")
    smc.set_editor_property("generate_overlap_events", False)
    smc.set_editor_property("can_character_step_up_on", unreal.CanBeCharacterBase.ECB_NO)
    smc.set_editor_property("cast_shadow", False)
    smc.set_editor_property("affect_distance_field_lighting", False)
    try:
        a.set_editor_property("is_spatially_loaded", False)
    except Exception:  # noqa: BLE001
        pass
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package()] + pk, False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"{key}: bol geplaatst, {len(old)} oude weg, opgeslagen {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
