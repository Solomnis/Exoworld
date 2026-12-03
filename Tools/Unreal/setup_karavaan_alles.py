"""Hele karavaankaart opnieuw opbouwen in de goede volgorde (2026-12-03). Na --rebuild verdwijnen alle losse actors;
deze stappen zetten alles terug. Elke stap is een eigen script (zelfde logregels als los); een fout stopt de rest niet.

  py "<repo>/Tools/Unreal/setup_karavaan_alles.py"            (editor open, geen onopgeslagen kaart)

Volgorde: materialen -> kaart (--rebuild) -> grond -> planten -> lichten -> hofbomen -> sterren -> NPC's.
Logregels: [EW] karavaan-alles: ...
"""
import runpy
import sys
import time
from pathlib import Path

import unreal

HERE = Path(__file__).resolve().parent
STAPPEN = [
    ("setup_karavaan_materials.py", []),
    ("setup_karavaan_map.py", ["--rebuild"]),
    ("setup_karavaan_landscape_material.py", []),
    ("setup_karavaan_scatter.py", []),
    ("setup_karavaan_lights.py", []),
    ("setup_karavaan_hofbomen.py", []),
    ("setup_sterren.py", ["--map", "karavaan"]),
    ("setup_npcs.py", ["--map", "karavaan"]),
]


def log(m):
    unreal.log_warning(f"[EW] karavaan-alles: {m}")


old_argv = list(sys.argv)
for name, args in STAPPEN:
    t = time.time()
    sys.argv = [str(HERE / name)] + args
    try:
        runpy.run_path(str(HERE / name), run_name="__main__")
        log(f"{name} {' '.join(args)}: klaar in {time.time() - t:.0f} s")
    except SystemExit:
        log(f"{name}: klaar (exit) in {time.time() - t:.0f} s")
    except Exception as e:  # noqa: BLE001
        log(f"{name}: FOUT {type(e).__name__} {e}")
sys.argv = old_argv
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
log("klaar")
