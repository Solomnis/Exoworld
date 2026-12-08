"""Materialen voor de kerkinrichting: licht altaarlinnen, kaarswas en messing (2026-12-01, roadmap blok 1.3).

  py "<repo>/Tools/Unreal/setup_church_furniture_materials.py"      (voor het importeren van SM_Kerk_*)

Kopieën van MI_Linnen en MI_IJzer met een eigen tint en ruwheid; de originelen veranderen niet. Reden: MI_Linnen is
gemiddeld net zo licht als de steen (0,43 tegen 0,46 lineair) en MI_Koper is getint ijzer (0,04 * 1,65 = 0,07), dus bijna
zwart. Messing krijgt daarom de lichte kleurtextuur van de binnenkalk en houdt de metaal- en reliëftextuur van ijzer.
Tinten zijn berekend uit het gemiddelde van de textuur naar een doelkleur ❓ (lineair). Bestaan ze al, dan worden alleen
de waarden opnieuw gezet. Logregels: [EW] kerkspulmat: ...
"""
import unreal

DIR = "/Game/Exoworld/Era1500/Materials"
TEX = "/Game/Exoworld/Era1500/Textures"
LINNEN, KALK = (0.43, 0.38, 0.26), (0.76, 0.73, 0.64)      # gemeten gemiddelden van T_*_D (lineair)
# naam -> (kopie van, kleurtextuur of None, gemiddelde van de kleurtextuur, doelkleur, ruwheid (keer de textuur))
MATERIALS = {"MI_Altaarlinnen": ("MI_Linnen", None, LINNEN, (0.72, 0.69, 0.60), 1.0),
             "MI_Kaarswas": ("MI_Linnen", None, LINNEN, (0.72, 0.63, 0.42), 0.55),
             "MI_Messing": ("MI_IJzer", "Kalk_Binnen/T_Kalk_Binnen_D", KALK, (0.78, 0.56, 0.26), 0.75),
             # 2026-12-02 (blok 1.5): schrift van de koster
             "MI_Leer": ("MI_Linnen", None, LINNEN, (0.10, 0.055, 0.03), 0.6),
             "MI_Papier": ("MI_Linnen", None, LINNEN, (0.66, 0.60, 0.46), 0.9),
             # 2026-12-08 (blok 1.5, hint 1): klokkentouw van hennep; waar de handen trekken donker en gladder
             "MI_Hennep": ("MI_Linnen", None, LINNEN, (0.30, 0.24, 0.15), 1.0),
             "MI_Hennep_Vuil": ("MI_Linnen", None, LINNEN, (0.19, 0.15, 0.10), 0.6)}
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary


def log(m):
    unreal.log_warning(f"[EW] kerkspulmat: {m}")


def main():
    need = [f"{DIR}/{src}" for src, *_ in MATERIALS.values()] + [f"{TEX}/{t}" for _, t, *_ in MATERIALS.values() if t]
    missing = [p for p in need if not eal.does_asset_exist(p)]
    if missing:
        raise RuntimeError(f"ontbreekt: {missing}; niets veranderd")
    for name, (source, color, mean, target, rough) in MATERIALS.items():
        path = f"{DIR}/{name}"
        mi = eal.load_asset(path) if eal.does_asset_exist(path) else eal.duplicate_asset(f"{DIR}/{source}", path)
        if not mi or mi.get_name() != name:
            raise RuntimeError(f"kopie {name} mislukt")
        tint = [t / m for t, m in zip(target, mean)]
        mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint, 1.0))
        mel.set_material_instance_scalar_parameter_value(mi, "Ruwheid", rough)
        if color:
            mel.set_material_instance_texture_parameter_value(mi, "Kleur", eal.load_asset(f"{TEX}/{color}"))
        mel.update_material_instance(mi)
        ok = eal.save_loaded_asset(mi, only_if_is_dirty=False)
        got = mel.get_material_instance_vector_parameter_value(mi, "Tint")
        kleur = mel.get_material_instance_texture_parameter_value(mi, "Kleur")
        log(f"{name}: tint {got.r:.2f} {got.g:.2f} {got.b:.2f}, ruwheid "
            f"{mel.get_material_instance_scalar_parameter_value(mi, 'Ruwheid'):.2f}, kleur {kleur.get_name() if kleur else None}, "
            f"opgeslagen {ok}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
