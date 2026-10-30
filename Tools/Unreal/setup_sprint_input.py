"""Sprint-invoer voor het basispersonage (idempotent).

- Maakt /Game/Input/Actions/IA_Sprint (bool, ingedrukt houden)
- Koppelt hem in IMC_Default aan Left Shift en de linkerstick-klik
- Zet SprintAction op BP_ThirdPersonCharacter

Draaien in de editor (Cmd-veld):  py "<repo>/Tools/Unreal/setup_sprint_input.py"
of headless:  UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script="<pad>"
"""
import unreal

ACTION_DIR = "/Game/Input/Actions"
ACTION_PATH = ACTION_DIR + "/IA_Sprint"
IMC_PATH = "/Game/Input/IMC_Default"
CHARACTER_BP = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
KEYS = ("LeftShift", "Gamepad_LeftThumbstick")

eal = unreal.EditorAssetLibrary


def get_or_create_action():
    if eal.does_asset_exist(ACTION_PATH):
        return unreal.load_asset(ACTION_PATH)
    action = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        "IA_Sprint", ACTION_DIR, unreal.InputAction, unreal.InputAction_Factory())
    action.set_editor_property("value_type", unreal.InputActionValueType.BOOLEAN)
    eal.save_loaded_asset(action, only_if_is_dirty=False)
    unreal.log(f"[EW] {ACTION_PATH} aangemaakt")
    return action


def mapped_keys(imc, action):
    data = imc.get_editor_property("default_key_mappings")
    return {str(m.get_editor_property("key").get_editor_property("key_name"))
            for m in data.get_editor_property("mappings")
            if m.get_editor_property("action") == action}


def map_keys(action):
    imc = unreal.load_asset(IMC_PATH)
    existing = mapped_keys(imc, action)
    for name in KEYS:
        if name in existing:
            continue
        key = unreal.Key()
        key.set_editor_property("key_name", name)
        imc.map_key(action, key)
        unreal.log(f"[EW] {name} -> IA_Sprint in IMC_Default")
    eal.save_loaded_asset(imc, only_if_is_dirty=False)


def assign_to_character(action):
    bp = unreal.load_asset(CHARACTER_BP)
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.set_editor_property("sprint_action", action)
    # Zonder compile krijgen gespawnde personages de oude standaardwaarde (None)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    unreal.log(f"[EW] SprintAction gezet op {CHARACTER_BP}")


action = get_or_create_action()
map_keys(action)
assign_to_character(action)
unreal.log("[EW] sprint-invoer klaar")
