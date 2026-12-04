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
Muren v07 (2026-12-04, geometrie): rollaag + negge van baksteen om poortboog, nissen en kamerbogen (slot MI_K_Rollaag),
tandlijst + afgeronde afdeklaag als dakrand (MI_K_Pleister), geen houten balkkoppen, uitgespoelde voet, licht golvende muren.
Oorsprong: midden op de vloer. setup_karavanserai.py zet ze samen tot de 40 x 40 m serai.
"""
import math
import random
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
COLORS = {"MI_K_Rollaag": (0.50, 0.27, 0.18), "MI_K_Pleister": (0.62, 0.52, 0.40), "MI_K_Baksteen": (0.55, 0.32, 0.22), "MI_K_Kalksteen": (0.66, 0.6, 0.5), "MI_K_Leem": (0.55, 0.45, 0.33), "MI_K_Hout": (0.30, 0.23, 0.16), STEEN: (0.62, 0.57, 0.48), LEEM: (0.55, 0.45, 0.33), HOUT: (0.30, 0.23, 0.16), BAK: (0.55, 0.32, 0.22),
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


# --- muren v07 (2026-12-04, oordeel regisseur v06: M4 dakrand, M5 bogen, M6 oppervlak, M7 voet, M11 balkkoppen) ------
# Gebakken baksteen los gemodelleerd (rollaag om bogen, negge, tandlijst onder de dakrand) in een eigen slot zonder
# baksteenpatroon in de textuur; de voeg (1,2 cm terug) is een strook kalk/leem achter de stenen. Houten balkkoppen
# (spuiers) zijn weg: Noord-Afrikaans/Sahel, niet Safavidisch.
from mathutils import Matrix, Vector  # noqa: E402
from mathutils import noise as mnoise  # noqa: E402

BRICK = "MI_K_Rollaag"      # los gemetselde baksteen: M_EW_Muur-instantie zonder baksteenpatroon (setup_muur_material.py)
VOEG = "MI_K_Pleister"      # voeg en afdeklaag (kalk/leem, lichter)
J = 0.012                   # voegbreedte


def ss(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def nz(a, b, seed):
    """Ruis ~ -1..1 in een vlak (a, b), per seed een eigen veld."""
    return mnoise.noise(Vector((a, b, seed * 7.31 + 0.37)))


def golf(u, z, seed, amp=0.055):
    """Handgesmeerd: lage golving (~2,5 m) van een paar cm plus een kleine (~0,8 m)."""
    return amp * (nz(u / 2.6, z / 2.2, seed) + 0.35 * nz(u / 0.85, z / 0.8, seed + 3))


def raster(bm, ys=(), zs=(), xs=()):
    """Snijdt de vorm met vlakken (zelfde plek in elk deel), zodat er punten zijn om te golven."""
    for vals, no in ((ys, (0, 1, 0)), (zs, (0, 0, 1)), (xs, (1, 0, 0))):
        for v in vals:
            co = (v if no[0] else 0, v if no[1] else 0, v if no[2] else 0)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
    return bm


def stap(a, b, s):
    n = int(round((b - a) / s))
    return [a + (b - a) * i / n for i in range(1, n)]


def prisma(poly, xa, xb):
    """Veelhoek in (t, z) (Y, Z), dik van x = xa tot xb."""
    bm = bmesh.new()
    f = [bm.verts.new((xa, t, z)) for t, z in poly]
    b = [bm.verts.new((xb, t, z)) for t, z in poly]
    bm.faces.new(f)
    bm.faces.new(list(reversed(b)))
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((f[i], b[i], b[j], f[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def schuif(bm, dx):
    bmesh.ops.translate(bm, verts=bm.verts, vec=(dx, 0, 0))
    return bm


def boog_baksteen(a, w, sill, spring, xf, out, rnd, rings=1, ring=0.25, depth=0.14, zmax=99.0, jamb_z0=None,
                  sill_row=False, wob=None):
    """Rollaag van gebakken baksteen (25 x 12 x 5 cm, op z'n kant, radiaal) om een spitsboog (arch_profile 'spits'),
    met sluitsteen, negge (penanten) in staand verband en een voegstrook erachter. Gevel bij x = xf, kijkt naar
    out (-1 = -X). wob(t, z) -> verschuiving naar buiten (golvende gevel), 0 rond de boog."""
    front, back, mortar = xf + out * 0.02, xf - out * depth, xf + out * J
    wob = wob or (lambda t, z: 0.0)
    R = w + rings * (ring + J)                                  # buitenstraal van de rollagen
    cz_out = spring + math.sqrt(max(R * R - (w / 2) ** 2, 0.0))  # top buitenkant

    def ring_pt(c, r, th):
        return (c + r * math.cos(th), spring + r * math.sin(th))

    for k in range(rings):
        r0 = w + k * (ring + J) - (0.01 if k == 0 else 0.0)    # binnenste rollaag 1 cm in de opening (geen z-fight)
        r1 = w + k * (ring + J) + ring
        rm = (r0 + r1) / 2
        hw = 0.025                                              # halve steendikte

        def corners(th):
            u, v = Vector((math.cos(th), math.sin(th))), Vector((-math.sin(th), math.cos(th)))
            c = Vector((-w / 2, 0.0))
            return [c + u * r0 - v * hw, c + u * r1 - v * hw, c + u * r1 + v * hw, c + u * r0 + v * hw]

        th0 = (hw + 0.004) / r0
        th1 = th0
        while min(p.x for p in corners(th1 + 0.001)) > 0.035 + J:
            th1 += 0.001
        n = max(1, int(round((th1 - th0) * rm / (2 * hw + J))))
        for side in (1, -1):
            for i in range(n + 1):
                th = th0 + (th1 - th0) * i / n
                cs = corners(th)
                if max(p.y for p in cs) + spring > zmax:
                    continue
                jit = rnd.uniform(-0.004, 0.004)
                poly = [(side * p.x, spring + p.y) for p in cs]
                if side < 0:
                    poly.reverse()
                tc, zc = sum(p[0] for p in poly) / 4, sum(p[1] for p in poly) / 4
                a.add(BRICK, schuif(prisma(poly, front + out * jit, back), out * wob(tc, zc)))
        # sluitsteen in de top: wig tussen de laatste stenen links en rechts (zijkanten radiaal, onderkant volgt de punt)
        cs = corners(th1)
        vj = Vector((-math.sin(th1), math.cos(th1))) * J
        p3, p2 = cs[3] + vj, cs[2] + vj
        zin = spring + math.sqrt(r0 * r0 - (w / 2) ** 2)
        zout = spring + math.sqrt(r1 * r1 - (w / 2) ** 2)
        if zout <= zmax:
            poly = [(p3.x, spring + p3.y), (p2.x, spring + p2.y), (0.0, zout), (-p2.x, spring + p2.y),
                    (-p3.x, spring + p3.y), (0.0, zin - 0.01)]
            a.add(BRICK, schuif(prisma(poly, front, back), out * wob(0.0, zout)))
    # voegstrook achter de rollagen (binnen- en buitenrand concentrisch, rechter en linker helft)
    alpha = math.acos(min(1.0, (w / 2) / R))
    N = 14
    for side in (1, -1):
        for i in range(N):
            ths = [math.radians(60) * i / N, math.radians(60) * (i + 1) / N]
            phs = [alpha * i / N, alpha * (i + 1) / N]
            pin = [ring_pt(-w / 2, w, th) for th in ths]
            pout = [ring_pt(-w / 2, R + 0.004, ph) for ph in phs]
            if max(p[1] for p in pout) > zmax:
                continue
            poly = [pin[0], pout[0], pout[1], pin[1]]
            poly = [(side * t, z) for t, z in poly]
            if side < 0:
                poly.reverse()
            a.add(VOEG, prisma(poly, mortar, xf - out * 0.05))
    # negge: staand verband, strek/kop om en om, van jamb_z0 tot de aanzet van de boog
    z0 = sill if jamb_z0 is None else jamb_z0
    for side in (1, -1):
        z, k = z0 + J / 2, 0
        while z + 0.05 <= spring + 1e-4:
            ln = (0.25 if k % 2 == 0 else 0.12) + rnd.uniform(-0.006, 0.006)
            t0 = w / 2 - 0.01
            poly = [(t0, z), (t0 + ln, z), (t0 + ln, z + 0.05), (t0, z + 0.05)]
            poly = [(side * t, zz) for t, zz in poly]
            if side < 0:
                poly.reverse()
            a.add(BRICK, schuif(prisma(poly, front + out * rnd.uniform(-0.004, 0.004), back),
                                out * wob(side * (t0 + ln / 2), z)))
            z, k = z + 0.05 + J, k + 1
        poly = [(w / 2, z0), (w / 2 + 0.25 + J, z0), (w / 2 + 0.25 + J, spring), (w / 2, spring)]
        poly = [(side * t, zz) for t, zz in poly]
        if side < 0:
            poly.reverse()
        a.add(VOEG, prisma(poly, mortar, xf - out * 0.05))
    if sill_row:                                                # koppen als dorpel van de nis
        t = -w / 2 - 0.26
        while t + 0.12 <= w / 2 + 0.26 + 1e-4:
            poly = [(t, sill - 0.05), (t + 0.12, sill - 0.05), (t + 0.12, sill + 0.01), (t, sill + 0.01)]
            a.add(BRICK, schuif(prisma(poly, front + out * rnd.uniform(-0.004, 0.004), xf - out * 0.32),
                                out * wob(t + 0.06, sill)))
            t += 0.12 + J
    return cz_out


def kroon(a, xf, out, y0, y1, zt, rnd, wob=None, binnen=None):
    """Dakrand (v07, M4): onder de afdeklaag een uitkragende baksteenlaag, een tandlijst (dandane: stenen op 45 graden)
    en nog een laag; bovenop een afgeronde afdeklaag die 5 cm overstekt. Borstwering met buitenvlak x = xf (kijkt
    naar out), bovenkant zt; binnen = x van de binnenkant van de borstwering (afdeklaag steekt daar 3 cm over)."""
    wob = wob or (lambda t, z: 0.0)
    L = y1 - y0

    def laag(z0, z1, proj, pitch_n):
        p = L / pitch_n
        for i in range(pitch_n):
            yc = y0 + p * (i + 0.5) + rnd.uniform(-0.003, 0.003)
            hl = (p - J) / 2
            bm = box(xf + out * (proj + rnd.uniform(-0.004, 0.004)), xf - out * 0.08, yc - hl, yc + hl, z0, z1)
            a.add(BRICK, schuif(bm, out * wob(yc, z0)))

    laag(zt - 0.32, zt - 0.26, 0.03, int(round(L / 0.263)))
    n = int(round(L / 0.19))                                   # tandlijst
    for i in range(n):
        yc = y0 + L / n * (i + 0.5)
        bm = box(-0.06, 0.06, -0.06, 0.06, zt - 0.25, zt - 0.19)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(45), 3, "Z"))
        bmesh.ops.translate(bm, verts=bm.verts, vec=(xf - out * (0.085 - 0.065 - rnd.uniform(0, 0.006)), yc, 0))
        a.add(BRICK, schuif(bm, out * wob(yc, zt - 0.2)))
    laag(zt - 0.18, zt - 0.12, 0.045, int(round(L / 0.263)))
    # afdeklaag: afgerond, 12 cm dik, licht ongelijk (hoogte +-1 cm, volgt de golving van de gevel)
    xin = binnen if binnen is not None else xf - out * 0.45
    cap = box(xf + out * 0.06, xin - out * 0.03, y0, y1, zt - 0.12, zt)
    bmesh.ops.bevel(cap, geom=[e for e in cap.edges if all(abs(v.co.z - zt) < 1e-4 for v in e.verts)
                               and abs(e.verts[0].co.y - e.verts[1].co.y) > 1e-3], offset=0.045, segments=3,
                    affect="EDGES")
    raster(cap, ys=stap(y0, y1, 0.5))
    for v in cap.verts:
        f = ss((min(v.co.y - y0, y1 - v.co.y)) / 0.5)
        v.co.z += 0.01 * nz(v.co.y / 0.7, 3.3, 41) * f if v.co.z > zt - 0.11 else 0.0
        v.co.x += out * wob(v.co.y, zt - 0.1)
    a.add(VOEG, cap)


def voet_uitspoeling(bm, faces_x, seed, y0=-5.0, y1=5.0, top=0.45):
    """Uitgespoelde voet (M7): onderaan 2-7 cm ingesleten, onregelmatig langs de muur, naar boven toe weg; aan de
    uiteinden een vaste diepte (aansluiting op het volgende muurdeel). faces_x = [(x van het vlak, richting naar buiten)]."""
    for v in bm.verts:
        for xface, out in faces_x:
            if abs(v.co.x - xface) < 0.003 and v.co.z < top + 0.1:
                y = v.co.y
                d = 0.02 + 0.09 * max(0.0, nz(y / 1.3, out * 3, seed)) + 0.02 * nz(y / 0.3, out, seed + 1)
                d = 0.03 + (d - 0.03) * ss(min(y - y0, y1 - y) / 0.6)
                h = top + 0.08 * nz(y / 0.9, out * 2, seed + 2)
                v.co.x -= out * d * (1.0 - ss((v.co.z - 0.03) / max(h - 0.03, 0.05)))


def muur(variant=""):
    a = pr.Asset(f"SM_Serai_Muur10{variant}")
    L, T = 10.0, 1.2
    rnd = random.Random({"": 11, "_B": 23, "_C": 37}[variant])
    seed = {"": 1, "_B": 2, "_C": 3}[variant]
    NW, NS, NZ0, NZ1 = 1.1 + 0.28, 1.95, 5.5, 0.6             # nis + rollaag (halve breedte, onder, boven) + vervaging

    def fade(y, z):
        return ss((L / 2 - abs(y)) / 0.8) * (0.3 + 0.7 * ss((z - 1.6) / 0.6))

    def d_out(y, z):                                           # buitenkant (-X): naar buiten
        d = math.hypot(max(abs(y) - NW, 0.0), max(NS - z, z - NZ0, 0.0))
        return golf(y, z, seed) * fade(y, z) * ss(d / NZ1)

    def d_in(y, z):                                            # binnenkant (+X): naar buiten
        return golf(y, z, seed + 20) * fade(y, z)

    def wobble(bm, inner_x=None):
        for v in bm.verts:
            if abs(v.co.x + T / 2) < 0.003:
                v.co.x -= d_out(v.co.y, v.co.z)
            elif abs(v.co.x - T / 2) < 0.003:
                v.co.x += d_in(v.co.y, v.co.z)
            elif inner_x is not None and abs(v.co.x - inner_x) < 0.003 and v.co.z > 5.71:
                v.co.x += 0.4 * golf(v.co.y, v.co.z, seed + 30) * ss((L / 2 - abs(v.co.y)) / 0.8)
        return bm

    ys = stap(-L / 2, L / 2, 0.5)
    # voet: schuine bovenrand (waterlijst, v05); v07: 12 cm de grond in, onderaan uitgespoeld en licht golvend
    voet = box(-T / 2 - 0.05, T / 2 + 0.05, -L / 2, L / 2, -0.12, 1.6)
    bmesh.ops.bevel(voet, geom=[e for e in voet.edges if all(abs(v.co.z - 1.6) < 1e-4 and abs(abs(v.co.x) - (T / 2 + 0.05)) < 1e-4
                                                          for v in e.verts)], offset=0.06, segments=1, affect="EDGES")
    raster(voet, ys=stap(-L / 2, L / 2, 0.25), zs=(0.04, 0.14, 0.26, 0.4, 0.55, 1.0))
    voet_uitspoeling(voet, [(-T / 2 - 0.05, -1), (T / 2 + 0.05, 1)], 50 + seed)
    for v in voet.verts:
        if abs(abs(v.co.x) - (T / 2 + 0.05)) < 0.08 and v.co.z > 0.5:
            v.co.x += (1 if v.co.x > 0 else -1) * 0.35 * golf(v.co.y, v.co.z, seed + 40) * ss((L / 2 - abs(v.co.y)) / 0.8)
    a.add(STEEN, voet)
    # blinde boognis (v09) met rollaag; v07: aanzet lager (3,3 m), zodat boog + rollaag onder de dakrand blijven
    body = cut(box(-T / 2, T / 2, -L / 2, L / 2, 1.6, 5.6), arch_cutter(2.2, 2.0, 3.3, -T / 2 - 0.1, -T / 2 + 0.2))
    a.add(LEEM, wobble(raster(body, ys=ys, zs=stap(1.6, 5.6, 0.5))))
    boog_baksteen(a, 2.2, 2.0, 3.3, -T / 2, -1, rnd, depth=0.2, sill_row=True)
    a.add(LEEM, wobble(raster(box(-T / 2, -T / 2 + 0.45, -L / 2, L / 2, 5.6, 6.2), ys=ys, zs=(5.9,)), -T / 2 + 0.45))
    a.add(LEEM, wobble(raster(box(-T / 2 + 0.45, T / 2, -L / 2, L / 2, 5.6, 5.7), ys=ys)))   # dakvlak
    kroon(a, -T / 2, -1, -L / 2, L / 2, 6.2 + 0.12, rnd, wob=lambda y, z: d_out(y, 6.0), binnen=-T / 2 + 0.45)
    lip = box(T / 2 - 0.14, T / 2 + 0.03, -L / 2, L / 2, 5.7, 5.8)       # afdekrand aan de hofkant van het muurpad
    bmesh.ops.bevel(lip, geom=[e for e in lip.edges if all(abs(v.co.z - 5.8) < 1e-4 for v in e.verts)
                               and abs(e.verts[0].co.y - e.verts[1].co.y) > 1e-3], offset=0.035, segments=2, affect="EDGES")
    raster(lip, ys=ys)
    for v in lip.verts:
        v.co.x += d_in(v.co.y, 5.6)
    a.add(VOEG, lip)
    # muren v03: onregelmatige lemen pleisterplekken (opnieuw aangesmeerd, iets lichter), 1,5-3 cm, golvende rand;
    # v07: volgen de golving van de muur en blijven van de baksteen af
    for side in (-1, 1):
        for _ in range(rnd.randint(2, 4)):
            yc, zc = rnd.uniform(-4.2, 4.2), rnd.uniform(2.0, 5.0)
            r0 = rnd.uniform(0.35, 0.9)
            sx, sz = rnd.uniform(0.9, 1.6), rnd.uniform(0.6, 1.0)        # breder dan hoog
            fase = [rnd.uniform(0, 6.3) for _ in range(3)]
            if side < 0 and abs(yc) < NW + 0.1 + r0 * sx * 1.35 and zc + r0 * sz * 1.35 > NS:
                continue                                                  # niet over de nis en de rollaag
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
            bmesh.ops.poke(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
            for v in bm.verts:
                v.co.x += -d_out(v.co.y, v.co.z) if side < 0 else d_in(v.co.y, v.co.z)
            a.add("MI_K_Pleister", bm)
    a.ucx(box(-T / 2 - 0.05, T / 2 + 0.05, -L / 2, L / 2, 0.0, 6.2))
    a.done()


def poort_versiering(a, xf, ring_z=None):
    """Serai v08 (2026-12-03): versierde poortnis aan de buitenkant (eigen ontwerp ❓, geen kopie van een bestaande
    poort): baksteenkader (dubbel) om de nis, geblokte band boven de boog, ruitjes in de zwikken en een stenen drempel.
    Gevel bij x = xf (naar -X), versiering steekt tot 0,18 m uit. v07: kaders lopen door tot de gevel (zweefden 12 cm
    ervoor); band en ruitjes wijken voor de rollaag (ring_z(y) = bovenkant rollaag, R = buitenstraal)."""
    K = "MI_K_Baksteen"
    t = 0.16
    rz = ring_z or (lambda y: -1.0)
    for (y0, y1, z0, z1, w) in ((-3.1, 3.1, 0.0, 8.3, 0.38), (-2.7, 2.7, 0.0, 7.75, 0.16)):   # buiten- en binnenkader
        a.add(K, box(xf - t, xf + 0.12, y0, y0 + w, z0, z1))
        a.add(K, box(xf - t, xf + 0.12, y1 - w, y1, z0, z1))
        a.add(K, box(xf - t, xf + 0.12, y0, y1, z1 - w, z1))
    for k in range(22):                                                     # geblokte band boven de boog
        y = -2.55 + k * 0.243
        for r in range(2):
            z0 = 6.85 + r * 0.22
            if (k + r) % 2 == 0 and z0 > max(rz(y), rz(y + 0.2)) + 0.04:
                a.add(K, box(xf - 0.1, xf, y, y + 0.2, z0, z0 + 0.18))
    for s_ in (-1, 1):                    # ruitjes in de zwikken: v07 boven de rollaag, binnen het binnenkader
        for i, ay in enumerate((2.33, 2.1, 1.87)):
            for j in range(6):
                zc = 4.6 + 0.4 * j + 0.2 * (i % 2)
                if zc - 0.19 < rz(ay - 0.19) + 0.04 or zc + 0.19 > 6.82:
                    continue
                bm = box(xf - 0.08, xf, -0.13, 0.13, -0.13, 0.13)
                bmesh.ops.rotate(bm, verts=bm.verts, cent=(xf, 0, 0), matrix=Matrix.Rotation(math.radians(45), 3, "X"))
                bmesh.ops.translate(bm, verts=bm.verts, vec=(0, s_ * ay, zc))
                a.add(K, bm)
    a.add("MI_K_Kalksteen", box(xf - 0.3, xf + 0.3, -2.0, 2.0, 0.0, 0.14))      # drempel


def poort():
    a = pr.Asset("SM_Serai_Poort")
    W, D, H = 8.0, 2.6, 9.0
    rnd = random.Random(5)

    def bevel_achter(bm, x):                                  # v07: hofkant-hoeken 5 cm afgerond
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if all(abs(v.co.x - x) < 1e-4 and abs(abs(v.co.y) - W / 2) < 1e-4
                                                              for v in e.verts)], offset=0.05, segments=2, affect="EDGES")
        return bm

    body = bevel_achter(box(-D / 2, D / 2, -W / 2, W / 2, 1.8, H), D / 2)
    body = raster(cut(body, arch_cutter(3.6, -0.1, 3.8, -D, D)), ys=stap(-W / 2, W / 2, 0.5), zs=stap(1.8, H, 0.5))
    for v in body.verts:                                      # hofkant licht golvend, weg rond de doorgang
        if abs(v.co.x - D / 2) < 0.003:
            d = math.hypot(max(abs(v.co.y) - 2.3, 0.0), max(v.co.z - 7.3, 0.0))
            v.co.x += golf(v.co.y, v.co.z, 9) * ss(d / 0.6) * ss((W / 2 - abs(v.co.y)) / 0.5)
    a.add(LEEM, body)
    base = bevel_achter(box(-D / 2 - 0.05, D / 2 + 0.05, -W / 2, W / 2, -0.12, 1.8), D / 2 + 0.05)
    base = raster(cut(base, arch_cutter(3.6, -0.3, 3.8, -D, D)), ys=stap(-W / 2, W / 2, 0.25), zs=(0.04, 0.14, 0.26, 0.4, 0.55))
    voet_uitspoeling(base, [(-D / 2 - 0.05, -1), (D / 2 + 0.05, 1)], 60, -W / 2, W / 2)
    a.add(STEEN, base)
    # stenen omlijsting van de boog (iets naar voren), aan de buitenkant
    rim = cut(cut(box(-D / 2 - 0.12, -D / 2 + 0.02, -2.6, 2.6, 0.0, 7.4), arch_cutter(3.6, -0.1, 3.8, -D, D)),
              arch_cutter(5.6, 7.45, 7.45, -D, D))   # leeg: alleen een rechthoekige band (eenvoudig)
    a.add(STEEN, rim)
    # v07 (M5): dubbele rollaag + negge van baksteen om de poortboog, op de omlijsting
    w, spring, rings = 3.6, 3.8, 2
    R = w + rings * (0.25 + J) + 0.02
    boog_baksteen(a, w, -0.1, spring, -D / 2 - 0.12, -1, rnd, rings=rings, depth=0.3, jamb_z0=1.8)

    def ring_z(y):
        q = R * R - (abs(y) + w / 2) ** 2 if abs(y) < R - w / 2 else -1.0
        return spring + math.sqrt(q) if q > 0 else -1.0
    a.add(LEEM, box(-D / 2, -D / 2 + 0.45, -W / 2, W / 2, H, H + 0.6))           # borstwering
    kroon(a, -D / 2, -1, -W / 2, W / 2, H + 0.6 + 0.12, rnd, binnen=-D / 2 + 0.45)
    lip = box(D / 2 - 0.14, D / 2 + 0.03, -W / 2, W / 2, H, H + 0.1)          # afdekrand aan de hofkant
    bmesh.ops.bevel(lip, geom=[e for e in lip.edges if all(abs(v.co.z - H - 0.1) < 1e-4 for v in e.verts)
                               and abs(e.verts[0].co.y - e.verts[1].co.y) > 1e-3], offset=0.035, segments=2, affect="EDGES")
    a.add(VOEG, lip)
    poort_versiering(a, -D / 2 - 0.12, ring_z)
    for s in (-1, 1):                                                          # open deuren tegen de dag
        y = s * (1.8 - 0.06)
        a.add(HOUT, box(0.15, 1.15, y - 0.04, y + 0.04, 0.05, 3.6))
    a.ucx(box(-D / 2 - 0.12, D / 2, -W / 2, -1.8, 0.0, H + 0.6))
    a.ucx(box(-D / 2 - 0.12, D / 2, 1.8, W / 2, 0.0, H + 0.6))
    a.ucx(box(-D / 2 - 0.12, D / 2, -1.8, 1.8, 6.95, H + 0.6))
    a.done()


def toren():
    """Serai v09 (2026-12-03): ronde hoektoren: stenen voet, leemromp die naar boven smaller wordt, baksteenband onder
    de top, borstwering met acht kantelen. v07: voet uitgespoeld, romp licht golvend, tandlijst + afdeklagen, geen
    houten spuier meer."""
    a = pr.Asset("SM_Serai_Toren")
    H, SEG = 8.0, 48
    voet = pr.lathe([(2.40, -0.12), (2.40, 0.04), (2.43, 0.16), (2.45, 0.4), (2.43, 1.2), (2.4, 2.0), (2.3, 2.0)],
                    seg=SEG, cap_top=False)
    for v in voet.verts:                                       # uitspoeling, per hoek anders diep
        r = math.hypot(v.co.x, v.co.y)
        if v.co.z < 0.45 and r > 1.0:
            ang = math.atan2(v.co.y, v.co.x)
            d = 0.012 + 0.03 * max(0.0, nz(math.cos(ang) * 2.2, math.sin(ang) * 2.2, 70)) * (1 - ss(v.co.z / 0.4))
            v.co.x, v.co.y = v.co.x * (r - d) / r, v.co.y * (r - d) / r
    a.add(STEEN, voet)
    prof = []
    for i in range(16):                                        # romp: 2,0 -> 8,0 m in 15 ringen
        z = 2.0 + 6.0 * i / 15
        r = 2.3 - 0.15 * (z - 2.0) / 3.0 if z <= 5.0 else 2.15 - 0.13 * (z - 5.0) / 3.0
        prof.append((r, z))
    romp = pr.lathe(prof, seg=SEG, cap_top=True, cap_bottom=False)
    for v in romp.verts:
        r = math.hypot(v.co.x, v.co.y)
        if r < 1.0:
            continue
        ang, z = math.atan2(v.co.y, v.co.x), v.co.z
        f = (0.3 + 0.7 * ss((z - 2.0) / 0.6)) * ss(abs(z - 6.8) / 0.5 - 0.4) * ss((H - z) / 0.6)
        d = golf(ang * 2.15, z, 71) * f
        v.co.x, v.co.y = v.co.x * (r + d) / r, v.co.y * (r + d) / r
    a.add(LEEM, romp)
    a.add("MI_K_Baksteen", pr.lathe([(2.07, 6.6), (2.1, 6.65), (2.1, 6.95), (2.06, 7.0)], seg=SEG, cap_bottom=False))
    # dakrand: uitkragende baksteenlaag, tandlijst op 45 graden, afdeklaag op de borstwering en kapjes op de kantelen
    a.add(BRICK, pr.lathe([(1.98, H - 0.30), (2.06, H - 0.30), (2.06, H - 0.24), (1.98, H - 0.24)], seg=SEG,
                          cap_bottom=False))
    rnd = random.Random(8)
    n = int(2 * math.pi * 2.0 / 0.19)
    for k in range(n):
        ang = 2 * math.pi * (k + 0.5) / n
        bm = box(-0.06, 0.06, -0.06, 0.06, H - 0.23, H - 0.17)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(45), 3, "Z"))
        rr = 2.0 + 0.02 + rnd.uniform(0, 0.006)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(rr, 0, 0))
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, "Z"))
        a.add(BRICK, bm)
    a.add(BRICK, pr.lathe([(1.98, H - 0.16), (2.07, H - 0.16), (2.07, H - 0.10), (1.98, H - 0.10)], seg=SEG,
                          cap_bottom=False))
    a.add(LEEM, pr.lathe([(2.02, H - 0.1), (2.02, H + 0.35), (1.65, H + 0.35), (1.65, H - 0.1)], seg=SEG, cap_bottom=False))
    a.add(VOEG, pr.lathe([(2.07, H + 0.33), (2.07, H + 0.38), (2.05, H + 0.41), (1.63, H + 0.41), (1.61, H + 0.38),
                          (1.61, H + 0.33)], seg=SEG, cap_bottom=False))
    for k in range(8):                                                       # kantelen met afgerond kapje
        ang = 2 * math.pi * k / 8
        cx, cy = 1.84 * math.cos(ang), 1.84 * math.sin(ang)
        for mat, bm in ((LEEM, box(-0.22, 0.22, -0.32, 0.32, H + 0.35, H + 0.85)),
                        (VOEG, box(-0.25, 0.25, -0.35, 0.35, H + 0.85, H + 0.93))):
            if mat == VOEG:
                bmesh.ops.bevel(bm, geom=[e for e in bm.edges if all(abs(v.co.z - H - 0.93) < 1e-4 for v in e.verts)],
                                offset=0.03, segments=2, affect="EDGES")
            bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, "Z"))
            bmesh.ops.translate(bm, verts=bm.verts, vec=(cx, cy, 0))
            a.add(mat, bm)
    a.ucx(box(-2.3, 2.3, -2.3, 2.3, 0.0, H + 0.85))
    a.done()


def kamer():
    a = pr.Asset("SM_Serai_Kamer")
    W, D, H, P = 4.4, 5.0, 4.4, 0.6                 # breedte (Y), diepte (X), hoogte, platform
    x0, x1 = -D / 2, D / 2                          # open kant (boog) bij x0 = hof
    rnd = random.Random(14)
    a.add(STEEN, box(x0, x1, -W / 2, W / 2, 0.0, P))                       # platform
    front = box(x0, x0 + 0.6, -W / 2, W / 2, P, H)
    a.add(LEEM, cut(front, arch_cutter(3.0, P - 0.05, P + 1.8, x0 - 0.1, x0 + 0.8)))
    # v07 (M5): rollaag + negge van baksteen om de kamerboog (de boog loopt tegen het dak: rollaag stopt eronder)
    boog_baksteen(a, 3.0, P - 0.05, P + 1.8, x0, -1, rnd, zmax=H - 0.08, jamb_z0=P)
    a.add(LEEM, box(x1 - 0.5, x1, -W / 2, W / 2, P, H))                    # achterwand
    for s in (-1, 1):                                                       # zijwanden (half, buren delen)
        a.add(LEEM, box(x0 + 0.6, x1 - 0.5, s * W / 2 - (0.25 if s > 0 else 0), s * W / 2 + (0 if s > 0 else 0.25), P, H))
    a.add(LEEM, box(x0, x1, -W / 2, W / 2, H, H + 0.35))                   # plat dak
    n = 17                                                                 # v07: baksteenlaag onder de dakrand
    for i in range(n):
        yc = -W / 2 + W / n * (i + 0.5)
        hl = (W / n - J) / 2
        a.add(BRICK, box(x0 - 0.03 - rnd.uniform(0, 0.005), x0 + 0.08, yc - hl, yc + hl, H - 0.065, H - 0.005))
    lip = box(x0 - 0.05, x0 + 0.22, -W / 2, W / 2, H + 0.35, H + 0.43)    # v07: afgeronde afdekrand
    bmesh.ops.bevel(lip, geom=[e for e in lip.edges if all(abs(v.co.z - H - 0.43) < 1e-4 for v in e.verts)
                               and abs(e.verts[0].co.y - e.verts[1].co.y) > 1e-3], offset=0.035, segments=2, affect="EDGES")
    a.add(VOEG, lip)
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
