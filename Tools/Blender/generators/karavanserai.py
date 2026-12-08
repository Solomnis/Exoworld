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
Muren v16 (2026-12-05, geometrie): platte veldstenen vlak in de leem (willekeurig, vakken tussen pijlertjes), zachte
doorlopende voetbovenlijn, rustiger reliëf zonder rijen, krimpscheurtjes en troffelkrassen als groeven, toren zonder
profielknikken, 22 getrapte kongere (Rayen).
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
COLORS = {"MI_K_LeemBinnen": (0.58, 0.48, 0.36), "MI_K_Rollaag": (0.50, 0.27, 0.18), "MI_K_Pleister": (0.62, 0.52, 0.40), "MI_K_Baksteen": (0.55, 0.32, 0.22), "MI_K_Kalksteen": (0.66, 0.6, 0.5), "MI_K_Leem": (0.55, 0.45, 0.33), "MI_K_Hout": (0.30, 0.23, 0.16), STEEN: (0.62, 0.57, 0.48), LEEM: (0.55, 0.45, 0.33), HOUT: (0.30, 0.23, 0.16), BAK: (0.55, 0.32, 0.22),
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
BINNEN = "MI_K_LeemBinnen"  # binnenwanden en -vloer kamers (lichtstudie v10; v09 MI_K_Pleister was te rood)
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
    """Lijst brede troffelhalen (handgesmeerd) op een vlak: (u, z, hoek, lengte, breedte, diepte, kromming).
    v16 (regisseur v15: "troffelbulten in regelmatige rijen", "gewatteerd"): minder (dens x 0,4), breder en ondieper
    (2-5 mm), in willekeurige richting (0-180 graden) i.p.v. bijna allemaal liggend."""
    rnd = random.Random(seed * 977 + 13)
    out = []
    for _ in range(int((u1 - u0) * (z1 - z0) * dens * 0.4)):
        out.append((rnd.uniform(u0, u1), rnd.uniform(z0, z1), rnd.uniform(0.0, math.pi), rnd.uniform(0.6, 1.4),
                    rnd.uniform(0.35, 0.7), rnd.uniform(0.002, 0.005), rnd.uniform(-0.3, 0.3)))
    return out


def troffel(u, z, halen):
    """Som van de troffelhalen v16: zachte holte (gauss) met een lage, brede opgestuwde rand; geen knik in het profiel."""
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
        if abs(q) > 2.2:
            continue
        t = ss((ln / 2 - abs(s)) / (0.35 * ln))
        d += dp * t * (-0.8 * math.exp(-q * q / 0.45) + 0.3 * math.exp(-((abs(q) - 1.1) / 0.45) ** 2))
    return d


def opp(u, z, seed, halen=(), amp=0.055):
    """Muuroppervlak. v16: zelfde lage golving, maar in een gedraaid en vervormd domein (geen rijen langs de raster-
    of ruisassen); de golfjes van ~0,3 m (7 mm, gaven het gewatteerde beeld) zijn vervangen door brede, zachte
    golven van ~1 m (4 mm) + de troffelhalen. Fijne krassen en krimpscheurtjes: groeven() (echte groeven in de mesh)."""
    r = 0.45 + 1.37 * seed
    c, s_ = math.cos(r), math.sin(r)
    ur, zr = u * c - z * s_, u * s_ + z * c
    ur, zr = ur + 0.3 * nz(u / 1.7, z / 1.7, seed + 40), zr + 0.3 * nz(u / 1.7, z / 1.7, seed + 41)
    return (amp * (nz(ur / 2.6, zr / 2.2, seed) + 0.22 * nz(ur / 0.95, zr / 1.15, seed + 3))
            + 0.004 * nz(ur / 0.7, zr / 0.9, seed + 5) + troffel(u, z, halen))


def scheur_netten(rnd, n, u0, u1, z0, z1, vrij=lambda u, z: False):
    """v16 (M6/M7): n kleine krimpscheur-netwerken: een hoofdscheur (willekeurige wandeling, 3-6 cm per stap, 0,3-0,9 m)
    met 1-3 zijtakken (0,08-0,35 m). Geeft polylijnen [(u, z), ...] met breedte en diepte (haarscheur 3-4 mm, 2-4 mm diep)."""
    lijnen = []
    for _ in range(n):
        for _p in range(20):
            u, z = rnd.uniform(u0, u1), rnd.uniform(z0, z1)
            if not vrij(u, z):
                break
        else:
            continue
        ang = rnd.uniform(0, math.pi * 2)
        pts = [(u, z)]
        for _s in range(int(rnd.uniform(0.3, 0.9) / 0.045)):
            ang += rnd.uniform(-0.55, 0.55)
            st = rnd.uniform(0.03, 0.06)
            u, z = u + st * math.cos(ang), z + st * math.sin(ang)
            if not (u0 - 0.2 < u < u1 + 0.2 and z0 - 0.3 < z < z1 + 0.3) or vrij(u, z):
                break
            pts.append((u, z))
        if len(pts) < 3:
            continue
        w, dp = rnd.uniform(0.003, 0.004), rnd.uniform(0.002, 0.004)
        lijnen.append((pts, w, dp))
        for _b in range(rnd.randint(1, 3)):
            i = rnd.randrange(1, len(pts) - 1)
            ba = math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0]) + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.3)
            bp = [pts[i]]
            bu, bz = pts[i]
            for _s in range(int(rnd.uniform(0.08, 0.35) / 0.04)):
                ba += rnd.uniform(-0.5, 0.5)
                bu, bz = bu + 0.04 * math.cos(ba), bz + 0.04 * math.sin(ba)
                if vrij(bu, bz):
                    break
                bp.append((bu, bz))
            if len(bp) >= 2:
                lijnen.append((bp, w * 0.8, dp * 0.7))
    return lijnen


def troffel_krassen(rnd, n, u0, u1, z0, z1, vrij=lambda u, z: False):
    """v16 (M6): n groepjes fijne troffelkrassen: 3-5 licht gebogen, bijna evenwijdige lijnen (0,2-0,5 m, 1-2,5 cm uit
    elkaar), 2 mm breed en 1-1,5 mm diep, in willekeurige richting."""
    lijnen = []
    for _ in range(n):
        u, z = rnd.uniform(u0, u1), rnd.uniform(z0, z1)
        if vrij(u, z):
            continue
        ang, ln, krom = rnd.uniform(0, math.pi), rnd.uniform(0.2, 0.5), rnd.uniform(-0.6, 0.6)
        nu, nzz = -math.sin(ang), math.cos(ang)
        off = 0.0
        for _l in range(rnd.randint(3, 5)):
            off += rnd.uniform(0.01, 0.025)
            pts = []
            ll = ln * rnd.uniform(0.6, 1.0)
            s0 = rnd.uniform(-0.05, 0.05)
            for k in range(6):
                t = s0 + ll * (k / 5 - 0.5)
                b = off + krom * t * t
                pts.append((u + t * math.cos(ang) + b * nu, z + t * math.sin(ang) + b * nzz))
            if not any(vrij(pu, pz) for pu, pz in pts):
                lijnen.append((pts, 0.002, rnd.uniform(0.001, 0.0015)))
    return lijnen


def groeven(bm, xface, lijnen):
    """v16: snijdt fijne groeven (krimpscheurtjes, troffelkrassen) als echte geometrie in een vlak x = xface (Y = u,
    Z = z): per segment drie sneden (midden en +-breedte/2), alleen in de vlakken rond het segment. Geeft {vert: diepte}
    voor de punten op de middenlijn (diepte loopt aan de uiteinden van elke lijn naar 0); de aanroeper duwt die na de
    golving naar binnen. Moet op het nog vlakke, al gerasterde vlak (voor wobble/zacht)."""
    CEL = 0.2
    cellen = {}

    def zet(f):
        ys = [v.co.y for v in f.verts]
        zs = [v.co.z for v in f.verts]
        for i in range(int(math.floor(min(ys) / CEL)), int(math.floor(max(ys) / CEL)) + 1):
            for j in range(int(math.floor(min(zs) / CEL)), int(math.floor(max(zs) / CEL)) + 1):
                cellen.setdefault((i, j), set()).add(f)

    for f in bm.faces:
        if all(abs(v.co.x - xface) < 0.003 for v in f.verts):
            zet(f)
    def vlakken(lo_u, hi_u, lo_z, hi_z):
        fs = set()
        for i in range(int(math.floor(lo_u / CEL)), int(math.floor(hi_u / CEL)) + 1):
            for j in range(int(math.floor(lo_z / CEL)), int(math.floor(hi_z / CEL)) + 1):
                fs |= {f for f in cellen.get((i, j), ()) if f.is_valid}
        return [f for f in fs if min(v.co.y for v in f.verts) <= hi_u and max(v.co.y for v in f.verts) >= lo_u
                and min(v.co.z for v in f.verts) <= hi_z and max(v.co.z for v in f.verts) >= lo_z]

    def snij(fs, co, no):
        if not fs:
            return
        es = {e for f in fs for e in f.edges}
        vs = {v for f in fs for v in f.verts}
        res = bmesh.ops.bisect_plane(bm, geom=list(vs) + list(es) + fs, dist=1e-5, plane_co=co, plane_no=no)
        for g in res["geom"]:
            if isinstance(g, bmesh.types.BMFace):
                zet(g)

    segs = []                                           # (a0, b0, du, dz, sl, s0, tot, w, dp)
    for pts, w, dp in lijnen:
        boog = [0.0]
        for (a0, b0), (a1, b1) in zip(pts, pts[1:]):
            boog.append(boog[-1] + math.hypot(a1 - a0, b1 - b0))
        tot = boog[-1]
        for k, ((a0, b0), (a1, b1)) in enumerate(zip(pts, pts[1:])):
            sl = math.hypot(a1 - a0, b1 - b0)
            if sl < 1e-4:
                continue
            du, dz = (a1 - a0) / sl, (b1 - b0) / sl
            nu, nzz = -dz, du
            box_ = (min(a0, a1) - w, max(a0, a1) + w, min(b0, b1) - w, max(b0, b1) + w)
            for off in (0.0, -w / 2, w / 2):                    # langs: midden en de twee randen
                snij(vlakken(*box_), (xface, a0 + off * nu, b0 + off * nzz), (0.0, nu, nzz))
            for pa, pb in ((a0, b0), (a1, b1)):                 # dwars op de eindpunten: punt op de middenlijn
                snij(vlakken(pa - w, pa + w, pb - w, pb + w), (xface, pa, pb), (0.0, du, dz))
            segs.append((a0, b0, du, dz, sl, boog[k], tot, w, dp, box_))
    diepte = {}
    for a0, b0, du, dz, sl, s0, tot, w, dp, box_ in segs:      # diepte pas na alle sneden (ook latere kruisingen)
        for v in {v for f in vlakken(*box_) for v in f.verts}:
            t = (v.co.y - a0) * du + (v.co.z - b0) * dz
            q = -(v.co.y - a0) * dz + (v.co.z - b0) * du
            if abs(q) < 2.5e-4 and -1e-4 <= t <= sl + 1e-4:
                s = s0 + max(0.0, min(sl, t))
                d = dp * ss(s / 0.06) * ss((tot - s) / 0.06)
                diepte[v] = max(diepte.get(v, 0.0), d)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges[:])     # splinters van sneden vlak langs een punt
    return {v: d for v, d in diepte.items() if v.is_valid}


def pleisterplek(a, x0, side, yc, zc, r0, sx, sz, dik, rnd, disp):
    """Pleisterplek v14 (M1/M6): onregelmatige klodder zonder rechte of harde rand. Dikte loopt van dik (midden) zacht
    naar 0 en zakt aan de rand 4 mm in de muur weg. Buitenste ring in MI_K_Leem (zelfde wereldtextuur als de muur:
    alleen reliëf), kern in MI_K_Pleister (kleurgrens ligt waar de plek al ~5 mm dik is). disp(y, z) = golving muur."""
    RHO = (0.0, 0.3, 0.55, 0.72, 0.84, 0.93, 1.0)
    NA = 72   # v18d: fijner rond (was 40), voor de rafelige kleurgrens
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

    # v18d (regisseur v17 M7: "oranje ronde vlekken als stickers"): kleurgrens kern/rand rafelig: per segment springt de
    # grens tussen ring 2 en 5 (rho 0,55-0,93), met grove golf + fijne sprongen (afgebrokkelde pleisterrand)
    grens, rg = [], random.Random(sd)   # eigen rng: de rest van de muur (plekken, keien) blijft gelijk
    for k in range(NA):
        t = 2 * math.pi * k / NA
        g = 3.4 + 0.9 * nz(math.cos(t) * 2.2, math.sin(t) * 2.2, sd + 7) + 0.9 * (rg.random() - 0.5) * 2
        grens.append(max(2, min(5, int(round(g)))))
    for i in range(len(RHO) - 1):
        for k in range(NA):
            j = (k + 1) % NA
            if i == 0:
                face(kern, (pts[0, 0], pts[1, k], pts[1, j]))
            else:
                face(rand if i >= grens[k] else kern, (pts[i, k], pts[i + 1, k], pts[i + 1, j], pts[i, j]))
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


def veldsteen(bm, M, rnd, ln, ht):
    """v16 (regisseur v15: "keien als witte eieren"; #10 Kharanaq): platte veldsteen ln x ht (10-20 cm), bijna gelijk
    met de leem: het midden steekt -2..+10 mm uit, de rand ligt 4-6 mm ONDER het leemvlak (leem loopt over de rand).
    Onregelmatige omtrek (11 punten, soms een rechte breukkant), licht bol, 3 cm diep in de muur. ~45 driehoeken.
    Lokaal: X = naar buiten (gevel op x = 0), Y langs, Z omhoog."""
    n = 11
    sd = rnd.uniform(0, 99)
    rot = rnd.uniform(-0.45, 0.45)
    prot = rnd.uniform(-0.001, 0.005)   # muren v18 (regisseur v17: keien liggen bovenop de leem; was 3-10 mm)
    zak = rnd.uniform(0.004, 0.009)     # v18: leem loopt verder over de rand (was 2-5 mm)
    if rnd.random() < 0.3:              # v18f: een deel bijna onder de leem (alleen een bultje en een rand)
        prot, zak = rnd.uniform(-0.006, -0.002), rnd.uniform(0.010, 0.016)
    breuk = rnd.uniform(0, 2 * math.pi) if rnd.random() < 0.5 else None
    cr, sr = math.cos(rot), math.sin(rot)

    def p(t, rho, x):
        r = 1.0 + 0.14 * nz(math.cos(t) * 1.4, math.sin(t) * 1.4, sd) + 0.06 * math.sin(3 * t + sd)
        if breuk is not None:
            r = min(r, 0.82 / max(0.2, math.cos(t - breuk)))      # rechte breukkant
        y, z = 0.5 * ln * rho * r * math.cos(t), 0.5 * ht * rho * r * math.sin(t)
        return bm.verts.new(M @ Vector((x, y * cr - z * sr, y * sr + z * cr)))

    ts = [2 * math.pi * (k + rnd.uniform(-0.2, 0.2)) / n for k in range(n)]
    c = bm.verts.new(M @ Vector((prot, 0, 0)))
    mid = [p(t, 0.75, prot * 0.85) for t in ts]
    rand = [p(t, 1.0, -zak) for t in ts]
    acht = [p(t, 0.8, -0.03) for t in ts]
    fs = []
    for k in range(n):
        j = (k + 1) % n
        fs.append(bm.faces.new((c, mid[k], mid[j])))
        fs.append(bm.faces.new((mid[k], rand[k], rand[j], mid[j])))
        fs.append(bm.faces.new((rand[k], acht[k], acht[j], rand[j])))
    fs.append(bm.faces.new(list(reversed(acht))))
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    for f in fs:
        f.smooth = True


def keien(bm_k, u0, u1, ztop, frame, rnd, vrij=lambda u: False, z0=0.05):
    """v16: platte veldstenen (10-20 cm) vlak in de leem van de voet (#10), willekeurig geplaatst (geen rijen): darts
    met een ellips-afstand (2-6 cm leem ertussen) en een grove dichtheidsruis (plekken met meer en minder steen).
    ztop(u) = bovenkant voet; frame(u, z) -> Matrix van de gevel op die plek; vrij(u) = pijlertje."""
    sd = rnd.uniform(0, 99)
    geplaatst, cel = {}, 0.25
    n = int((u1 - u0) * 1600)                           # v19: meer darts (regisseur v18 M4: voet bijna zonder steen)
    for k in range(n):                                  # eerst de grote stenen, dan kleinere in de gaten
        u, z = rnd.uniform(u0 + 0.05, u1 - 0.05), rnd.uniform(z0, 1.25)
        # muren v18f (regisseur v17 M10: "netjes verdeeld als stippen"): meer spreiding in maat, en een sterke
        # dichtheidsruis op twee schalen: lege leemvlakken naast dicht gepakte groepjes (was 60-100 % kans overal,
        # waarna de darts alles gelijkmatig vulden)
        # muren v19 (regisseur v18 M4/#10: "grauwe strook, geen breuksteen in leem"): ~de helft steen, grotere stenen
        ln = rnd.uniform(0.20, 0.32) if k < n * 0.3 else rnd.uniform(0.09, 0.20)
        ht = ln * rnd.uniform(0.4, 0.8)
        if z + ht / 2 > ztop(u) - 0.30 or z - ht / 2 < z0 - 0.03:   # v18f: onder de schuine waterlijst (was 0,09)
            continue
        if vrij(u) or vrij(u - ln / 2) or vrij(u + ln / 2):
            continue
        dicht = 0.5 + 0.35 * nz(u / 0.75, z / 0.45, sd) + 0.2 * nz(u / 0.25, z / 0.2, sd + 3)
        if rnd.random() > ss((dicht - 0.12) / 0.35):   # v19: groepjes blijven, maar weinig lege vlakken (was 0,38)
            continue
        gap = rnd.uniform(0.008, 0.035)
        ci, cj = int(u // cel), int(z // cel)
        botst = False
        for i in (ci - 1, ci, ci + 1):
            for j in (cj - 1, cj, cj + 1):
                for pu, pz, pl, ph in geplaatst.get((i, j), ()):
                    du_ = (u - pu) / ((ln + pl) / 2 + gap)
                    dz_ = (z - pz) / ((ht + ph) / 2 + gap)
                    if du_ * du_ + dz_ * dz_ < 1.0:
                        botst = True
                        break
        if botst:
            continue
        geplaatst.setdefault((ci, cj), []).append((u, z, ln, ht))
        veldsteen(bm_k, frame(u, z), rnd, ln, ht)


def pijler(a, xface, out, yc, ztop, rnd, dfn=lambda z: 0.0):
    """Baksteenpijlertje in de voet (#10): kop/strek om en om, 1,2 cm voor de gevel, tot net onder de waterlijst."""
    z, k = 0.0, 0
    while z + 0.05 < ztop - 0.08:
        hl = (0.125 if k % 2 == 0 else 0.11) + rnd.uniform(-0.004, 0.004)
        xf = xface - out * dfn(z) * 0.4
        a.add(BRICK, box(xf + out * (0.012 + rnd.uniform(-0.003, 0.003)), xf - out * 0.12, yc - hl, yc + hl, z, z + 0.05))
        z, k = z + 0.05 + J, k + 1


def voet_top(y, seed, y0, y1, base=VOET_H):
    """Bovenlijn van de voet. v16 (regisseur v15: "stapt hard per vak"): één doorlopende, zachte lijn, alleen licht
    onregelmatig (±4 cm over ~3 m, ±1 cm over ~0,8 m); aan de uiteinden VOET_H (naadloos naar het volgende deel)."""
    f = ss(min(y - y0, y1 - y) / 1.5)
    return base + f * (0.04 * nz(y / 3.2, 0.5, seed) + 0.012 * nz(y / 0.8, 1.5, seed))


def voet_blok(x0, x1, y0, y1, seed, zt_fn=None, ys_step=0.12):
    """Voetblok v14: van -0,12 tot een onregelmatige bovenkant, afgeronde waterlijst (2 segmenten) aan beide kanten.
    v16 (M7): fijner raster (12 cm) en de waterlijst onregelmatig uitgesleten (0-1,5 cm, cm-schaal, niet aan de
    uiteinden)."""
    zt_fn = zt_fn or (lambda y: voet_top(y, seed, y0, y1))
    vb = box(x0, x1, y0, y1, -0.12, 1.0)
    # muren v18f (regisseur v17 M1/M10, cam 3: "rechte lichte lijn op de muurplint"): geen afgeronde vlakke bovenkant meer
    # (ving het hemellicht) maar een schuine, afgesleten waterlijst zoals de toren (v18c): de laatste ~0,32 m loopt
    # 6 cm terug, tot net achter het muurvlak (voet steekt 5 cm uit)
    raster(vb, ys=stap(y0, y1, ys_step), zs=(0.04, 0.14, 0.26, 0.4, 0.55, 0.66, 0.74, 0.82, 0.9, 0.96))
    for v in vb.verts:
        if v.co.z > 0.9 and min(v.co.x - x0, x1 - v.co.x) < 0.08:
            out = -1 if v.co.x - x0 < x1 - v.co.x else 1
            e = 0.015 * max(0.0, nz(v.co.y / 0.35, out * 5.0, seed + 9)) * ss(min(v.co.y - y0, y1 - v.co.y) / 0.4)
            v.co.x -= out * e * ss((v.co.z - 0.9) / 0.1)
        v.co.z = -0.12 + (v.co.z + 0.12) * (zt_fn(v.co.y) + 0.12) / 1.12
        zt = zt_fn(v.co.y)
        d = min(v.co.x - x0, x1 - v.co.x)
        if d < 0.03:                                              # buitenvlak: schuine waterlijst
            out = -1 if v.co.x - x0 < x1 - v.co.x else 1
            v.co.x -= out * 0.06 * ss((v.co.z - (zt - 0.32)) / 0.32) ** 1.3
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


def kongere(a, ang, r_in, r_out, z0, rnd, w=0.40, h=0.60, trap=0.035):
    """Lemen kantelen (kongere, M11). v16 (regisseur v15: "ver uit elkaar"; foto Rayen #11 lokaal): breder (40 cm) en
    dicht op elkaar, getrapt profiel: voet op volle breedte tot ~0,22 m, dan een trede van 3,5 cm naar binnen en een
    ronde kop; licht ongelijk en scheef, zachte randen. Radiaal van r_in tot r_out op hoek ang."""
    hw0 = w / 2
    hw1 = hw0 - trap
    hs = h * rnd.uniform(0.94, 1.06)
    h1 = hs * rnd.uniform(0.34, 0.40)
    zs_ = hs - hw1 * 1.05
    poly = [(-hw0, 0.0), (hw0, 0.0), (hw0, h1), (hw1, h1 + 0.012), (hw1, zs_)]
    for i in range(1, 10):
        th = math.pi * i / 10
        poly.append((hw1 * math.cos(th), zs_ + hw1 * 1.05 * math.sin(th) ** 0.8))
    poly += [(-hw1, zs_), (-hw1, h1 + 0.012), (-hw0, h1)]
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


NAAD_W = 1.6   # muren v17: uitloop naar de naad (was 0,8)
# muren v19h (M11/M12, vraag V20 zonder antwoord -> A): muur 1,3 m hoger (~8 m met kantelen); de extra hoogte zit in de
# vlakke band tussen de nis en de dakrand, voet, nis en kroon blijven gelijk. Muurpad nu op 5,7 + DZ = 7,0 m.
DZ = 1.3


def muur(variant=""):
    a = pr.Asset(f"SM_Serai_Muur10{variant}")
    L, T = 10.0, 1.2
    rnd = random.Random({"": 11, "_B": 23, "_C": 37}[variant])
    seed = {"": 1, "_B": 2, "_C": 3}[variant]
    NW, NS, NZ0, NZ1 = 1.1 + 0.28, 1.95, 5.5, 0.6             # nis + rollaag (halve breedte, onder, boven) + vervaging

    # v14: troffelhalen per kant (M6/M9), fijner raster (14 cm) zodat het reliëf op cm-schaal in de mesh zit
    h_out = troffel_halen(seed, -L / 2 + 0.6, L / 2 - 0.6, 1.3, 5.9 + DZ)
    h_in = troffel_halen(seed + 20, -L / 2 + 0.6, L / 2 - 0.6, 1.3, 5.6 + DZ)

    def fade(y, z):
        return ss((L / 2 - abs(y)) / NAAD_W)   # v17: alleen langs y (de hoogte-uitloop zit in d_out/d_in)

    # muren v17 (cam 5, open punt v16): het reliefgemiddelde ligt naar buiten; met fade naar 0 op de naad lag daar een
    # verticale groef tussen twee muurdelen. Nu loopt het relief op de naad uit naar het gemiddelde van dat vlak.
    def gem(sd, halen):
        vs = [opp(y, z, sd, halen) for y in stap(-L / 2 + 0.6, L / 2 - 0.6, 0.35) for z in stap(1.4, 5.4 + DZ, 0.35)]
        return sum(vs) / len(vs)
    m_out, m_in = gem(seed, h_out), gem(seed + 20, h_in)

    def d_out(y, z):                                           # buitenkant (-X): naar buiten
        d = math.hypot(max(abs(y) - NW, 0.0), max(NS - z, z - NZ0, 0.0))
        return (m_out + (opp(y, z, seed, h_out) - m_out) * fade(y, z)) * ss(d / NZ1) * (0.3 + 0.7 * ss((z - 1.0) / 0.6))

    def d_in(y, z):                                            # binnenkant (+X): naar buiten
        return (m_in + (opp(y, z, seed + 20, h_in) - m_in) * fade(y, z)) * (0.3 + 0.7 * ss((z - 1.0) / 0.6))

    def wobble(bm, inner_x=None, groef=None):
        groef = groef or {}
        for v in bm.verts:
            if abs(v.co.x + T / 2) < 0.003:
                v.co.x -= d_out(v.co.y, v.co.z) - groef.get(v, 0.0)
            elif abs(v.co.x - T / 2) < 0.003:
                v.co.x += d_in(v.co.y, v.co.z) - groef.get(v, 0.0)
            elif inner_x is not None and abs(v.co.x - inner_x) < 0.003 and v.co.z > 5.71 + DZ:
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
        # v16 (#10): baksteenpijlertjes elke 2,2-3,2 m (vakken), niet op de naad naar het volgende deel
        pyl, py = [], -L / 2 + rnd.uniform(1.0, 1.9)
        while py < L / 2 - 0.9:
            pyl.append(py)
            py += rnd.uniform(2.2, 3.2)
        for py in pyl:
            pijler(a, out * xv, out, py, zt(py), rnd, lambda z, py=py, out=out: uitspoel_d(py, z, out, 50 + seed))
        rot = Matrix.Rotation(math.pi, 4, "Z") if out < 0 else Matrix.Identity(4)

        def frame(u, z, out=out, rot=rot):
            return Matrix.Translation((out * (xv - uitspoel_d(u, z, out, 50 + seed)), u, z)) @ rot
        keien(stenen, -L / 2 + 0.02, L / 2, zt, frame, rnd, vrij=lambda u, pyl=pyl: any(abs(u - p) < 0.165 for p in pyl))
    a.add(STEEN, stenen)
    # blinde boognis (v09) met rollaag; v07: aanzet lager (3,3 m); v14: romp begint achter de voet (0,4 m)
    body = cut(box(-T / 2, T / 2, -L / 2, L / 2, 0.4, 5.6 + DZ), arch_cutter(2.2, 2.0, 3.3, -T / 2 - 0.1, -T / 2 + 0.2))
    raster(body, ys=ys, zs=[z for z in stap(0.4, 5.6 + DZ, 0.14) if z > 0.8])
    # v16 (M6/M7): krimpscheurtjes (bij de voet, bij de uiteinden en op het vlak) en troffelkrassen als echte groeven
    rg = random.Random(seed * 31 + 7)
    nis = lambda u, z: abs(u) < NW + 0.12 and NS - 0.12 < z < NZ0 + 0.15
    groef = {}
    for xf in (-T / 2, T / 2):
        vr = nis if xf < 0 else (lambda u, z: False)
        lijnen = (scheur_netten(rg, rg.randint(1, 2), -4.6, 4.6, 1.2, 1.7, vr)
                  + scheur_netten(rg, 1, -4.7, -3.9, 1.3, 4.5 + DZ, vr) + scheur_netten(rg, 1, 3.9, 4.7, 1.3, 4.5 + DZ, vr)
                  + scheur_netten(rg, rg.randint(1, 2), -4.0, 4.0, 1.8, 5.2 + DZ, vr)
                  + troffel_krassen(rg, 7, -4.5, 4.5, 1.4, 5.2 + DZ, vr))
        groef.update(groeven(body, xf, lijnen))
    a.add(LEEM, zacht(wobble(body, groef=groef)))
    boog_baksteen(a, 2.2, 2.0, 3.3, -T / 2, -1, rnd, depth=0.2, sill_row=True)
    a.add(LEEM, zacht(wobble(raster(box(-T / 2, -T / 2 + 0.45, -L / 2, L / 2, 5.6 + DZ, 6.2 + DZ), ys=ys, zs=(5.75 + DZ, 5.9 + DZ, 6.05 + DZ)), -T / 2 + 0.45)))
    a.add(LEEM, wobble(raster(box(-T / 2 + 0.45, T / 2, -L / 2, L / 2, 5.6 + DZ, 5.7 + DZ), ys=stap(-L / 2, L / 2, 0.5))))   # dakvlak
    kroon(a, -T / 2, -1, -L / 2, L / 2, 6.2 + DZ + 0.12, rnd, wob=lambda y, z: d_out(y, 6.0 + DZ), binnen=-T / 2 + 0.45)
    lip = box(T / 2 - 0.14, T / 2 + 0.03, -L / 2, L / 2, 5.7 + DZ, 5.8 + DZ)       # afdekrand aan de hofkant van het muurpad
    bmesh.ops.bevel(lip, geom=[e for e in lip.edges if all(abs(v.co.z - 5.8 - DZ) < 1e-4 for v in e.verts)
                               and abs(e.verts[0].co.y - e.verts[1].co.y) > 1e-3], offset=0.035, segments=2, affect="EDGES")
    raster(lip, ys=ys)
    for v in lip.verts:
        v.co.x += d_in(v.co.y, 5.6 + DZ)
    a.add(VOEG, zacht(lip))
    # pleisterplekken v14: onregelmatige klodders met een uitlopende rand (geen papieren plaat met harde rand meer)
    for side in (-1, 1):
        for _ in range(rnd.randint(2, 4)):
            yc, zc = rnd.uniform(-4.0, 4.0), rnd.uniform(2.0, 5.0 + DZ)
            r0 = rnd.uniform(0.35, 0.9)
            sx, sz = rnd.uniform(0.9, 1.6), rnd.uniform(0.6, 1.0)        # breder dan hoog
            if side < 0 and abs(yc) < NW + 0.1 + r0 * sx * 1.4 and zc + r0 * sz * 1.4 > NS:
                continue                                                  # niet over de nis en de rollaag
            if abs(yc) + r0 * sx * 1.4 > L / 2 - 0.3:
                continue                                                  # niet over de naad naar het volgende deel
            if zc - r0 * sz * 1.4 < 1.35 or zc + r0 * sz * 1.4 > (6.0 if side < 0 else 5.5) + DZ:
                continue                                                  # niet over voet, afdeklaag of muurpad
            pleisterplek(a, side * (T / 2), side, yc, zc, r0, sx, sz, rnd.uniform(0.012, 0.025), rnd,
                         d_out if side < 0 else d_in)
    a.ucx(box(-T / 2 - 0.05, T / 2 + 0.05, -L / 2, L / 2, 0.0, 6.2 + DZ))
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
    W, D, H = 8.0, 2.6, 9.0 + DZ                              # v19h: +DZ met de muur
    rnd = random.Random(5)

    def bevel_hoeken(bm, x, off=0.09, zmin=-1.0):              # v14: hoeken 9 cm rond (v07: 5 cm, alleen hofkant)
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if all(abs(v.co.x - x) < 1e-4 and abs(abs(v.co.y) - W / 2) < 1e-4
                                                              and v.co.z >= zmin - 1e-4 for v in e.verts)
                                  and abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-3], offset=off, segments=3,
                        affect="EDGES")
        return bm

    # v14: romp begint achter de voet (0,4 m); hoeken rond en uitgesleten (hofkant hele hoogte, voorkant boven de muur)
    body = box(-D / 2, D / 2, -W / 2, W / 2, 0.4, H)
    bmesh.ops.bisect_plane(body, geom=body.verts[:] + body.edges[:] + body.faces[:], plane_co=(0, 0, 6.3 + DZ), plane_no=(0, 0, 1))
    body = bevel_hoeken(bevel_hoeken(body, D / 2), -D / 2, 0.08, 6.3 + DZ)
    body = raster(cut(body, arch_cutter(3.6, -0.1, 3.8, -D, D)), ys=stap(-W / 2, W / 2, 0.14),
                  zs=[z for z in stap(0.4, H, 0.14) if z > 0.8])
    halen = troffel_halen(9, -W / 2 + 0.4, W / 2 - 0.4, 1.2, H - 0.3)
    rg = random.Random(905)                                   # v16: krimpscheurtjes + troffelkrassen op de hofkant
    deur = lambda u, z: (abs(u) < 2.15 and z < 6.6) or abs(u) > W / 2 - 0.2
    groef = groeven(body, D / 2, scheur_netten(rg, 2, -3.8, 3.8, 1.2, 1.8, deur) + scheur_netten(rg, 2, -3.8, 3.8, 2.0, 8.5 + DZ, deur)
                    + troffel_krassen(rg, 5, -3.6, 3.6, 1.4, 8.4 + DZ, deur))
    for v in body.verts:                                      # hofkant golvend + troffelhalen, weg rond de doorgang
        if abs(v.co.x - D / 2) < 0.003:
            d = math.hypot(max(abs(v.co.y) - 2.3, 0.0), max(v.co.z - 7.3, 0.0))
            v.co.x += opp(v.co.y, v.co.z, 9, halen) * ss(d / 0.6) * ss((W / 2 - abs(v.co.y)) / 0.5)                 * (0.3 + 0.7 * ss((v.co.z - 1.0) / 0.6)) - groef.get(v, 0.0)
    for s_ in (-1, 1):
        ronde_hoek(body, D / 2, s_ * W / 2, -1, -s_, seed=9 + s_)
        ronde_hoek(body, -D / 2, s_ * W / 2, 1, -s_, seed=19 + s_, zmin=6.3 + DZ)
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
    H, SEG = 8.0 + DZ, 48                                        # v19h: +DZ met de muur
    rnd = random.Random(8)
    RV = 2.44                                                  # straal gevel voet

    def ztop(ang):                                             # v14: onregelmatige bovenlijn voet (rondom naadloos)
        c, s_ = math.cos(ang), math.sin(ang)
        return VOET_H + 0.04 * nz(c * 0.8, s_ * 0.8, 72) + 0.012 * nz(c * 3.0, s_ * 3.0, 73)   # v16: zacht, doorlopend

    def uit_t(ang, z):                                         # uitspoeling, per hoek anders diep
        if z >= 0.45:
            return 0.0
        return 0.012 + 0.03 * max(0.0, nz(math.cos(ang) * 2.2, math.sin(ang) * 2.2, 70)) * (1 - ss(z / 0.4))

    # voet v14 (M4/M7, #10): keien in leem, afgeronde waterlijst, onregelmatige bovenlijn, baksteenpijlertjes
    # muren v18 (regisseur v17 M1/M10: "harde richel bovenop de torenplint"): bovenkant als afgesleten, schuine
    # waterlijst (14 cm terug over ~30 cm hoogte) i.p.v. een plat randje dat het hemellicht vangt (grijze band)
    voet = pr.lathe([(2.40, -0.12), (2.40, 0.04), (2.43, 0.16), (RV, 0.4), (RV, 0.72), (2.435, 0.80), (2.42, 0.87),
                     (2.395, 0.93), (2.36, 0.98), (2.325, 1.02), (2.29, 1.05)], seg=96, cap_top=False)
    for v in voet.verts:
        r = math.hypot(v.co.x, v.co.y)
        if r < 1.0:
            continue
        ang = math.atan2(v.co.y, v.co.x)
        v.co.z = -0.12 + (v.co.z + 0.12) * (ztop(ang) + 0.12) / 1.12
        d = uit_t(ang, v.co.z)
        v.co.x, v.co.y = v.co.x * (r - d) / r, v.co.y * (r - d) / r
    a.add(LEEM, zacht(voet))
    pyl = [rnd.uniform(0, 2 * math.pi) + (k + rnd.uniform(-0.15, 0.15)) * 2 * math.pi / 5 for k in range(5)]   # v16: 5 vakken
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
          vrij=lambda u: any(angd(u / RV, pa) * RV < 0.165 for pa in pyl))
    a.add(STEEN, stenen)
    # romp v14: begint achter de voet (0,4 m), fijner (96 x 0,15 m), golving + handgesmeerd + troffelhalen (M6/M9)
    # v16 (regisseur v15: "toren donker rechthoekig vlak en banden"): het profiel had knikken op 2 en 5 m (lichtsprong
    # over de hele omtrek); nu één doorlopende zachte taps (2,30 -> 2,02 m); onderkant dicht (gesloten romp voor de
    # distance field van Lumen); troffelhalen rondom naadloos (geen strook zonder halen op de naad)
    rr = lambda z: 2.3 - 0.28 * max(0.0, (z - 0.9) / (H - 0.9)) ** 1.6
    prof = [(2.3, 0.4)]
    z = 0.9
    while z < H - 1e-6:
        prof.append((rr(z), z))
        z += 0.15
    prof.append((rr(H), H))
    romp = pr.lathe(prof, seg=96, cap_top=True, cap_bottom=True)
    OM = 2 * math.pi * 2.2
    halen = troffel_halen(71, -OM / 2, OM / 2, 1.3, 6.2 + DZ)
    for v in romp.verts:
        r = math.hypot(v.co.x, v.co.y)
        if r < 1.0:
            continue
        ang, z = math.atan2(v.co.y, v.co.x), v.co.z
        f = (0.3 + 0.7 * ss((z - 1.0) / 0.6)) * ss(abs(z - 6.8 - DZ) / 0.5 - 0.4) * ss((H - z) / 0.6)
        p = Vector((math.cos(ang) * 2.2, math.sin(ang) * 2.2, z))
        d = 0.055 * (mnoise.noise(p / 2.4 + Vector((0, 0, 71.3))) + 0.22 * mnoise.noise(p / 1.0 + Vector((0, 0, 74.1))))
        d += 0.004 * mnoise.noise(p / 0.8 + Vector((0, 0, 76.7))) + sum(troffel(ang * 2.2 + k * OM, z, halen) for k in (-1, 0, 1))
        v.co.x, v.co.y = v.co.x * (r + d * f) / r, v.co.y * (r + d * f) / r
    a.add(LEEM, zacht(romp))
    a.add("MI_K_Baksteen", pr.lathe([(rr(6.6 + DZ) - 0.005, 6.6 + DZ), (rr(6.65 + DZ) + 0.025, 6.65 + DZ),
                                     (rr(6.95 + DZ) + 0.025, 6.95 + DZ), (rr(7.0 + DZ) - 0.01, 7.0 + DZ)], seg=SEG, cap_bottom=False))   # v16: volgt de taps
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
    # muren v18e (regisseur v17 M11: "kleine hoekige blokjes met brede tussenruimte"; foto Rayen #11 lokaal): hoge
    # borstwering (~1 m) die licht naar buiten loopt boven de tandlijst, met 8 smalle schietgaten; geen uitstekende
    # afdekplaat meer (las als richel); 16 brede kongere (62 x 85 cm) met rechte flanken en volle ronde kop, tussenruimte
    # ~1/3 van de breedte. Was: borstwering 45 cm + plaat, 22 getrapte kongere van 40 x 60 cm.
    PB = 0.95                                                    # hoogte borstwering boven H
    prof = [(2.02 + 0.06 * ss((z + 0.1) / (PB + 0.1)), H + z) for z in (-0.1, 0.1, 0.3, 0.5, 0.7, PB)]
    borst = pr.lathe(prof + [(1.96, H + PB + 0.03), (1.70, H + PB + 0.03), (1.70, H - 0.1), prof[0]], seg=SEG * 2,
                     cap_bottom=False)
    bmesh.ops.remove_doubles(borst, verts=borst.verts, dist=1e-4)   # dicht (boolean met de schietgaten)
    for v in borst.verts:                                        # handwerk: kleine golving, rondom naadloos
        ang = math.atan2(v.co.y, v.co.x)
        rv = math.hypot(v.co.x, v.co.y)
        if rv > 1.9:
            f = 1.0 + 0.006 * nz(math.cos(ang) * 3.0 + v.co.z, math.sin(ang) * 3.0, 81) / rv
            v.co.x *= f
            v.co.y *= f
    gat = bmesh.new()
    for k in range(8):                                           # schietgaten, tussen twee kongere
        g = box(1.5, 2.4, -0.045, 0.045, H + 0.34, H + 0.66)
        bmesh.ops.rotate(g, verts=g.verts, cent=(0, 0, 0),
                         matrix=Matrix.Rotation(2 * math.pi * (2 * k + 1) / 16 + math.pi / 16, 3, "Z"))
        me_g = bpy.data.meshes.new("gat_tmp")
        g.to_mesh(me_g)
        gat.from_mesh(me_g)
        bpy.data.meshes.remove(me_g)
        g.free()
    a.add(LEEM, zacht(cut(borst, gat)))
    for k in range(16):
        kongere(a, 2 * math.pi * (k + 0.5) / 16 + rnd.uniform(-0.01, 0.01), 1.72, 2.07, H + PB, rnd,
                w=0.62, h=0.85, trap=0.0)
    # muren v18f (regisseur v17 M1/M7: "hoek cam 3 mesrecht"): holle leemvulling (cove) waar de ronde toren de twee muren
    # raakt, buiten en binnen. Kanoniek voor de hoek Unreal (+x, +y) (Blender (+x, -y), FBX spiegelt Y);
    # setup_karavaan_map.serai_torens draait elke toren naar zijn hoek (yaw 0/90/180/270). Muurvlakken t.o.v. het hart:
    # buiten 0,9 m, binnen -0,3 m (TOREN_IN 0,9, muur 1,2 m dik). Muur langs Y loopt naar +Y (Blender), langs X naar -X.
    def r_t(z):                                                  # straal torengevel op hoogte z (voet, dan romp)
        rz = 2.3 - 0.28 * max(0.0, (z - 0.9) / (H - 0.9)) ** 1.6       # = rr(z) van de romp (rr wordt verderop een getal)
        return 2.42 + (rz - 2.42) * ss((z - 0.8) / 0.3)

    def cove(c, as_y, ext, zmax, seed):
        """c = vlak (x = c, of y = c als as_y), ext = +1/-1 kant van de buitenruimte t.o.v. het vlak."""
        R, NB = 0.17, 8
        zs = [-0.1 + 0.1 * k for k in range(int((zmax + 0.1) / 0.1) + 1)]
        bm, rows = bmesh.new(), []
        for z in zs:
            r = r_t(z) - 0.035
            t = math.sqrt(max(r * r - c * c, 0.0))
            if not as_y:                                          # vlak x = c, muur naar +y
                J, Aw = Vector((c, t)), Vector((c - 0.012 * ext, t + R))
                th = math.atan2(t, c) - ext * R / r
            else:                                                 # vlak y = c, muur naar -x
                J, Aw = Vector((-t, c)), Vector((-t - R, c - 0.012 * ext))
                th = math.atan2(c, -t) - ext * R / r
            Bt = Vector((r * math.cos(th), r * math.sin(th)))
            w = 1.0 + 0.25 * nz(z / 0.6, seed, seed + 1)          # handwerk: breedte wisselt met de hoogte
            row = []
            for i in range(NB + 1):
                u = i / NB
                P = (1 - u) ** 2 * Aw + 2 * u * (1 - u) * J + u * u * Bt
                P = J + (P - J) * w
                row.append(bm.verts.new((P.x, P.y, z)))
            Jv = J + (J - (Aw + Bt) / 2).normalized() * 0.03       # rug in de muur/toren
            row.append(bm.verts.new((Jv.x, Jv.y, z)))
            rows.append(row)
        for a_, b_ in zip(rows, rows[1:]):
            n = len(a_)
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((a_[i], a_[j], b_[j], b_[i]))
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return bm

    for c, as_y, ext, zmax, sd in ((0.9, False, 1, 6.1 + DZ, 91), (-0.3, False, -1, 5.5 + DZ, 92),
                                   (-0.9, True, -1, 6.1 + DZ, 93), (0.3, True, 1, 5.5 + DZ, 94)):
        a.add(LEEM, zacht(cove(c, as_y, ext, zmax, sd)))
    a.ucx(box(-2.3, 2.3, -2.3, 2.3, 0.0, H + PB + 0.9))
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
    a.add(BINNEN, zacht(plat))   # lichtstudie v10: lichte leemvloer kaatst meer licht naar de achterwand (was STEEN)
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
            f = ss((W / 2 - 0.25 - abs(v.co.y)) / 0.2) * ss((v.co.z - P) / 0.3) * ss((H - v.co.z) / 0.3)
            v.co.x -= 0.5 * opp(v.co.y, v.co.z, 14, halen) * f
    # lichtstudie v09 (oordeel v08 L5: "kijk ook naar het materiaal van de achterwanden"): binnen warme leempleister
    # (kahgel, MI_K_Pleister) i.p.v. dezelfde leem als de gevel; de kamers lazen grijsbeige naast de oranje gevel
    a.add(BINNEN, zacht(achter))                                                   # achterwand
    for s in (-1, 1):                                                       # zijwanden (half, buren delen)
        zw = raster(box(xa, xb, s * W / 2 - (0.25 if s > 0 else 0), s * W / 2 + (0 if s > 0 else 0.25), P, H),
                    xs=stap(xa, xb, 0.14), zs=zs)
        yi = s * (W / 2 - 0.25)
        hz = troffel_halen(15 + s, xa + 0.4, xb - 0.4, P + 0.4, H - 0.3, dens=0.9)
        for v in zw.verts:
            if abs(v.co.y - yi) < 0.003:
                f = ss((v.co.x - xa) / 0.35) * ss((xb - v.co.x) / 0.35) * ss((v.co.z - P) / 0.3) * ss((H - v.co.z) / 0.3)
                v.co.y -= s * 0.5 * opp(v.co.x, v.co.z, 15 + s, hz) * f
        a.add(BINNEN, zacht(zw))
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
    x RUN (5,7 + DZ m, bovenkant muurpad), 1,2 m breed (Y -0,6..0,6); bordes x RUN..RUN+1. Massief eronder.
    v19h: muurpad 7,0 m -> 28 treden van 25 cm, 10 m lang (35 graden); eindigt 0,3 m voor de poort (setup_karavaan_map)."""
    import bmesh
    a = pr.Asset("SM_Serai_Trap")
    RUN = 10.0
    n, h, run = 28, 5.7 + DZ, RUN / 28
    for i in range(n):
        a.add(STEEN, box(i * run, (i + 1) * run, -0.6, 0.6, 0.0, (i + 1) * h / n))
    a.add(STEEN, box(RUN, RUN + 1.0, -0.6, 0.6, 0.0, h))
    bm = bmesh.new()
    v = [bm.verts.new(c) for c in ((0, -0.6, 0), (0, 0.6, 0), (RUN, 0.6, 0), (RUN, -0.6, 0), (RUN, -0.6, h), (RUN, 0.6, h))]
    for f in ((0, 3, 2, 1), (0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5)):
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    a.ucx(bm)                                                                     # één helling: lopen, niet klimmen
    a.ucx(box(RUN, RUN + 1.0, -0.6, 0.6, 0.0, h))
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
