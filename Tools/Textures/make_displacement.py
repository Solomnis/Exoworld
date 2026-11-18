"""Displacement-kaarten voor Nanite-tessellation (3D-baksteen, roadmap 2026-11-18) uit de hoogtekaarten van
gen_materials_1535.py (Art/Textures/Era1500/<naam>/T_<naam>_H.png, 16 bit).

Nabewerking met ImageMagick (afspraak texture-pipeline): licht vervagen (afgeronde steenranden van ~3 mm i.p.v. een
messcherpe trede), normaliseren naar 0..1 en als 16-bit grijs opslaan: T_<naam>_Disp.png. Het materiaal (M_EW_Surface,
parameter 'Hoogte') duwt het oppervlak hiermee echt naar buiten/binnen; setup_building_materials.py importeert en koppelt.

Gebruik:  python Tools/Textures/make_displacement.py [naam ...]     (standaard: Baksteen_Klein Baksteen_Groot)
"""
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
GEN = REPO / "Art/Textures/Era1500"
# naam -> vervaging in pixels (tegel 3,6 m op 2048 px = 1,8 mm per pixel)
BLUR = {"Baksteen_Klein": 1.6, "Baksteen_Groot": 1.8, "Tufsteen": 2.0}


def make(name):
    src = GEN / name / f"T_{name}_H.png"
    dst = GEN / name / f"T_{name}_Disp.png"
    subprocess.run(["magick", str(src), "-colorspace", "Gray", "-blur", f"0x{BLUR.get(name, 1.5)}", "-auto-level",
                    "-depth", "16", str(dst)], check=True)
    print(f"{name}: {dst}")


if __name__ == "__main__":
    for n in (sys.argv[1:] or ["Baksteen_Klein", "Baksteen_Groot"]):
        make(n)
