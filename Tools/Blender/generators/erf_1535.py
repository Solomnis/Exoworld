"""Erven en open ruimtes van Hattem 1535: de stadswerf bij de Waterpoort en de hof (moestuin, boomgaard, varkenshof) bij
de Verkentoren, plus de props voor de erfregel (roadmap fase 2, 2026-11-20; ontwerp docs/research/OPEN_RUIMTES_1535.md
§1, §2 en §4).

Assets (Art/Blender/Era1500/Props/Erf_1535.blend -> Export-BlenderAssets.ps1 -> import_assets.py --filter SM_Erf_).
Draaipunt: midden van de voetafdruk op maaiveld, Z omhoog, lange as langs X. Wat in de grond staat (palen, staken,
poeren) gaat 0,2-0,5 m onder 0. "Achterkant -Y" = vlak, kan tegen een muur of gevel.
Werf:
  SM_Erf_Loods        open timmerloods 10 x 5 m (palen x = +-4,8, y = +-2,4): eiken stijlen op zandstenen poeren, platen,
                      ankerbalken met korbelen, lessenaarsdak van planken met latten (laag 2,2 m voor/+Y, hoog 3,4 m
                      achter/-Y; riet kan niet op ~14 graden, riet wil >= 45 graden). OPEN aan +Y; achterwand (-Y) en beide
                      kopse kanten (+-X) dicht met staande planken. Werkbank tegen de achterwand, planken tegen de +X-wand.
  SM_Erf_Balkstapel   vierkant behakte eiken balken (4-5 m langs X) in 3 lagen (5/4/3) op drie klossen, stapellatten ertussen;
                      ~4,6 x 1,5 x 0,9 m
  SM_Erf_Steenstapel  losse kloostermoppen (29 x 14 x 8 cm), 12 lagen om en om gekruist, 1,2 (X) x 0,9 (Y) x 1,0 m; bovenste
                      laag deels weggenomen, drie losse moppen ernaast. Elke steen is een eigen blokje (MI_Moppen)
  SM_Erf_Leistapel    leien op hun kant in twee rijen op een pallet van planken (1,0 x 0,6 m), een paar plat bovenop
  SM_Erf_Kalkkuip     lage kuip (duigen, wilgen hoepels, Ø 0,9 m, 0,45 m hoog) met witte kalk en een roerstok
  SM_Erf_Mortelbak    plankenbak 1,6 x 0,8 x 0,36 m (langs X) op twee sloffen, mortel (MI_Leem) met een berg aan -X,
                      kalkhaak (ijzeren blad in de mortel, steel over de kopse kant +X)
  SM_Erf_Zaagbok      twee X-bokken met een eiken balk van 3,2 m (langs X) erop, handzaag op de balk, zaagsel eronder
  SM_Erf_Kraan        draaikraan ~4 m: eiken staander op een kruisvoet met schoren, giek 2,4 m naar +X met schoor, twee
                      katrollen, windas met ijzeren zwengels aan de staander (+X), touw met haak (hangt bij x = 2,3)
  SM_Erf_Steiger      steiger 3 m breed (X) x ~6,6 m hoog: twee staanders (y = +0,55), kortelingen naar de muur aan -Y
                      (eindigen op y = -0,85; muurvlak ~ y = -0,75), regels op 1,8/3,65/5,5 m met plankenvloeren,
                      leuning op 6,4 m, schoor, sjorringen van touw, ladder naar de eerste vloer aan +Y
Hof / erf:
  SM_Erf_Heg_2m / _4m vlechtheg van wilgentenen, 1,2 m hoog, staken om de ~0,4 m, getwijnde kroon; lengte langs X
  SM_Erf_Hekje        poortje: twee eiken stijlen (x = +-0,72), vrije opening 1,3 m langs X, gevlochten hekje (horde) met
                      wilgen ringen als hengsels aan -X, 90 graden open naar +Y (botsing: stijlen en horde)
  SM_Erf_Kippenren    ren 3 x 2 m (X x Y) van vlechtwerk (0,9 m) met een hok op palen aan -X (vloer 0,6 m, plankenwanden,
                      dakje), luikje aan +X met een kippenladder naar de grond, stro onder het hok
  SM_Erf_Houtstapel   brandhout 2,5 m (X) x 1,6 m hoog x ~0,5 m diep: gekloofde blokken (MI_Schors / MI_Eikenbalk /
                      MI_Kopshout zoals Kit_Brandhout), ACHTERKANT VLAK op y = -0,25 (tegen de muur), kopse kanten naar +Y;
                      onderleggers, staken aan de uiteinden, twee oude planken bovenop
  SM_Erf_Waslijn      twee gaffelpalen op x = +-2,0 (1,95 m), touw met doorhang, laken, hemd en twee doeken over de lijn
  SM_Erf_Putwip       putwip ~6,3 x 6 m langs X: bakstenen put (Ø 1,5 m, zandstenen rand, water op -1 m) bij x = -2,6,
                      gaffelpaal met pen bij x = +1,0, wipboom met zwerfkei als contragewicht aan +X, wipstok met emmer
  SM_Erf_Afdak        afdak 4 x 2,5 m tegen een gevel: ACHTERKANT -Y (muurplaat op y = -1,16, gevelvlak y = -1,25),
                      voorkant open (+Y): twee stijlen op poeren, plaat, planken lessenaarsdak 3,0 m -> 2,2 m
  SM_Erf_Mesthoop     mesthoop 2,8 x 2,0 x 0,7 m (MI_Mest) met stro en een mestvork erin
  SM_Erf_Regenton     regenton (duigen, drie ijzeren banden, Ø 0,66 m, 0,85 m) met water op twee klossen
  SM_Erf_Bijenschans  bijenschans 2,1 x 0,6 m, 1,75 m hoog: OPEN aan +Y, achterwand -Y en zijkanten planken, plank met
                      4 strokorven (gewonden strorollen, vlieggat naar +Y), dakje aflopend naar achter
  SM_Erf_Varkenskot   plankenhok 3 x 2 m (x -3,5..-0,5, lessenaarsdak 1,65 -> 1,2 m, deuropening naar +X) met een ren
                      van planken 4 x 3 m (x -0,5..3,5, 1,0 m hoog) en een hek in de +X-zijde (op een kier naar +X)
  SM_Erf_Trog         uitgeholde boomstam 1,5 m (langs X), Ø 0,48 m, kopse kanten met jaarringen, wat water erin
  SM_Erf_Bed_A / _B   verhoogd bed 4,0 (X) x 1,2 (Y) m met een lage vlechtrand (0,28 m): A = kool (3 rijen),
                      B = prei (2 rijen, -Y) en uien (2 rijen, +Y)
  SM_Erf_Bonenstokken rij van 6 A-bokken bonenstaken (3,6 m langs X, 2,1 m hoog) met nokstaak, ranken en blad
  SM_Erf_Ladder_Boom  boomgaardladder 3,5 m, onder 0,62 m, boven 0,26 m breed; staat RECHTOP (sporten langs X), in Unreal
                      ~15-20 graden tegen een boom kantelen
  SM_Erf_Fruitmand    plukmand met appels, drie appels ernaast
Materiaalslots: bestaand MI_Eiken, MI_Eikenbalk, MI_EikenbalkGrijs, MI_HoutGrijs, MI_IJzer, MI_Zandsteen, MI_Vlechtwerk,
  MI_Wilg, MI_Linnen, MI_Kleed (touw), MI_Stro, MI_Kruid, MI_Kool, MI_Ui, MI_Raap, MI_Appel, MI_AppelGeel, MI_Pekel
  (water), MI_Baksteen_Groot, MI_Graf (aarde), MI_Kalk, MI_Leem (mortel), MI_Schors, MI_Kopshout.
  NIEUW: MI_Moppen (losse rode moppen; kind van MI_Aardewerk, donkerder/ruwer), MI_Lei (losse blauwgrijze leien; kind
  van MI_Linnen of MI_Zandsteen, NIET MI_Leien: die heeft een dakpatroon), MI_Mest (donkerbruin; kind van MI_Leem).

Gebruik: blender -b --factory-startup -P Tools/Blender/generators/erf_1535.py
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import market_1535 as mk  # noqa: E402
import organic_1535 as og  # noqa: E402
from scale_refs import reset_scene  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Props/Erf_1535.blend"
TAU = 2 * math.pi
Asset, balk, stok, blob, xf, bm_box, revolve, rod, sheet = (mk.Asset, mk.balk, mk.stok, mk.blob, mk.xf, mk.bm_box,
                                                           mk.revolve, mk.rod, mk.sheet)
bm_hull = mk.bm_hull
SCHORS, KOPS = "MI_Schors", "MI_Kopshout"
KOPS_DISC, KOPS_CELL = 0.2, 0.5            # atlas van Kopshout (zie kit_houses_1535.py)
ROPE = "MI_Kleed"                          # touw: grauw hennep
_M = mk.MAT_DEFS
MAT_DEFS = {n: _M[n] for n in ("MI_Eiken", "MI_HoutGrijs", "MI_Eikenbalk", "MI_EikenbalkGrijs", "MI_IJzer", "MI_Zandsteen",
                               "MI_Vlechtwerk", "MI_Wilg", "MI_Linnen", "MI_Kleed", "MI_Stro", "MI_Kruid", "MI_Kool",
                               "MI_Ui", "MI_Raap", "MI_Appel", "MI_AppelGeel", "MI_Pekel", "MI_Baksteen_Groot")}
MAT_DEFS.update({
    "MI_Graf": ((0.30, 0.24, 0.17), (0.40, 0.32, 0.23), (0.85, 0.95), 0.0, 14.0, 0.35),      # = kerkhof_1535
    "MI_Kalk": ((0.80, 0.77, 0.68), (0.88, 0.86, 0.80), (0.8, 0.95), 0.0, 8.0, 0.15),         # bestaat (huizen v3)
    "MI_Leem": ((0.60, 0.50, 0.35), (0.68, 0.58, 0.42), (0.85, 0.95), 0.0, 10.0, 0.3),        # bestaat (gebouwen)
    SCHORS: ((0.25, 0.20, 0.15), (0.36, 0.30, 0.22), (0.8, 0.95), 0.0, 20.0, 0.5),            # bestaat (brandhout)
    KOPS: ((0.62, 0.48, 0.32), (0.72, 0.58, 0.40), (0.6, 0.85), 0.0, 12.0, 0.2),              # bestaat (brandhout)
    # nieuw (2026-11-20)
    "MI_Moppen": ((0.55, 0.26, 0.17), (0.68, 0.36, 0.24), (0.8, 0.95), 0.0, 9.0, 0.35),
    "MI_Lei": ((0.22, 0.23, 0.26), (0.30, 0.31, 0.34), (0.45, 0.7), 0.0, 10.0, 0.15),
    "MI_Mest": ((0.20, 0.15, 0.10), (0.30, 0.23, 0.14), (0.6, 0.9), 0.0, 9.0, 0.5),
})


# --- hulpen -----------------------------------------------------------------------------------------------------------
def V(*c):
    return Vector(c)


def pad(a, x, y, s=0.38, top=0.12):
    """Zandstenen poer onder een stijl (gekapt, iets scheef), 0,2 m in de grond."""
    rng = a.rng
    pts = []
    for z, k in ((-0.2, 1.0), (top - 0.04, 1.0), (top, 0.82)):
        for sx in (-1, 1):
            for sy in (-1, 1):
                pts.append((x + sx * s / 2 * k + rng.uniform(-0.015, 0.015), y + sy * s / 2 * k + rng.uniform(-0.015, 0.015),
                            z + rng.uniform(-0.008, 0.008)))
    a.add("MI_Zandsteen", bm_hull(pts))


def post(a, x, y, z1, w=0.2, mat="MI_Eiken", stone=True, z0=None):
    if stone:
        pad(a, x, y)
    z0 = (0.12 if stone else -0.4) if z0 is None else z0
    balk(a, (x, y, z0), (x, y, z1), w, w, mat, wob=0.5, up=(1, 0, 0))


def lash(a, c, axis, r, length=0.12, turns=4, rr=0.007):
    """Sjorring: touw in een schroeflijn om een paal (as 'axis', straal r) rond punt c."""
    c, ax = Vector(c), Vector(axis).normalized()
    s = ax.orthogonal().normalized()
    u = ax.cross(s)
    n = turns * 10
    pts = [c + ax * (-length / 2 + length * k / n) + (s * math.cos(TAU * k / 10) + u * math.sin(TAU * k / 10)) * (r + rr)
           for k in range(n + 1)]
    a.add(ROPE, og.rope(pts, rr, strands=2, twist=90.0, sides=5), "zacht", uv="keep")


def slope(yb, zb, yf, zf):
    d = Vector((0.0, yf - yb, zf - zb)).normalized()
    n = Vector((0.0, -d.z, d.y))
    return d, (n if n.z > 0 else -n)


def plank_roof(a, x0, x1, yb, zb, yf, zf, over_b=0.2, over_f=0.4, mat="MI_HoutGrijs", rafters=True, rh=0.12,
               rstep=0.65, bw=0.26, t=0.03, ucx=True):
    """Lessenaarsdak van planken: (yb, zb) en (yf, zf) = bovenkant van de platen achter/voor. Sporen langs de helling,
    planken langs de helling naast elkaar langs X met kieren, latten over de kieren."""
    rng = a.rng
    d, n = slope(yb, zb, yf, zf)
    P0 = Vector((0.0, yb, zb)) - d * over_b
    P1 = Vector((0.0, yf, zf)) + d * over_f
    base = rh if rafters else 0.0
    if rafters:
        nr = max(2, round((x1 - x0) / rstep)) + 1
        for k in range(nr):
            x = x0 + 0.06 + (x1 - x0 - 0.12) * k / (nr - 1)
            balk(a, P0 + n * (rh / 2) + V(x, 0, 0) + d * 0.06, P1 + n * (rh / 2) + V(x, 0, 0) - d * 0.08, 0.09, rh, mat,
                 wob=0.6, up=tuple(n))
    off = n * (base + t / 2)
    x = x0
    while x < x1 - 0.06:
        w = min(bw * rng.uniform(0.8, 1.2), x1 - x)
        xc = x + w / 2
        balk(a, P0 + off + V(xc, 0, 0) + d * rng.uniform(-0.04, 0.02), P1 + off + V(xc, 0, 0) + d * rng.uniform(-0.03, 0.03),
             w - 0.012, t, mat, wob=0.4, up=tuple(n))
        x += w
        if x < x1 - 0.06:
            balk(a, P0 + off + n * (t / 2 + 0.01) + V(x, 0, 0) + d * 0.02, P1 + off + n * (t / 2 + 0.01) + V(x, 0, 0) - d * 0.02,
                 0.06, 0.02, mat, wob=0.5, up=tuple(n))
    if ucx:
        top = base + t + 0.03
        a.ucx(bm_hull([P + V(xx, 0, 0) + n * hh for P in (P0, P1) for xx in (x0, x1) for hh in (0.0, top)]))
    return d, n, P0, P1


def board_wall(a, axis, c, s0, s1, z0, ztop, mat="MI_HoutGrijs", bw=0.24, t=0.025, face=1, battens=True, hole=None):
    """Wand van staande planken. axis 'x': wand langs X op y = c; 'y': langs Y op x = c. ztop(s) -> bovenkant.
    hole(s) -> (zlo, zhi) voor een opening (geen plank tussen zlo en zhi) of None. Latten op de buitenkant (face)."""
    rng = a.rng
    up = (0, 1, 0) if axis == "x" else (1, 0, 0)

    def P(s, z, dc=0.0):
        return (s, c + dc, z) if axis == "x" else (c + dc, s, z)
    s = s0
    while s < s1 - 0.05:
        w = min(bw * rng.uniform(0.8, 1.2), s1 - s)
        sc = s + w / 2
        zt = ztop(sc) - rng.uniform(0.0, 0.02)
        zb = z0 + rng.uniform(0.0, 0.03)
        spans = [(zb, zt)]
        if hole and hole(sc):
            lo, hi = hole(sc)
            spans = [(zb, lo), (hi, zt)]
        for za, zz in spans:
            if zz - za > 0.05:
                balk(a, P(sc, za), P(sc, zz), w - 0.01, t, mat, wob=0.35, up=up)
        s += w
        if battens and s < s1 - 0.05:
            zt = min(ztop(s - 0.02), ztop(s + 0.02)) - 0.04
            spans = [(z0 + 0.05, zt)]
            if hole and (hole(s - 0.04) or hole(s + 0.04)):
                h_ = hole(s - 0.04) or hole(s + 0.04)
                spans = [(z0 + 0.05, h_[0]), (h_[1], zt)]
            for za, zz in spans:
                if zz - za > 0.1:
                    balk(a, P(s, za, face * (t / 2 + 0.01)), P(s, zz, face * (t / 2 + 0.01)), 0.06, 0.02, mat, wob=0.4, up=up)


def ladder(a, b0, b1, w0, w1, side=(1, 0, 0), step=0.28, rr=0.035, rung=0.018, mat="MI_HoutGrijs"):
    """Ladder van b0 (voet, midden) naar b1 (top): twee ronde bomen, sporten om de 'step' m, breedte w0 -> w1."""
    b0, b1, s = Vector(b0), Vector(b1), Vector(side).normalized()
    for sg in (-1, 1):
        stok(a, b0 + s * (sg * w0 / 2), b1 + s * (sg * w1 / 2), rr, 8, mat)
    L = (b1 - b0).length
    k = 1
    while step * k < L - 0.15:
        f = step * k / L
        c = b0 + (b1 - b0) * f
        w = w0 + (w1 - w0) * f
        stok(a, c - s * (w / 2 + 0.02), c + s * (w / 2 + 0.02), rung, 6, mat)
        k += 1


def wattle(a, p0, p1, H, z0=0.08, spacing=0.4, row=0.056, rr=0.024, sr=0.028, amp=0.034, over=0.05, stake_up=(0.0, 0.1),
           stakes=True, ph0=0.0, stake_down=0.25):
    """Vlechtwerk tussen p0 en p1 (XY): staken + rijen tenen om en om voor/achter de staken (als SM_Kerkhof_Hek)."""
    rng = a.rng
    p0, p1 = V(p0[0], p0[1], 0.0), V(p1[0], p1[1], 0.0)
    L = (p1 - p0).length
    t = (p1 - p0) / L
    nrm = V(-t.y, t.x, 0.0)
    ns = max(1, round(L / spacing))
    sp = L / ns
    if stakes:
        for k in range(ns + 1):
            b = p0 + t * (sp * k)
            stok(a, b - V(0, 0, stake_down), b + V(rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02), H + rng.uniform(*stake_up)),
                 sr, 7, "MI_HoutGrijs")
    rows = int((H - z0 - 0.02) / row) + 1
    npts = int((L + 2 * over) / 0.05) + 1
    for r in range(rows):
        z = z0 + r * row
        rad = rr * rng.uniform(0.8, 1.12)
        pts = []
        for k in range(npts):
            s = -over + (L + 2 * over) * k / (npts - 1)
            ph = s / sp * math.pi + r * math.pi + ph0
            pts.append(p0 + t * s + nrm * (amp * math.cos(ph)) + V(0, 0, z + 0.008 * math.sin(k * 0.7 + r)))
        a.add("MI_Vlechtwerk", og.rope(pts, rad, strands=3, twist=40.0, sides=6), "zacht", uv="keep")
    return nrm


def add_tagged(a, bm, tags, spec):
    """Gesloten bmesh met per vlak een sleutel (tags, in volgorde van aanmaken): normalen in één keer goed, daarna
    per sleutel een eigen stuk (spec[sleutel] = (materiaal, soort, uv))."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("tmp_tag")
    bm.to_mesh(me)
    bm.free()
    for key, (mat, kind, uv) in spec.items():
        b2 = bmesh.new()
        b2.from_mesh(me)
        b2.faces.ensure_lookup_table()
        bmesh.ops.delete(b2, geom=[f for f in b2.faces if tags[f.index] != key], context="FACES")
        a.add(mat, b2, kind, uv=uv)
    bpy.data.meshes.remove(me)


def disc(c, rx, ry, z, seg=20):
    """Plat ovaal vlak (water, kalk), normaal omhoog."""
    bm = revolve([(1.0, 0.0), (0.0001, 0.0)], seg=seg, cap_bottom=False)
    bmesh.ops.scale(bm, vec=(rx, ry, 1.0), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(c[0], c[1], z), verts=bm.verts)
    return bm


def stone(c, sx, sy, sz, seed, amp=0.18):
    """Zwerfkei/klont: ruwe bol met platte onderkant."""
    return blob(c, sx, sy, sz, seg=12, rings=8, amp=amp, seed=seed, flat=c[2] - sz * 0.8)


# --- werf -------------------------------------------------------------------------------------------------------------
def loods():
    a = Asset("SM_Erf_Loods")
    yb, yf, zb, zf = -2.4, 2.4, 3.4, 2.2
    xs = [-4.8 + 2.4 * k for k in range(5)]
    zl = lambda y: zb + (zf - zb) * (y - yb) / (yf - yb)             # bovenkant platen / onderkant sporen
    for x in xs:
        for y, zt in ((yb, zb - 0.2), (yf, zf - 0.2)):
            post(a, x, y, zt)
            a.ucx_box(x - 0.12, x + 0.12, y - 0.12, y + 0.12, 0.0, zt)
    for y, zt in ((yb, zb), (yf, zf)):                                                       # platen
        balk(a, (-5.15, y, zt - 0.1), (5.15, y, zt - 0.1), 0.22, 0.2, "MI_Eiken", wob=0.4, up=(0, 0, 1))
    for x in xs:
        balk(a, (x, yb - 0.16, 2.05), (x, yf + 0.26, 2.05), 0.18, 0.18, "MI_Eiken", wob=0.4, up=(0, 0, 1))   # ankerbalk
        balk(a, (x, yb + 0.05, 1.35), (x, yb + 0.68, 1.98), 0.12, 0.12, "MI_Eiken", wob=0.5, up=(1, 0, 0))  # korbeel
        for s in (-1, 1):
            if abs(x + s * 0.7) > 4.85:
                continue
            balk(a, (x + s * 0.05, yb, zb - 0.9), (x + s * 0.72, yb, zb - 0.18), 0.12, 0.12, "MI_Eiken", wob=0.5,
                 up=(0, 1, 0))
            balk(a, (x + s * 0.05, yf, 1.6), (x + s * 0.45, yf, 1.98), 0.11, 0.11, "MI_Eiken", wob=0.5, up=(0, 1, 0))
    plank_roof(a, -5.2, 5.2, yb, zb, yf, zf, over_b=0.25, over_f=0.5)
    # achterwand (-Y) en kopse kanten (+-X): staande planken op regels
    yw = yb - 0.1125
    for z in (0.35, 1.7, 2.9):
        balk(a, (-4.8, yb - 0.04, z), (4.8, yb - 0.04, z), 0.08, 0.12, "MI_HoutGrijs", wob=0.4, up=(0, 0, 1))
    board_wall(a, "x", yw, -4.92, 4.92, 0.04, lambda s: zl(yw) - 0.01, face=-1)
    a.ucx_box(-4.95, 4.95, yb - 0.14, yb - 0.08, 0.0, zb)
    for sx in (-1, 1):
        xw = sx * (4.8 + 0.1125)
        for z in (0.35, 1.6):
            balk(a, (sx * 4.84, yb, z), (sx * 4.84, yf, z), 0.08, 0.12, "MI_HoutGrijs", wob=0.4, up=(0, 0, 1))
        board_wall(a, "y", xw, yb - 0.1, yf + 0.1, 0.04, lambda s: zl(s) - 0.005, face=sx)
        a.ucx(bm_hull([(xw + dx, y, z) for dx in (-0.03, 0.03) for y in (yb - 0.1, yf + 0.1) for z in (0.0, zl(y))]))
    # werkbank tegen de achterwand en planken tegen de +X-wand
    bx, by, L, D, H = -2.2, yb + 0.5, 2.6, 0.6, 0.86
    for sx in (-1, 1):
        for sy in (-1, 1):
            balk(a, (bx + sx * (L / 2 - 0.15), by + sy * (D / 2 - 0.08), 0.0), (bx + sx * (L / 2 - 0.15), by + sy * (D / 2 - 0.08), H - 0.08),
                 0.1, 0.1, "MI_Eiken", wob=0.6, up=(1, 0, 0))
        balk(a, (bx + sx * (L / 2 - 0.15), by - D / 2 + 0.03, 0.25), (bx + sx * (L / 2 - 0.15), by + D / 2 - 0.03, 0.25), 0.07, 0.07,
             "MI_Eiken", wob=0.6, up=(0, 0, 1))
    balk(a, (bx - L / 2 + 0.1, by, 0.25), (bx + L / 2 - 0.1, by, 0.25), 0.07, 0.07, "MI_Eiken", wob=0.6, up=(0, 0, 1))
    for k, w in enumerate((0.32, 0.28)):
        y = by - D / 2 + (0.16 if k == 0 else 0.45)
        balk(a, (bx - L / 2, y, H - 0.04), (bx + L / 2, y, H - 0.04), w - 0.01, 0.08, "MI_Eiken", wob=0.4, up=(0, 0, 1))
    a.ucx_box(bx - L / 2, bx + L / 2, by - D / 2, by + D / 2, 0.0, H)
    rng = a.rng
    for k in range(4):
        y = -1.4 + k * 0.32 + rng.uniform(-0.05, 0.05)
        balk(a, (4.45 - k * 0.03, y, 0.0), (4.74, y + rng.uniform(-0.1, 0.1), 2.5 + rng.uniform(-0.3, 0.2)),
             rng.uniform(0.22, 0.3), 0.035, "MI_Eiken", wob=0.5, up=(1, 0, 0.12))
    a.done()


def balkstapel():
    a = Asset("SM_Erf_Balkstapel")
    rng = a.rng
    xs = (-1.75, 0.0, 1.75)
    for x in xs:                                                                             # klossen
        balk(a, (x + rng.uniform(-0.05, 0.05), -0.78, 0.07), (x, 0.78, 0.07), 0.22, 0.2, "MI_HoutGrijs", wob=0.8, up=(0, 0, 1))
    z = 0.17
    for layer, n in enumerate((5, 4, 3)):
        w = 0.24
        tot = n * w + (n - 1) * 0.05
        for k in range(n):
            y = -tot / 2 + w / 2 + k * (w + 0.05) + rng.uniform(-0.02, 0.02)
            Lb = rng.uniform(4.0, 5.0)
            x0 = rng.uniform(-0.2, 0.2) - Lb / 2
            ww, dd = w * rng.uniform(0.9, 1.04), w * rng.uniform(0.9, 1.04)
            balk(a, (x0, y, z + dd / 2), (x0 + Lb, y + rng.uniform(-0.03, 0.03), z + dd / 2), ww, dd, "MI_Eiken", wob=0.6,
                 up=(0, 0, 1))
        z += w
        if layer < 2:
            for x in xs:                                                                     # stapellatten
                balk(a, (x + rng.uniform(-0.1, 0.1), -tot / 2 - 0.06, z + 0.025), (x, tot / 2 + 0.06, z + 0.025), 0.05, 0.05,
                     "MI_HoutGrijs", wob=0.6, up=(0, 0, 1))
            z += 0.05
    a.ucx(bm_hull([(x, y, 0.0) for x in (-2.3, 2.3) for y in (-0.8, 0.8)] + [(x, y, z) for x in (-2.3, 2.3) for y in (-0.42, 0.42)]))
    a.done()


def brick(a, c, along_x, rng, rz=0.0):
    lx, ly, lz = 0.29 + rng.uniform(-0.006, 0.004), 0.14 + rng.uniform(-0.004, 0.003), 0.08 + rng.uniform(-0.004, 0.003)
    if not along_x:
        lx, ly = ly, lx
    ca, sa = math.cos(rz), math.sin(rz)
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                x, y = sx * lx / 2 + rng.uniform(-0.002, 0.002), sy * ly / 2 + rng.uniform(-0.002, 0.002)
                pts.append((c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, c[2] + sz * lz / 2 + rng.uniform(-0.002, 0.002)))
    a.add("MI_Moppen", bm_hull(pts))


def steenstapel():
    """12 lagen moppen: even lagen 4 x 6 langs X, oneven 8 x 3 langs Y (gekruist, zoals op de werf gestapeld)."""
    a = Asset("SM_Erf_Steenstapel")
    rng = a.rng
    dz = 0.083
    for k in range(12):
        z = 0.041 + k * dz
        top = k == 11
        if k % 2 == 0:
            cells = [(-0.45 + i * 0.3, -0.375 + j * 0.15, True) for i in range(4) for j in range(6)]
        else:
            cells = [(-0.525 + i * 0.15, -0.3 + j * 0.3, False) for i in range(8) for j in range(3)]
        for x, y, ax in cells:
            if top and (x > 0.0 or (x > -0.4 and y > 0.1)):                     # bovenste laag deels weggenomen
                continue
            brick(a, (x + rng.uniform(-0.006, 0.006), y + rng.uniform(-0.006, 0.006), z), ax, rng, rng.uniform(-0.02, 0.02))
    for c, ax, r in (((0.85, 0.2, 0.04), True, 0.5), ((0.8, -0.35, 0.07), False, -0.2), ((0.95, -0.1, 0.04), False, 1.1)):
        brick(a, c, ax, rng, r)
    a.ucx_box(-0.6, 0.6, -0.45, 0.45, 0.0, 12 * dz)
    a.done()


def leistapel():
    a = Asset("SM_Erf_Leistapel")
    rng = a.rng
    for x in (-0.42, 0.0, 0.42):                                                             # pallet: sloffen + planken
        balk(a, (x, -0.32, 0.04), (x, 0.32, 0.04), 0.08, 0.08, "MI_HoutGrijs", wob=0.6, up=(0, 0, 1))
    for k in range(4):
        y = -0.24 + k * 0.16
        balk(a, (-0.52, y, 0.095), (0.52, y + rng.uniform(-0.01, 0.01), 0.095), 0.145, 0.03, "MI_HoutGrijs", wob=0.5, up=(0, 0, 1))
    zb = 0.11

    def lei(cx, cy, cz, lx, ly, t, rx=0.0, ry=0.0, rz=0.0):
        cut = rng.uniform(0.0, 0.03)                                                       # afgeschuinde hoeken
        poly = [(lx / 2 - cut, ly / 2), (lx / 2, ly / 2 - cut), (lx / 2, -ly / 2 + cut), (lx / 2 - cut, -ly / 2),
                (-lx / 2 + cut, -ly / 2), (-lx / 2, -ly / 2 + cut), (-lx / 2, ly / 2 - cut), (-lx / 2 + cut, ly / 2)]
        pts = [(x + rng.uniform(-0.004, 0.004), y + rng.uniform(-0.004, 0.004), sz * t / 2) for x, y in poly for sz in (-1, 1)]
        bm = bm_hull(pts)
        xf(bm, (cx, cy, cz), rz=rz, ry=ry, rx=rx)
        a.add("MI_Lei", bm, "plat")
    for row_y in (-0.15, 0.15):                                                              # op hun kant, langs X gestapeld
        x = -0.46
        while x < 0.46:
            t = rng.uniform(0.005, 0.008)
            lean = rng.uniform(-0.06, 0.06)
            lx, ly = rng.uniform(0.27, 0.31), rng.uniform(0.18, 0.21)        # lange kant langs Y, korte rechtop
            lei(x, row_y + rng.uniform(-0.01, 0.01), zb + ly / 2 * math.cos(lean), lx, ly, t, rx=math.pi / 2, rz=math.pi / 2,
                ry=lean)
            x += t + rng.uniform(0.0015, 0.004)
    for k in range(4):                                                                       # een paar plat bovenop
        lei(rng.uniform(-0.25, 0.25), rng.uniform(-0.12, 0.12), zb + 0.21 + k * 0.008, 0.3, 0.2, 0.007, rz=rng.uniform(-0.4, 0.4))
    a.ucx_box(-0.52, 0.52, -0.32, 0.32, 0.0, 0.34)
    a.done()


def kalkkuip():
    a = Asset("SM_Erf_Kalkkuip")
    rng = a.rng
    h = 0.45
    rad = lambda z: 0.40 + 0.05 * z / h
    a.add("MI_EikenbalkGrijs", og.staves(rng, rad, h, 24, t=0.022, top_jit=0.006, rows=3), "plat", uv="keep")
    a.add("MI_EikenbalkGrijs", og.board_disc(rng, rad(0.04) - 0.02, 0.05, 0.025, n=5), "plat", uv="keep")
    for z in (0.08, h - 0.09):
        a.add("MI_Wilg", og.hoop(rng, rad, z, 0.05, th=0.008, tilt=0.008, seg=32), "plat", uv="keep")
    zk = 0.36                                                                                # kalk, licht golvend
    prof = [(rad(zk) - 0.02 + 0.01, zk + 0.012)] + [(rad(zk) * (1 - k / 6), zk + 0.006 * math.sin(k * 1.7)) for k in range(1, 6)]
    prof += [(0.0001, zk)]
    a.add("MI_Kalk", revolve(prof, seg=28, cap_bottom=False, radial=lambda t, k: 0.006 * math.sin(3 * t + k)), "zacht", uv="keep")
    for k in range(9):                                                                       # kalkspatten buiten
        t = rng.uniform(0, TAU)
        z = rng.uniform(0.15, h - 0.02)
        r = rad(z) + 0.003
        sp = blob((0, 0, 0), 0.004, rng.uniform(0.02, 0.05), rng.uniform(0.03, 0.08), seg=8, rings=5, amp=0.2, seed=k)
        xf(sp, (r * math.cos(t), r * math.sin(t), z - 0.03), rz=t)
        a.add("MI_Kalk", sp, "zacht")
    stok(a, (-0.12, 0.05, 0.2), (0.62, -0.08, 0.75), 0.022, 7, "MI_HoutGrijs")              # roerstok over de rand
    a.ucx(bm_hull([(rad(z) * math.cos(TAU * k / 10), rad(z) * math.sin(TAU * k / 10), z) for k in range(10) for z in (0.0, h)]))
    a.done()


def mortelbak():
    a = Asset("SM_Erf_Mortelbak")
    rng = a.rng
    L, W, t = 1.6, 0.8, 0.03
    for x in (-0.6, 0.6):                                                                    # sloffen
        balk(a, (x, -W / 2 - 0.05, 0.03), (x, W / 2 + 0.05, 0.03), 0.08, 0.06, "MI_HoutGrijs", wob=0.6, up=(0, 0, 1))
    for k in range(3):                                                                       # bodem
        y = -W / 2 + W * (k + 0.5) / 3
        balk(a, (-L / 2, y, 0.075), (L / 2, y, 0.075), W / 3 - 0.006, t, "MI_HoutGrijs", wob=0.4, up=(0, 0, 1))
    for sy in (-1, 1):                                                                       # zijplanken (twee hoog)
        for zc in (0.155, 0.29):
            balk(a, (-L / 2 - 0.03, sy * (W / 2 - t / 2), zc), (L / 2 + 0.03, sy * (W / 2 - t / 2), zc), 0.135, t, "MI_HoutGrijs",
                 wob=0.5, up=(0, 1, 0))
    for sx in (-1, 1):                                                                       # kopschotten
        for zc in (0.155, 0.29):
            balk(a, (sx * (L / 2 - t / 2), -W / 2 + t, zc), (sx * (L / 2 - t / 2), W / 2 - t, zc), 0.135, t, "MI_HoutGrijs",
                 wob=0.4, up=(1, 0, 0))
        for sy in (-1, 1):
            a.add("MI_IJzer", og.nail(rng, (sx * (L / 2 + 0.001), sy * (W / 2 - 0.06), 0.29), n=(sx, 0, 0)), "zacht", uv="keep")
    xi, yi = L / 2 - t - 0.005, W / 2 - t - 0.005

    def hgt(i, j):
        x = -xi + 2 * xi * i / 32
        y = -yi + 2 * yi * j / 12
        z = 0.27 + 0.012 * noise.noise(V(x * 6, y * 6, 1.3)) + 0.006 * noise.noise(V(x * 19, y * 19, 4.0))
        z += 0.07 * max(0.0, 1 - ((x + 0.45) / 0.35) ** 2 - (y / 0.28) ** 2)                 # berg aan -X
        edge = min(xi - abs(x), yi - abs(y))
        z += 0.012 * max(0.0, 1 - edge / 0.03)                                               # randje tegen de wand
        return (x, y, z)
    a.add("MI_Leem", og.grid_surface(hgt, 32, 12, closed_u=False, uv=lambda i, j: (hgt(i, j)[0], hgt(i, j)[1])), "zacht",
          uv="keep")
    # kalkhaak: blad half in de mortel bij x = -0,45, steel over de kopse kant +X
    s0, s1 = V(-0.42, 0.05, 0.33), V(1.35, -0.06, 0.47)
    stok(a, s0, s1, 0.017, 7, "MI_HoutGrijs")
    blade = bm_box(-0.004, 0.004, -0.1, 0.1, -0.06, 0.06)
    xf(blade, (-0.46, 0.05, 0.3), ry=-0.35)
    a.add("MI_IJzer", blade, "zacht")
    a.add("MI_IJzer", rod(s0 + (s1 - s0).normalized() * -0.03, s0 + (s1 - s0).normalized() * 0.08, 0.022, 6), "zacht")
    a.ucx_box(-L / 2, L / 2, -W / 2, W / 2, 0.0, 0.36)
    a.done()


def zaagbok():
    a = Asset("SM_Erf_Zaagbok")
    rng = a.rng
    for x in (-0.6, 0.6):                                                                    # X-bok in het YZ-vlak
        for sy in (-1, 1):
            balk(a, (x + sy * 0.05, sy * 0.36, 0.0), (x + sy * 0.05, -sy * 0.17, 0.98), 0.08, 0.08, "MI_HoutGrijs", wob=0.8,
                 up=(1, 0, 0))
        a.add("MI_HoutGrijs", rod((x - 0.1, 0.0, 0.63), (x + 0.1, 0.0, 0.63), 0.016, 6), "zacht")   # pen door de kruising
    balk(a, (-0.75, 0.0, 0.4), (0.75, 0.0, 0.4), 0.06, 0.06, "MI_HoutGrijs", wob=0.6, up=(0, 0, 1))  # verbinding
    for x in (-0.6, 0.6):
        balk(a, (x, 0.0, 0.4), (x, 0.0, 0.62), 0.05, 0.05, "MI_HoutGrijs", wob=0.4, up=(1, 0, 0))
    zb = 0.9
    balk(a, (-1.6, 0.0, zb), (1.6, 0.02, zb), 0.2, 0.2, "MI_Eiken", wob=0.5, up=(0, 0, 1))
    # 2026-11-23 (verfijnronde): geen handzaag meer op de balk; de timmerman houdt de zaag vast (anders twee zagen)
    a.add("MI_Stro", blob((0.1, 0.05, -0.01), 0.45, 0.3, 0.025, seg=14, rings=5, amp=0.35, seed=2.0), "zacht")   # zaagsel
    a.ucx_box(-1.6, 1.6, -0.38, 0.38, 0.0, 1.0)
    a.done()


def kraan():
    a = Asset("SM_Erf_Kraan")
    rng = a.rng
    for ax in ((1, 0, 0), (0, 1, 0)):                                                        # kruisvoet
        d = V(*ax)
        balk(a, -d * 1.0 + V(0, 0, 0.08), d * 1.0 + V(0, 0, 0.08), 0.2, 0.2, "MI_Eiken", wob=0.4, up=(0, 0, 1))
    balk(a, (0, 0, 0.18), (0, 0, 4.0), 0.28, 0.28, "MI_Eiken", wob=0.4, up=(1, 0, 0))       # staander
    for ax in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        balk(a, (ax[0] * 0.85, ax[1] * 0.85, 0.2), (ax[0] * 0.15, ax[1] * 0.15, 1.15), 0.12, 0.12, "MI_Eiken", wob=0.5)
    balk(a, (-0.3, 0, 3.55), (2.45, 0, 3.7), 0.18, 0.18, "MI_Eiken", wob=0.4, up=(0, 0, 1))  # giek
    balk(a, (0.14, 0, 2.3), (1.45, 0, 3.6), 0.13, 0.13, "MI_Eiken", wob=0.5, up=(0, 1, 0))   # schoor
    a.add("MI_IJzer", bm_box(-0.15, 0.15, -0.15, 0.15, 3.42, 3.47))                          # band

    # katrollen: wangen + schijf: revolve rond Z, daarna kantelen naar de Y-as
    for x, z in ((0.45, 3.32), (2.3, 3.5)):
        for sy in (-1, 1):
            balk(a, (x, sy * 0.065, z + 0.17), (x, sy * 0.065, z - 0.13), 0.26, 0.03, "MI_Eiken", wob=0.2, up=(0, 1, 0))
        sh = revolve([(0.0001, -0.035), (0.1, -0.035), (0.088, 0.0), (0.1, 0.035), (0.0001, 0.035)], seg=16, cap_bottom=False)
        xf(sh, (x, 0, z), rx=math.pi / 2)
        a.add("MI_Eiken", sh, "zacht")
        a.add("MI_IJzer", rod((x, -0.1, z), (x, 0.1, z), 0.014, 6), "zacht")
    # windas: wangen aan de staander, trommel langs Y, zwengels
    wz, wx = 1.05, 0.48
    for sy in (-1, 1):
        balk(a, (0.1, sy * 0.17, wz), (0.68, sy * 0.17, wz), 0.3, 0.05, "MI_Eiken", wob=0.3, up=(0, 1, 0))
    drum = revolve([(0.0001, -0.15), (0.075, -0.15), (0.075, 0.15), (0.0001, 0.15)], seg=14, cap_bottom=False)
    xf(drum, (wx, 0, wz), rx=math.pi / 2)
    a.add("MI_Eikenbalk", drum, "zacht")
    pts = []                                                                                 # opgewonden touw
    for k in range(9 * 16 + 1):
        t = TAU * k / 16
        pts.append(V(wx + 0.088 * math.cos(t), -0.13 + 0.26 * k / (9 * 16), wz + 0.088 * math.sin(t)))
    a.add(ROPE, og.rope(pts, 0.012, strands=3, twist=90.0, sides=6), "zacht", uv="keep")
    for sy in (-1, 1):
        a.add("MI_IJzer", rod((wx, sy * 0.14, wz), (wx, sy * 0.3, wz), 0.016, 6), "zacht")
        ang = 0.6 if sy > 0 else 0.6 + math.pi
        e = V(wx + 0.32 * math.cos(ang), sy * 0.3, wz + 0.32 * math.sin(ang))
        a.add("MI_IJzer", rod((wx, sy * 0.3, wz), e, 0.013, 6), "zacht")
        balk(a, e, e + V(0, sy * 0.16, 0), 0.04, 0.04, "MI_Eiken", wob=0.2)
    # touw: trommel -> katrol 1 -> langs de giek -> katrol 2 -> omlaag naar de haak
    top1, r1 = V(0.45, 0, 3.32), 0.095
    seg = [V(wx - 0.09, 0, wz + 0.02), top1 + V(-r1, 0, 0)]
    arc = [top1 + V(-r1 * math.cos(math.pi * k / 6), 0, r1 * math.sin(math.pi * k / 6)) for k in range(4)]
    top2 = V(2.3, 0, 3.5)
    run = [top1 + V(0, 0, r1), top2 + V(0, 0, 0.095)]
    arc2 = [top2 + V(0.095 * math.sin(math.pi / 2 * k / 3), 0, 0.095 * math.cos(math.pi / 2 * k / 3)) for k in range(4)]
    down = [top2 + V(0.095, 0, -0.3 * k) for k in range(1, 8)]
    path = seg[:1] + [seg[0] + (seg[1] - seg[0]) * k / 8 for k in range(1, 8)] + arc + [run[0] + (run[1] - run[0]) * k / 8 for k in range(1, 8)] + arc2 + down
    a.add(ROPE, og.rope(path, 0.012, strands=3, twist=60.0, sides=6), "zacht", uv="keep")
    hz = down[-1].z
    hx = down[-1].x
    hook =[V(hx, 0, hz - 0.02), V(hx, 0, hz - 0.12)] + [V(hx - 0.05 + 0.05 * math.cos(math.pi * k / 8), 0, hz - 0.12 - 0.05 * math.sin(math.pi * k / 8))
                                                     for k in range(9)]
    a.add("MI_IJzer", mk.tube(hook, 0.012, 6), "zacht")
    a.ucx_box(-0.16, 0.16, -0.16, 0.16, 0.0, 4.0)
    a.ucx_box(-1.0, 1.0, -0.12, 0.12, 0.0, 0.2)
    a.ucx_box(-0.12, 0.12, -1.0, 1.0, 0.0, 0.2)
    a.done()


def steiger():
    a = Asset("SM_Erf_Steiger")
    rng = a.rng
    ys, yw = 0.55, -0.85
    xs = (-1.45, 1.45)
    levels = (1.8, 3.65, 5.5)
    for x in xs:
        stok(a, (x, ys, -0.35), (x + rng.uniform(-0.03, 0.03), ys + rng.uniform(-0.03, 0.03), 6.7), 0.075, 10, "MI_HoutGrijs")
        a.ucx_box(x - 0.08, x + 0.08, ys - 0.08, ys + 0.08, 0.0, 6.6)
    yl = ys + 0.14
    for z in levels + (6.4,):
        stok(a, (-1.75, yl, z), (1.75, yl, z + rng.uniform(-0.03, 0.03)), 0.06, 8, "MI_HoutGrijs")       # regel
        for x in xs:
            lash(a, (x, ys, z), (0, 0, 1), 0.075, length=0.16, turns=5)
            lash(a, (x + 0.12, yl, z), (1, 0, 0), 0.06, length=0.1, turns=3)
    for z in levels:
        zp = z + 0.06 + 0.05
        for x in (-1.25, 0.0, 1.25):                                                         # kortelingen naar de muur
            stok(a, (x, yl + 0.18, zp), (x + rng.uniform(-0.04, 0.04), yw, zp + rng.uniform(-0.02, 0.02)), 0.05, 8, "MI_HoutGrijs")
            lash(a, (x, yl, zp - 0.02), (0, 1, 0), 0.05, length=0.1, turns=3)
        zf = zp + 0.05 + 0.02
        y = yw + 0.06
        while y < yl + 0.05:                                                                 # vloer van planken
            w = rng.uniform(0.22, 0.3)
            balk(a, (-1.65 + rng.uniform(-0.05, 0.05), y + w / 2, zf), (1.65 + rng.uniform(-0.05, 0.05), y + w / 2, zf), w - 0.015, 0.04,
                 "MI_HoutGrijs", wob=0.4, up=(0, 0, 1))
            y += w
        a.ucx_box(-1.65, 1.65, yw + 0.06, yl + 0.05, zf - 0.02, zf + 0.02)
    # schoor over de voorkant
    stok(a, (-1.45, ys + 0.12, 0.1), (1.45, ys + 0.12, 5.3), 0.055, 8, "MI_HoutGrijs")
    lash(a, (-1.45, ys + 0.06, 0.4), (0, 0, 1), 0.075, length=0.12, turns=4)
    lash(a, (1.45, ys + 0.06, 5.2), (0, 0, 1), 0.075, length=0.12, turns=4)
    # ladder naar de eerste vloer
    ladder(a, (0.55, 1.55, 0.0), (0.55, yl + 0.04, levels[0] + 0.95), 0.5, 0.45, step=0.3)
    a.ucx(bm_hull([(0.55 + dx, y, z) for dx in (-0.3, 0.3) for y, z in ((1.6, 0.0), (1.48, 0.0), (yl, levels[0] + 0.95), (yl - 0.1, levels[0] + 0.95))]))
    a.done()


# --- hof / erf --------------------------------------------------------------------------------------------------------
def heg(name, L):
    a = Asset(name)
    H = 1.2
    wattle(a, (-L / 2, 0), (L / 2, 0), H, z0=0.07, spacing=0.4, stake_up=(0.0, 0.14))
    for k in range(2):                                                                       # getwijnde kroon
        pts = [V(x, 0.03 * math.cos(x * 9 + k * math.pi), H + 0.03 + 0.02 * math.sin(x * 9 + k * math.pi))
               for x in [-L / 2 - 0.04 + (L + 0.08) * i / int(L * 25) for i in range(int(L * 25) + 1)]]
        a.add("MI_Vlechtwerk", og.rope(pts, 0.02, strands=3, twist=40.0, sides=6), "zacht", uv="keep")
    a.ucx_box(-L / 2, L / 2, -0.07, 0.07, 0.0, H)
    a.done()


def hekje():
    a = Asset("SM_Erf_Hekje")
    rng = a.rng
    # 2026-12-01: was +-0,56 m met de horde 35 graden open. Het hekje telde niet mee voor de navmesh, dus de tuinvrouw liep
    # recht tegen een stijl en bleef staan. Nu breed genoeg (1,3 m) om het weer mee te laten tellen; de horde staat
    # 90 graden open naast de doorgang (setup_hattem_erven.py).
    PX = 0.72
    for s in (-1, 1):
        balk(a, (s * PX, 0.0, -0.4), (s * PX, 0.0, 1.35), 0.12, 0.12, "MI_Eiken", wob=0.5, up=(1, 0, 0))
        a.ucx_box(s * PX - 0.07, s * PX + 0.07, -0.07, 0.07, 0.0, 1.35)
    ang = math.radians(90)
    hinge = V(-0.61, 0.0, 0.0)
    d = V(math.cos(ang), math.sin(ang), 0.0)
    n = V(-math.sin(ang), math.cos(ang), 0.0)
    W, H = 1.22, 1.1
    a.ucx_box(hinge.x - 0.04, hinge.x + 0.04, 0.08, W, 0.05, H)
    for u in (0.03, 0.33, 0.62, 0.91, W - 0.03):                                                   # staanders van de horde
        stok(a, hinge + d * u + V(0, 0, 0.05), hinge + d * u + V(0, 0, H + 0.04), 0.022 if 0.1 < u < W - 0.1 else 0.028, 7, "MI_HoutGrijs")
    for r in range(17):
        z = 0.1 + r * 0.06
        pts = []
        for k in range(29):
            u = -0.02 + (W + 0.04) * k / 28
            ph = u / 0.3 * math.pi + r * math.pi
            pts.append(hinge + d * u + n * (0.026 * math.cos(ph)) + V(0, 0, z))
        a.add("MI_Vlechtwerk", og.rope(pts, 0.021 * rng.uniform(0.85, 1.1), strands=3, twist=40.0, sides=6), "zacht", uv="keep")
    for z in (0.25, 0.95):                                                                   # wilgen ringen als hengsel
        c = (V(-PX, 0, z) + hinge + d * 0.03) / 2
        ax = (hinge + d * 0.03 - V(-PX, 0, z))
        ax.z = 0
        r1 = ax.length / 2 + 0.07
        ax.normalize()
        side = V(-ax.y, ax.x, 0)
        ring = [c + ax * (r1 * math.cos(TAU * k / 16)) + side * (0.075 * math.sin(TAU * k / 16)) + V(0, 0, 0.012 * math.sin(TAU * k / 8))
                for k in range(16)]
        a.add("MI_Wilg", og.rope(ring, 0.009, strands=2, twist=60.0, sides=5, closed=True), "zacht", uv="keep")
    a.done()


def kippenren():
    a = Asset("SM_Erf_Kippenren")
    rng = a.rng
    X, Y, H = 1.5, 1.0, 0.9
    corners = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]
    for k in range(4):
        wattle(a, corners[k], corners[(k + 1) % 4], H, z0=0.06, spacing=0.42, row=0.062, rr=0.02, sr=0.026, amp=0.028,
               over=0.03, stake_up=(0.0, 0.1), ph0=k * 0.7)
    for k in range(4):
        x0, y0 = corners[k]
        x1, y1 = corners[(k + 1) % 4]
        a.ucx_box(min(x0, x1) - 0.05, max(x0, x1) + 0.05, min(y0, y1) - 0.05, max(y0, y1) + 0.05, 0.0, H)
    # hok op palen aan -X: x -1,38..-0,42, y -0,5..0,5, vloer op 0,6 m
    hx0, hx1, hy, fz = -1.38, -0.42, 0.5, 0.6
    for x in (hx0 + 0.04, hx1 - 0.04):
        for y in (-hy + 0.04, hy - 0.04):
            balk(a, (x, y, -0.25), (x, y, fz + (0.75 if y < 0 else 0.6)), 0.07, 0.07, "MI_HoutGrijs", wob=0.6, up=(1, 0, 0))
    for y in (-hy + 0.04, hy - 0.04):
        balk(a, (hx0, y, fz - 0.05), (hx1, y, fz - 0.05), 0.06, 0.06, "MI_HoutGrijs", wob=0.4, up=(0, 0, 1))
    for k in range(5):
        x = hx0 + (hx1 - hx0) * (k + 0.5) / 5
        balk(a, (x, -hy, fz), (x, hy, fz), (hx1 - hx0) / 5 - 0.008, 0.025, "MI_HoutGrijs", wob=0.3, up=(0, 0, 1))
    zt = lambda y: fz + 0.6 + 0.15 * (hy - y) / (2 * hy)                                    # hoger aan -Y
    hole = lambda s: (fz, fz + 0.32) if abs(s - 0.15) < 0.14 else None
    board_wall(a, "y", hx1 + 0.012, -hy, hy, fz, lambda s: zt(s), bw=0.16, t=0.02, face=1, battens=False, hole=hole)
    board_wall(a, "y", hx0 - 0.012, -hy, hy, fz, lambda s: zt(s), bw=0.16, t=0.02, face=-1, battens=False)
    for sy in (-1, 1):
        board_wall(a, "x", sy * (hy + 0.012), hx0 - 0.02, hx1 + 0.02, fz, lambda s, sy=sy: zt(sy * hy), bw=0.16, t=0.02, face=sy,
                   battens=False)
    plank_roof(a, hx0 - 0.12, hx1 + 0.12, -hy, zt(-hy), hy, zt(hy), over_b=0.12, over_f=0.15, rafters=False, bw=0.2, t=0.022,
               ucx=False)
    a.ucx_box(hx0 - 0.05, hx1 + 0.05, -hy - 0.05, hy + 0.05, 0.0, zt(-hy) + 0.05)
    # kippenladder: plank met latjes van het luikje (x = -0,42, y = 0,15) naar de grond
    p0, p1 = V(hx1 + 0.02, 0.15, fz + 0.01), V(hx1 + 0.75, 0.15, 0.0)
    balk(a, p1, p0, 0.2, 0.02, "MI_HoutGrijs", wob=0.3, up=(0.62, 0, 0.78))
    for k in range(1, 6):
        c = p1 + (p0 - p1) * (k / 6) + V(0.0, 0, 0.02)
        balk(a, c + V(0, -0.09, 0), c + V(0, 0.09, 0), 0.025, 0.015, "MI_HoutGrijs", wob=0.2, up=(0.62, 0, 0.78))
    a.add("MI_Stro", blob((-0.9, 0.0, -0.02), 0.65, 0.55, 0.05, seg=16, rings=5, amp=0.35, seed=7.0), "zacht")
    a.done()


def log_piece(a, sec, bark, ya, yb_, cell):
    """Blok brandhout langs Y (als kit_houses_1535.log_block, 90 graden gedraaid: hout-x -> wereld-y, hout-y -> -x).
    sec [(u, z)] tegen de klok in; ya/yb_(u, z) -> y van de achter-/voorkop."""
    n = len(sec)
    pu, pz, cu, cv, sc = cell
    groups = {SCHORS: bmesh.new(), "MI_Eikenbalk": bmesh.new(), KOPS: bmesh.new()}
    for i in range(n):
        (u0, z0), (u1, z1) = sec[i], sec[(i + 1) % n]
        bm = groups[SCHORS if bark[i] else "MI_Eikenbalk"]
        vs = [bm.verts.new((-u0, ya(u0, z0), z0)), bm.verts.new((-u1, ya(u1, z1), z1)),
              bm.verts.new((-u1, yb_(u1, z1), z1)), bm.verts.new((-u0, yb_(u0, z0), z0))]
        bm.faces.new(vs)
    bm = groups[KOPS]
    uv = bm.loops.layers.uv.verify()
    for fy, order in ((yb_, sec), (ya, list(reversed(sec)))):
        f = bm.faces.new([bm.verts.new((-u, fy(u, z), z)) for u, z in order])
        for loop, (u, z) in zip(f.loops, order):
            loop[uv].uv = (cu + (u - pu) * sc, cv + (z - pz) * sc)
    for mat, bm in groups.items():
        if bm.faces:
            a.add(mat, bm, "zacht" if mat == SCHORS else "plat", uv="keep" if mat == KOPS else "box")
        else:
            bm.free()


def houtstapel():
    """Brandhout tegen een muur: 2,5 m breed (X), 1,6 m hoog, blokken 0,42-0,5 m (Y); achterkant vlak op y = -0,25."""
    a = Asset("SM_Erf_Houtstapel")
    rng = a.rng
    W, Hs, YB = 2.5, 1.6, -0.25
    for y in (-0.15, 0.13):                                                                  # onderleggers
        balk(a, (-W / 2 - 0.05, y, 0.035), (W / 2 + 0.05, y, 0.035), 0.07, 0.07, "MI_HoutGrijs", wob=0.6, up=(0, 0, 1))
    z = 0.065
    while z < Hs - 0.12:
        u = -W / 2 + 0.01
        while u < W / 2 - 0.09:
            rad = rng.uniform(0.05, 0.08)
            a0 = rng.uniform(0, TAU)
            kind = rng.random()

            def arc(r0, t0, t1, segs):
                return [(r0 * (1 + rng.uniform(-0.035, 0.035)) * math.cos(t0 + (t1 - t0) * i / segs),
                         r0 * (1 + rng.uniform(-0.035, 0.035)) * math.sin(t0 + (t1 - t0) * i / segs)) for i in range(segs + 1)]
            if kind < 0.4:
                R = 1.5 * rad
                sec = [(0.0, 0.0)] + arc(R, a0, a0 + math.pi / 2, 7)
                bark = [False] + [True] * 7 + [False]
            elif kind < 0.75:
                R = 1.2 * rad
                sec = arc(R, a0, a0 + math.pi, 10)
                bark = [True] * 10 + [False]
            else:
                R = rad
                sec = arc(R, a0, a0 + TAU, 14)[:-1]
                bark = [True] * 14
            us = [q[0] for q in sec]
            zs = [q[1] for q in sec]
            du, dz = u - min(us), z - min(zs) + rng.uniform(-0.01, 0.0)
            if du + max(us) > W / 2:
                break
            sec = [(uu + du, zz + dz) for uu, zz in sec]
            y1 = YB + rng.uniform(0.42, 0.5)
            tb = (rng.uniform(-0.18, 0.18), rng.uniform(-0.18, 0.18))
            c = rng.randrange(4)
            cell = (du, dz, (c % 2 + 0.5) * KOPS_CELL, (c // 2 + 0.5) * KOPS_CELL, KOPS_DISC / R)
            log_piece(a, sec, bark, lambda uu, zz: YB,
                      lambda uu, zz, tb=tb, du=du, dz=dz, y1=y1: y1 + tb[0] * (uu - du) + tb[1] * (zz - dz), cell)
            u = du + max(us) + rng.uniform(0.003, 0.012)
        z += 0.135 + rng.uniform(-0.01, 0.01)
    top = z + 0.02
    for s in (-1, 1):                                                                        # staken
        x = s * (W / 2 + 0.035)
        for y in (-0.19, 0.15):
            balk(a, (x, y, -0.3), (x, y, top + 0.08), 0.055, 0.055, "MI_HoutGrijs", wob=0.6, up=(1, 0, 0))
    for k, x in enumerate((-0.62, 0.62)):                                                    # twee oude planken bovenop
        balk(a, (x - 0.66, -0.2, top + 0.01 + 0.04 * k), (x + 0.66, 0.3, top - 0.02 + 0.03 * k), 0.3, 0.025, "MI_HoutGrijs", wob=0.6,
             up=(0, 0.15, 1))
    a.ucx_box(-W / 2 - 0.07, W / 2 + 0.07, YB, YB + 0.5, 0.0, top)
    a.done()


def drape(a, xa, xb, zl, drop_f, drop_b, mat, amp=0.025, freq=11.0, seed=0.0):
    """Doek over de lijn: voor (+Y) drop_f, achter drop_b omlaag; zl(x) = hoogte van de lijn."""
    nx = max(3, int((xb - xa) / 0.035) + 1)
    grid = []
    for i in range(nx):
        x = xa + (xb - xa) * i / (nx - 1)
        z0 = zl(x)
        row = []
        nf = max(2, int(drop_f / 0.05))
        for k in range(nf):
            f = 1 - k / nf
            fold = amp * math.sin(x * freq + seed) * f ** 0.7 + 0.006 * noise.noise(V(x * 7, f * 3, seed))
            row.append((x + 0.01 * f * math.sin(x * 23 + seed), 0.012 + fold, z0 - drop_f * f + 0.01 * f * math.sin(x * 9 + seed)))
        for k in range(5):
            t = math.pi * k / 4
            row.append((x, 0.012 * math.cos(t), z0 + 0.012 * math.sin(t)))
        nb = max(2, int(drop_b / 0.05))
        for k in range(1, nb + 1):
            f = k / nb
            fold = amp * 0.7 * math.sin(x * freq * 0.9 + seed + 1.3) * f ** 0.7
            row.append((x, -0.012 - fold, z0 - drop_b * f))
        grid.append(row)
    a.add(mat, sheet(grid), "doek", uv="keep")


def waslijn():
    a = Asset("SM_Erf_Waslijn")
    rng = a.rng
    zh, sag = 1.93, 0.13
    zl = lambda x: zh - sag * (1 - (x / 2.0) ** 2)
    for s in (-1, 1):                                                                        # gaffelpalen
        x = s * 2.0
        stok(a, (x, 0, -0.35), (x - s * 0.03, 0, 1.9), 0.045, 9, "MI_HoutGrijs")
        for sy in (-1, 1):
            stok(a, (x - s * 0.03, 0, 1.86), (x - s * 0.03, sy * 0.1, 2.08), 0.022, 6, "MI_HoutGrijs")
        a.ucx_box(x - 0.06, x + 0.06, -0.06, 0.06, 0.0, 2.0)
    pts = [V(x, 0, zl(x)) for x in [-2.05 + 4.1 * k / 60 for k in range(61)]]
    a.add(ROPE, og.rope(pts, 0.007, strands=2, twist=80.0, sides=5), "zacht", uv="keep")
    for s in (-1, 1):
        lash(a, (s * 2.0 - s * 0.03, 0, zh - 0.02), (0, 0, 1), 0.045, length=0.06, turns=3, rr=0.006)
    drape(a, -1.75, -0.4, zl, 0.85, 0.6, "MI_Linnen", amp=0.03, freq=9.0, seed=1.0)          # laken
    drape(a, -0.15, 0.4, zl, 0.72, 0.7, "MI_Linnen", amp=0.02, freq=14.0, seed=2.0)          # hemd: lijf
    for xa, xb in ((-0.33, -0.17), (0.42, 0.58)):                                            # mouwen
        drape(a, xa, xb, lambda x: zl(x) - 0.02, 0.5, 0.05, "MI_Linnen", amp=0.012, freq=20.0, seed=xa)
    drape(a, 0.8, 1.2, zl, 0.42, 0.3, "MI_Kleed", amp=0.015, freq=16.0, seed=3.0)            # doeken
    drape(a, 1.35, 1.72, zl, 0.36, 0.36, "MI_Linnen", amp=0.012, freq=18.0, seed=4.0)
    # botsing op het wasgoed (2026-11-27, feedback 21: de speler liep door de doeken; alleen de palen hadden UCX). Een
    # dunne wand onder de lijn tot de onderkant van het laken; bewegen bij aanraken (doek/cloth) staat op de roadmap.
    a.ucx_box(-1.8, 1.75, -0.06, 0.06, zh - sag - 0.85, zh)
    a.done()


def putwip():
    a = Asset("SM_Erf_Putwip")
    rng = a.rng
    wx = -2.6
    # put: bakstenen schacht, zandstenen rand, water
    a.add("MI_Baksteen_Groot", revolve([(0.72, -0.3), (0.735, 0.35), (0.72, 0.78), (0.55, 0.78), (0.55, -1.6)], seg=28,
                                       cap_bottom=False, center=(wx, 0, 0)), "zacht", uv="keep")
    prof = [(0.52, 0.78), (0.77, 0.78), (0.77, 0.9), (0.52, 0.9)]
    a0 = rng.uniform(0, TAU)
    for k in range(8):
        t0 = a0 + TAU * k / 8 + 0.006
        t1 = a0 + TAU * (k + 1) / 8 - 0.006
        a.add("MI_Zandsteen", og.sweep_block(rng, prof, t0, t1, steps=4, center=(wx, 0, 0), wear=0.004), uv="box")
    # water op +0,15 m, 0,75 m onder de rand (feedback 23 "geen water in de put": het water lag op -1,0 m, maar het
    # landschap loopt door de put heen op maaiveldhoogte en dekte het af)
    a.add("MI_Pekel", disc((wx, 0), 0.56, 0.56, 0.15, seg=24), "zacht", uv="box")
    a.ucx(bm_hull([(wx + 0.77 * math.cos(TAU * k / 10), 0.77 * math.sin(TAU * k / 10), z) for k in range(10) for z in (0.0, 0.9)]))
    # gaffelpaal met pen
    px, pz = 1.0, 3.55
    balk(a, (px, 0, -0.5), (px, 0, 3.0), 0.26, 0.26, "MI_Eiken", wob=0.4, up=(1, 0, 0))
    for sy in (-1, 1):
        balk(a, (px, sy * 0.165, 2.75), (px, sy * 0.165, 3.78), 0.2, 0.07, "MI_Eiken", wob=0.3, up=(0, 1, 0))
        balk(a, (px, sy * 1.0, -0.1), (px, sy * 0.14, 1.7), 0.12, 0.12, "MI_Eiken", wob=0.5)                  # schoren
        a.add("MI_IJzer", og.nail(rng, (px, sy * 0.2, 2.88), n=(0, sy, 0), size=0.016), "zacht", uv="keep")
    a.add("MI_IJzer", rod((px, -0.24, pz), (px, 0.24, pz), 0.022, 8), "zacht")
    a.ucx_box(px - 0.15, px + 0.15, -0.22, 0.22, 0.0, 3.8)
    # wipboom: lang eind naar de put (omhoog), kort eind met kei
    th = math.radians(33)
    dl = V(-math.cos(th), 0, math.sin(th))
    piv = V(px, 0, pz)
    E = piv + dl * ((wx - px) / dl.x)
    S = piv - dl * 2.1
    a.add("MI_EikenbalkGrijs", og.pole(rng, S, E, 0.11, segs=10, taper=0.45, cut=0.02, bow=0.03), "zacht", uv="keep")
    kei = stone((S.x - 0.12, 0, S.z - 0.33), 0.26, 0.22, 0.2, 3.3, amp=0.22)
    a.add("MI_Zandsteen", kei, "zacht")
    c = V(S.x - 0.12, 0, S.z - 0.2)
    for ry in (0.0, 0.35):
        ring = [c + V(0.24 * math.sin(TAU * k / 18) * math.sin(ry), 0.26 * math.cos(TAU * k / 18), 0.0) +
                V(0, 0, 0.3 * math.sin(TAU * k / 18)) for k in range(18)]
        a.add(ROPE, og.rope(ring, 0.012, strands=3, twist=60.0, sides=5, closed=True), "zacht", uv="keep")
    # wipstok met haak en emmer
    zb = 1.22
    top = E + V(0, 0, -0.05)
    stok(a, top, (E.x, 0, zb + 0.28 + 0.2 + 0.06), 0.032, 8, "MI_HoutGrijs")
    a.add("MI_IJzer", mk.tube([V(E.x, 0, E.z + 0.08), V(E.x + 0.07, 0, E.z + 0.04), V(E.x + 0.06, 0, E.z - 0.06), V(E.x, 0, E.z - 0.07)],
                              0.012, 6), "zacht")
    hz = zb + 0.28 + 0.2
    a.add("MI_IJzer", mk.tube([V(E.x, 0, hz + 0.08), V(E.x, 0, hz - 0.01), V(E.x + 0.03, 0, hz - 0.03), V(E.x + 0.05, 0, hz)], 0.008, 6),
          "zacht")
    mk.emmer(a, E.x, 0.0, zb)
    a.done()


def afdak():
    a = Asset("SM_Erf_Afdak")
    yw, yf, zb, zf = -1.25, 1.0, 3.0, 2.2
    ym = yw + 0.09
    balk(a, (-2.1, ym, zb - 0.09), (2.1, ym, zb - 0.09), 0.18, 0.18, "MI_Eiken", wob=0.4, up=(0, 0, 1))      # muurplaat
    for x in (-1.6, 0.0, 1.6):                                                                             # muurhaken
        a.add("MI_IJzer", bm_box(x - 0.025, x + 0.025, yw, ym + 0.1, zb - 0.2, zb - 0.17))
        a.add("MI_IJzer", bm_box(x - 0.025, x + 0.025, ym + 0.09, ym + 0.1, zb - 0.2, zb - 0.02))
    for x in (-1.85, 1.85):
        post(a, x, yf, zf - 0.2, w=0.18)
        balk(a, (x, yf, zf - 0.75), (x - math.copysign(0.5, x), yf, zf - 0.2), 0.1, 0.1, "MI_Eiken", wob=0.5, up=(0, 1, 0))
        a.ucx_box(x - 0.11, x + 0.11, yf - 0.11, yf + 0.11, 0.0, zf - 0.2)
    balk(a, (-2.1, yf, zf - 0.1), (2.1, yf, zf - 0.1), 0.2, 0.2, "MI_Eiken", wob=0.4, up=(0, 0, 1))          # voorplaat
    _, n, P0, _ = plank_roof(a, -2.05, 2.05, ym, zb, yf, zf, over_b=0.08, over_f=0.35, rstep=0.7)
    a.done()


def mesthoop():
    a = Asset("SM_Erf_Mesthoop")
    rng = a.rng
    a.add("MI_Mest", blob((0, 0, -0.12), 1.4, 1.0, 0.82, seg=32, rings=14, amp=0.16, seed=4.4, flat=-0.15), "zacht")

    def surf(x, y):
        f = 1 - (x / 1.4) ** 2 - (y / 1.0) ** 2
        return -0.12 + 0.82 * math.sqrt(max(0.0, f))
    for k in range(260):                                                                     # strootjes
        t, r = rng.uniform(0, TAU), math.sqrt(rng.random()) * 0.95
        x, y = 1.4 * r * math.cos(t), 1.0 * r * math.sin(t)
        z = surf(x, y)
        if z < 0.02:
            continue
        b = rng.uniform(0, TAU)
        L = rng.uniform(0.1, 0.25)
        d = V(math.cos(b), math.sin(b), rng.uniform(-0.2, 0.3)) * L / 2
        a.add("MI_Stro", rod(V(x, y, z) - d, V(x, y, z) + d, 0.004, 3), "zacht")
    for k in range(14):                                                                      # plukken stro
        t, r = rng.uniform(0, TAU), rng.uniform(0.2, 0.85)
        x, y = 1.4 * r * math.cos(t), 1.0 * r * math.sin(t)
        a.add("MI_Stro", blob((x, y, surf(x, y) - 0.02), rng.uniform(0.12, 0.25), rng.uniform(0.08, 0.16), 0.04, seg=10, rings=5,
                              amp=0.4, seed=k * 1.3), "zacht")
    # mestvork in de hoop
    b0, b1 = V(0.35, -0.2, surf(0.35, -0.2) - 0.1), V(0.75, -0.75, 1.75)
    stok(a, b0 + (b1 - b0).normalized() * 0.08, b1, 0.017, 7, "MI_HoutGrijs")
    dd = (b0 - b1).normalized()
    side = dd.cross(V(0, 0, 1)).normalized()
    for k in (-1, 0, 1):
        a.add("MI_IJzer", rod(b0 + side * (k * 0.045) + dd * 0.02, b0 + side * (k * 0.06) + dd * 0.3, 0.006, 4), "zacht")
    a.add("MI_IJzer", rod(b0 - side * 0.06, b0 + side * 0.06, 0.008, 4), "zacht")
    a.ucx(bm_hull([(1.3 * math.cos(TAU * k / 10), 0.95 * math.sin(TAU * k / 10), 0.0) for k in range(10)] + [(0, 0, 0.6)]))
    a.done()


def regenton():
    a = Asset("SM_Erf_Regenton")
    rng = a.rng
    h, z0 = 0.85, 0.08
    rad = lambda z: 0.3 + 0.035 * math.sin(math.pi * min(max(z / h, 0.0), 1.0))
    for x in (-0.16, 0.16):
        balk(a, (x, -0.38, 0.04), (x, 0.38, 0.04), 0.1, 0.08, "MI_HoutGrijs", wob=0.6, up=(0, 0, 1))
    c = (0, 0, z0)
    a.add("MI_EikenbalkGrijs", og.staves(rng, rad, h, 20, t=0.022, top_jit=0.004, rows=6, center=c), "plat", uv="keep")
    a.add("MI_EikenbalkGrijs", og.board_disc(rng, rad(0.05) - 0.02, 0.05, 0.025, n=4, center=c), "plat", uv="keep")
    for z in (0.07, h * 0.5, h - 0.07):
        a.add("MI_IJzer", og.hoop(rng, rad, z, 0.035, th=0.004, tilt=0.006, seg=32, center=c), "plat", uv="keep")
    a.add("MI_Pekel", disc((0, 0), rad(h - 0.08) - 0.02, rad(h - 0.08) - 0.02, z0 + h - 0.08, seg=24), "zacht", uv="box")
    a.ucx(bm_hull([(0.34 * math.cos(TAU * k / 10), 0.34 * math.sin(TAU * k / 10), z) for k in range(10) for z in (0.0, z0 + h)]))
    a.done()


def korf(a, c, R, H, seed):
    """Strokorf: één gewonden strorol (schroeflijn langs een klokprofiel), dicht knopje bovenop, vlieggat naar +Y."""
    rng = random.Random(seed)
    prof = []
    for k in range(41):
        al = math.pi / 2 * k / 40
        prof.append((R * math.cos(al) ** 0.75, H * math.sin(al) ** 1.1))
    acc = [0.0]
    for k in range(1, len(prof)):
        acc.append(acc[-1] + math.dist(prof[k], prof[k - 1]))
    pitch, rr = 0.03, 0.017
    pts, th, s = [], rng.uniform(0, TAU), 0.0
    while s < acc[-1] - 0.03:
        k = max(i for i in range(len(acc)) if acc[i] <= s)
        k = min(k, len(prof) - 2)
        f = (s - acc[k]) / max(acc[k + 1] - acc[k], 1e-6)
        r = prof[k][0] + (prof[k + 1][0] - prof[k][0]) * f
        z = prof[k][1] + (prof[k + 1][1] - prof[k][1]) * f
        r *= 1 + 0.02 * noise.noise(V(math.cos(th) * 3, math.sin(th) * 3, z * 5 + seed))
        pts.append(V(c[0] + r * math.cos(th), c[1] + r * math.sin(th), c[2] + z + rr * 0.9))
        dth = 0.04 / max(r, 0.04)
        th += dth
        s += pitch * dth / TAU
    a.add("MI_Stro", og.rope(pts, rr, strands=4, twist=140.0, sides=6), "zacht", uv="keep")
    a.add("MI_Stro", blob((c[0], c[1], c[2] + H + 0.005), 0.05, 0.05, 0.03, seg=8, rings=5, amp=0.2, seed=seed), "zacht")
    a.add("MI_Mest", blob((c[0], c[1] + R * 0.95, c[2] + 0.015), 0.04, 0.015, 0.018, seg=8, rings=4), "zacht")   # vlieggat


def bijenschans():
    a = Asset("SM_Erf_Bijenschans")
    X, yb, yf, zb, zf = 1.05, -0.3, 0.3, 1.45, 1.72
    for x in (-X, X):
        for y, z in ((yb, zb), (yf, zf)):
            balk(a, (x, y, -0.35), (x, y, z - 0.12), 0.1, 0.1, "MI_Eiken", wob=0.5, up=(1, 0, 0))
    for y, z in ((yb, zb), (yf, zf)):
        balk(a, (-X - 0.1, y, z - 0.06), (X + 0.1, y, z - 0.06), 0.1, 0.12, "MI_Eiken", wob=0.4, up=(0, 0, 1))
    zl = lambda y: zb + (zf - zb) * (y - yb) / (yf - yb)
    board_wall(a, "x", yb - 0.065, -X - 0.05, X + 0.05, 0.02, lambda s: zb - 0.12, bw=0.22, t=0.025, face=-1)
    for sx in (-1, 1):
        board_wall(a, "y", sx * (X + 0.065), yb - 0.05, yf + 0.05, 0.02, lambda s: zl(s) - 0.13, bw=0.22, t=0.025, face=sx)
        balk(a, (sx * (X - 0.05), yb, 0.5), (sx * (X - 0.05), yf, 0.5), 0.05, 0.08, "MI_Eiken", wob=0.4, up=(0, 0, 1))
    balk(a, (0, yb + 0.05, -0.2), (0, yb + 0.05, 0.5), 0.08, 0.08, "MI_Eiken", wob=0.4, up=(1, 0, 0))     # middenpoot
    balk(a, (0, yf - 0.05, -0.2), (0, yf - 0.05, 0.5), 0.08, 0.08, "MI_Eiken", wob=0.4, up=(1, 0, 0))
    for y in (-0.15, 0.15):                                                                   # plank
        balk(a, (-X - 0.04, y, 0.56), (X + 0.04, y, 0.56), 0.29, 0.04, "MI_Eikenbalk", wob=0.3, up=(0, 0, 1))
    for k, x in enumerate((-0.75, -0.25, 0.25, 0.75)):
        korf(a, (x, 0.0, 0.58), 0.2, 0.36 + 0.02 * (k % 2), 10 + k)
    plank_roof(a, -X - 0.25, X + 0.25, yf, zf, yb, zb, over_b=0.35, over_f=0.15, rh=0.08, rstep=0.55, bw=0.22, t=0.025)
    a.ucx_box(-X - 0.1, X + 0.1, yb - 0.1, yf, 0.0, zf)
    a.done()


def varkenskot():
    a = Asset("SM_Erf_Varkenskot")
    rng = a.rng
    x0, x1, Y, zb, zf = -3.5, -0.5, 1.0, 1.65, 1.2
    zl = lambda y: zb + (zf - zb) * (y + Y) / (2 * Y)
    for x in (x0, -2.0, x1):
        for y in (-Y, Y):
            balk(a, (x, y, -0.4), (x, y, zl(y) - 0.1), 0.12, 0.12, "MI_Eiken", wob=0.5, up=(1, 0, 0))
    for y in (-Y, Y):
        balk(a, (x0 - 0.1, y, zl(y) - 0.05), (x1 + 0.1, y, zl(y) - 0.05), 0.12, 0.1, "MI_Eiken", wob=0.4, up=(0, 0, 1))
    for x in (x0, x1):
        balk(a, (x, -Y, 0.35), (x, Y, 0.35), 0.06, 0.1, "MI_HoutGrijs", wob=0.4, up=(0, 0, 1))
    for y in (-Y, Y):
        balk(a, (x0, y, 0.35), (x1, y, 0.35), 0.06, 0.1, "MI_HoutGrijs", wob=0.4, up=(0, 1, 0))
    t = 0.0825
    board_wall(a, "x", -Y - t, x0 - 0.06, x1 + 0.06, 0.0, lambda s: zl(-Y) - 0.02, face=-1)
    board_wall(a, "x", Y + t, x0 - 0.06, x1 + 0.06, 0.0, lambda s: zl(Y) - 0.02, face=1)
    board_wall(a, "y", x0 - t, -Y, Y, 0.0, lambda s: zl(s) - 0.02, face=-1)
    board_wall(a, "y", x1 + t, -Y, Y, 0.0, lambda s: zl(s) - 0.02, face=1,
               hole=lambda s: (0.0, 0.85) if abs(s) < 0.32 else None)
    balk(a, (x1 + 0.06, -0.36, 0.9), (x1 + 0.06, 0.36, 0.9), 0.1, 0.08, "MI_HoutGrijs", wob=0.3, up=(0, 0, 1))   # latei
    plank_roof(a, x0 - 0.2, x1 + 0.2, -Y, zl(-Y), Y, zl(Y), over_b=0.2, over_f=0.3, rh=0.1)
    for x, y0_, y1_ in ((x0, -Y - 0.1, Y + 0.1), (x1, -Y - 0.1, -0.32), (x1, 0.32, Y + 0.1)):
        a.ucx_box(x - 0.11, x + 0.11, y0_, y1_, 0.0, zf)
    a.ucx_box(x0 - 0.1, x1 + 0.1, -Y - 0.11, -Y + 0.05, 0.0, zb)
    a.ucx_box(x0 - 0.1, x1 + 0.1, Y - 0.05, Y + 0.11, 0.0, zf)
    # ren: planken hek 1,0 m, x -0,5..3,5, y -1,5..1,5, hek in de +X-zijde
    X1, Yp, Hh = 3.5, 1.5, 1.0
    runs = [((x1, -Yp), (X1, -Yp)), ((x1, Yp), (X1, Yp)), ((X1, -Yp), (X1, -0.48)), ((X1, 0.48), (X1, Yp)),
            ((x1, -Yp), (x1, -Y)), ((x1, Y), (x1, Yp))]
    posts = {(x1, -Yp), (x1, Yp), (X1, -Yp), (X1, Yp), (X1, -0.48), (X1, 0.48), (1.33, -Yp), (2.17, -Yp), (1.33, Yp), (2.17, Yp),
             (0.42, -Yp), (0.42, Yp)}
    for (px, py) in posts:
        balk(a, (px, py, -0.4), (px + rng.uniform(-0.01, 0.01), py, Hh + 0.08), 0.1, 0.1, "MI_HoutGrijs", wob=0.6, up=(1, 0, 0))
    for (ax, ay), (bx, by) in runs:
        horiz = abs(by - ay) < 1e-6
        off = 0.065 * (1 if (horiz and ay > 0) or (not horiz and ax > 0) else -1)
        for z in (0.18, 0.43, 0.68, 0.93):
            p0 = (ax, ay + off, z) if horiz else (ax + off, ay, z)
            p1 = (bx, by + off, z) if horiz else (bx + off, by, z)
            balk(a, p0, p1, 0.15, 0.03, "MI_HoutGrijs", wob=0.5, up=(0, 1, 0) if horiz else (1, 0, 0))
        a.ucx_box(min(ax, bx) - 0.05, max(ax, bx) + 0.05, min(ay, by) - 0.08, max(ay, by) + 0.08, 0.0, Hh)
    # hek: scharnier op (3,5; -0,45), 25 graden open naar +X
    ang = math.radians(25)
    hinge = V(X1 + 0.065, -0.44, 0.0)
    d = V(math.sin(ang), math.cos(ang), 0.0)
    nn = V(math.cos(ang), -math.sin(ang), 0.0)
    for z in (0.18, 0.45, 0.72, 0.95):
        balk(a, hinge + d * 0.02 + V(0, 0, z), hinge + d * 0.88 + V(0, 0, z), 0.14, 0.03, "MI_HoutGrijs", wob=0.4,
             up=tuple(nn))
    for u in (0.05, 0.85):
        balk(a, hinge + d * u + nn * 0.03 + V(0, 0, 0.1), hinge + d * u + nn * 0.03 + V(0, 0, 1.02), 0.08, 0.03, "MI_HoutGrijs",
             wob=0.3, up=tuple(nn))
    balk(a, hinge + d * 0.08 + nn * 0.03 + V(0, 0, 0.2), hinge + d * 0.82 + nn * 0.03 + V(0, 0, 0.92), 0.08, 0.03, "MI_HoutGrijs",
         wob=0.3, up=tuple(nn))
    for z in (0.25, 0.85):
        a.add("MI_IJzer", bm_box(X1 - 0.02, X1 + 0.12, -0.5, -0.4, z - 0.02, z + 0.02))
    a.done()


def trog():
    """Uitgeholde stam: gesloten mesh (ringen langs X: bolle onderkant + uitgehakte kom), daarna per materiaal."""
    a = Asset("SM_Erf_Trog")
    rng = a.rng
    L, R = 1.5, 0.24
    zc = R - 0.03
    ztop = zc + 0.13
    phi0 = math.asin((ztop - zc) / R)
    K, B = 20, 14
    w_out, w_in, depth = R * math.cos(phi0), 0.15, 0.17
    xs = [-0.75, -0.65, -0.56, -0.3, 0.0, 0.3, 0.56, 0.65, 0.75]
    fd = lambda x: 0.0 if abs(x) >= 0.64 else (0.75 if abs(x) > 0.5 else 1.0)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.verify()
    rings, us = [], []
    for x in xs:
        Ri = R * (1 + 0.03 * math.sin(x * 5.0 + 1.0))
        ring, pts = [], []
        for k in range(K):
            ph = phi0 - (math.pi + 2 * phi0) * k / (K - 1)
            y, z = Ri * math.cos(ph), zc + Ri * math.sin(ph)
            if k in (0, K - 1):
                z = ztop
            pts.append((y, z))
        f = fd(x)
        for k in range(B):
            tt = math.pi * k / (B - 1)
            pts.append((-w_in * math.cos(tt), ztop - depth * f * max(0.0, math.sin(tt)) ** 0.8))
        ring = [bm.verts.new((x, y, z)) for y, z in pts]
        rings.append(ring)
        if not us:
            acc = [0.0]
            for k in range(1, len(pts) + 1):
                acc.append(acc[-1] + math.dist(pts[k % len(pts)], pts[k - 1]))
            us = acc
    M = K + B
    tags = []
    for i in range(len(xs) - 1):
        for m in range(M):
            mm = (m + 1) % M
            f = bm.faces.new((rings[i][m], rings[i][mm], rings[i + 1][mm], rings[i + 1][m]))
            for loop, (uu, vv) in zip(f.loops, ((us[m], xs[i]), (us[m + 1], xs[i]), (us[m + 1], xs[i + 1]), (us[m], xs[i + 1]))):
                loop[uvl].uv = (uu * 0.6, vv)
            tags.append("buiten" if m < K - 1 else "binnen")
    sc = KOPS_DISC / R
    for ring in (rings[0], rings[-1]):
        f = bm.faces.new(ring)
        for loop in f.loops:
            loop[uvl].uv = (0.25 + loop.vert.co.y * sc, 0.25 + (loop.vert.co.z - zc) * sc)
        tags.append("kop")
    add_tagged(a, bm, tags, {"buiten": ("MI_EikenbalkGrijs", "zacht", "keep"), "binnen": ("MI_Eikenbalk", "zacht", "keep"),
                             "kop": (KOPS, "plat", "keep")})
    a.add("MI_Pekel", disc((0, 0), 0.48, 0.12, ztop - depth * 0.62, seg=24), "zacht", uv="box")
    a.ucx_box(-L / 2, L / 2, -R, R, 0.0, ztop)
    a.done()


def bed(name, crop):
    a = Asset(name)
    rng = a.rng
    X, Y = 2.0, 0.6
    xi, yi = X - 0.03, Y - 0.03

    def h(x, y):
        e = min((xi - abs(x)) / 0.25, (yi - abs(y)) / 0.2, 1.0)
        return 0.12 + 0.08 * math.sin(math.pi / 2 * max(e, 0.0)) + 0.012 * noise.noise(V(x * 4, y * 4, 2.0)) + \
            0.006 * noise.noise(V(x * 15, y * 15, 5.0))

    def P(i, j):
        x, y = -xi + 2 * xi * i / 48, -yi + 2 * yi * j / 14
        return (x, y, h(x, y))
    a.add("MI_Graf", og.grid_surface(P, 48, 14, closed_u=False, uv=lambda i, j: P(i, j)[:2]), "zacht", uv="keep")
    corners = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]
    for k in range(4):                                                                        # lage vlechtrand
        wattle(a, corners[k], corners[(k + 1) % 4], 0.26, z0=0.03, spacing=0.36, row=0.045, rr=0.018, sr=0.022, amp=0.022,
               over=0.02, stake_up=(0.0, 0.05), ph0=k, stake_down=0.2)
    if crop == "kool":
        for y in (-0.36, 0.0, 0.36):
            for k in range(8):
                x = -1.6 + k * 0.457 + rng.uniform(-0.04, 0.04)
                yy = y + rng.uniform(-0.03, 0.03)
                koolplant(a, (x, yy, h(x, yy)), rng.uniform(0.1, 0.13), rng.uniform(0, 50))
    else:
        for y in (-0.36, -0.14):                                                              # prei
            x = -1.75
            while x < 1.78:
                prei(a, (x, y + rng.uniform(-0.02, 0.02), h(x, y)), rng)
                x += rng.uniform(0.17, 0.21)
        for y in (0.14, 0.36):                                                                # uien
            x = -1.78
            while x < 1.8:
                c = (x, y + rng.uniform(-0.02, 0.02), 0.0)
                ui_plant(a, (c[0], c[1], h(c[0], c[1])), rng)
                x += rng.uniform(0.1, 0.13)
    a.ucx_box(-X - 0.04, X + 0.04, -Y - 0.04, Y + 0.04, 0.0, 0.26)
    a.done()


def koolplant(a, c, r, seed):
    a.add("MI_Kool", blob((c[0], c[1], c[2] + r * 0.75), r, r, r * 0.88, seg=12, rings=8, amp=0.1, seed=seed), "zacht")
    for k in range(7):
        t = TAU * k / 7 + seed
        lr = r * (1.1 + 0.15 * math.sin(seed + k))
        leaf = blob((0, 0, 0), lr, lr * 0.75, 0.012, seg=10, rings=5, amp=0.15, seed=seed + k)
        xf(leaf, (c[0] + r * 1.0 * math.cos(t), c[1] + r * 1.0 * math.sin(t), c[2] + r * 0.35), rz=t, ry=-0.55 - 0.2 * (k % 2))
        a.add("MI_Kool", leaf, "zacht")


def prei(a, c, rng):
    a.add("MI_Raap", rod((c[0], c[1], c[2] - 0.02), (c[0], c[1], c[2] + 0.16), 0.017, 8), "zacht")
    fan = rng.uniform(0, math.pi)
    for k in range(6):
        side = 1 if k % 2 else -1
        al = 0.15 + 0.12 * k
        phi = fan + (0 if side > 0 else math.pi)
        base = V(c[0], c[1], c[2] + 0.14 + 0.015 * k)
        for seg_, (ln, al2) in enumerate(((0.16, al), (0.14, al + 0.5 + 0.1 * k))):
            dvec = V(math.cos(phi) * math.sin(al2), math.sin(phi) * math.sin(al2), math.cos(al2))
            leaf = blob((0, 0, 0), ln / 2, 0.024, 0.004, seg=6, rings=4, amp=0.05, seed=k + seg_)
            xf(leaf, base + dvec * (ln / 2), rz=phi, ry=-(math.pi / 2 - al2))
            a.add("MI_Kruid", leaf, "zacht")
            base = base + dvec * (ln * 0.92)


def ui_plant(a, c, rng):
    r = rng.uniform(0.03, 0.042)
    a.add("MI_Ui", blob((c[0], c[1], c[2] + r * 0.3), r, r, r * 0.95, seg=10, rings=7, amp=0.06, seed=rng.random() * 9,
                        top_pull=0.6), "zacht")
    for k in range(3):
        t = rng.uniform(0, TAU)
        b = V(c[0], c[1], c[2] + r * 1.1)
        m = b + V(0.04 * math.cos(t), 0.04 * math.sin(t), 0.16)
        e = m + V(0.12 * math.cos(t), 0.12 * math.sin(t), rng.uniform(-0.02, 0.06))
        a.add("MI_Kruid", mk.tube([b, m, e], 0.004, 5), "zacht")


def bonenstokken():
    a = Asset("SM_Erf_Bonenstokken")
    rng = a.rng
    a.add("MI_Graf", blob((0, 0, -0.08), 1.95, 0.45, 0.16, seg=28, rings=8, amp=0.1, seed=1.0, flat=-0.1), "zacht")
    poles = []
    for k in range(6):
        x = -1.5 + k * 0.6 + rng.uniform(-0.04, 0.04)
        for s in (-1, 1):
            p0 = V(x + rng.uniform(-0.03, 0.03), s * 0.36, -0.25)
            p1 = V(x + rng.uniform(-0.05, 0.05), -s * 0.12, 2.1 + rng.uniform(-0.08, 0.08))
            stok(a, p0, p1, 0.022, 7, "MI_HoutGrijs")
            poles.append((p0, p1))
    stok(a, (-1.85, 0, 1.6), (1.85, 0.0, 1.58), 0.025, 7, "MI_HoutGrijs")                       # nokstaak
    for p0, p1 in poles:                                                                         # ranken + blad
        d = (p1 - p0).normalized()
        s_ = d.orthogonal().normalized()
        u_ = d.cross(s_)
        L = (p1 - p0).length
        t0 = rng.uniform(0, TAU)
        top = rng.uniform(1.6, 2.1)
        pts = []
        n = 50
        for k in range(n + 1):
            f = k / n
            dist = 0.25 + (top - 0.1) * f
            th = t0 + 5 * TAU * f
            pts.append(p0 + d * dist + (s_ * math.cos(th) + u_ * math.sin(th)) * 0.028)
        a.add("MI_Kruid", mk.tube(pts, 0.004, 4), "zacht")
        # 2026-11-28 (feedback 2026-11-26 (51) "bonenrek oogt kaal"): blad 8-12 cm (was 4-6) en om de 2 punten (was 3)
        for k in range(2, n + 1, 2):
            p = pts[k]
            for j in range(3):                                                                   # drietallig blad
                ang = rng.uniform(0, TAU)
                leaf = blob((0, 0, 0), rng.uniform(0.08, 0.12), 0.06, 0.003, seg=6, rings=4, amp=0.12, seed=k + j)
                off = V(math.cos(ang), math.sin(ang), 0) * rng.uniform(0.07, 0.11)
                xf(leaf, p + off, rz=ang, ry=rng.uniform(-0.6, 0.3), rx=rng.uniform(-0.4, 0.4))
                a.add("MI_Kool", leaf, "zacht")
            if k % 6 == 2:                                                                       # peul
                pod = blob((0, 0, 0), 0.006, 0.008, 0.06, seg=6, rings=5, seed=k)
                xf(pod, p + V(0, 0, -0.07), ry=rng.uniform(-0.2, 0.2))
                a.add("MI_Kool", pod, "zacht")
    a.ucx_box(-1.85, 1.85, -0.4, 0.4, 0.0, 2.1)
    a.done()


def ladder_boom():
    a = Asset("SM_Erf_Ladder_Boom")
    ladder(a, (0, 0, 0), (0, 0, 3.5), 0.62, 0.26, side=(1, 0, 0), step=0.29, rr=0.035, rung=0.018)
    a.ucx(bm_hull([(x, y, z) for y in (-0.04, 0.04) for x, z in ((-0.35, 0.0), (0.35, 0.0), (-0.16, 3.5), (0.16, 3.5))]))
    a.done()


def fruitmand():
    a = Asset("SM_Erf_Fruitmand")
    h = mk.mand(a, r0=0.2, r1=0.27, h=0.3, seed=3)
    rng = random.Random(21)
    for k in range(20):
        t, rr = rng.uniform(0, TAU), 0.21 * math.sqrt(rng.random())
        mk.appel(a, (rr * math.cos(t), rr * math.sin(t), h - 0.02 + 0.07 * (1 - rr / 0.21) + rng.uniform(-0.01, 0.01)),
                 rng.uniform(0.035, 0.045), k * 1.7)
    a.add("MI_Vlechtwerk", revolve([(0.26, h - 0.06), (0.0001, h - 0.06)], seg=24, cap_bottom=False), "zacht", uv="keep")
    for k, (x, y) in enumerate(((0.42, 0.1), (0.36, -0.22), (-0.15, 0.4))):
        mk.appel(a, (x, y, 0.036), 0.04, 30 + k * 2.3)
    a.ucx(bm_hull([(0.28 * math.cos(t), 0.28 * math.sin(t), z) for t in [TAU * k / 8 for k in range(8)] for z in (0, 0.36)]))
    a.done()


def tri_report():
    dg = bpy.context.evaluated_depsgraph_get()
    rows = []
    for c in bpy.data.collections:
        if not c.name.startswith("SM_"):
            continue
        n = 0
        for o in c.objects:
            if o.type != "MESH" or o.name.startswith("UCX_"):
                continue
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            me.calc_loop_triangles()
            n += len(me.loop_triangles)
            ev.to_mesh_clear()
        rows.append((c.name, n))
    for name, n in rows:
        print(f"[EW]   {name}: {n} driehoeken (met modifiers)")


def build():
    reset_scene()
    for nm, dd in MAT_DEFS.items():
        mk.MATS[nm] = mk.pbr(nm, *dd)
    loods()
    balkstapel()
    steenstapel()
    leistapel()
    kalkkuip()
    mortelbak()
    zaagbok()
    kraan()
    steiger()
    heg("SM_Erf_Heg_2m", 2.0)
    heg("SM_Erf_Heg_4m", 4.0)
    hekje()
    kippenren()
    houtstapel()
    waslijn()
    putwip()
    afdak()
    mesthoop()
    regenton()
    bijenschans()
    varkenskot()
    trog()
    bed("SM_Erf_Bed_A", "kool")
    bed("SM_Erf_Bed_B", "prei")
    bonenstokken()
    ladder_boom()
    fruitmand()
    tri_report()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    print(f"[EW] erf -> {OUT} ({len([c for c in bpy.data.collections if c.name.startswith('SM_')])} assets)")


if __name__ == "__main__":
    build()
