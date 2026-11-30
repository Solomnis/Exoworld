"""Maakt de portretopnames voor Tools/Unreal/metahuman_portraits.py via de Unreal-MCP (viewport) en een overzichtsvel.

    python Tools/Scripts/metahuman_shots.py <label> [--views f,l,r] [--warm 15]

Leest Saved/MetaHuman/<label>/camera.txt (naam x y z pitch yaw; camera voor het gezicht, yaw -90) en schrijft
<naam>_<kant>.png + overzicht.jpg (ImageMagick) in dezelfde map.
"""
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
label = sys.argv[1]
views = sys.argv[sys.argv.index("--views") + 1].split(",") if "--views" in sys.argv else ["f"]
warm = sys.argv[sys.argv.index("--warm") + 1] if "--warm" in sys.argv else "15"
out = ROOT / "Saved/MetaHuman" / label
DIST = float(sys.argv[sys.argv.index("--dist") + 1]) if "--dist" in sys.argv else 38.0   # viewport is breed
TURN = {"f": 0.0, "l": 60.0, "r": -60.0, "p": 90.0}   # graden om het hoofd (p = profiel)

pngs = []
for line in (out / "camera.txt").read_text(encoding="utf-8").split("\n"):
    if not line.strip():
        continue
    name, x, y, z, pitch, yaw = line.split()
    x, y, z = float(x), float(y), float(z)
    hx, hy = x, y - 90.0   # camera.txt staat 90 cm voor het gezicht op +Y
    for v in views:
        a = math.radians(90.0 + TURN[v])          # +Y = voor
        cx, cy = hx + math.cos(a) * DIST, hy + math.sin(a) * DIST
        cyaw = math.degrees(math.atan2(hy - cy, hx - cx))
        png = out / f"{name}_{v}.png"
        subprocess.run([sys.executable, str(ROOT / "Tools/Scripts/ue_mcp.py"), "shot", f"{cx:.1f}", f"{cy:.1f}",
                        f"{z:.1f}", "0", f"{cyaw:.1f}", str(png), warm], check=False)
        if png.exists():
            # middenstuk vierkant uitsnijden (het hoofd staat in het midden)
            subprocess.run(["magick", str(png), "-gravity", "center", "-crop", "52%x92%+0+0", "+repage", str(png)],
                           check=False)
            pngs.append(png)
if pngs:
    subprocess.run(["magick", "montage", "-label", "%t", *[str(p) for p in pngs], "-tile", f"{max(len(views), 6 if len(views) == 1 else len(views))}x", "-geometry",
                    "300x300+4+4", "-pointsize", "14", str(out / "overzicht.jpg")], check=False)
print(f"{len(pngs)} opnames -> {out}")
