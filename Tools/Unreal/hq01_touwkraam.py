"""Order 002 HQ01 punt 5 (2026-12-09): touwkraam op de markt zonder de hele HQ01-opzet opnieuw te bouwen.
1. importeert SM_Prop_TouwRol, SM_Prop_TouwStreng en SM_Markt_Kraam_Touw (import_assets.py --filter Touw);
2. zet de markt opnieuw (setup_hattem_market.py --no-import: stal 7 is nu Kraam_Touw met rollen op de tafel);
3. haalt de oude grijze cilinder EWHQ01_RolTouw weg.
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/hq01_touwkraam.py;QUIT_EDITOR"
"""
import runpy
import sys
from pathlib import Path

import unreal

HERE = Path(__file__).resolve().parent
saved = sys.argv
try:
    sys.argv = [str(HERE / "import_assets.py"), "--filter", "Touw"]
    runpy.run_path(sys.argv[0], run_name="__main__")
    sys.argv = [str(HERE / "setup_hattem_market.py"), "--no-import"]
    runpy.run_path(sys.argv[0], run_name="__main__")
finally:
    sys.argv = saved
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n = 0
for a in actors.get_all_level_actors():
    if a.get_actor_label().endswith("RolTouw"):
        actors.destroy_actor(a)
        n += 1
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
unreal.log_warning(f"[EW] touwkraam: {n} oude RolTouw weg; klaar")
