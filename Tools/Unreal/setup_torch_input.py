"""Fakkel-invoer (roadmap "Fakkel in de hand", 2026-11-25; idempotent).

- Maakt /Game/Input/Actions/IA_Torch (bool) en koppelt hem in IMC_Default aan T en de eerste vrije gamepadknop (D-pad omhoog, ...)
- Zet TorchAction op BP_ThirdPersonCharacter (met compile, anders krijgen gespawnde personages None)
Het model SM_Prop_Fakkel_Hand komt uit props_1535.py (export) en import_assets.py --filter SM_Prop_Fakkel_Hand.

Gebruik (editor dicht):
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/import_assets.py --filter SM_Prop_Fakkel_Hand;py @Tools/Unreal/setup_torch_input.py;QUIT_EDITOR"
"""
import unreal

ACTION_DIR = "/Game/Input/Actions"
ACTION_NAME = "IA_Torch"
IMC_PATH = "/Game/Input/IMC_Default"
CHARACTER_BP = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
KEYS = ("T",)
# gamepad: de eerste vrije knop (D-pad links is IA_SwapShoulder, 2026-11-25)
PAD_CANDIDATES = ("Gamepad_DPad_Up", "Gamepad_DPad_Right", "Gamepad_LeftShoulder", "Gamepad_RightShoulder",
                  "Gamepad_Special_Left")

eal = unreal.EditorAssetLibrary
path = f"{ACTION_DIR}/{ACTION_NAME}"
if eal.does_asset_exist(path):
    action = unreal.load_asset(path)
else:
    action = unreal.AssetToolsHelpers.get_asset_tools().create_asset(ACTION_NAME, ACTION_DIR, unreal.InputAction, unreal.InputAction_Factory())
    action.set_editor_property("value_type", unreal.InputActionValueType.BOOLEAN)
    eal.save_loaded_asset(action, only_if_is_dirty=False)
    unreal.log_warning(f"[EW] {path} aangemaakt")

imc = unreal.load_asset(IMC_PATH)
mappings = imc.get_editor_property("default_key_mappings").get_editor_property("mappings")
existing = {str(m.get_editor_property("key").get_editor_property("key_name")) for m in mappings
            if m.get_editor_property("action") == action}
taken = {str(m.get_editor_property("key").get_editor_property("key_name")): m.get_editor_property("action").get_name()
         for m in mappings if m.get_editor_property("action") != action}
pad = next((k for k in PAD_CANDIDATES if k not in taken), None)
keys = KEYS + ((pad,) if pad else ())
for name in sorted(existing - set(keys)):                  # oude koppelingen weg (bv. D-pad links)
    key = unreal.Key()
    key.set_editor_property("key_name", name)
    imc.unmap_key(action, key)
    unreal.log_warning(f"[EW] {name} niet meer -> {ACTION_NAME}")
for name in keys:
    if name in taken:
        unreal.log_warning(f"[EW] let op: {name} is ook gekoppeld aan {taken[name]}")
    if name not in existing:
        key = unreal.Key()
        key.set_editor_property("key_name", name)
        imc.map_key(action, key)
        unreal.log_warning(f"[EW] {name} -> {ACTION_NAME}")
eal.save_loaded_asset(imc, only_if_is_dirty=False)

bp = unreal.load_asset(CHARACTER_BP)
cdo = unreal.get_default_object(bp.generated_class())
cdo.set_editor_property("torch_action", action)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eal.save_loaded_asset(bp, only_if_is_dirty=False)
unreal.log_warning("[EW] fakkel-invoer klaar")
