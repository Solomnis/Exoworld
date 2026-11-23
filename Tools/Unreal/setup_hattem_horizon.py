"""Horizon rond L_Hattem_1535: een ring van vlak land (30 km) om het kaartgebied, zodat je aan de rand geen blauwe
"zee" ziet (de bodem van de SkyAtmosphere onder de horizon; visuele review 2026-11-06).

Vier grote vlakken (Engine BasicShapes Plane) rondom de landschapsrechthoek, op ~0,8 m NAP (Z = NAP in cm), met
M_EW_Verte: de gemiddelde verre graskleur van het landschap. Later: verre bomenrijen/kerktorens als horizonkaart.

Ook: de landschapsstukken (LandscapeStreamingProxy, 20 x ~508 m) altijd geladen (2026-11-23). World Partition laadt
ze anders alleen binnen het laadbereik en er zijn geen HLOD's: verder weg zat een gat in de grond waardoor je de onderkant
van de lucht zag (blauwe band; unlit zwart). Het hele landschap is 2,5 x 2 km, dus altijd geladen kost weinig.

Gebruik (editor dicht):
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_hattem_horizon.py --quit"
"""
import sys

import unreal

ARGS = list(sys.argv)
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
MAT_PATH = "/Game/Exoworld/Era1500/Materials"
LABEL = "EWHorizon_"
# kaartgebied in Unreal-cm (RD x 200000-202541, y 497699-499732; oorsprong RD 201330, 498760; Y = zuid)
X0, X1 = -133000.0, 121100.0
Y0, Y1 = -97200.0, 106100.0
FAR = 3000000.0          # 30 km
Z = 80.0                 # ~0,8 m NAP: polderhoogte rond Hattem
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def material():
    path = f"{MAT_PATH}/M_EW_Verte"
    mat = eal.load_asset(path) if eal.does_asset_exist(path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        "M_EW_Verte", MAT_PATH, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(mat)
    col = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 0)
    # verre graskleur van M_Landscape_Hattem: gemiddelde texture (0.33, 0.24, 0.11) x Tint_Gras (0.72, 1.12, 0.62)
    col.set_editor_property("constant", unreal.LinearColor(0.235, 0.27, 0.068, 1))
    rough = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 150)
    rough.set_editor_property("r", 0.95)
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    return mat


def landscape_always_loaded():
    n = 0
    for a in actors_ss.get_all_level_actors():
        if a.get_class().get_name() == "LandscapeStreamingProxy" and a.get_editor_property("is_spatially_loaded"):
            a.set_editor_property("is_spatially_loaded", False)
            n += 1
    unreal.log_warning(f"[EW] horizon: {n} landschapsstukken nu altijd geladen")


def main():
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    landscape_always_loaded()
    old = [a for a in actors_ss.get_all_level_actors() if a.get_actor_label().startswith(LABEL)]
    for a in old:
        actors_ss.destroy_actor(a)
    mat = material()
    plane = eal.load_asset("/Engine/BasicShapes/Plane")
    # vier stroken: noord en zuid over de volle breedte, oost en west ertussen (geen overlap -> geen z-fighting)
    pieces = {
        "Noord": (X0 - FAR, X1 + FAR, Y0 - FAR, Y0),
        "Zuid": (X0 - FAR, X1 + FAR, Y1, Y1 + FAR),
        "West": (X0 - FAR, X0, Y0, Y1),
        "Oost": (X1, X1 + FAR, Y0, Y1),
    }
    for name, (xa, xb, ya, yb) in pieces.items():
        a = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector((xa + xb) / 2, (ya + yb) / 2, Z))
        a.static_mesh_component.set_static_mesh(plane)
        a.static_mesh_component.set_material(0, mat)
        a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        a.static_mesh_component.set_cast_shadow(False)
        a.set_actor_scale3d(unreal.Vector((xb - xa) / 100.0, (yb - ya) / 100.0, 1.0))
        a.set_actor_label(f"{LABEL}{name}")
        a.set_folder_path("Horizon")
        try:
            a.set_editor_property("is_spatially_loaded", False)     # World Partition: altijd geladen
        except Exception:  # noqa: BLE001
            pass
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log_warning(f"[EW] horizon: 4 stroken land rond de kaart op Z {Z} cm, {len(old)} oude verwijderd")


try:
    main()
finally:
    if "--quit" in ARGS:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
