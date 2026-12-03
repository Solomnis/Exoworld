"""Bouwset karavanserai De Drie Lantaarns (karavaanland, roadmap 2.4, 2026-12-02). Eigen ontwerp ❓, gebaseerd op
docs/research/karavaanland/HUIZEN_RANGEN_KLEDING.md §2.2 en §2.5 (klein, 40 x 40 m, één poort, kamers op platforms,
kalksteen onder en leem/baksteen boven, platte daken met houten spuiers) en het conceptbeeld
docs/design/karavaanland/concept/karavanserai_sdxl_1538.jpg (alleen vorm en verhoudingen). Geen kopie van een bekende
karavanserai; geen windtorens, koepels of tegels.

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/karavanserai.py [-- --out <pad.blend>]

  SM_Serai_Muur10     muurdeel 10 m (lengte langs Y), 1,2 m dik, 6,2 m hoog; buitenkant = -X; stenen voet 1,6 m
  SM_Serai_Poort      poortgebouw 8 m breed, 2,6 m diep, 9 m hoog, spitsboogdoorgang 3,6 m met open houten deuren
  SM_Serai_Toren      hoektoren 4,4 x 4,4 x 8 m
  SM_Serai_Kamer      kamer achter een spitsboog op een platform (0,6 m): 4,4 m breed (Y), 5 m diep (X, open kant -X), 4,4 m hoog
  SM_Serai_Waterbak   stenen waterbak 3 x 3 x 0,8 m met water
Oorsprong: midden op de vloer. setup_karavanserai.py zet ze samen tot de 40 x 40 m serai.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import props_1535 as pr  # noqa: E402
from church_kit_v1 import arch_profile  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Karavanserai_1535.blend"
# eigen materialen zonder Hadem-natheid (setup_karavaan_materials.py, 2026-12-02)
STEEN, LEEM, HOUT, BAK, WATER = "MI_K_Kalksteen", "MI_K_Leem", "MI_K_Hout", "MI_Baksteen_Klein", "MI_Pekel"
COLORS = {"MI_K_Pleister": (0.62, 0.52, 0.40), "MI_K_Baksteen": (0.55, 0.32, 0.22), "MI_K_Kalksteen": (0.66, 0.6, 0.5), "MI_K_Leem": (0.55, 0.45, 0.33), "MI_K_Hout": (0.30, 0.23, 0.16), STEEN: (0.62, 0.57, 0.48), LEEM: (0.55, 0.45, 0.33), HOUT: (0.30, 0.23, 0.16), BAK: (0.55, 0.32, 0.22),
          WATER: (0.03, 0.04, 0.04), "MI_Eiken": (0.3, 0.22, 0.15), "MI_EikenProp": (0.3, 0.22, 0.15),
          "MI_EikenbalkProp": (0.30, 0.23, 0.16)}


def box(x0, x1, y0, y1, z0, z1):
    return pr.bm_box(x0, x1, y0, y1, z0, z1)


def cut(solid, cutter):
    """Boolean: solid min cutter (beide bmesh), geeft een nieuwe bmesh terug."""
    me_a, me_b = bpy.data.meshes.new("a"), bpy.data.meshes.new("b")
    solid.to_mesh(me_a)
    cutter.to_mesh(me_b)
    solid.free()
    cutter.free()
    oa, ob = bpy.data.objects.new("a", me_a), bpy.data.objects.new("b", me_b)
    bpy.context.scene.collection.objects.link(oa)
    bpy.context.scene.collection.objects.link(ob)
    mod = oa.modifiers.new("cut", "BOOLEAN")
    mod.operation, mod.object, mod.solver = "DIFFERENCE", ob, "EXACT"
    dg = bpy.context.evaluated_depsgraph_get()
    res = bmesh.new()
    res.from_mesh(oa.evaluated_get(dg).to_mesh())
    oa.evaluated_get(dg).to_mesh_clear()
    for o in (oa, ob):
        bpy.data.objects.remove(o)
    for m in (me_a, me_b):
        bpy.data.meshes.remove(m)
    return res


def arch_cutter(w, sill, spring, x0, x1, yc=0.0, seg=10):
    """Prisma met spitsboogprofiel door de muur (X van x0 tot x1), midden op Y = yc."""
    prof = arch_profile(w, sill, spring, "spits", seg)
    bm = bmesh.new()
    a = [bm.verts.new((x0, yc + t, z)) for t, z in prof]
    b = [bm.verts.new((x1, yc + t, z)) for t, z in prof]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(len(prof)):
        j = (i + 1) % len(prof)
        bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def spouts(a, ys, x_out, z):
    for y in ys:                                    # houten spuiers door de borstwering naar buiten
        a.add(HOUT, box(x_out - 0.55, x_out + 0.15, y - 0.08, y + 0.08, z - 0.08, z + 0.06))


def muur(variant=""):
    a = pr.Asset(f"SM_Serai_Muur10{variant}")
    L, T = 10.0, 1.2
    # muren v05 (speeltest: overgang voet-muur te scherp): voet met een schuine bovenrand (waterlijst), 12 cm hoog
    voet = box(-T / 2 - 0.05, T / 2 + 0.05, -L / 2, L / 2, 0.0, 1.6)
    bmesh.ops.bevel(voet, geom=[e for e in voet.edges if all(abs(v.co.z - 1.6) < 1e-4 and abs(abs(v.co.x) - (T / 2 + 0.05)) < 1e-4
                                                          for v in e.verts)], offset=0.06, segments=1, affect="EDGES")
    a.add(STEEN, voet)
    # v09: ondiepe blinde boognis in het midden van de buitenkant (ritme langs de lange muren)
    a.add(LEEM, cut(box(-T / 2, T / 2, -L / 2, L / 2, 1.6, 5.6), arch_cutter(2.2, 2.0, 4.2, -T / 2 - 0.1, -T / 2 + 0.2)))
    a.add(LEEM, box(-T / 2, -T / 2 + 0.45, -L / 2, L / 2, 5.6, 6.2))           # borstwering aan de buitenkant
    a.add(LEEM, box(-T / 2 + 0.45, T / 2, -L / 2, L / 2, 5.6, 5.7))            # dakvlak
    spouts(a, (-2.5, 2.5), -T / 2, 5.65)
    # muren v03 (speeltest 2026-12-03: "bakstenen hergebruikt, zoek iets anders"): onregelmatige lemen pleisterplekken
    # (opnieuw aangesmeerd leem, iets lichter), 2-3 cm op de muur, golvende rand; drie varianten (A/B/C) met elk eigen
    # plekken, buiten en binnen. De kaart wisselt de varianten af.
    import math
    import random
    rnd = random.Random({"": 11, "_B": 23, "_C": 37}[variant])
    for side in (-1, 1):
        for _ in range(rnd.randint(2, 4)):
            yc, zc = rnd.uniform(-4.2, 4.2), rnd.uniform(2.0, 5.0)
            if abs(yc) < 1.4 and side < 0 and 2.0 < zc < 4.4:            # niet in de blinde nis
                continue
            r0 = rnd.uniform(0.35, 0.9)
            sx, sz = rnd.uniform(0.9, 1.6), rnd.uniform(0.6, 1.0)        # breder dan hoog
            fase = [rnd.uniform(0, 6.3) for _ in range(3)]
            n = 28
            bm = bmesh.new()
            x0 = side * (T / 2)
            ring = []
            for k in range(n):
                t = 2 * math.pi * k / n
                r = r0 * (1.0 + 0.18 * math.sin(3 * t + fase[0]) + 0.10 * math.sin(5 * t + fase[1])
                          + 0.06 * math.sin(9 * t + fase[2]))
                ring.append(bm.verts.new((x0, yc + r * sx * math.cos(t), zc + r * sz * math.sin(t))))
            f = bm.faces.new(ring if side > 0 else ring[::-1])
            ex = bmesh.ops.extrude_face_region(bm, geom=[f])
            dik = rnd.uniform(0.015, 0.03)
            bmesh.ops.translate(bm, verts=[v for v in ex["geom"] if isinstance(v, bmesh.types.BMVert)],
                                vec=(side * dik, 0, 0))
            bmesh.ops.bevel(bm, geom=[e for e in bm.edges if all(abs(v.co.x - x0) > 0.001 for v in e.verts)],
                            offset=dik * 0.8, segments=2, affect="EDGES")
            a.add("MI_K_Pleister", bm)
    a.ucx(box(-T / 2 - 0.05, T / 2 + 0.05, -L / 2, L / 2, 0.0, 6.2))
    a.done()


def poort_versiering(a, xf):
    """Serai v08 (2026-12-03): versierde poortnis aan de buitenkant (eigen ontwerp ❓, geen kopie van een bestaande
    poort): baksteenkader (dubbel) om de nis, geblokte band boven de boog, ruitjes in de zwikken, twee blinde nissen
    naast de poort en een stenen drempel. Gevel bij x = xf (naar -X), versiering steekt tot 0,18 m uit."""
    import math
    from mathutils import Matrix
    K = "MI_K_Baksteen"
    t = 0.16
    for (y0, y1, z0, z1, w) in ((-3.1, 3.1, 0.0, 8.3, 0.38), (-2.7, 2.7, 0.0, 7.75, 0.16)):   # buiten- en binnenkader
        a.add(K, box(xf - t, xf, y0, y0 + w, z0, z1))
        a.add(K, box(xf - t, xf, y1 - w, y1, z0, z1))
        a.add(K, box(xf - t, xf, y0, y1, z1 - w, z1))
    for k in range(22):                                                     # geblokte band boven de boog
        y = -2.55 + k * 0.243
        for r in range(2):
            if (k + r) % 2 == 0:
                a.add(K, box(xf - 0.1, xf, y, y + 0.2, 6.85 + r * 0.22, 7.03 + r * 0.22))
    for s_ in (-1, 1):                                                      # ruitjes in de zwikken naast de boogtop
        for i in range(3):
            for j in range(2):
                bm = box(xf - 0.08, xf, -0.13, 0.13, -0.13, 0.13)
                bmesh.ops.rotate(bm, verts=bm.verts, cent=(xf, 0, 0), matrix=Matrix.Rotation(math.radians(45), 3, "X"))
                bmesh.ops.translate(bm, verts=bm.verts, vec=(0, s_ * (2.05 + 0.24 * j - 0.12 * i), 4.55 + 0.42 * i + 0.12 * j))
                a.add(K, bm)
    a.add("MI_K_Kalksteen", box(xf - 0.3, xf + 0.3, -2.0, 2.0, 0.0, 0.14))      # drempel


def poort():
    a = pr.Asset("SM_Serai_Poort")
    W, D, H = 8.0, 2.6, 9.0
    body = box(-D / 2, D / 2, -W / 2, W / 2, 1.8, H)
    a.add(LEEM, cut(body, arch_cutter(3.6, -0.1, 3.8, -D, D)))
    base = box(-D / 2 - 0.05, D / 2 + 0.05, -W / 2, W / 2, 0.0, 1.8)
    a.add(STEEN, cut(base, arch_cutter(3.6, -0.1, 3.8, -D, D)))
    # stenen omlijsting van de boog (iets naar voren), aan de buitenkant
    rim = cut(cut(box(-D / 2 - 0.12, -D / 2 + 0.02, -2.6, 2.6, 0.0, 7.4), arch_cutter(3.6, -0.1, 3.8, -D, D)),
              arch_cutter(5.6, 7.45, 7.45, -D, D))   # leeg: alleen een rechthoekige band (eenvoudig)
    a.add(STEEN, rim)
    a.add(LEEM, box(-D / 2, -D / 2 + 0.45, -W / 2, W / 2, H, H + 0.6))           # borstwering
    spouts(a, (-3.0, 3.0), -D / 2, H + 0.05)
    poort_versiering(a, -D / 2 - 0.12)
    for s in (-1, 1):                                                          # open deuren tegen de dag
        y = s * (1.8 - 0.06)
        a.add(HOUT, box(0.15, 1.15, y - 0.04, y + 0.04, 0.05, 3.6))
    a.ucx(box(-D / 2 - 0.12, D / 2, -W / 2, -1.8, 0.0, H + 0.6))
    a.ucx(box(-D / 2 - 0.12, D / 2, 1.8, W / 2, 0.0, H + 0.6))
    a.ucx(box(-D / 2 - 0.12, D / 2, -1.8, 1.8, 6.95, H + 0.6))
    a.done()


def toren():
    """Serai v09 (2026-12-03): ronde hoektoren (was een vierkant blok): stenen voet, leemromp die naar boven smaller
    wordt, baksteenband onder de top, borstwering met acht kantelen. Zelfde plek en hoogte als voorheen."""
    import math
    a = pr.Asset("SM_Serai_Toren")
    H = 8.0
    a.add(STEEN, pr.lathe([(2.45, 0.0), (2.4, 2.0), (2.3, 2.0)], seg=28, cap_top=False))
    a.add(LEEM, pr.lathe([(2.3, 2.0), (2.15, 5.0), (2.02, H)], seg=28, cap_top=True, cap_bottom=False))
    a.add("MI_K_Baksteen", pr.lathe([(2.07, 6.6), (2.1, 6.65), (2.1, 6.95), (2.06, 7.0)], seg=28, cap_bottom=False))
    a.add(LEEM, pr.lathe([(2.02, H), (2.02, H + 0.35), (1.65, H + 0.35), (1.65, H)], seg=28, cap_bottom=False))
    for k in range(8):                                                       # kantelen
        ang = 2 * math.pi * k / 8
        cx, cy = 1.84 * math.cos(ang), 1.84 * math.sin(ang)
        bm = box(-0.22, 0.22, -0.32, 0.32, H + 0.35, H + 0.85)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(ang, 3, "Z"))
        bmesh.ops.translate(bm, verts=bm.verts, vec=(cx, cy, 0))
        a.add(LEEM, bm)
    spouts(a, (0.0,), -2.02, H + 0.05)
    a.ucx(box(-2.3, 2.3, -2.3, 2.3, 0.0, H + 0.85))
    a.done()


def kamer():
    a = pr.Asset("SM_Serai_Kamer")
    W, D, H, P = 4.4, 5.0, 4.4, 0.6                 # breedte (Y), diepte (X), hoogte, platform
    x0, x1 = -D / 2, D / 2                          # open kant (boog) bij x0 = hof
    a.add(STEEN, box(x0, x1, -W / 2, W / 2, 0.0, P))                       # platform
    front = box(x0, x0 + 0.6, -W / 2, W / 2, P, H)
    a.add(LEEM, cut(front, arch_cutter(3.0, P - 0.05, P + 1.8, x0 - 0.1, x0 + 0.8)))
    a.add(LEEM, box(x1 - 0.5, x1, -W / 2, W / 2, P, H))                    # achterwand
    for s in (-1, 1):                                                       # zijwanden (half, buren delen)
        a.add(LEEM, box(x0 + 0.6, x1 - 0.5, s * W / 2 - (0.25 if s > 0 else 0), s * W / 2 + (0 if s > 0 else 0.25), P, H))
    a.add(LEEM, box(x0, x1, -W / 2, W / 2, H, H + 0.35))                   # plat dak
    a.add(HOUT, box(x0 + 0.6, x1 - 0.5, -0.06, 0.06, H - 0.25, H))        # balk onder het dak
    a.ucx(box(x0, x1, -W / 2, W / 2, 0.0, P))
    a.ucx(box(x1 - 0.5, x1, -W / 2, W / 2, P, H + 0.35))
    a.ucx(box(x0, x1, -W / 2, W / 2, H, H + 0.35))
    for s in (-1, 1):
        a.ucx(box(x0, x0 + 0.6, s * 1.5 if s > 0 else -W / 2, W / 2 if s > 0 else -1.5, P, H))
        a.ucx(box(x0 + 0.6, x1 - 0.5, s * W / 2 - (0.25 if s > 0 else 0), s * W / 2 + (0 if s > 0 else 0.25), P, H))
    a.done()


def waterbak():
    a = pr.Asset("SM_Serai_Waterbak")
    S, H, R = 3.0, 0.8, 0.25
    a.add(STEEN, cut(box(-S / 2, S / 2, -S / 2, S / 2, 0.0, H), box(-S / 2 + R, S / 2 - R, -S / 2 + R, S / 2 - R, 0.25, H + 0.1)))
    a.add(WATER, box(-S / 2 + R, S / 2 - R, -S / 2 + R, S / 2 - R, 0.25, 0.62), "box")
    # speeltest 2026-12-03: "ik kan staan op water": botsing alleen rand en bodem, niet over het water
    a.ucx(box(-S / 2, S / 2, -S / 2, -S / 2 + R, 0.0, H))
    a.ucx(box(-S / 2, S / 2, S / 2 - R, S / 2, 0.0, H))
    a.ucx(box(-S / 2, -S / 2 + R, -S / 2 + R, S / 2 - R, 0.0, H))
    a.ucx(box(S / 2 - R, S / 2, -S / 2 + R, S / 2 - R, 0.0, H))
    a.ucx(box(-S / 2 + R, S / 2 - R, -S / 2 + R, S / 2 - R, 0.0, 0.25))
    a.done()


def trap():
    """Stenen trap langs de binnenkant van een muur naar het muurpad (2026-12-03, verfijnen): klimt van x 0 (grond) naar
    x 9 (5,7 m, bovenkant muurpad), 1,2 m breed (Y -0,6..0,6), 32 graden; bordes x 9..10. Massief eronder."""
    import bmesh
    a = pr.Asset("SM_Serai_Trap")
    n, h, run = 21, 5.7, 9.0 / 21
    for i in range(n):
        a.add(STEEN, box(i * run, (i + 1) * run, -0.6, 0.6, 0.0, (i + 1) * h / n))
    a.add(STEEN, box(9.0, 10.0, -0.6, 0.6, 0.0, h))
    bm = bmesh.new()
    v = [bm.verts.new(c) for c in ((0, -0.6, 0), (0, 0.6, 0), (9, 0.6, 0), (9, -0.6, 0), (9, -0.6, h), (9, 0.6, h))]
    for f in ((0, 3, 2, 1), (0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5)):
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    a.ucx(bm)                                                                     # één helling: lopen, niet klimmen
    a.ucx(box(9.0, 10.0, -0.6, 0.6, 0.0, h))
    a.done()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else OUT
    pr.reset_scene()
    for name, rgb in COLORS.items():
        pr.hc.MATS[name] = pr.material(name, rgb)
    for v in ("", "_B", "_C"):
        muur(v)
    poort()
    toren()
    kamer()
    waterbak()
    trap()
    bpy.context.view_layer.update()
    for c in bpy.data.collections:
        objs = [o for o in c.objects if o.type == "MESH" and not o.name.startswith("UCX_")]
        if not objs:
            continue
        pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
        lo = [min(p[i] for p in pts) for i in range(3)]
        hi = [max(p[i] for p in pts) for i in range(3)]
        tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
        ucx = sum(1 for o in c.objects if o.name.startswith("UCX_"))
        print(f"[EW] serai {c.name}: {hi[0]-lo[0]:.2f} x {hi[1]-lo[1]:.2f} x {hi[2]-lo[2]:.2f} m, z {lo[2]:.2f}, {tris} driehoeken, {ucx} UCX")
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print(f"[EW] serai: opgeslagen {out}")


if __name__ == "__main__":
    main()
