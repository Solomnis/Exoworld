"""Neerleggen-invoer en de vorm van de testvoorwerpen in de wereld (idempotent).

- Maakt /Game/Input/Actions/IA_PutDown (bool) en koppelt hem in IMC_Default aan G en de D-pad omlaag
- Zet PutDownAction op BP_ThirdPersonCharacter (met compile, anders krijgen gespawnde personages None)
- Zet WorldScale op de itemdefinities, gelijk aan de geplaatste voorwerpen op L_Proving_Flat

Headless:  UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script="<pad>"
"""
import unreal

ACTION_DIR = "/Game/Input/Actions"
ACTION_NAME = "IA_PutDown"
IMC_PATH = "/Game/Input/IMC_Default"
CHARACTER_BP = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
KEYS = ("G", "Gamepad_DPad_Down")
ITEMS = "/Game/Exoworld/Shared/Data/Items/"
WORLD_SCALES = {
    "DA_Item_DebugBox": (0.3, 0.3, 0.3),
    "DA_Item_FlourSack": (0.6, 0.4, 0.4),
    "DA_Item_Knife": (0.25, 0.05, 0.03),
    "DA_Item_Stuiver": (0.06, 0.06, 0.02),
}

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
existing = {str(m.get_editor_property("key").get_editor_property("key_name"))
            for m in imc.get_editor_property("default_key_mappings").get_editor_property("mappings")
            if m.get_editor_property("action") == action}
for name in KEYS:
    if name not in existing:
        key = unreal.Key()
        key.set_editor_property("key_name", name)
        imc.map_key(action, key)
        unreal.log_warning(f"[EW] {name} -> {ACTION_NAME}")
eal.save_loaded_asset(imc, only_if_is_dirty=False)

bp = unreal.load_asset(CHARACTER_BP)
cdo = unreal.get_default_object(bp.generated_class())
cdo.set_editor_property("put_down_action", action)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eal.save_loaded_asset(bp, only_if_is_dirty=False)

for name, scale in WORLD_SCALES.items():
    item = unreal.load_asset(ITEMS + name)
    item.set_editor_property("world_scale", unreal.Vector(*scale))
    eal.save_loaded_asset(item, only_if_is_dirty=False)
    unreal.log_warning(f"[EW] {name}: WorldScale {scale}")
unreal.log_warning("[EW] neerleggen-invoer klaar")
