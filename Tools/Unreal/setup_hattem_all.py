"""Bouwmaterialen + huizen + blokmodel (setup_hattem_town.py) en daarna het landschapsmateriaal, in één keer."""
import runpy
from pathlib import Path
HERE = Path(__file__).resolve().parent
runpy.run_path(str(HERE / "setup_hattem_town.py"), run_name="__main__")
runpy.run_path(str(HERE / "setup_landscape_material.py"), run_name="__main__")
