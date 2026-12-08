"""Badhuis in het rijke deel van karavaanland (roadmap 2.4b, wens gebruiker 2026-12-02). Eigen ontwerp ❓ volgens
docs/research/karavaanland/HUIZEN_RANGEN_KLEDING.md §2.5 (kleedruimte -> bocht -> warme ruimte, stookplaats en
personeelsgang, dakopeningen) en de conceptbeelden docs/design/karavaanland/concept/badhuis_*.jpg (alleen vorm). Geen
bekend badhuis nagemaakt; geen tegels, geen glas: licht door kleine ronde openingen in de koepels.

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/badhuis.py [-- --out <pad.blend>]

  SM_Badhuis   ~15 x 7 m, hol en beloopbaar. Oorsprong midden op de vloer; ingang aan de westkant (-X).
     kleedruimte (A, x -6,1..-1,9) -> tussenruimte met bocht (in aan de noordkant, uit aan de zuidkant) -> warme ruimte
     (B, x 1,1..5,3) -> stookruimte (x 6,1..7,9, eigen deur aan de oostkant) met schoorsteen.
  SM_K_Olielamp aardewerk lampje met vlam (geplaatst door setup_karavaan_lights.py op de banken).
Materialen: MI_K_Leem buiten, MI_K_Baksteen gewelven en binnenmuren, MI_K_Kalksteen vloer en banken
(setup_karavaan_materials.py).
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import props_1535 as pr  # noqa: E402
from church_kit_v1 import arch_profile  # noqa: E402
from karavanserai import cut, arch_cutter, raster, stap, ronde_hoek, zacht, ss, nz  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Badhuis_1535.blend"
LEEM, BAK, STEEN, HOUT = "MI_K_Leem", "MI_K_Baksteen", "MI_K_Kalksteen", "MI_K_Hout"
COLORS = {LEEM: (0.62, 0.52, 0.40), BAK: (0.55, 0.32, 0.22), STEEN: (0.66, 0.6, 0.5), HOUT: (0.30, 0.23, 0.16),
          "MI_Aardewerk": (0.55, 0.30, 0.18), "MI_Vlam": (1.0, 0.55, 0.15)}
T = 0.8                                             # muurdikte
WALL_H = 3.0                                        # tot waar de koepel begint


def box(x0, x1, y0, y1, z0, z1):
    return pr.bm_box(x0, x1, y0, y1, z0, z1)


def sphere(cx, cy, cz, r, seg=32, rings=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(cx, cy, cz))
    return bm


def cyl_z(cx, cy, r, z0, z1, seg=12):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=z1 - z0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(cx, cy, (z0 + z1) / 2))
    return bm


def hoeken_rond(bm, hoeken, z0, z1, off=0.12, seed=0):
    """Muren v19g (regisseur v18 M7, extra cam 1/11 "hoek mesrecht"): vrije buitenhoeken 9 cm rond (bevel, 3 segm.) en
    uitgesleten zoals de serai (ronde_hoek: 0-2 cm wisselend, onderaan tot 4 cm). hoeken = [(cx, cy, ix, iy)], ix/iy
    -1/+1 naar het binnenste. Alleen hoeken die niet tegen een ander deel staan."""
    sel = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-3
           and any(all(abs(v.co.x - cx) < 1e-4 and abs(v.co.y - cy) < 1e-4 for v in e.verts) for cx, cy, _, _ in hoeken)]
    if sel:
        bmesh.ops.bevel(bm, geom=sel, offset=off, segments=4, affect="EDGES")
    raster(bm, zs=stap(z0, z1, 0.12))
    for k, (cx, cy, ix, iy) in enumerate(hoeken):
        ronde_hoek(bm, cx, cy, ix, iy, r=0.2, seed=seed + k)
        for v in bm.verts:                     # afgebrokkelde plekken: 0-11 cm extra in, in vlekken van ~0,4-0,8 m hoog
            d = math.hypot(v.co.x - cx, v.co.y - cy)
            if d > 0.36:
                continue
            w = max(0.0, nz(v.co.z / 0.5, cx * 3 + cy, seed + k + 40)) + 0.4 * max(0.0, nz(v.co.z / 0.18, cy, seed + k))
            e = (0.11 * min(1.8 * w, 1.0) + 0.04 * (1 - ss((v.co.z - z0) / 0.7))) * ss(1 - d / 0.36)
            v.co.x += ix * e * 0.7071
            v.co.y += iy * e * 0.7071
    return bm


def door_x(xw, yc, w, spring):
    """Snijder voor een deur met spitsboog in een muur loodrecht op X (muur rond x = xw)."""
    return arch_cutter(w, -0.05, spring, xw - 1.0, xw + 1.0, yc)


def room(a, x0, x1, y0, y1, doors, dome_r, skylights, vrij=()):
    """Vierkante ruimte met dikke muren (buitenmaat), koepel op de muren en kleine ronde daklichten."""
    shell = box(x0, x1, y0, y1, 0.0, WALL_H)
    shell = cut(shell, box(x0 + T, x1 - T, y0 + T, y1 - T, -0.1, WALL_H + 0.1))
    hk = [(x, y, 1 if x == x0 else -1, 1 if y == y0 else -1) for x, y in vrij]
    shell = hoeken_rond(shell, hk, 0.0, WALL_H, seed=int(x0 * 10))
    for xw, yc, w in doors:
        shell = cut(shell, door_x(xw, yc, w, 1.6))
    a.add(LEEM, zacht(shell))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    inner = (x1 - x0) / 2 - T
    slab = box(x0, x1, y0, y1, WALL_H, WALL_H + 0.3)                      # plat vlak waar de koepel op rust
    slab = cut(slab, cyl_z(cx, cy, inner, WALL_H - 0.1, WALL_H + 0.4, 24))
    a.add(LEEM, zacht(hoeken_rond(slab, hk, WALL_H, WALL_H + 0.3, seed=int(x0 * 10))))
    dome = cut(sphere(cx, cy, WALL_H + 0.3, dome_r), sphere(cx, cy, WALL_H + 0.3, dome_r - 0.35))
    dome = cut(dome, box(x0 - 1, x1 + 1, y0 - 1, y1 + 1, -5.0, WALL_H + 0.3))  # alleen de bovenste helft
    for k in range(skylights):                                             # ronde daklichten in een kring
        ang = 2 * math.pi * k / skylights
        rr = dome_r * 0.45
        dome = cut(dome, cyl_z(cx + rr * math.cos(ang), cy + rr * math.sin(ang), 0.14, WALL_H, WALL_H + dome_r + 0.5))
    if skylights == 0:
        pass
    a.add(LEEM, dome)
    # binnen: baksteen gewelf (dunne laag onder de koepel) en baksteen langs de muren tot 1 m
    vault = cut(sphere(cx, cy, WALL_H + 0.3, dome_r - 0.36), sphere(cx, cy, WALL_H + 0.3, dome_r - 0.42))
    vault = cut(vault, box(x0 - 1, x1 + 1, y0 - 1, y1 + 1, -5.0, WALL_H + 0.3))
    for k in range(skylights):
        ang = 2 * math.pi * k / skylights
        rr = dome_r * 0.45
        vault = cut(vault, cyl_z(cx + rr * math.cos(ang), cy + rr * math.sin(ang), 0.14, WALL_H, WALL_H + dome_r + 0.5))
    a.add(BAK, vault)
    a.add(STEEN, box(x0 + T, x1 - T, y0 + T, y1 - T, 0.0, 0.05))          # vloer
    a.ucx(box(x0, x1, y0, y0 + T, 0.0, WALL_H + 0.3))
    a.ucx(box(x0, x1, y1 - T, y1, 0.0, WALL_H + 0.3))
    for xw, yc, w in doors:                                                 # muren met deur: twee stukken
        pass
    for xs in (x0, x1 - T):
        ys = [yc for xw, yc, w in doors if abs(xw - (xs + T / 2)) < 0.6]
        if ys:
            yc = ys[0]
            w = [w for xw, yy, w in doors if abs(xw - (xs + T / 2)) < 0.6][0]
            if yc - w / 2 > y0 + T:
                a.ucx(box(xs, xs + T, y0 + T, yc - w / 2, 0.0, WALL_H + 0.3))
            if yc + w / 2 < y1 - T:
                a.ucx(box(xs, xs + T, yc + w / 2, y1 - T, 0.0, WALL_H + 0.3))
        else:
            a.ucx(box(xs, xs + T, y0 + T, y1 - T, 0.0, WALL_H + 0.3))
    a.ucx(box(x0, x1, y0, y1, WALL_H, WALL_H + 0.3 + dome_r * 0.9))       # dak en koepel (grof)


def bench(a, x0, x1, y0, y1):
    a.add(STEEN, box(x0, x1, y0, y1, 0.0, 0.45))
    a.ucx(box(x0, x1, y0, y1, 0.0, 0.45))


def olielamp():
    """SM_K_Olielamp (2026-12-03, verfijnen "badhuis: olielampjes"): klein aardewerk lampje (~14 cm) met tuit en een
    kleine vlam (MI_Vlam). M_EW_Vlam leest de hoogte uit de UV (2,56-2,92 m): vlam daar maken, dan schalen en zakken."""
    a = pr.Asset("SM_K_Olielamp")
    a.add("MI_Aardewerk", pr.lathe([(0.03, 0.0), (0.055, 0.015), (0.06, 0.03), (0.045, 0.045), (0.015, 0.05)], seg=12,
                                   cap_top=True))
    tuit = pr.lathe([(0.012, 0.0), (0.014, 0.05), (0.01, 0.07)], seg=6, cap_top=True, axis="x")
    bmesh.ops.translate(tuit, verts=list(tuit.verts), vec=(0.03, 0.0, 0.035))
    a.add("MI_Aardewerk", tuit)
    f = pr.lathe([(0.05, 2.56), (0.07, 2.62), (0.06, 2.70), (0.035, 2.80), (0.004, 2.92)], seg=8, cap_bottom=False,
                 cap_top=True)
    bmesh.ops.scale(f, vec=(0.24, 0.24, 0.34), space=__import__("mathutils").Matrix.Translation((0.0, 0.0, -2.56)),
                    verts=list(f.verts))
    bmesh.ops.translate(f, verts=list(f.verts), vec=(0.1, 0.0, 0.045 - 2.56))
    a.add("MI_Vlam", f, "keep")
    a.done(nanite=False)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else OUT
    pr.reset_scene()
    for name, rgb in COLORS.items():
        pr.hc.MATS[name] = pr.material(name, rgb)
    a = pr.Asset("SM_Badhuis")
    # A: kleedruimte (buitenmaat x -6,1..-1,9, y -3..3), deur west (ingang) en deur oost bovenaan (y +1,3)
    room(a, -6.1, -1.9, -3.0, 3.0, [(-5.7, 0.0, 1.3), (-2.3, 1.3, 1.0)], 2.55, 4, vrij=[(-6.1, -3.0), (-6.1, 3.0)])
    # B: warme ruimte (x 1,1..5,3), deur west onderaan (y -1,3), deur oost naar de stookruimte (y 0)
    room(a, 1.1, 5.3, -3.0, 3.0, [(1.5, -1.3, 1.0), (4.9, 0.0, 0.9)], 2.55, 6, vrij=[(5.3, -3.0), (5.3, 3.0)])
    # tussenruimte met bocht (x -1,9..1,1): in bij y +1,3, scheidingswand in het midden, uit bij y -1,3
    mid = box(-1.9, 1.1, -3.0, 3.0, 0.0, 2.6)
    mid = cut(mid, box(-1.9 + 0.01, 1.1 - 0.01, -2.2, 2.2, -0.1, 2.3))
    a.add(LEEM, mid)
    a.add(BAK, box(-0.55, -0.25, -0.6, 2.2, 0.0, 2.3))                     # wand: je loopt er omheen (bocht)
    a.add(LEEM, box(-1.9, 1.1, -3.0, 3.0, 2.6, 2.9))                       # plat dak
    a.add(STEEN, box(-1.9, 1.1, -2.2, 2.2, 0.0, 0.05))
    a.ucx(box(-1.9, 1.1, -3.0, -2.2, 0.0, 2.9))
    a.ucx(box(-1.9, 1.1, 2.2, 3.0, 0.0, 2.9))
    a.ucx(box(-0.55, -0.25, -0.6, 2.2, 0.0, 2.3))
    a.ucx(box(-1.9, 1.1, -3.0, 3.0, 2.3, 2.9))
    # stookruimte (x 6,1..7,9): lage aanbouw, deur oost (personeel), stookplaats tegen de muur van B, schoorsteen
    st = box(5.3, 7.9, -2.0, 2.0, 0.0, 2.4)
    st = cut(st, box(5.31, 7.1, -1.2, 1.2, -0.1, 2.1))
    st = hoeken_rond(st, [(7.9, -2.0, -1, 1), (7.9, 2.0, -1, -1)], 0.0, 2.4, seed=79)
    st = cut(st, door_x(7.5, 0.6, 0.9, 1.4))
    a.add(LEEM, zacht(st))
    a.add(STEEN, box(5.35, 6.2, -0.7, 0.7, 0.0, 1.0))                      # stookplaats
    a.add(LEEM, box(5.6, 6.3, 0.9, 1.6, 2.4, 4.6))                         # schoorsteen
    a.ucx(box(5.3, 7.9, -2.0, -1.2, 0.0, 2.4))
    a.ucx(box(5.3, 7.9, 1.2, 2.0, 0.0, 2.4))
    a.ucx(box(7.1, 7.9, -1.2, 0.15, 0.0, 2.4))
    a.ucx(box(5.3, 7.9, -1.2, 1.2, 2.1, 2.4))
    # banken langs de wanden
    bench(a, -5.3, -2.7, 1.6, 2.2)
    bench(a, -5.3, -2.7, -2.2, -1.6)
    bench(a, 1.9, 4.5, 1.6, 2.2)
    bench(a, 2.4, 4.5, -2.2, -1.6)
    a.done()
    olielamp()
    bpy.context.view_layer.update()
    objs = [o for o in bpy.data.collections["SM_Badhuis"].objects if o.type == "MESH" and not o.name.startswith("UCX_")]
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
    print(f"[EW] badhuis: {hi[0]-lo[0]:.2f} x {hi[1]-lo[1]:.2f} x {hi[2]-lo[2]:.2f} m, z {lo[2]:.2f}, {tris} driehoeken")
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print(f"[EW] badhuis: opgeslagen {out}")


if __name__ == "__main__":
    main()
