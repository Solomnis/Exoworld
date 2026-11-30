"""Haarkleur van een MetaHuman Character per slot: melanine (0 = blond, 1 = zwart), roodheid (0..1)
en eventueel helderheid (Lightness, standaard 0,5; 2026-11-30: 0,1 bij wenkbrauwen gaf in de
preview geen zichtbaar verschil).

  py "<pad>/setup_metahuman_haircolor.py" --char /Game/.../MHC_X --hair 0.95,0.1 [--brows 0.97,0.08[,0.5]] [--beard ..] [--mustache ..]
  --check   alleen de huidige waarden loggen, niets wijzigen
Alleen de gekozen items (niet alles wat in de palette zit) worden aangepast. Logregels: [EW] haarkleur: ...
"""
import sys

import unreal

ARGS = list(sys.argv)
SLOTS = {"--hair": "Hair", "--brows": "Eyebrows", "--beard": "Beard", "--mustache": "Mustache"}


def arg(name):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else None


def log(msg):
    unreal.log_warning(f"[EW] haarkleur: {msg}")


sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
try:
    char = unreal.load_asset(arg("--char"))
    if not char or not sub.try_add_object_to_edit(char):
        raise RuntimeError("--char is niet te bewerken")
    try:
        sub.assemble_for_preview(char)
        col = sub.get_preview_collection(char)
        inst = col.get_editor_property("default_instance")
        done = 0
        for path in inst.get_instance_parameter_item_paths():
            text = path.export_text()
            for opt, slot in SLOTS.items():
                if f"/Grooms/Bindings/{slot}" not in text:
                    continue
                params = {str(p.get_editor_property("name")): p for p in inst.get_instance_parameters(path)}
                if "Melanin" not in params or "Redness" not in params:
                    continue
                value = arg(opt)
                if value and "--check" not in ARGS:
                    names = ("Melanin", "Redness", "Lightness")
                    ok = []
                    for name, x in zip(names, value.split(",")):
                        ok.append(params[name].set_float(float(x)))
                    done += 1
                    log(f"{slot}: {value} gezet ({ok})")
                else:
                    light = f"{params['Lightness'].get_float():.3f}" if "Lightness" in params else "-"
                    log(f"{slot}: melanine {params['Melanin'].get_float():.3f}, rood {params['Redness'].get_float():.3f}, "
                        f"helderheid {light}")
        if done:
            sub.on_edit_preview_collection(char)
            log(f"{done} onderdelen aangepast")
    finally:
        sub.remove_object_to_edit(char)
    if done:
        char.modify()
        log(f"opgeslagen: {unreal.EditorAssetLibrary.save_asset(arg('--char'), False)}")
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
