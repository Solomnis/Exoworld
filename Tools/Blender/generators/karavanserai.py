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
Muren v14 (2026-12-04, geometrie): voet van veldkeien (MI_K_Kalksteen) in leem met onregelmatige bovenlijn en
baksteenpijlertjes, dikke afgeronde afdeklaag (38 cm), pleisterplekken als klodders met uitlopende rand, reliëf op
cm-schaal (troffelhalen, zachte normalen), ronde uitgesleten hoeken (poort, borstwering, platform), 18 ronde kongere op de toren.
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
    # v14 (M4, #10): dikke afgeronde lemen afdeklaag (32 cm, 8 cm overstek) i.p.v. de dunne plaat van v07
    xin = binnen if binnen is not None else xf - out * 0.45
    a.add(VOEG, kroon_kap(xf + out * 0.10, xin - out * 0.04, out, y0, y1, zt - 0.12, rnd,
                          lambda y, z: wob(y, zt - 0.1), seed=rnd.randint(0, 99)))


def uitspoel_d(y, z, out, seed, y0=-5.0, y1=5.0, top=0.45):
    """Diepte van de uitspoeling (naar binnen) op hoogte z langs de muur (y)."""
    if z >= top + 0.1:
        return 0.0
    d = 0.02 + 0.09 * max(0.0, nz(y / 1.3, out * 3, seed)) + 0.02 * nz(y / 0.3, out, seed + 1)
    d = 0.03 + (d - 0.03) * ss(min(y - y0, y1 - y) / 0.6)
    h = top + 0.08 * nz(y / 0.9, out * 2, seed + 2)
    return d * (1.0 - ss((z - 0.03) / max(h - 0.03, 0.05)))


def voet_uitspoeling(bm, faces_x, seed, y0=-5.0, y1=5.0, top=0.45):
    """Uitgespoelde voet (M7): onderaan 2-7 cm ingesleten, onregelmatig langs de muur, naar boven toe weg; aan de
    uiteinden een vaste diepte (aansluiting op het volgende muurdeel). faces_x = [(x van het vlak, richting naar buiten)]."""
    for v in bm.verts:
        for xface, out in faces_x:
            if abs(v.co.x - xface) < 0.003 and v.co.z < top + 0.1:
                v.co.x -= out * uitspoel_d(v.co.y, v.co.z, out, seed, y0, y1, top)


# --- muren v14 (2026-12-04, oordeel regisseur v13) ------------------------------------------------------------------
# M1/M3/M6 pleisterplekken als onregelmatige klodder met een rand die dun uitloopt en in de muur wegzakt; M6/M9 reliëf op
# cm-schaal (golving + brede troffelhalen) op fijner raster; M4 dikke afgeronde afdeklaag (Kharanaq #10); M4/M7 voet van
# keien in leem met onregelmatige bovenlijn en baksteenpijlertjes; M6/M7 ronde, uitgesleten hoeken; M11 ronde kongere.
VOET_H = 1.05               # hoogte bovenkant voet aan de uiteinden van elk deel (naadloos naar het volgende deel)


def zacht(bm, hoek=35.0):
    """v14: zachte normalen op golvende vlakken (reliëf leest ook in de schaduw), harde randen boven `hoek` graden los
    (gesplitst), zodat de export (smoothing per vlak) niet over 90-gradenhoeken middelt."""
    bm.normal_update()
    lim = math.radians(hoek)
    sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim]
    if sharp:
        bmesh.ops.split_edges(bm, edges=sharp)
    for f in bm.faces:
        f.smooth = True
    return bm


def troffel_halen(seed, u0, u1, z0, z1, dens=0.7):
    """Lijst brede troffelhalen (handgesmeerd) op een vlak: (u, z, hoek, lengte, breedte, diepte)."""
    rnd = random.Random(seed * 977 + 13)
    out = []
    for _ in range(int((u1 - u0) * (z1 - z0) * dens)):
        ang = rnd.uniform(-0.7, 0.7) + (math.pi / 2 if rnd.random() < 0.15 else 0.0)
        out.append((rnd.uniform(u0, u1), rnd.uniform(z0, z1), ang, rnd.uniform(0.7, 1.7), rnd.uniform(0.25, 0.55),
                    rnd.uniform(0.004, 0.010), rnd.uniform(-0.25, 0.25)))
    return out


def troffel(u, z, halen):
    """Som van de troffelhalen: holte in het midden van de haal, licht opgestuwde rand (6-10 mm)."""
    d = 0.0
    for cu, cz, ang, ln, wd, dp, krom in halen:
        du, dz = u - cu, z - cz
        if abs(du) > ln or abs(dz) > ln:
            continue
        c, s_ = math.cos(ang), math.sin(ang)
        s = du * c + dz * s_
        if abs(s) > ln / 2:
            continue
        w = -du * s_ + dz * c - krom * s * s / ln             # licht gebogen haal
        q = w / (wd / 2)
        if abs(q) > 1.8:
            continue
        t = ss((ln / 2 - abs(s)) / 0.3)
        d += dp * t * (-0.7 * max(0.0, 1 - q * q) + 0.5 * math.exp(-((abs(q) - 1.0) / 0.3) ** 2))
    return d


def opp(u, z, seed, halen=(), amp=0.055):
    """Muuroppervlak v14: golving (v07) + handgesmeerd op ~0,3 m (5-7 mm) + troffelhalen."""
    return golf(u, z, seed, amp) + 0.007 * nz(u / 0.32, z / 0.28, seed + 5) + troffel(u, z, halen)


def pleisterplek(a, x0, side, yc, zc, r0, sx, sz, dik, rnd, disp):
    """Pleisterplek v14 (M1/M6): onregelmatige klodder zonder rechte of harde rand. Dikte loopt van dik (midden) zacht
    naar 0 en zakt aan de rand 4 mm in de muur weg. Buitenste ring in MI_K_Leem (zelfde wereldtextuur als de muur:
    alleen reliëf), kern in MI_K_Pleister (kleurgrens ligt waar de plek al ~5 mm dik is). disp(y, z) = golving muur."""
    RHO = (0.0, 0.3, 0.55, 0.72, 0.84, 0.93, 1.0)
    NA = 40
    fase = [rnd.uniform(0, 6.3) for _ in range(4)]
    sd = rnd.randint(0, 999)
    pts = {}
    for i, rho in enumerate(RHO):
        for k in range(NA if i else 1):
            t = 2 * math.pi * k / NA
            rr = r0 * (1.0 + 0.16 * math.sin(2 * t + fase[0]) + 0.10 * math.sin(3 * t + fase[1])
                       + 0.06 * math.sin(5 * t + fase[2]) + 0.10 * nz(math.cos(t) * 1.7, math.sin(t) * 1.7, sd))
            y, z = yc + rho * rr * sx * math.cos(t), zc + rho * rr * sz * math.sin(t)
            h = dik * (1 - rho * rho) ** 1.6 * (1 + 0.3 * nz(y / 0.25, z / 0.25, sd + 1)) - 0.004 * rho ** 4
            pts[i, k] = (x0 + side * (h + disp(y, z)), y, z)
    kern, rand = bmesh.new(), bmesh.new()

    def face(bm, cos):
        vs = [bm.verts.new(c) for c in cos]
        f = bm.faces.new(vs if side > 0 else vs[::-1])
        f.normal_update()

    for i in range(len(RHO) - 1):
        for k in range(NA):
            j = (k + 1) % NA
            if i == 0:
                face(kern, (pts[0, 0], pts[1, k], pts[1, j]))
            else:
                face(rand if RHO[i] >= 0.72 else kern, (pts[i, k], pts[i + 1, k], pts[i + 1, j], pts[i, j]))
    for bm in (kern, rand):
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    # vlakken kijken naar +X bij side > 0: (y, z) tegen de klok in vanaf +X gezien
    for bm in (kern, rand):
        bm.faces.ensure_lookup_table()
        bm.normal_update()
        if bm.faces and bm.faces[0].normal.x * side < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
    a.add("MI_K_Pleister", zacht(kern))
    a.add(LEEM, zacht(rand))


def kiezel(bm, M, rnd):
    """Eén veldkei (afgerond, ~64 driehoeken). Lokaal: X = naar buiten (buitenkant op +prot), Y langs, Z omhoog."""
    ga, gb, gc = rnd.uniform(0.065, 0.12), rnd.uniform(0.045, 0.065), rnd.uniform(0.045, 0.08)
    prot = rnd.uniform(0.018, 0.045)
    S = Matrix.Diagonal((gb, ga, gc, 1.0))
    L = Matrix.Translation((prot - gb, 0, 0)) @ Matrix.Rotation(rnd.uniform(-0.6, 0.6), 4, "X") @ S
    res = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=1.0, matrix=M @ L)
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.smooth = True
    sd = rnd.uniform(0, 99)
    for v in res["verts"]:
        n = nz(v.co.x * 9 + v.co.y * 5, v.co.z * 9, sd)
        v.co += (v.co - (M @ L @ Vector((0, 0, 0)))).normalized() * 0.008 * n


def keien(bm_k, u0, u1, ztop, frame, rnd, vrij=lambda u: False, z0=0.06):
    """Rij-voor-rij keien in de leem van de voet (#10): rijen ~19 cm, keien ~26 cm uit elkaar, verspringend, soms een
    gat (alleen leem). ztop(u) = bovenkant voet; frame(u, z) -> Matrix van de gevel op die plek."""
    z, rij = z0, 0
    while True:
        zr = z + rnd.uniform(-0.02, 0.02)
        u = u0 + (0.11 if rij % 2 else 0.0) + rnd.uniform(0.0, 0.06)
        any_ = False
        while u < u1 - 0.1:
            if zr < ztop(u) - 0.17:
                any_ = True
                if not vrij(u) and rnd.random() > 0.1:
                    kiezel(bm_k, frame(u, zr + rnd.uniform(-0.025, 0.025)), rnd)
            u += rnd.uniform(0.19, 0.26)
        if not any_ and z > 0.5:
            break
        z, rij = z + rnd.uniform(0.14, 0.18), rij + 1


def pijler(a, xface, out, yc, ztop, rnd, dfn=lambda z: 0.0):
    """Baksteenpijlertje in de voet (#10): kop/strek om en om, 1,2 cm voor de gevel, tot net onder de waterlijst."""
    z, k = 0.0, 0
    while z + 0.05 < ztop - 0.08:
        hl = (0.125 if k % 2 == 0 else 0.11) + rnd.uniform(-0.004, 0.004)
        xf = xface - out * dfn(z) * 0.4
        a.add(BRICK, box(xf + out * (0.012 + rnd.uniform(-0.003, 0.003)), xf - out * 0.12, yc - hl, yc + hl, z, z + 0.05))
        z, k = z + 0.05 + J, k + 1


def voet_top(y, seed, y0, y1, base=VOET_H):
    """Onregelmatige bovenlijn van de voet (±12 cm), aan de uiteinden VOET_H."""
    f = ss(min(y - y0, y1 - y) / 0.8)
    return base + f * (0.11 * nz(y / 1.9, 0.5, seed) + 0.035 * nz(y / 0.45, 1.5, seed))


def voet_blok(x0, x1, y0, y1, seed, zt_fn=None, ys_step=0.25):
    """Voetblok v14: van -0,12 tot een onregelmatige bovenkant, afgeronde waterlijst (2 segmenten) aan beide kanten."""
    zt_fn = zt_fn or (lambda y: voet_top(y, seed, y0, y1))
    vb = box(x0, x1, y0, y1, -0.12, 1.0)
    bmesh.ops.bevel(vb, geom=[e for e in vb.edges if all(abs(v.co.z - 1.0) < 1e-4 and (abs(v.co.x - x0) < 1e-4 or abs(v.co.x - x1) < 1e-4)
                                                    for v in e.verts)], offset=0.07, segments=2, affect="EDGES")
    raster(vb, ys=stap(y0, y1, ys_step), zs=(0.04, 0.14, 0.26, 0.4, 0.55, 0.75, 0.9))
    for v in vb.verts:
        v.co.z = -0.12 + (v.co.z + 0.12) * (zt_fn(v.co.y) + 0.12) / 1.12
    return vb


def kroon_kap(xo, xi, out, y0, y1, zb, rnd, wob, hoog=0.38, seed=0):
    """Dikke afgeronde lemen afdeklaag (v14, M4, Kharanaq #10): broodvorm 32 cm hoog, steekt 8 cm over, hoogte en breedte
    licht ongelijk per 25 cm; aan de uiteinden vast (naadloos). xo = buitenkant (overstek), xi = binnenkant."""
    Wd = abs(xi - xo)
    prof = [(0.0, 0.0), (-0.012, 0.07), (-0.008, 0.15), (0.03, 0.23), (0.09, 0.285), (0.18, 0.315)]
    prof = prof + [(Wd / 2, 0.325)] + [(Wd - p, z) for p, z in reversed(prof)]
    bm = bmesh.new()
    ys = [y0] + stap(y0, y1, 0.25) + [y1]
    rows = []
    for y in ys:
        f = ss(min(y - y0, y1 - y) / 0.5)
        hs = 1.0 + f * (0.09 * nz(y / 1.1, 7.7, seed) + 0.04 * nz(y / 0.35, 2.1, seed))
        bulge = f * 0.015 * nz(y / 0.8, 4.4, seed + 1)
        row = []
        for p, z in prof:
            pp = p - (bulge if p < Wd / 2 else -bulge) * (1 if 0.03 < z < 0.3 else 0.3)
            zz = zb + z * hoog / 0.325 * hs
            zz += f * 0.005 * nz(y / 0.15, p / 0.15, seed + 2) * (1 if z > 0.05 else 0)
            row.append(bm.verts.new((xo - out * pp + out * wob(y, zz), y, zz)))
        rows.append(row)
    n = len(prof)
    for r0, r1 in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return zacht(bm, 50.0)


def kongere(a, ang, r_in, r_out, z0, rnd, w=0.34, h=0.56):
    """Ronde lemen kantelen (kongere, M11, bron #11 Rayen/Bam): smal (34 cm), afgerond boven, licht ongelijk en scheef,
    zachte randen. Radiaal van r_in tot r_out op hoek ang."""
    hw0, hw1 = w / 2, w / 2 - 0.02
    hs = h * rnd.uniform(0.93, 1.07)
    zs_ = hs - hw1 * 1.1
    poly = [(-hw0, 0.0), (hw0, 0.0), (hw1, zs_)]
    for i in range(1, 10):
        th = math.pi * i / 10
        poly.append((hw1 * math.cos(th), zs_ + hw1 * 1.1 * math.sin(th) ** 0.8))
    poly.append((-hw1, zs_))
    bm = prisma(poly, r_in, r_out)
    try:
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.x - e.verts[1].co.x) < 1e-4 and e.verts[0].co.z + e.verts[1].co.z > 0.02],
                        offset=0.022, segments=2, affect="EDGES", clamp_overlap=True)
    except Exception:
        pass
    raster(bm, zs=(hs * 0.3, hs * 0.6))
    sd = rnd.uniform(0, 99)
    lean = rnd.uniform(-0.03, 0.03)
    for v in bm.verts:
        v.co.y += lean * v.co.z + 0.006 * nz(v.co.y * 6, v.co.z * 6, sd)
        v.co.x += 0.008 * nz(v.co.y * 5 + v.co.x, v.co.z * 5, sd + 1)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, z0))
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, "Z"))
    a.add(LEEM, zacht(bm))


def ronde_hoek(bm, cx, cy, ix, iy, r=0.14, seed=0, zmin=-1.0, zmax=99.0):
    """Uitgesleten hoek (M6/M7): punten binnen r van de hoeklijn (cx, cy) wisselend 0-2 cm naar binnen (richting ix, iy
    = -1/+1 naar het binnenste van de vorm), onderaan (tot 0,6 m) tot 4 cm extra; samen met een bevel 8-10 cm rond."""
    for v in bm.verts:
        if not (zmin <= v.co.z <= zmax):
            continue
        d = math.hypot(v.co.x - cx, v.co.y - cy)
        if d > r:
            continue
        k = ss(1 - d / r)
        e = 0.014 * (0.5 + 0.5 * nz(v.co.z / 0.35, cx + cy, seed)) + 0.04 * (1 - ss(v.co.z / 0.6))
        v.co.x += ix * e * k * 0.7071
        v.co.y += iy * e * k * 0.7071


def muur(variant=""):
    a = pr.Asset(f"SM_Serai_Muur10{variant}")
    L, T = 10.0, 1.2
    rnd = random.Random({"": 11, "_B": 23, "_C": 37}[variant])
    seed = {"": 1, "_B": 2, "_C": 3}[variant]
    NW, NS, NZ0, NZ1 = 1.1 + 0.28, 1.95, 5.5, 0.6             # nis + rollaag (halve breedte, onder, boven) + vervaging

    # v14: troffelhalen per kant (M6/M9), fijner raster (14 cm) zodat het reliëf op cm-schaal in de mesh zit
    h_out = troffel_halen(seed, -L / 2 + 0.6, L / 2 - 0.6, 1.3, 5.9)
    h_in = troffel_halen(seed + 20, -L / 2 + 0.6, L / 2 - 0.6, 1.3, 5.6)

    def fade(y, z):
        return ss((L / 2 - abs(y)) / 0.8) * (0.3 + 0.7 * ss((z - 1.0) / 0.6))

    def d_out(y, z):                                           # buitenkant (-X): naar buiten
        d = math.hypot(max(abs(y) - NW, 0.0), max(NS - z, z - NZ0, 0.0))
        return opp(y, z, seed, h_out) * fade(y, z) * ss(d / NZ1)

    def d_in(y, z):                                            # binnenkant (+X): naar buiten
        return opp(y, z, seed + 20, h_in) * fade(y, z)

    def wobble(bm, inner_x=None):
        for v in bm.verts:
            if abs(v.co.x + T / 2) < 0.003:
                v.co.x -= d_out(v.co.y, v.co.z)
            elif abs(v.co.x - T / 2) < 0.003:
                v.co.x += d_in(v.co.y, v.co.z)
            elif inner_x is not None and abs(v.co.x - inner_x) < 0.003 and v.co.z > 5.71:
                v.co.x += 0.4 * golf(v.co.y, v.co.z, seed + 30) * ss((L / 2 - abs(v.co.y)) / 0.8)
        return bm

    ys = stap(-L / 2, L / 2, 0.14)
    # voet v14 (M4/M7, #10): veldkeien in leem met een onregelmatige bovenlijn (~0,95-1,2 m), afgeronde waterlijst,
    # een of twee baksteenpijlertjes per kant; onderaan uitgespoeld (v07). Leem = MI_K_Leem, keien = MI_K_Kalksteen.
    xv = T / 2 + 0.05
    zt = lambda y: voet_top(y, 50 + seed, -L / 2, L / 2)
    voet = voet_blok(-xv, xv, -L / 2, L / 2, 50 + seed)
    voet_uitspoeling(voet, [(-xv, -1), (xv, 1)], 50 + seed)
    a.add(LEEM, zacht(voet))
    stenen = bmesh.new()
    for out in (-1, 1):
        pyl = [rnd.uniform(-3.9, -1.2)] + ([rnd.uniform(1.2, 3.9)] if rnd.random() < 0.7 else [])
        for py in pyl:
            pijler(a, out * xv, out, py, zt(py), rnd, lambda z, py=py, out=out: uitspoel_d(py, z, out, 50 + seed))
        rot = Matrix.Rotation(math.pi, 4, "Z") if out < 0 else Matrix.Identity(4)

        def frame(u, z, out=out, rot=rot):
            return Matrix.Translation((out * (xv - uitspoel_d(u, z, out, 50 + seed)), u, z)) @ rot
        keien(stenen, -L / 2 + 0.02, L / 2, zt, frame, rnd, vrij=lambda u, pyl=pyl: any(abs(u - p) < 0.24 for p in pyl))
    a.add(STEEN, stenen)
    # blinde boognis (v09) met rollaag; v07: aanzet lager (3,3 m); v14: romp begint achter de voet (0,4 m)
    body = cut(box(-T / 2, T / 2, -L / 2, L / 2, 0.4, 5.6), arch_cutter(2.2, 2.0, 3.3, -T / 2 - 0.1, -T / 2 + 0.2))
    a.add(LEEM, zacht(wobble(raster(body, ys=ys, zs=[z for z in stap(0.4, 5.6, 0.14) if z > 0.8]))))
    boog_baksteen(a, 2.2, 2.0, 3.3, -T / 2, -1, rnd, depth=0.2, sill_row=True)
    a.add(LEEM, zacht(wobble(raster(box(-T / 2, -T / 2 + 0.45, -L / 2, L / 2, 5.6, 6.2), ys=ys, zs=(5.75, 5.9, 6.05)), -T / 2 + 0.45)))
    a.add(LEEM, wobble(raster(box(-T / 2 + 0.45, T / 2, -L / 2, L / 2, 5.6, 5.7), ys=stap(-L / 2, L / 2, 0.5))))   # dakvlak
    kroon(a, -T / 2, -1, -L / 2, L / 2, 6.2 + 0.12, rnd, wob=lambda y, z: d_out(y, 6.0), binnen=-T / 2 + 0.45)
    lip = box(T / 2 - 0.14, T / 2 + 0.03, -L / 2, L / 2, 5.7, 5.8)       # afdekrand aan de hofkant van het muurpad
    bmesh.ops.bevel(lip, geom=[e for e in lip.edges if all(abs(v.co.z - 5.8) < 1e-4 for v in e.verts)
                               and abs(e.verts[0].co.y - e.verts[1].co.y) > 1e-3], offset=0.035, segments=2, affect="EDGES")
    raster(lip, ys=ys)
    for v in lip.verts:
        v.co.x += d_in(v.co.y, 5.6)
    a.add(VOEG, zacht(lip))
    # pleisterplekken v14: onregelmatige klodders met een uitlopende rand (geen papieren plaat met harde rand meer)
    for side in (-1, 1):
        for _ in range(rnd.randint(2, 4)):
            yc, zc = rnd.uniform(-4.0, 4.0), rnd.uniform(2.0, 5.0)
            r0 = rnd.uniform(0.35, 0.9)
            sx, sz = rnd.uniform(0.9, 1.6), rnd.uniform(0.6, 1.0)        # breder dan hoog
            if side < 0 and abs(yc) < NW + 0.1 + r0 * sx * 1.4 and zc + r0 * sz * 1.4 > NS:
                continue                                                  # niet over de nis en de rollaag
            if abs(yc) + r0 * sx * 1.4 > L / 2 - 0.3:
                continue                                                  # niet over de naad naar het volgende deel
            if zc - r0 * sz * 1.4 < 1.35 or zc + r0 * sz * 1.4 > (6.0 if side < 0 else 5.5):
                continue                                                  # niet over voet, afdeklaag of muurpad
            pleisterplek(a, side * (T / 2), side, yc, zc, r0, sx, sz, rnd.uniform(0.012, 0.025), rnd,
                         d_out if side < 0 else d_in)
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

    def bevel_hoeken(bm, x, off=0.09, zmin=-1.0):              # v14: hoeken 9 cm rond (v07: 5 cm, alleen hofkant)
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if all(abs(v.co.x - x) < 1e-4 and abs(abs(v.co.y) - W / 2) < 1e-4
                                                              and v.co.z >= zmin - 1e-4 for v in e.verts)
                                  and abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-3], offset=off, segments=3,
                        affect="EDGES")
        return bm

    # v14: romp begint achter de voet (0,4 m); hoeken rond en uitgesleten (hofkant hele hoogte, voorkant boven de muur)
    body = box(-D / 2, D / 2, -W / 2, W / 2, 0.4, H)
    bmesh.ops.bisect_plane(body, geom=body.verts[:] + body.edges[:] + body.faces[:], plane_co=(0, 0, 6.3), plane_no=(0, 0, 1))
    body = bevel_hoeken(bevel_hoeken(body, D / 2), -D / 2, 0.08, 6.3)
    body = raster(cut(body, arch_cutter(3.6, -0.1, 3.8, -D, D)), ys=stap(-W / 2, W / 2, 0.14),
                  zs=[z for z in stap(0.4, H, 0.14) if z > 0.8])
    halen = troffel_halen(9, -W / 2 + 0.4, W / 2 - 0.4, 1.2, H - 0.3)
    for v in body.verts:                                      # hofkant golvend + troffelhalen, weg rond de doorgang
        if abs(v.co.x - D / 2) < 0.003:
            d = math.hypot(max(abs(v.co.y) - 2.3, 0.0), max(v.co.z - 7.3, 0.0))
            v.co.x += opp(v.co.y, v.co.z, 9, halen) * ss(d / 0.6) * ss((W / 2 - abs(v.co.y)) / 0.5)                 * (0.3 + 0.7 * ss((v.co.z - 1.0) / 0.6))
    for s_ in (-1, 1):
        ronde_hoek(body, D / 2, s_ * W / 2, -1, -s_, seed=9 + s_)
        ronde_hoek(body, -D / 2, s_ * W / 2, 1, -s_, seed=19 + s_, zmin=6.3)
    a.add(LEEM, zacht(body))
    # voet v14: keien in leem, onregelmatige bovenlijn, waterlijst rond (zie muur)
    xv = D / 2 + 0.05
    zt = lambda y: voet_top(y, 60, -W / 2, W / 2)
    base = voet_blok(-xv, xv, -W / 2, W / 2, 60)
    bmesh.ops.bevel(base, geom=[e for e in base.edges if all(abs(v.co.x - xv) < 1e-4 and abs(abs(v.co.y) - W / 2) < 1e-4
                                                          for v in e.verts)], offset=0.09, segments=3, affect="EDGES")
    voet_uitspoeling(base, [(-xv, -1), (xv, 1)], 60, -W / 2, W / 2)
    for s_ in (-1, 1):
        ronde_hoek(base, xv, s_ * W / 2, -1, -s_, seed=29 + s_)
    base = cut(base, arch_cutter(3.6, -0.3, 3.8, -D, D))
    a.add(LEEM, zacht(base))
    stenen = bmesh.new()
    for out, spans in ((-1, ((-4.0, -3.14), (3.14, 4.0))), (1, ((-3.85, -1.9), (1.9, 3.85)))):
        rot = Matrix.Rotation(math.pi, 4, "Z") if out < 0 else Matrix.Identity(4)

        def frame(u, z, out=out, rot=rot):
            return Matrix.Translation((out * (xv - uitspoel_d(u, z, out, 60, -W / 2, W / 2)), u, z)) @ rot
        for u0, u1 in spans:
            keien(stenen, u0, u1, zt, frame, rnd, vrij=lambda u, out=out: out > 0 and abs(abs(u) - 2.95) < 0.25)
        if out > 0:
            for py in (-2.95, 2.95):
                pijler(a, xv, 1, py, zt(py), rnd, lambda z, py=py: uitspoel_d(py, z, 1, 60, -W / 2, W / 2))
    a.add(STEEN, stenen)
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
    bw = box(-D / 2, -D / 2 + 0.45, -W / 2, W / 2, H, H + 0.6)                     # borstwering, v14 hoeken rond
    bmesh.ops.bevel(bw, geom=[e for e in bw.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-3], offset=0.07,
                    segments=3, affect="EDGES")
    a.add(LEEM, zacht(bw))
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
    rnd = random.Random(8)
    RV = 2.44                                                  # straal gevel voet

    def ztop(ang):                                             # v14: onregelmatige bovenlijn voet (rondom naadloos)
        c, s_ = math.cos(ang), math.sin(ang)
        return VOET_H + 0.11 * nz(c * 1.6, s_ * 1.6, 72) + 0.035 * nz(c * 6, s_ * 6, 73)

    def uit_t(ang, z):                                         # uitspoeling, per hoek anders diep
        if z >= 0.45:
            return 0.0
        return 0.012 + 0.03 * max(0.0, nz(math.cos(ang) * 2.2, math.sin(ang) * 2.2, 70)) * (1 - ss(z / 0.4))

    # voet v14 (M4/M7, #10): keien in leem, afgeronde waterlijst, onregelmatige bovenlijn, baksteenpijlertjes
    voet = pr.lathe([(2.40, -0.12), (2.40, 0.04), (2.43, 0.16), (RV, 0.4), (RV, 0.8), (RV, 0.93), (2.42, 0.985),
                     (2.38, 1.0), (2.28, 1.0)], seg=96, cap_top=False)
    for v in voet.verts:
        r = math.hypot(v.co.x, v.co.y)
        if r < 1.0:
            continue
        ang = math.atan2(v.co.y, v.co.x)
        v.co.z = -0.12 + (v.co.z + 0.12) * (ztop(ang) + 0.12) / 1.12
        d = uit_t(ang, v.co.z)
        v.co.x, v.co.y = v.co.x * (r - d) / r, v.co.y * (r - d) / r
    a.add(LEEM, zacht(voet))
    pyl = [rnd.uniform(0, 2 * math.pi) + k * 2 * math.pi / 3 for k in range(3)]
    for pa in pyl:
        z, k = 0.0, 0
        while z + 0.05 < ztop(pa) - 0.08:
            hl = (0.125 if k % 2 == 0 else 0.11) + rnd.uniform(-0.004, 0.004)
            bm = box(RV - 0.12 - uit_t(pa, z) * 0.4, RV + 0.012 - uit_t(pa, z) * 0.4, -hl, hl, z, z + 0.05)
            bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(pa, 3, "Z"))
            a.add(BRICK, bm)
            z, k = z + 0.05 + J, k + 1
    stenen = bmesh.new()

    def angd(x, y):
        return abs((x - y + math.pi) % (2 * math.pi) - math.pi)
    keien(stenen, 0.0, 2 * math.pi * RV - 0.15, lambda u: ztop(u / RV),
          lambda u, z: Matrix.Rotation(u / RV, 4, "Z") @ Matrix.Translation((RV - uit_t(u / RV, z), 0, z)), rnd,
          vrij=lambda u: any(angd(u / RV, pa) * RV < 0.24 for pa in pyl))
    a.add(STEEN, stenen)
    # romp v14: begint achter de voet (0,4 m), fijner (96 x 0,15 m), golving + handgesmeerd + troffelhalen (M6/M9)
    prof = [(2.3, 0.4)]
    z = 0.9
    while z < H - 1e-6:
        r = 2.3 if z <= 2.0 else (2.3 - 0.15 * (z - 2.0) / 3.0 if z <= 5.0 else 2.15 - 0.13 * (z - 5.0) / 3.0)
        prof.append((r, z))
        z += 0.15
    prof.append((2.15 - 0.13, H))
    romp = pr.lathe(prof, seg=96, cap_top=True, cap_bottom=False)
    halen = troffel_halen(71, -math.pi * 2.2 + 0.9, math.pi * 2.2 - 0.9, 1.3, 6.2)
    for v in romp.verts:
        r = math.hypot(v.co.x, v.co.y)
        if r < 1.0:
            continue
        ang, z = math.atan2(v.co.y, v.co.x), v.co.z
        f = (0.3 + 0.7 * ss((z - 1.0) / 0.6)) * ss(abs(z - 6.8) / 0.5 - 0.4) * ss((H - z) / 0.6)
        p = Vector((math.cos(ang) * 2.2, math.sin(ang) * 2.2, z))
        d = 0.055 * (mnoise.noise(p / 2.4 + Vector((0, 0, 71.3))) + 0.35 * mnoise.noise(p / 0.8 + Vector((0, 0, 74.1))))
        d += 0.007 * mnoise.noise(p / 0.3 + Vector((0, 0, 76.7))) + troffel(ang * 2.2, z, halen)
        v.co.x, v.co.y = v.co.x * (r + d * f) / r, v.co.y * (r + d * f) / r
    a.add(LEEM, zacht(romp))
    a.add("MI_K_Baksteen", pr.lathe([(2.07, 6.6), (2.1, 6.65), (2.1, 6.95), (2.06, 7.0)], seg=SEG, cap_bottom=False))
    # dakrand: uitkragende baksteenlaag, tandlijst op 45 graden, afdeklaag op de borstwering en kapjes op de kantelen
    a.add(BRICK, pr.lathe([(1.98, H - 0.30), (2.06, H - 0.30), (2.06, H - 0.24), (1.98, H - 0.24)], seg=SEG,
                          cap_bottom=False))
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
    # v14 (M11, #11 Rayen/Bam): 18 smalle ronde lemen kongere i.p.v. 8 vierkante blokken met kapje
    for k in range(18):
        kongere(a, 2 * math.pi * (k + 0.5) / 18 + rnd.uniform(-0.02, 0.02), 1.68, 2.0, H + 0.38, rnd)
    a.ucx(box(-2.3, 2.3, -2.3, 2.3, 0.0, H + 0.85))
    a.done()


def kamer():
    a = pr.Asset("SM_Serai_Kamer")
    W, D, H, P = 4.4, 5.0, 4.4, 0.6                 # breedte (Y), diepte (X), hoogte, platform
    x0, x1 = -D / 2, D / 2                          # open kant (boog) bij x0 = hof
    rnd = random.Random(14)
    plat = box(x0, x1, -W / 2, W / 2, 0.0, P)                               # platform, v14 voorrand afgerond
    bmesh.ops.bevel(plat, geom=[e for e in plat.edges if all(abs(v.co.x - x0) < 1e-4 and abs(v.co.z - P) < 1e-4
                                                          for v in e.verts)], offset=0.06, segments=3, affect="EDGES")
    raster(plat, ys=stap(-W / 2, W / 2, 0.3))
    for v in plat.verts:
        if v.co.x < x0 + 0.07 and v.co.z > P - 0.07:
            v.co.x += 0.012 * (0.5 + 0.5 * nz(v.co.y / 0.4, 3.0, 15)) * ss((W / 2 - abs(v.co.y)) / 0.3)
    a.add(STEEN, zacht(plat))
    front = box(x0, x0 + 0.6, -W / 2, W / 2, P, H)
    a.add(LEEM, cut(front, arch_cutter(3.0, P - 0.05, P + 1.8, x0 - 0.1, x0 + 0.8)))
    # v07 (M5): rollaag + negge van baksteen om de kamerboog (de boog loopt tegen het dak: rollaag stopt eronder)
    boog_baksteen(a, 3.0, P - 0.05, P + 1.8, x0, -1, rnd, zmax=H - 0.08, jamb_z0=P)
    # v14 (M1/M6/M9): binnenwanden handgesmeerd (golving + troffelhalen, fijn raster), naar 0 in de hoeken, zodat ze
    # niet als vlakke rechthoeken lezen
    xa, xb = x0 + 0.6, x1 - 0.5
    halen = troffel_halen(14, -W / 2 + 0.5, W / 2 - 0.5, P + 0.4, H - 0.3, dens=0.9)
    zs = stap(P, H, 0.14)
    achter = raster(box(xb, x1, -W / 2, W / 2, P, H), ys=stap(-W / 2, W / 2, 0.14), zs=zs)
    for v in achter.verts:
        if abs(v.co.x - xb) < 0.003:
            f = ss((W / 2 - 0.25 - abs(v.co.y)) / 0.35) * ss((v.co.z - P) / 0.3) * ss((H - v.co.z) / 0.3)
            v.co.x -= 0.5 * opp(v.co.y, v.co.z, 14, halen) * f
    a.add(LEEM, zacht(achter))                                                     # achterwand
    for s in (-1, 1):                                                       # zijwanden (half, buren delen)
        zw = raster(box(xa, xb, s * W / 2 - (0.25 if s > 0 else 0), s * W / 2 + (0 if s > 0 else 0.25), P, H),
                    xs=stap(xa, xb, 0.14), zs=zs)
        yi = s * (W / 2 - 0.25)
        hz = troffel_halen(15 + s, xa + 0.4, xb - 0.4, P + 0.4, H - 0.3, dens=0.9)
        for v in zw.verts:
            if abs(v.co.y - yi) < 0.003:
                f = ss((v.co.x - xa) / 0.35) * ss((xb - v.co.x) / 0.35) * ss((v.co.z - P) / 0.3) * ss((H - v.co.z) / 0.3)
                v.co.y -= s * 0.5 * opp(v.co.x, v.co.z, 15 + s, hz) * f
        a.add(LEEM, zacht(zw))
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
