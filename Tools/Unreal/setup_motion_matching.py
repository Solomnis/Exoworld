"""Zet het spelerspersonage op de Motion Matching-AnimBP uit het Game Animation Sample (idempotent).

- BP_ThirdPersonCharacter implementeert BPI_SandboxCharacter_Pawn (de AnimBP vraagt daarmee de toestand op)
- mesh = SKM_UEFN_Mannequin (het skelet van de MM-animaties), AnimClass = SandboxCharacter_CMC_ABP
- de AnimBP krijgt UEWAnimInstance als ouder (kijk-IK, ademhaling, vermoeidheid in C++)

Vereist: Tools/Unreal/migrate_gasp.py is gedraaid. De functie Get_PropertiesForAnimation wordt daarna via
de MCP (graph-DSL) ingevuld; zie docs/SESSION_LOG.md.

Headless:  UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script="<pad>" -nullrhi -unattended
"""
import unreal

CHARACTER_BP = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
INTERFACE_BP = "/Game/Blueprints/BPI_SandboxCharacter_Pawn"
MESH = "/Game/Characters/UEFN_Mannequin/Meshes/SKM_UEFN_Mannequin"
ANIM_BP = "/Game/Blueprints/SandboxCharacter_CMC_ABP"

bp = unreal.load_asset(CHARACTER_BP)
interface = unreal.load_asset(INTERFACE_BP).generated_class()

anim_bp = unreal.load_asset(ANIM_BP)
if unreal.BlueprintEditorLibrary.get_blueprint_parent_class(anim_bp) != unreal.EWAnimInstance.static_class():
    unreal.BlueprintEditorLibrary.reparent_blueprint(anim_bp, unreal.EWAnimInstance.static_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(anim_bp)
    unreal.EditorAssetLibrary.save_loaded_asset(anim_bp, only_if_is_dirty=False)
unreal.log(f"[EW] AnimBP-ouder: {unreal.BlueprintEditorLibrary.get_blueprint_parent_class(anim_bp).get_name()}")
anim_class = anim_bp.generated_class()

ok = unreal.EWEditorBlueprintLibrary.add_interface_to_blueprint(bp, interface)
unreal.log(f"[EW] interface: {ok}")

cdo = unreal.get_default_object(bp.generated_class())
mesh_comp = cdo.get_editor_property("mesh")
mesh_comp.set_editor_property("skeletal_mesh_asset", unreal.load_asset(MESH))
mesh_comp.set_editor_property("anim_class", anim_class)
# voeten precies op de onderkant van de capsule (half height 90 in de BP), kijkend langs +X
mesh_comp.set_editor_property("relative_location", unreal.Vector(0, 0, -cdo.get_editor_property("capsule_component").get_editor_property("capsule_half_height")))
mesh_comp.set_editor_property("relative_rotation", unreal.Rotator(0, 0, -90))

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
unreal.log(f"[EW] mesh={mesh_comp.get_editor_property('skeletal_mesh_asset').get_name()} anim={mesh_comp.get_editor_property('anim_class').get_name()}")

# Fab-animaties (UE5-mannequinskelet) bruikbaar maken op het UEFN-skelet: compatibele skeletten (zelfde botnamen)
PACK_SKELETONS = [
    "/Game/FreeAnimationLibrary/Demo/Characters/Mannequins/Meshes/SK_Mannequin",
    "/Game/GameAnimsPack/Demo/Mannequins/Meshes/SK_Mannequin",
    "/Game/CombatMagicAnims/Demo/Mannequins/Meshes/SK_Mannequin",
    "/Game/FreeAnimationsPack2/Demo/Mannequins/Meshes/SK_Mannequin",
    "/Game/LookWindowPack01/Demo/Characters/Meshes/SK_Mannequin",
    "/Game/Characters/Mannequins/Meshes/SK_Mannequin",
]
skeleton = unreal.load_asset("/Game/Characters/UEFN_Mannequin/Meshes/SK_UEFN_Mannequin")
compatible = [unreal.load_asset(p) for p in PACK_SKELETONS if unreal.EditorAssetLibrary.does_asset_exist(p)]
skeleton.set_editor_property("compatible_skeletons", compatible)
unreal.EditorAssetLibrary.save_loaded_asset(skeleton, only_if_is_dirty=False)
unreal.log(f"[EW] compatibele skeletten: {len(compatible)}")

# Klimanimaties: root motion aan voor schuiven en optrekken (de root beweegt in deze animaties)
for path in ["/Game/FreeAnimationLibrary/Animations/LedgeClimb/anim_LedgeClimbing_Left",
             "/Game/FreeAnimationLibrary/Animations/LedgeClimb/anim_LedgeClimbing_Right",
             "/Game/FreeAnimationLibrary/Animations/LedgeClimb/anim_LedgeClimb_ClimbUp"]:
    anim = unreal.load_asset(path)
    if anim:
        anim.set_editor_property("enable_root_motion", True)
        unreal.EditorAssetLibrary.save_loaded_asset(anim, only_if_is_dirty=False)
unreal.log("[EW] root motion aan voor klimanimaties")
