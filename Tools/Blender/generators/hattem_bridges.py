"""Genereert Art/Blender/Era1500/Architecture/Hattem_Bruggen.blend: bruggen en beschoeiing rond de gracht van Hattem (1535).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/hattem_bridges.py [-- --out pad.blend] [--only SM_x,SM_y]
Eerst:    python Tools/Terrain/build_hattem_bridges.py  (bridges.json: lengte, dekhoogtes, grondprofiel per brug)

Bronnen en keuzes: zie de docstring van Tools/Terrain/build_hattem_bridges.py. Kort:
- houten **jukbrug**: jukken (3 eiken palen + kesp + schoren) om de ~4,5 m, vier langsliggers, dwarse dekplanken,
  leuning met schoren, landhoofden van planken tussen palen (beschoeiing);
- **ophaalbrug** (soort "ophaal"): het eerste vak aan de stadskant is een beweegbaar val (klep) met een **galg** (twee
  staanders + bovenregel) en een **balans** (twee balken met kettingen), dicht/neergelaten (later animeerbaar: SOCKET_Val);
- **sluisbrug** (soort "sluis"): bakstenen dam op een tufstenen voet met een doorvaart van 6 m onder een segmentboog met
  zandstenen boogrand; in de doorvaart een drempel met **schotbalken** (houdt het grachtpeil 1,7 m vast) en een houten
  stortbed naar de Streng (0,5 m); weg met borstweringen erover.
- SM_Beschoeiing_4m: oeverbeschoeiing van 4 m (palen om de meter, planken aan de landkant, gording), draaipunt op het
  waterpeil, lokaal +Y = waterkant.
Lokaal (bruggen): X = over het water (A = -X = stadskant), Y = dwars, Z = omhoog; draaipunt = midden, z = gemiddelde van de
dekhoogtes aan de uiteinden (sluis: z = dek). Afwerking zoals hattem_walls.py (Bevel + Weighted Normal, 'Verwering', UCX).
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hattem_walls as hw  # noqa: E402
from hattem_walls import Part, finish, new_asset, BRICK, TUF, STONE, OAK, IRON, clamp, smooth  # noqa: E402
from scale_refs import reset_scene, material  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "Art/Terrain/Hattem_1535/bridges.json"
OUT = ROOT / "Art/Blender/Era1500/Architecture/Hattem_Bruggen.blend"

DECK_W = 3.2               # m: breedte tussen de leuningen (een kar kan erover)
BENT_STEP = 4.5            # m tussen de jukken
PILE_R = 0.15


def cyl(p, mat, a, b, r, segs=8):
    a, b = Vector(a), Vector(b)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=d.length)
    rot = d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    from mathutils import Matrix
    bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation((a + b) / 2) @ rot)
    p.add(mat, bm)


def bridge_weather(level, age=0.6):
    def fn(co, n, mat):
        x, y, z = co
        # R: vuil + natte zone rond de waterlijn; G: algen/mos net boven het water en op horizontale planken
        dz = z - level
        r = 0.6 * (1.0 - smooth(-0.2, 0.9, dz)) if dz > -0.3 else 0.75
        g = 0.55 * (1.0 - smooth(0.0, 0.7, abs(dz))) + (0.15 if n.z > 0.6 else 0.0)
        if mat in (BRICK, TUF):
            g += 0.2 * (1.0 - smooth(-0.5, 1.5, dz))
        if mat == IRON:
            r, g = 0.3, 0.0
        return (clamp(r), clamp(g), 0.0, age)
    return fn


# --- houten jukbrug (met of zonder ophaalbrug) --------------------------------------------------------
def wooden_bridge(b, offset):
    coll = new_asset(b["asset"], offset)
    p = Part()
    L = b["length"]
    xa, xb = -L / 2, L / 2
    za, zb = b["z_a"], b["z_b"]
    prof = b["profile"]
    level = b["level"]

    def deck(x):                       # bovenkant dek
        return za + (zb - za) * (x - xa) / (xb - xa) + 0.05

    def bed(x):                        # maaiveld/bodem onder x
        best = min(prof, key=lambda q: abs(q[0] - x))
        return best[1]
    hw_ = DECK_W / 2
    # langsliggers (4) en dekplanken (dwars)
    for y in (-1.45, -0.5, 0.5, 1.45):
        p.beam(OAK, (xa + 0.1, y, deck(xa) - 0.2), (xb - 0.1, y, deck(xb) - 0.2), 0.22, 0.28)
    val = b["kind"] == "ophaal"
    val_x0, val_x1 = xa + 1.2, xa + 1.2 + 4.2                 # klep aan de stadskant (tussen landhoofd en eerste juk)
    x = xa + 0.05
    while x < xb - 0.05:
        x1 = min(x + 0.26, xb - 0.05)
        if x1 - x > 0.08:
            zc = deck((x + x1) / 2)
            p.box(OAK, x, x1, -hw_ - 0.15, hw_ + 0.15, zc - 0.07, zc)
        x = x1 + 0.025
    # jukken
    span = xb - xa - 2.4
    n_b = max(1, int(round(span / BENT_STEP)))
    bents = [xa + 1.2 + span * (k + 1) / (n_b + 1) for k in range(n_b)]
    if val:                                                   # eerste juk draagt de klep en de galg
        rest = xb - 1.2 - val_x1
        n2 = max(0, int(round(rest / BENT_STEP)) - 1)
        bents = [val_x1] + [val_x1 + rest * (k + 1) / (n2 + 1) for k in range(n2)]
    for bx in bents:
        zt = deck(bx) - 0.34
        zbed = bed(bx) - 1.2
        if zt - zbed < 0.6:
            continue
        for y in (-1.35, 0.0, 1.35):
            cyl(p, OAK, (bx, y, zbed), (bx, y, zt), PILE_R)
            p.ucx.append([(bx + dx, y + dy, z) for dx in (-PILE_R, PILE_R) for dy in (-PILE_R, PILE_R) for z in (zbed, zt)])
        p.box(OAK, bx - 0.14, bx + 0.14, -1.8, 1.8, zt, zt + 0.26)                     # kesp
        if zt - max(bed(bx), level - 0.3) > 1.2:                                       # schoren (kruis) tussen de palen
            zl = max(bed(bx), level - 0.2) + 0.2
            for s in (-1, 1):
                p.beam(OAK, (bx + 0.17, -1.35 * s, zl), (bx + 0.17, 0.0, zt - 0.1), 0.12, 0.08)
    # leuningen: staanders om de ~2,2 m, handregel, knieschoren naar buiten
    n_p = max(2, int(round((xb - xa) / 2.2)))
    for s in (-1, 1):
        y = s * (hw_ + 0.1)
        posts = [xa + 0.3 + (xb - xa - 0.6) * k / n_p for k in range(n_p + 1)]
        for px in posts:
            if val and val_x0 - 0.1 < px < val_x1 + 0.1:
                continue                                    # boven de klep geen staanders (die moet omhoog kunnen)
            z0 = deck(px) - 0.25
            p.box(OAK, px - 0.07, px + 0.07, y - 0.07, y + 0.07, z0, deck(px) + 1.05)
            p.beam(OAK, (px, y + s * 0.05, deck(px) + 0.35), (px, y + s * 0.45, deck(px) - 0.3), 0.08, 0.08)
        segs = [(xa + 0.3, xb - 0.3)] if not val else [(xa + 0.3, val_x0 - 0.1), (val_x1 + 0.1, xb - 0.3)]
        for s0, s1 in segs:
            if s1 - s0 > 0.3:
                p.beam(OAK, (s0, y, deck(s0) + 1.0), (s1, y, deck(s1) + 1.0), 0.12, 0.1)
                p.beam(OAK, (s0, y, deck(s0) + 0.5), (s1, y, deck(s1) + 0.5), 0.07, 0.07)
                p.ucx.append([(xx, y + dy, deck(xx) + dz) for xx in (s0, s1) for dy in (-0.08, 0.08) for dz in (0.0, 1.1)])
    # landhoofden: palenrij + planken tot onder het dek, met vleugels schuin de oever in
    for xe, sgn in ((xa + 0.6, 1), (xb - 0.6, -1)):
        zt = deck(xe) - 0.3
        zlo = min(bed(xe), level) - 0.8
        for y in [-2.0 + 0.5 * k for k in range(9)]:
            cyl(p, OAK, (xe, y, zlo), (xe, y, zt + 0.05), 0.1, 6)
        z = zlo + 0.3
        while z < zt:
            p.box(OAK, xe + sgn * 0.1, xe + sgn * 0.15, -2.05, 2.05, z, min(z + 0.22, zt))
            z += 0.24
    # ophaalbrug: galg + balans + kettingen aan de klep
    if val:
        gx = val_x1 + 0.3                                 # galg staat op het eerste vaste juk
        zg = deck(gx)
        for y in (-hw_ - 0.25, hw_ + 0.25):
            p.box(OAK, gx - 0.15, gx + 0.15, y - 0.15, y + 0.15, zg - 0.5, zg + 5.6)
            p.beam(OAK, (gx + 1.2, y, zg), (gx, y, zg + 2.2), 0.15, 0.15)             # schoor achter de staander
        p.box(OAK, gx - 0.17, gx + 0.17, -hw_ - 0.5, hw_ + 0.5, zg + 5.6, zg + 5.92)   # bovenregel (as van de balans)
        bal_len = (val_x1 - val_x0) + 0.8
        for y in (-hw_ - 0.05, hw_ + 0.05):
            # balans in rust: iets schuin, voorste eind boven de klepkop, achterste eind (met contragewicht) omhoog
            a = (gx - bal_len, y, zg + 4.9)
            bb = (gx + 3.0, y, zg + 6.6)
            p.beam(OAK, a, bb, 0.2, 0.22)
            p.box(OAK, gx + 2.2, gx + 3.1, y - 0.25, y + 0.25, zg + 6.0, zg + 6.6)   # contragewicht (kist)
            # ketting (ijzeren staaf) naar de kop van de klep
            cyl(p, IRON, (val_x0 + 0.2, y, deck(val_x0) + 0.05), (gx - bal_len + 0.1, y, zg + 4.85), 0.025, 6)
        for y in (-hw_, hw_):                              # klep: zware randbalken, iets losser van het vaste dek
            p.beam(OAK, (val_x0, y, deck(val_x0) - 0.12), (val_x1 - 0.05, y, deck(val_x1) - 0.12), 0.18, 0.2)
        e = bpy.data.objects.new("SOCKET_Val", None)
        e.location = Vector((val_x1, 0.0, deck(val_x1))) + offset
        e.empty_display_size = 0.5
        coll.objects.link(e)
    # collision: dek als convexe strook per ~5 m (helt mee), landhoofden
    n_c = max(1, int(math.ceil((xb - xa) / 5.0)))
    for k in range(n_c):
        x0 = xa + (xb - xa) * k / n_c
        x1 = xa + (xb - xa) * (k + 1) / n_c
        p.ucx.append([(xx, yy, deck(xx) + dz) for xx in (x0, x1) for yy in (-hw_ - 0.15, hw_ + 0.15) for dz in (-0.35, 0.0)])
    finish(p, coll, bridge_weather(level), (level - 0.3, level, level + 0.4, level + 1.0), offset=offset)
    return coll


# --- sluisbrug -----------------------------------------------------------------------------------------
def sluice_bridge(b, offset):
    coll = new_asset(b["asset"], offset)
    p = Part()
    half_x = b["length"] / 2                      # langs het dek
    ph = b["pass_half"]                           # doorvaart halve breedte (langs X)
    hl = b["half_len"]                            # landhoofd halve dikte (langs Y = stroom)
    sill = b["sill_z"]
    lu, ld = b["level_up"], b["level_down"]
    z_bot = ld - 2.0                              # fundering onder de Streng-bodem
    za, zb = b.get("z_a", 0.0), b.get("z_b", 0.0)  # dek helt van oever naar oever (draaipunt = midden)

    def deck(x):
        return za + (zb - za) * (x + half_x) / (2 * half_x)
    spring, crown = sill + 0.35, -0.25            # boog: aanzet net boven de drempel, kruin 0,25 m onder het dek
    # landhoofden (dam) aan weerszijden van de doorvaart, licht taps (talud) met tufstenen voet
    for s in (-1, 1):
        x0, x1 = sorted((s * ph, s * (half_x - 3.0)))
        p.hull(BRICK, [(x, y, z) for x in (x0, x1) for y, z in ((-hl - 0.25, z_bot + 1.6), (-hl, deck(x)), (hl, deck(x)),
                                                                (hl + 0.25, z_bot + 1.6))])
        p.hull(TUF, [(x, y, z) for x in (x0, x1) for y, z in ((-hl - 0.45, z_bot), (-hl - 0.25, z_bot + 1.65), (hl + 0.25, z_bot + 1.65),
                                                              (hl + 0.45, z_bot))])
        p.ucx.append([(x, y, z) for x in (x0, x1) for y in (-hl - 0.3, hl + 0.3) for z in (z_bot, deck(x))])
        # sponningen (zandstenen stijlen) voor de schotbalken aan de bovenstroomse kant
        xs = s * ph
        p.box(STONE, xs - 0.25 if s > 0 else xs - 0.05, xs + 0.05 if s > 0 else xs + 0.25, hl - 1.6, hl - 1.0, sill - 0.3, spring + 0.1)
    # boog: prisma met segmentboog-onderkant over de doorvaart, langs Y (stroom)
    span = 2 * ph
    rise = crown - spring
    rc = (span * span / 4 + rise * rise) / (2 * rise)
    arc = [(x, crown - rc + math.sqrt(max(rc * rc - x * x, 0.0))) for x in [-ph + span * k / 16 for k in range(17)]]
    outline = arc + [(ph + 0.01, deck(ph + 0.01)), (-ph - 0.01, deck(-ph - 0.01))]
    p.prism_xz(BRICK, [(x, z) for x, z in outline], -hl, hl)
    # zandstenen boogrand aan beide gevels
    for yf, d in ((-hl, -1), (hl, 1)):
        for (xa_, za_), (xb_, zb_) in zip(arc, arc[1:]):
            pts = []
            for (xx, zz) in ((xa_, za_), (xb_, zb_)):
                nx, nz = xx / rc, (zz - (crown - rc)) / rc
                for t in (0.0, 0.32):
                    for yy in (yf, yf + d * 0.06):
                        pts.append((xx + nx * t, yy, zz + nz * t))
            p.hull(STONE, pts)
        p.box(STONE, -ph - 0.35, -ph, yf - 0.03 if d < 0 else yf, yf if d < 0 else yf + 0.03, spring - 0.25, spring)
        p.box(STONE, ph, ph + 0.35, yf - 0.03 if d < 0 else yf, yf if d < 0 else yf + 0.03, spring - 0.25, spring)
    # dek (klinkers) en borstweringen met zandstenen dekplaat
    dk = 0.04                                         # dek 4 cm boven het landschap (dat ligt hier vlak op 0)
    p.hull(BRICK, [(x, y, deck(x) + dz) for x in (-half_x, half_x) for y in (-hl - 0.05, hl + 0.05) for dz in (-0.12, dk)])
    for s in (-1, 1):
        y0, y1 = sorted((s * (hl - 0.4), s * (hl + 0.05)))
        p.hull(BRICK, [(x, y, deck(x) + dz) for x in (-half_x + 2.0, half_x - 2.0) for y in (y0, y1) for dz in (dk - 0.01, 0.75)])
        p.hull(STONE, [(x, y, deck(x) + dz) for x in (-half_x + 1.95, half_x - 1.95) for y in (y0 - 0.05, y1 + 0.05)
                       for dz in (0.75, 0.85)])
        p.ucx.append([(x, y, deck(x) + dz) for x in (-half_x + 2.0, half_x - 2.0) for y in (y0, y1) for dz in (0.0, 0.85)])
        for xe in (-half_x + 2.0, half_x - 2.0):           # stootpalen (zandsteen) aan de uiteinden
            p.hull(STONE, [(xe + dx, (y0 + y1) / 2 + dy, deck(xe) + z) for dx in (-0.22, 0.22) for dy in (-0.22, 0.22)
                           for z in (0.0, 0.9)])
    p.ucx.append([(x, y, z) for x in (-ph, ph) for y in (-hl, hl) for z in (crown - 0.05, deck(x))])
    p.ucx.append([(x, y, deck(x) + dz) for x in (-half_x, half_x) for y in (-hl - 0.05, hl + 0.05) for dz in (-0.12, dk)])
    # sluis: drempel (eiken), schotbalken bovenstrooms (tot boven het grachtpeil), stortbed naar de Streng
    p.box(OAK, -ph, ph, -hl, hl, sill - 0.25, sill)
    zz = sill
    while zz < lu + 0.3:
        p.box(OAK, -ph - 0.1, ph + 0.1, hl - 1.42, hl - 1.18, zz, zz + 0.22)
        zz += 0.23
    p.ucx.append([(x, y, z) for x in (-ph, ph) for y in (hl - 1.45, hl - 1.15) for z in (sill - 0.25, lu + 0.3)])
    for k in range(10):                               # stortbed: planken schuin omlaag van de drempel naar de Streng
        x0 = -ph + 2 * ph * k / 10
        x1 = x0 + 2 * ph / 10 - 0.02
        p.hull(OAK, [(x, y, z) for x in (x0, x1) for y, z in ((-hl + 0.1, sill - 0.05), (-hl + 0.1, sill - 0.15),
                                                               (-hl - 2.2, ld - 0.25), (-hl - 2.2, ld - 0.35))])
    # windas boven de sluis (om de schotbalken te trekken): twee stijlen + rol op de borstwering bovenstrooms
    for x in (-ph + 0.4, ph - 0.4):
        p.box(OAK, x - 0.08, x + 0.08, hl - 0.3, hl - 0.14, 0.75, 1.55)
    cyl(p, OAK, (-ph + 0.4, hl - 0.22, 1.4), (ph - 0.4, hl - 0.22, 1.4), 0.09, 8)
    finish(p, coll, bridge_weather(ld, 0.7), (ld - 0.3, ld, lu, lu + 0.4, -0.5), offset=offset)
    return coll


# --- beschoeiing -----------------------------------------------------------------------------------------
def revetment(offset):
    coll = new_asset("SM_Beschoeiing_4m", offset)
    p = Part()
    L = 4.0
    # 2026-11-14: bovenkant van 0,4 naar 0,8 m boven het peil; de kade erachter (build_hattem_heightmap.py, QUAY_TOP 0,75)
    # ligt nu tot vlak onder de gording, dus de planken houden echt grond tegen (was: losse balken op een glooiende oever)
    top = 0.8
    for k in range(5):
        x = -L / 2 + 0.05 + (L - 0.1) * k / 4 + (0.03 if k % 2 else -0.02)
        h = top + 0.02 + 0.04 * ((k * 7) % 3) / 2                    # palen niet allemaal even hoog
        cyl(p, OAK, (x, 0.0, -1.6), (x, 0.0, h), 0.085, 7)
        bm = bmesh.new()                                     # afgeschuinde paalkop
        bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=0.085, radius2=0.03, depth=0.08)
        bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((x, 0.0, h + 0.04)))
        p.add(OAK, bm)
    z = -1.15
    while z < top - 0.1:
        p.box(OAK, -L / 2, L / 2, -0.13, -0.085, z, min(z + 0.21, top - 0.08))
        z += 0.22
    p.box(OAK, -L / 2, L / 2, -0.14, -0.02, top - 0.08, top)                            # gording
    p.ucx.append([(x, y, z) for x in (-L / 2, L / 2) for y in (-0.15, 0.09) for z in (-1.6, top + 0.05)])
    finish(p, coll, bridge_weather(0.0, 0.6), (-0.3, 0.0, 0.3), offset=offset)
    return coll


def build(out=OUT, only=None):
    reset_scene()
    for name, rgb in hw.MAT_RGB.items():
        hw.MATS[name] = material(name, rgb)
    data = json.loads(DATA.read_text(encoding="utf-8"))
    stats = []
    jobs = [("SM_Beschoeiing_4m", revetment)]
    for b in data["bridges"]:
        fn = sluice_bridge if b["kind"] == "sluis" else wooden_bridge
        jobs.append((b["asset"], lambda o, b=b, fn=fn: fn(b, o)))
    for k, (name, fn) in enumerate(jobs):
        if only and name not in only:
            continue
        coll = fn(Vector((0.0, k * 30.0, 0.0)))
        dg = bpy.context.evaluated_depsgraph_get()
        tris = 0
        for ob in coll.objects:
            if ob.type == "MESH" and not ob.name.startswith("UCX_"):
                me = ob.evaluated_get(dg).to_mesh()
                tris += sum(len(pp.vertices) - 2 for pp in me.polygons)
                ob.evaluated_get(dg).to_mesh_clear()
        stats.append(f"{name}: {tris} driehoeken, {sum(1 for o in coll.objects if o.name.startswith('UCX_'))} UCX")
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print("[EW] " + "\n[EW] ".join(stats))
    print(f"[EW] bruggen -> {out}")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build(Path(argv[argv.index("--out") + 1]) if "--out" in argv else OUT,
          set(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else None)
