"""Alleen de materialen opnieuw: bouwmaterialen (setup_building_materials.py) en landschap (setup_landscape_material.py)."""
import runpy
from pathlib import Path
HERE = Path(__file__).resolve().parent
runpy.run_path(str(HERE / "setup_building_materials.py"), run_name="__main__")
runpy.run_path(str(HERE / "setup_landscape_material.py"), run_name="__main__")
