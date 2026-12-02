"""Rijk huis bovenaan in karavaanland (roadmap 2.4, 2026-12-02). Eigen ontwerp ❓ volgens HUIZEN_RANGEN_KLEDING.md §2.3
(rijk type: bocht in de ingang, hof, goed steenwerk, houten galerij, klein stuk tegelwerk, water en bomen) en conceptbeeld
docs/design/karavaanland/concept/rijkhuis_sdxl_1538.jpg (alleen de opbouw: hof met waterbak en galerij; de klassieke zuilen
en pannendaken uit het beeld horen NIET bij de streek: hier platte daken en houten palen).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/rijkhuis.py [-- --out <pad.blend>]

  SM_Rijkhuis  16 x 16 m erf, hol en beloopbaar. Oorsprong midden op de grond; voorkant -Y (de helling af).
     Voor: muur met poort (links), portaal met bocht (je draait rechtsaf de hof in). Midden: hof 10 x 8 m met waterbak.
     Achter: woonhuis met twee lagen en een galerij op vier houten palen (talar). Links en rechts: lage zijvleugels.
Materialen: MI_K_Leem (pleister), MI_K_Kalksteen (plint, randen, waterbak, vloer), MI_K_Hout, MI_K_Water.
"""
import sys
from pathlib import Path

import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import props_1535 as pr  # noqa: E402
from karavanserai import cut  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Rijkhuis_1535.blend"
LEEM, STEEN, HOUT, WATER = "MI_K_Leem", "MI_K_Kalksteen", "MI_K_Hout", "MI_K_Water"
COLORS = {LEEM: (0.72, 0.64, 0.52), STEEN: (0.66, 0.6, 0.5), HOUT: (0.30, 0.23, 0.16), WATER: (0.25, 0.32, 0.28)}
H = 8.0                                                  # halve maat van het erf
T = 0.6                                                  # muurdikte


def box(x0, x1, y0, y1, z0, z1):
    return pr.bm_box(x0, x1, y0, y1, z0, z1)


def wall(a, x0, x1, y0, y1, z1, holes=(), plint=True):
    """Muur met openingen (x0..x1 of y0..y1 langs; holes = [(van, tot, hoogte)] langs de lange as), stenen plint."""
    w = box(x0, x1, y0, y1, 0.0, z1)
    along_x = (x1 - x0) >= (y1 - y0)
    for h0, h1, hz in holes:
        if along_x:
            w = cut(w, box(h0, h1, y0 - 0.1, y1 + 0.1, 0.0, hz))
        else:
            w = cut(w, box(x0 - 0.1, x1 + 0.1, h0, h1, 0.0, hz))
    a.add(LEEM, w)
    if plint:
        p = box(x0 - 0.03, x1 + 0.03, y0 - 0.03, y1 + 0.03, 0.0, 0.6)
        for h0, h1, hz in holes:
            if along_x:
                p = cut(p, box(h0, h1, y0 - 0.2, y1 + 0.2, -0.1, 0.7))
            else:
                p = cut(p, box(x0 - 0.2, x1 + 0.2, h0, h1, -0.1, 0.7))
        a.add(STEEN, p)
    a.add(STEEN, box(x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, z1, z1 + 0.12))     # deklaag
    # botsing: stukken tussen de openingen
    cuts = sorted(holes)
    lo = x0 if along_x else y0
    hi = x1 if along_x else y1
    edges = [lo] + [v for h0, h1, hz in cuts for v in (h0, h1)] + [hi]
    for i in range(0, len(edges), 2):
        s0, s1 = edges[i], edges[i + 1]
        if s1 - s0 > 0.05:
            a.ucx(box(s0, s1, y0, y1, 0.0, z1 + 0.12) if along_x else box(x0, x1, s0, s1, 0.0, z1 + 0.12))
    for h0, h1, hz in cuts:                                                         # boven de openingen
        a.ucx(box(h0, h1, y0, y1, hz, z1 + 0.12) if along_x else box(x0, x1, h0, h1, hz, z1 + 0.12))


def flat_roof(a, x0, x1, y0, y1, z, beams_side=None):
    a.add(LEEM, box(x0 - 0.1, x1 + 0.1, y0 - 0.1, y1 + 0.1, z, z + 0.25))
    a.ucx(box(x0, x1, y0, y1, z, z + 0.25))
    a.add(LEEM, box(x0 - 0.1, x1 + 0.1, y0 - 0.1, y0 + 0.1, z + 0.25, z + 0.6))     # lage rand
    a.add(LEEM, box(x0 - 0.1, x1 + 0.1, y1 - 0.1, y1 + 0.1, z + 0.25, z + 0.6))
    a.add(LEEM, box(x0 - 0.1, x0 + 0.1, y0, y1, z + 0.25, z + 0.6))
    a.add(LEEM, box(x1 - 0.1, x1 + 0.1, y0, y1, z + 0.25, z + 0.6))


def build():
    a = pr.Asset("SM_Rijkhuis")
    # buitenmuren (3,6 m), voor met poort links (x -6..-4,6)
    wall(a, -H, H, -H, -H + T, 3.6, holes=[(-6.2, -4.8, 2.4)])
    a.add(HOUT, box(-6.35, -4.65, -H - 0.05, -H + 0.08, 2.4, 2.6))                  # houten latei boven de poort
    wall(a, -H, -H + T, -H + T, H, 3.6)
    wall(a, H - T, H, -H + T, H, 3.6)
    wall(a, -H + T, H - T, H - T, H, 6.4)                                           # achtermuur (twee lagen)
    # portaal met bocht: kamer achter de poort (x -7,4..-3,4, y -7,4..-4,6); uitgang rechts naar de hof
    wall(a, -7.4, -3.4, -4.6, -4.0, 3.0, holes=[])                                 # binnenmuur: je kunt niet rechtdoor
    wall(a, -3.4, -2.8, -7.4, -4.0, 3.0, holes=[(-6.6, -5.2, 2.2)])                # deur naar rechts (de bocht)
    flat_roof(a, -7.4, -2.8, -7.4, -4.0, 3.0)
    # zijvleugels (3 m diep, 3 m hoog) links en rechts van de hof, open naar de hof met een deur en raampje
    for sx in (-1, 1):
        xin = sx * (H - T - 3.0)
        xo = sx * (H - T)
        x0, x1 = min(xin, xo), max(xin, xo)
        wx0, wx1 = (xin - 0.5, xin) if sx < 0 else (xin, xin + 0.5)                   # binnenmuur aan de hofkant
        wall(a, wx0, wx1, -3.4, 4.0, 3.0, holes=[(-0.6, 0.6, 2.1)])
        flat_roof(a, x0, x1, -3.4, 4.0, 3.0)
        a.add(STEEN, box(x0, x1, -3.4, 4.0, 0.0, 0.05))
    # achterhuis: twee lagen (y 4..7,4), galerij (talar) ervoor op vier houten palen (y 2,2..4)
    wall(a, -H + T + 3.0, H - T - 3.0, 3.6, 4.0, 6.0, holes=[(-0.7, 0.7, 2.4), (-3.2, -2.4, 1.6), (2.4, 3.2, 1.6)])
    flat_roof(a, -H + T, H - T, 4.0, H - T, 6.0)
    a.add(LEEM, box(-H + T, H - T, 4.0, H - T, 3.0, 3.2))                          # verdiepingsvloer
    for px in (-4.4, -1.5, 1.5, 4.4):                                              # houten palen met kapiteelblok
        a.add(HOUT, box(px - 0.13, px + 0.13, 2.25, 2.51, 0.15, 3.0))
        a.add(HOUT, box(px - 0.35, px + 0.35, 2.15, 2.6, 3.0, 3.18))
        a.add(STEEN, box(px - 0.2, px + 0.2, 2.18, 2.58, 0.0, 0.15))
        a.ucx(box(px - 0.13, px + 0.13, 2.25, 2.51, 0.0, 3.0))
    a.add(HOUT, box(-5.0, 5.0, 2.15, 4.0, 3.18, 3.36))                              # galerijdak (balken)
    a.add(LEEM, box(-5.0, 5.0, 2.1, 4.0, 3.36, 3.6))
    a.ucx(box(-5.0, 5.0, 2.1, 4.0, 3.18, 3.6))
    a.add(STEEN, box(-5.0, 5.0, 2.1, 4.0, 0.0, 0.2))                               # verhoogde vloer van de galerij
    a.ucx(box(-5.0, 5.0, 2.1, 4.0, 0.0, 0.2))
    a.add(STEEN, box(-0.9, 0.9, 3.55, 3.62, 2.55, 3.0))                            # tegelpaneel boven de deur (later tegels)
    # hof: stenen vloer en waterbak in het midden
    a.add(STEEN, box(-H + T, H - T, -H + T, H - T, 0.0, 0.04))
    bak = cut(box(-1.6, 1.6, -1.6, 0.4, 0.0, 0.45), box(-1.4, 1.4, -1.4, 0.2, 0.1, 0.6))
    a.add(STEEN, bak)
    a.add(WATER, box(-1.38, 1.38, -1.38, 0.18, 0.1, 0.36))
    a.ucx(box(-1.6, 1.6, -1.6, 0.4, 0.0, 0.45))
    # twee boomvakken (aarde, verhoogde rand) links en rechts van de bak
    for sx in (-1, 1):
        a.add(STEEN, cut(box(sx * 3.2 - 0.6, sx * 3.2 + 0.6, -1.3, -0.1, 0.0, 0.3),
                         box(sx * 3.2 - 0.45, sx * 3.2 + 0.45, -1.15, -0.25, 0.1, 0.4)))
        a.add(LEEM, box(sx * 3.2 - 0.45, sx * 3.2 + 0.45, -1.15, -0.25, 0.0, 0.25))
    a.done()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else OUT
    pr.reset_scene()
    for name, rgb in COLORS.items():
        pr.hc.MATS[name] = pr.material(name, rgb)
    build()
    bpy.context.view_layer.update()
    objs = [o for o in bpy.data.collections["SM_Rijkhuis"].objects if o.type == "MESH" and not o.name.startswith("UCX_")]
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
    print(f"[EW] rijkhuis: {hi[0]-lo[0]:.2f} x {hi[1]-lo[1]:.2f} x {hi[2]-lo[2]:.2f} m, {tris} driehoeken")
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print(f"[EW] rijkhuis: opgeslagen {out}")


if __name__ == "__main__":
    main()
