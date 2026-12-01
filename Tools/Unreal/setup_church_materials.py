"""Schone materialen voor de binnenkant van de kerk: MI_Kalk_Binnen en MI_Zandsteen_Binnen (2026-12-01).

  py "<pad>/setup_church_materials.py"      (voor het importeren van SM_Kerk_Hattem_Hol: de import koppelt op naam)

Het zijn kopieën van MI_Kalk en MI_Zandsteen zonder verwering (geen vuil, mos of vocht: dat is voor buiten) en met een
eigen tint. De gewone materialen en de andere gebouwen veranderen niet. Bestaan ze al, dan worden alleen de waarden
opnieuw gezet. Logregels: [EW] kerkmat: ...
"""
import unreal

DIR = "/Game/Exoworld/Era1500/Materials"
# naam -> (kopie van, tint-factor op de bestaande tint)
MATERIALS = {"MI_Kalk_Binnen": ("MI_Kalk", (1.0, 1.0, 1.0)), "MI_Zandsteen_Binnen": ("MI_Zandsteen", (1.0, 1.0, 1.0))}
OFF = ("Verwering", "Verwering_Vuil", "Verwering_Mos", "Verwering_Roet", "Verwering_Vocht")
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary


def log(m):
    unreal.log_warning(f"[EW] kerkmat: {m}")


def main():
    for name, (source, tint) in MATERIALS.items():
        src = eal.load_asset(f"{DIR}/{source}")
        if not src:
            raise RuntimeError(f"{source} ontbreekt")
        path = f"{DIR}/{name}"
        mi = eal.load_asset(path) if eal.does_asset_exist(path) else eal.duplicate_asset(f"{DIR}/{source}", path)
        if not mi or mi.get_path_name() == src.get_path_name():
            raise RuntimeError(f"kopie {name} mislukt")
        mel.set_material_instance_static_switch_parameter_value(mi, "GebruikVerwering", False)
        for prm in OFF:
            mel.set_material_instance_scalar_parameter_value(mi, prm, 0.0)
        base = mel.get_material_instance_vector_parameter_value(src, "Tint")
        mel.set_material_instance_vector_parameter_value(
            mi, "Tint", unreal.LinearColor(base.r * tint[0], base.g * tint[1], base.b * tint[2], 1.0))
        mel.update_material_instance(mi)
        ok = eal.save_loaded_asset(mi, only_if_is_dirty=False)
        sw = mel.get_material_instance_static_switch_parameter_value(mi, "GebruikVerwering")
        log(f"{name}: verwering {sw}, tint {base.r:.2f} {base.g:.2f} {base.b:.2f}, opgeslagen {ok}; "
            f"{source} verwering {mel.get_material_instance_static_switch_parameter_value(src, 'GebruikVerwering')}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
