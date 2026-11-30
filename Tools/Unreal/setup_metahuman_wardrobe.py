"""Haar, wenkbrauwen, wimpers of baard van een MetaHuman Character kiezen (wardrobe items uit de Core Data).

  py "<pad>/setup_metahuman_wardrobe.py" --chars /Game/.../MHC_A,/Game/.../MHC_B --hair Hair_L_MessyClumps
     [--brows Eyebrows_M_Full] [--lashes Eyelashes_L_Curl] [--beard Beard_S_Stubble] [--mustache ...]
Namen zoals in /MetaHumanCharacter/Optional/Grooms/Bindings/<Soort>/WI_<naam>; "none" leegt het slot.
Logregels: [EW] wardrobe: ...
"""
import sys

import unreal

ARGS = list(sys.argv)
BIND = "/MetaHumanCharacter/Optional/Grooms/Bindings"
SLOTS = {"--hair": ("Hair", "Hair"), "--brows": ("Eyebrows", "Eyebrows"), "--lashes": ("Eyelashes", "Eyelashes"),
         "--beard": ("Beard", "Beards"), "--mustache": ("Mustache", "Mustaches")}


def arg(name, default=None):
    return ARGS[ARGS.index(name) + 1] if name in ARGS and ARGS.index(name) + 1 < len(ARGS) else default


def log(msg):
    unreal.log_warning(f"[EW] wardrobe: {msg}")


eal = unreal.EditorAssetLibrary
for path in (arg("--chars", "") or "").split(","):
    if not path:
        continue
    try:
        char = unreal.load_asset(path)
        col = char.get_editor_property("internal_collection")
        inst = col.get_editor_property("default_instance")
        done = []
        for opt, (slot, folder) in SLOTS.items():
            value = arg(opt)
            if not value:
                continue
            if value.lower() == "none":
                inst.set_single_slot_selection(slot, unreal.MetaHumanPaletteItemKey())
                done.append(f"{slot}=leeg")
                continue
            wi = unreal.load_asset(f"{BIND}/{folder}/WI_{value}")
            if not wi:
                log(f"{path}: WI_{value} niet gevonden")
                continue
            keys = list(col.get_item_keys_for_wardrobe_item(wi))
            if keys:
                key = keys[0]
            else:
                res = col.try_add_item_from_wardrobe_item(slot, wi)
                ok, key = res if isinstance(res, tuple) else (True, res)
                if not ok:
                    log(f"{path}: {value} kon niet in slot {slot}")
                    continue
            inst.set_single_slot_selection(slot, key)
            done.append(f"{slot}={value}")
        char.modify()
        eal.save_asset(path, False)
        log(f"{path}: {', '.join(done)}")
    except Exception as ex:  # noqa: BLE001
        log(f"{path}: fout {ex}")
