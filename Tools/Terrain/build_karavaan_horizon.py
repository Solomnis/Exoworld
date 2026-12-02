"""Verre bergen rond karavaanland, gebied 1 (2026-12-02, roadmap 2.3): een ring van 0,75 tot 6 km om het midden, zodat
je achter de bergrand van het landschap geen platte wereld of blauwe band ziet.

Gebruik:  python Tools/Terrain/build_karavaan_horizon.py  ->  Art/Export/Era1500/Landscape/SM_Karavaan_Bergen.obj
Import en plaatsen: Tools/Unreal/setup_karavaan_horizon.py.

Vorm (ontwerp ❓): binnenrand op ~0,75 km net onder de randhoogte van het landschap (~150-230 m), dan ruige toppen tot
~1100 m op 2-4 km en weer iets lager naar 6 km. In het noordoosten een lagere zadelrug (daar komt Shekaf, blok 9).
Eén vlak (geen dikte), normalen naar boven, UV in kilometers. Geen botsing (te ver weg om te bereiken).
Assen zoals Unreal: X = oost, Y = zuid, Z = omhoog, in cm; oorsprong = midden van het gebied.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from karavaan_gebied1 import SIZE, height_outside  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Art/Export/Era1500/Landscape/SM_Karavaan_Bergen.obj"
RADII = [450, 500, 540, 580, 630, 700, 800, 950, 1150, 1400, 1800, 2300, 2900, 3600, 4400, 5200, 6000]   # m
HALF = 508.0                                          # halve breedte van het landschap (1017 m)
SEG = 256


def ridge(a, r):
    """Hoogte in m op hoek a (rad, 0 = oost, tegen de klok in vanaf boven = noord bij pi/2) en straal r."""
    n = (0.55 * math.sin(3 * a + 0.7) + 0.3 * math.sin(7 * a + 2.1) + 0.18 * math.sin(13 * a + 0.4)
         + 0.1 * math.sin(29 * a + 1.9))
    rough = 0.5 + 0.5 * n
    peak = 650 + 450 * rough                                     # 650-1100 m
    # 2026-12-02: aansluiten op de rand van het (vierkante) landschap, anders bleef er een blauw "meer" tussen rand en ring.
    # Binnen het landschap 15 m onder de grond (niet te zien); erbuiten vanaf de randhoogte geleidelijk naar de bergen.
    x, north = r * math.cos(a), r * math.sin(a)
    cx, cy = max(-HALF, min(HALF, x)), max(-HALF, min(HALF, north))
    edge = height_outside(cx + SIZE / 2, cy + SIZE / 2)
    out = math.hypot(x - cx, north - cy)
    if out <= 0.0:
        return edge - 15.0
    t = (r - 750) / (3200 - 750)
    if r <= 3200:
        h = 170 + (peak - 170) * (0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, t))))
    else:
        h = peak - (peak - 0.7 * peak) * (r - 3200) / (6000 - 3200)
    # zadel in het noordoosten (hoek ~45 graden): lager, daar ligt later Shekaf
    ne = math.exp(-((math.atan2(math.sin(a - math.pi / 4), math.cos(a - math.pi / 4))) / 0.35) ** 2)
    h -= ne * 0.55 * max(0.0, h - 250)
    # kleine ribbels langs de straal (geulen)
    h += 25 * math.sin(r / 140.0 + 5 * a) * max(0.0, min(1.0, (r - 750) / 600))
    k = min(1.0, out / 900.0)
    k = k * k * (3 - 2 * k)                                      # zacht van de randhoogte naar het bergprofiel
    return edge + (max(h, edge) - edge) * k


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# SM_Karavaan_Bergen (Tools/Terrain/build_karavaan_horizon.py)", "o SM_Karavaan_Bergen"]
    for r in RADII:
        for k in range(SEG):
            a = 2 * math.pi * k / SEG
            x, north = r * math.cos(a), r * math.sin(a)
            # Unreal spiegelt Y bij het inlezen van OBJ (2026-12-02: noordrand van de ring kwam in het zuiden en de vlakken
            # leken omgekeerd); dus hier +noord, dan wordt het in Unreal Y = zuid
            lines.append(f"v {x * 100:.1f} {north * 100:.1f} {ridge(a, r) * 100:.1f}")
    for r in RADII:
        for k in range(SEG):
            a = 2 * math.pi * k / SEG
            lines.append(f"vt {r * math.cos(a) / 1000:.4f} {r * math.sin(a) / 1000:.4f}")
    for i in range(len(RADII) - 1):
        for k in range(SEG):
            a0 = i * SEG + k + 1
            a1 = i * SEG + (k + 1) % SEG + 1
            b0, b1 = a0 + SEG, a1 + SEG
            # volgorde zo dat de normaal omhoog wijst (Y is gespiegeld: zuid)
            lines.append(f"f {a0}/{a0} {a1}/{a1} {b1}/{b1} {b0}/{b0}")   # tegen de klok in van boven (+noord): normaal omhoog
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    hs = [ridge(2 * math.pi * k / SEG, r) for r in RADII for k in range(SEG)]
    print(f"{OUT} ({len(RADII) * SEG} punten, hoogte {min(hs):.0f}..{max(hs):.0f} m)")


if __name__ == "__main__":
    main()
