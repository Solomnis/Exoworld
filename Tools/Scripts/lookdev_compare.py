"""Zet lookdev-opnames van twee versies naast elkaar (links oud, rechts nieuw), per huis één vel.

Gebruik:  python Tools/Scripts/lookdev_compare.py <map> <tag_oud> <tag_nieuw> [view,view,...]
Invoer:   <map>/<tag>_<huis>_<view>.png uit Tools/Blender/lookdev_houses.py
Uitvoer:  <map>/vergelijk_<huis>.jpg  (ImageMagick)
"""
import subprocess
import sys
from pathlib import Path


def main():
    folder, old, new = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    views = sys.argv[4].split(",") if len(sys.argv) > 4 else None
    houses = sorted({f.name.split("_")[1] for f in folder.glob(f"{new}_*_*.png")})
    for h in houses:
        rows = []
        for f in sorted(folder.glob(f"{new}_{h}_*.png")):
            view = f.stem.split("_", 2)[2]
            o = folder / f"{old}_{h}_{view}.png"
            if (views and view not in views) or not o.exists():
                continue
            rows += ["(", str(o), "-resize", "800x", "-gravity", "NorthWest", "-fill", "white", "-undercolor", "#00000080",
                     "-pointsize", "22", "-annotate", "+8+8", f" {old} {view} ",
                     "(", str(f), "-resize", "800x", "-annotate", "+8+8", f" {new} {view} ", ")", "+append", ")"]
        if rows:
            out = folder / f"vergelijk_{h}.jpg"
            subprocess.run(["magick", *rows, "-append", "-quality", "88", str(out)], check=True)
            print(out)


if __name__ == "__main__":
    main()
