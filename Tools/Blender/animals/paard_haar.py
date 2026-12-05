"""Echt haar (groom) voor paard en ezel (speeltest D 2026-12-03, v11, 2026-12-05). Maakt haarcurves (Blender Curves)
op het spelmodel en exporteert ze als Alembic-groom voor Unreal (Tools/Unreal/setup_paard_groom.py).

  paard: manen (vallen naar één kant, plukken, dunne punten) + kuif, staart (korte haren aan de wortel, lange losse
         haren die uitwaaieren, rafelige punt)
  ezel:  korte rechtopstaande manen, staart als touw van korte vachtkleurige haren (GR_Ezel_Staart) met een donkere
         kwast aan het onderste derde (GR_Ezel_Kwast, v14)

Leest Art/Blender/Era1500/Animals/{Paard,Ezel}_spel.blend (paard_spel.py / ezel_spel.py), schrijft
  Art/Export/Era1500/Animals/GR_{Paard,Ezel}_Manen.abc en GR_{Paard,Ezel}_Staart.abc (+ GR_Ezel_Kwast.abc, v14)
  Art/Blender/Era1500/Animals/{Paard,Ezel}_haar.blend (ter controle, niet in git)

Assen: de Alembic-punten staan al in Unreal-ruimte (cm, Unreal-Y = -Blender-Y, zoals de FBX-import van SK_Paard).
Blender schrijft Alembic Y-op (x, z, -y); daarom gaat er een omgezette kopie de export in. In Unreal dus importeren
met Rotation (0,0,0) en Scale (1,1,1) (de standaard).

Staartwortels: de lange staartharen staan niet alleen op de staartwortel maar langs de onzichtbare staartkaarten
(die hangen aan DEF-tail.001-004); zo volgt de groom via de binding het zwiepen van de staartbotten.

Gebruik:  blender -b --factory-startup -P Tools/Blender/animals/paard_haar.py -- paard|ezel [--render]
          blender -b --factory-startup -P Tools/Blender/animals/paard_haar.py -- --detail   (T_Paard_HaarDetail.png)
          (--render: Cycles-close-ups paardhaar_<dier>_*.png in --out <map>, standaard Saved/Lookdev/paard_haar)
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[3]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DIER = "Ezel" if "ezel" in ARGS else "Paard"
RENDER = "--render" in ARGS
OUT_DIR = Path(ARGS[ARGS.index("--out") + 1]) if "--out" in ARGS else ROOT / "Saved/Lookdev/paard_haar"
SRC = ROOT / f"Art/Blender/Era1500/Animals/{DIER}_spel.blend"
EXPORT = ROOT / "Art/Export/Era1500/Animals"
OUT_BLEND = ROOT / f"Art/Blender/Era1500/Animals/{DIER}_haar.blend"
rnd = random.Random(1535)
Z = Vector((0, 0, 1))


def log(m):
    print(f"[EW] haar {DIER}: {m}")


# ---------------------------------------------------------------- hulpjes
def body_bvh(body):
    """BVH van alleen de huid (geen haarkaarten, ogen of halster)."""
    me = body.data
    huid = {i for i, m in enumerate(me.materials) if m and m.name == "horse material"}
    verts = [v.co.copy() for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons if p.material_index in huid]
    return BVHTree.FromPolygons(verts, polys)


def chain(arm, names):
    mw = arm.matrix_world
    bs = arm.data.bones
    pts = [mw @ bs[names[0]].head_local] + [mw @ bs[n].tail_local for n in names]
    return pts


def along(pts, t):
    """Punt en richting op een polylijn bij fractie t van de lengte."""
    seg = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
    tot = sum(seg)
    d = t * tot
    for i, s in enumerate(seg):
        if d <= s or i == len(seg) - 1:
            f = min(1.0, d / s) if s else 0.0
            return pts[i].lerp(pts[i + 1], f), (pts[i + 1] - pts[i]).normalized()
        d -= s


def resample(pts, n):
    """Polylijn naar n punten op gelijke afstand."""
    seg = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
    tot = sum(seg) or 1e-6
    out = []
    for k in range(n):
        d = tot * k / (n - 1)
        for i, s in enumerate(seg):
            if d <= s or i == len(seg) - 1:
                out.append(pts[i].lerp(pts[i + 1], min(1.0, d / s) if s else 0.0))
                break
            d -= s
    return out


def push_out(bvh, p, off):
    """Punt dat in of te dicht op de huid zit naar buiten duwen (simpele botsing)."""
    loc, nor, _, dist = bvh.find_nearest(p)
    if loc is None or dist > 0.15:
        return p
    h = (p - loc).dot(nor)
    return loc + nor * off + (p - loc - nor * h) if h < off else p


def grow(bvh, root, d0, length, n, grav, side=Vector(), stiff=1.0, off=0.006):
    """Haar laten groeien: begint in richting d0, buigt met de lengte naar beneden (zwaartekracht) en opzij; botst met
    de huid. stiff > 1 = stijver (ezelmanen)."""
    pts = [root.copy()]
    d = d0.normalized()
    seg = length / (n - 1)
    for i in range(1, n):
        s = i / (n - 1)
        pull = (-Z * grav * (0.35 + 0.65 * s) + side * (1 - s * 0.5)) / stiff
        d = (d + pull * 0.35).normalized()
        p = push_out(bvh, pts[-1] + d * seg, off)
        d = (p - pts[-1]).normalized()
        pts.append(p)
    return pts


def hairs_from_guide(bvh, guide, root, groot, clump, frac, frizz, n, off=0.004):
    """Haar naast een gidshaar (pluk): verschoven met (root - groot), naar de punt toe naar de gids getrokken (clump),
    ingekort tot fractie frac van de lengte, met wat ruis aan de punt (frizz)."""
    g = resample(guide, 24)
    cut = max(2, int(round(frac * 23)))
    g = resample(g[:cut + 1], n)
    delta = root - groot
    out = []
    ph = rnd.uniform(0, 6.28)
    for i, p in enumerate(g):
        s = i / (n - 1)
        c = clump * (s ** 0.8)
        nz = Vector((math.sin(ph + s * 7.0), math.cos(ph * 1.3 + s * 5.0), math.sin(ph * 0.7 + s * 6.0))) * frizz * s * s
        q = p + delta * (1 - c) + nz
        out.append(push_out(bvh, q, off) if s < 0.95 else q)
    return out


def ruw_kort(bvh, root, d0, length, rad, n=7):
    """v18: kort ruw haar: groeit in richting d0, met per stuk een willekeurige knik (kroes) en lichte trek naar
    beneden; blijft dicht op de huid (off 2,5 mm)."""
    pts = [root.copy()]
    d = d0.normalized()
    seg = length / (n - 1)
    for i in range(1, n):
        kn = Vector((rnd.gauss(0, 0.35), rnd.gauss(0, 0.35), rnd.gauss(0, 0.35)))
        d = (d + kn * 0.5 - Z * 0.12 + rad * 0.05).normalized()
        p = push_out(bvh, pts[-1] + d * seg, 0.0025)
        d = (p - pts[-1]).normalized()
        pts.append(p)
    return pts


# ---------------------------------------------------------------- vormen
def crest(arm, bvh, t, start, stop, lateral=0.0):
    """Punt op de halskam: van boven op de huid geschoten, langs de hals-/rugbotten."""
    pts = chain(arm, ["DEF-spine.006", "DEF-neck.001", "DEF-neck.002", "DEF-neck.003", "DEF-neck.004"])
    p, d = along(pts, start + (stop - start) * t)
    up = Vector((0, d.z, -d.y))
    if up.z < 0:
        up = -up
    up.normalize()
    o = p + up * 0.6 + Vector((lateral, 0, 0))
    hit, nor, _, _ = bvh.ray_cast(o, -up, 1.2)
    return (hit, up) if hit else (p + up * 0.12, up)


def mane(arm, bvh, paard):
    """Manen: plukken (gidsen) langs de halskam; per pluk veel haren eromheen."""
    curves = []
    n_clump = 90 if paard else 120
    per = 40 if paard else 26
    side = Vector((-1, 0, 0))                     # valt naar de linkerkant van het beeld (paard kijkt naar -Y)
    for c in range(n_clump):
        t = (c + rnd.uniform(0.1, 0.9)) / n_clump
        lat = rnd.uniform(-0.012, 0.012)
        groot, up = crest(arm, bvh, t, 0.12, 1.0, lat)
        if paard:
            # lang in het midden van de hals, korter bij schoft en achter de oren
            L = (0.18 + 0.27 * math.sin(math.pi * min(1, t * 1.15)) ** 0.7) * rnd.uniform(0.8, 1.2)
            d0 = up * 0.9 + side * 0.45 + Vector((0, rnd.uniform(-0.15, 0.15), 0))   # eerst omhoog, dan over de kam
            guide = grow(bvh, groot, d0, L, 14, grav=1.3, side=side * 0.3, off=0.014 + 0.01 * rnd.random())
        else:
            L = 0.075 * rnd.uniform(0.85, 1.15) * (0.75 + 0.25 * math.sin(math.pi * t))
            d0 = up + Vector((0, -0.12, 0))       # rechtop, iets naar voren
            guide = grow(bvh, groot, d0, L, 8, grav=0.15, stiff=3.0)
        for _ in range(per):
            dt = rnd.gauss(0, (0.45 if paard else 0.8) / n_clump)
            root, _ = crest(arm, bvh, min(1, max(0, t + dt)), 0.12, 1.0, lat + rnd.gauss(0, 0.009))
            frac = rnd.uniform(0.7, 1.0) if paard else rnd.uniform(0.8, 1.0)
            curves.append(hairs_from_guide(bvh, guide, root, groot, clump=0.6 if paard else 0.35, frac=frac,
                                           frizz=0.02 if paard else 0.003, n=14 if paard else 8))
    if paard:
        curves += forelock(arm, bvh)
    return curves


def forelock(arm, bvh):
    """Kuif: tussen de oren naar voren over het voorhoofd."""
    out = []
    mw = arm.matrix_world
    hb = arm.data.bones["DEF-head"]
    h0, h1 = mw @ hb.head_local, mw @ hb.tail_local
    fwd = (h1 - h0).normalized()
    for c in range(14):
        o = h0 + fwd * rnd.uniform(0.0, 0.05) + Vector((rnd.uniform(-0.035, 0.035), 0, 0.5))
        hit, _, _, _ = bvh.ray_cast(o, -Z, 1.0)
        if not hit:
            log("kuif: geen huid geraakt")
            continue
        L = rnd.uniform(0.18, 0.30)
        guide = grow(bvh, hit, Z * 0.1 + fwd + Vector((rnd.uniform(-0.3, 0.3), 0, 0)), L, 12, grav=2.5)
        for _ in range(36):
            o2 = o + Vector((rnd.gauss(0, 0.008), rnd.gauss(0, 0.008), 0))
            r2, _, _, _ = bvh.ray_cast(o2, -Z, 1.0)
            if r2:
                out.append(hairs_from_guide(bvh, guide, r2, hit, 0.7, rnd.uniform(0.7, 1.0), 0.01, 12))
    log(f"kuif: {len(out)} haren")
    return out


def tail(arm, bvh, paard, z_ground, kwast=False):
    """Staart langs DEF-tail.001-004. Paard: korte ruwe haren op de wortel + lange losse haren die uitwaaieren, rafelige
    punt. Ezel (v14): touw van korte vachtkleurige haren (kwast=False) of de donkere kwast eraan (kwast=True)."""
    pts = chain(arm, ["DEF-tail.001", "DEF-tail.002", "DEF-tail.003", "DEF-tail.004"])
    span = pts[0].z - pts[-1].z
    curves = []

    def radial_root(t, r):
        p, d = along(pts, t)
        a = rnd.uniform(0, 2 * math.pi)
        ax = Vector((1, 0, 0))
        bx = d.cross(ax).normalized()
        rad = (ax * math.cos(a) + bx * math.sin(a)).normalized()
        q = p + rad * r
        # op de huid als die er is (staartwortel), anders op de onzichtbare kaartenkern
        hit, _, _, dist = bvh.find_nearest(q)
        if hit is not None and dist < 0.03:
            q = hit
        return q, rad, d

    def frac_rafelig():
        """v14: lengte per haar als fractie van de gids. Veel haren korter -> de staart wordt naar de punt dunner en
        rafelig i.p.v. een stompe, egale kwast (oordeel v12 P4)."""
        u = rnd.random()
        if paard:   # v18 (oordeel v16/v17: "punt niet rafelig"): sterker wisselende lengtes, meer korte haren
            return rnd.uniform(0.85, 1.0) if u < 0.4 else rnd.uniform(0.55, 0.85) if u < 0.7 else rnd.uniform(0.2, 0.55)
        return rnd.uniform(0.8, 1.0) if u < 0.55 else rnd.uniform(0.5, 0.8) if u < 0.85 else rnd.uniform(0.25, 0.5)

    if paard:
        # v14 (oordeel v12 P4 "glad als een pruik"): plukken met wisselende dichtheid, losse haren ertussen, uitwaaierend
        # naar onderen, punten op heel verschillende hoogte; korte ruwe haren plat langs de wortel (ref #1) i.p.v. een prop
        # v18 (oordeel v16 P4 "wortel gladde grijze band"): de lange haren beginnen pas onder de korte wortelharen
        # (t >= 0,07) en waaieren daaronder uit; minder haren per pluk (het totaal blijft ~5.500 door meer wortelharen)
        guides = []
        for c in range(100):
            t = 0.07 + rnd.random() ** 1.6 * 0.48
            groot, rad, d = radial_root(t, 0.035 * (1 - 0.5 * t))
            z_end = pts[-1].z - span * rnd.triangular(-0.1, 0.5, 0.05)     # rafelig: punten op verschillende hoogte
            z_end = max(z_end, z_ground + 0.12)
            L = (groot.z - z_end) * 1.08
            out = Vector((rad.x, max(rad.y, 0.3), 0)).normalized()            # alleen naar achter en opzij, niet naar de benen
            fan = rnd.uniform(0.12, 0.34)                                     # uitwaaieren: meer zijwaartse trek
            guide = grow(bvh, groot, out * (0.9 - t) + d, L, 18, grav=2.2,
                         side=Vector((rad.x * fan, abs(rad.y) * fan * 0.6, 0)), off=0.01)
            guides.append((guide, groot, t))
            klont = rnd.uniform(0.4, 0.8)                                     # strakke en losse plukken
            for _ in range(int(rnd.uniform(20, 44))):
                root, _, _ = radial_root(min(0.6, max(0.06, t + rnd.gauss(0, 0.04))), 0.035 * (1 - 0.5 * t) * rnd.uniform(0.4, 1.0))
                curves.append(hairs_from_guide(bvh, guide, root, groot, klont, frac_rafelig(), 0.025, 18))
        # losse haren tussen de plukken: nauwelijks geklonterd, meer kroes, eigen wortel
        for _ in range(450):
            guide, groot, t = guides[rnd.randrange(len(guides))]
            root, _, _ = radial_root(min(0.6, max(0, t + rnd.gauss(0, 0.08))), 0.035 * rnd.uniform(0.3, 1.1))
            curves.append(hairs_from_guide(bvh, guide, root, groot, rnd.uniform(0.0, 0.2), frac_rafelig() * rnd.uniform(0.85, 1.05),
                                           0.035, 18))
        # v18: korte ruwe haren op de staartwortel (ref #1): liggen in lagen langs de wortel naar beneden, dakpansgewijs
        # (hoger op de wortel korter), elk met eigen knik en kroes zodat het een ruwe borstel is en geen gladde band;
        # een deel staat af. Lengte 4-16 cm, wortels rondom (ook opzij), 2.100 haren.
        for _ in range(2100):
            t = rnd.uniform(0, 0.2)
            root, rad, d = radial_root(t, rnd.uniform(0.025, 0.04))
            af = rnd.uniform(0.05, 0.35) if rnd.random() < 0.7 else rnd.uniform(0.5, 1.0)
            L = rnd.uniform(0.04, 0.09) + 0.35 * t * rnd.random() + (0.04 * rnd.random() if rnd.random() < 0.3 else 0)
            curves.append(ruw_kort(bvh, root, d + rad * af, L, rad))
    elif kwast:
        # v14: kwast van lange, donkere haren aan het onderste derde van de staart (ref #6), tot ongeveer de hak
        for c in range(70):
            # v19 (oordeel v18: "staart vol als paardenstaart"): kwast alleen aan het onderste derde (t 0,45-0,6),
            # smaller uitwaaieren, punt tot net boven de hak
            t = rnd.uniform(0.45, 0.6)
            groot, rad, d = radial_root(t, 0.01)
            z_end = rnd.triangular(0.3, 0.46, 0.38)                           # rafelige punt, rond de hak
            L = max(0.08, (groot.z - z_end) * 1.05)
            fan = rnd.uniform(0.04, 0.18)                                     # kwast waaiert iets uit
            guide = grow(bvh, groot, d + rad * 0.6, L, 14, grav=1.6, side=Vector((rad.x * fan, rad.y * fan * 0.5, 0)), off=0.004)
            klont = rnd.uniform(0.35, 0.75)
            for _ in range(int(rnd.uniform(25, 45))):
                root, _, _ = radial_root(min(0.62, max(0.44, t + rnd.gauss(0, 0.03))), 0.012 * rnd.uniform(0.5, 1.0))
                curves.append(hairs_from_guide(bvh, guide, root, groot, klont, frac_rafelig(), 0.02, 14))
    else:
        # v14: staart van een ezel = korte, vachtkleurige haren rond een touw, dik bij de wortel (als bij een koe),
        # tot ongeveer de hak; de kwast is een eigen groom (GR_Ezel_Kwast, donker)
        # v19: dun touw (oordeel v18: "vol als paardenstaart"): kortere haren (1,2-2,8 cm) die plat langs de staart liggen,
        # minder haren; het touw is zo ~4-5 cm dik i.p.v. ~13 cm
        for _ in range(4200):
            t = rnd.uniform(0.03, 0.6)
            r = 0.012 - 0.004 * t / 0.6                                        # dun bij de wortel: geen ring/prop
            root, rad, d = radial_root(t, r)
            L = rnd.uniform(0.012, 0.028)
            jit = Vector((rnd.gauss(0, 0.08), rnd.gauss(0, 0.08), rnd.gauss(0, 0.08)))
            curves.append(grow(bvh, root, d + rad * 0.15 + jit, L, 5, grav=0.25, off=0.002))
        # het stompje van de staartwortel in het model (een bolle kap) ook met korte haren bedekken, plat naar beneden
        for _ in range(1400):
            t = rnd.uniform(0.0, 0.09)
            root, rad, d = radial_root(t, rnd.uniform(0.02, 0.045))
            jit = Vector((rnd.gauss(0, 0.15), rnd.gauss(0, 0.15), rnd.gauss(0, 0.15)))
            curves.append(grow(bvh, root, d + rad * 0.25 + jit, rnd.uniform(0.025, 0.055), 5, grav=0.6, off=0.002))
    return curves


# ---------------------------------------------------------------- curves + export
def make_curves(name, curves, r_root, r_tip):
    c = bpy.data.hair_curves.new(name)
    c.add_curves([len(k) for k in curves])
    c.attributes["position"].data.foreach_set("vector", [x for k in curves for p in k for x in p])
    rad = c.attributes.get("radius") or c.attributes.new("radius", "FLOAT", "POINT")
    vals = []
    for k in curves:
        n = len(k)
        vals += [r_root + (r_tip - r_root) * (i / (n - 1)) ** 1.3 for i in range(n)]
    rad.data.foreach_set("value", vals)
    # v14: curve_type niet meer op POLY zetten. foreach_set op het INT8-attribuut 'curve_type' (lijst of numpy) gaf
    # heapcorruptie in Blender 5.2 (EXCEPTION_ACCESS_VIOLATION verderop) zodra er meer curves waren. De Alembic-export
    # schrijft de punten ongewijzigd (Catmull-Rom loopt door de punten); Unreal leest alleen de punten.
    o = bpy.data.objects.new(name, c)
    bpy.context.scene.collection.objects.link(o)
    return o


def export_abc(obj, path):
    """Kopie in Unreal-ruimte: cm, Unreal (X, Y, Z) = 100 (x, -y, z). Blender schrijft (x, z, -y) -> kopie (x, -z, -y)."""
    src = obj.data
    pos = [0.0] * (len(src.points) * 3)
    src.attributes["position"].data.foreach_get("vector", pos)
    out = []
    for i in range(0, len(pos), 3):
        x, y, z = pos[i:i + 3]
        out += [100 * x, -100 * z, -100 * y]
    c = src.copy()
    c.attributes["position"].data.foreach_set("vector", out)
    r = [0.0] * len(src.points)
    src.attributes["radius"].data.foreach_get("value", r)
    c.attributes["radius"].data.foreach_set("value", [v * 100 for v in r])
    tmp = bpy.data.objects.new(path.stem, c)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.ops.object.select_all(action="DESELECT")
    tmp.select_set(True)
    bpy.context.view_layer.objects.active = tmp
    bpy.ops.wm.alembic_export(filepath=str(path), selected=True, start=1, end=1, export_hair=False,
                              export_particles=False, uvs=False, normals=False)
    bpy.data.objects.remove(tmp, do_unlink=True)
    log(f"export {path.name}: {len(src.curves)} haren, {len(src.points)} punten")


# ---------------------------------------------------------------- render
def render(body, objs):
    import bmesh
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 900, 700
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    # haarkaarten, halster en ogen uit het lijf voor de render (niet opgeslagen)
    bm = bmesh.new()
    bm.from_mesh(body.data)
    huid = {i for i, m in enumerate(body.data.materials) if m and m.name in ("horse material", "eyes")}
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in huid], context="FACES")
    bm.to_mesh(body.data)
    bm.free()
    for m in list(body.modifiers):
        body.modifiers.remove(m)
    skin = bpy.data.materials.new("render_huid")
    skin.use_nodes = True
    b = skin.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.16, 0.085, 0.045, 1) if DIER == "Paard" else (0.22, 0.19, 0.16, 1)
    b.inputs["Roughness"].default_value = 0.55
    body.data.materials.clear()
    body.data.materials.append(skin)
    hm = bpy.data.materials.new("render_haar")
    hm.use_nodes = True
    nt = hm.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    hb = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    hb.parametrization = "MELANIN"
    hb.inputs["Melanin"].default_value = 0.95 if DIER == "Paard" else 0.9
    hb.inputs["Roughness"].default_value = 0.35
    outn = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(hb.outputs[0], outn.inputs[0])
    for o in objs:
        o.data.materials.append(hm)
    world = bpy.data.worlds.new("W")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.62, 0.72, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    sc.world = world
    sun = bpy.data.objects.new("Zon", bpy.data.lights.new("Zon", "SUN"))
    sun.data.energy = 4.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(-140))
    sc.collection.objects.link(sun)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    s = 1.0 if DIER == "Paard" else 1.15 / 1.5
    views = {"manen": (Vector((-1.6, -1.4, 2.1)) * 1, Vector((0, -1.0, 1.75)), 40),
             "staart": (Vector((-1.2, 2.6, 1.3)), Vector((0, 1.0, 0.95)), 40),
             "hoofd": (Vector((-0.9, -2.6, 2.0)), Vector((0, -1.45, 1.85)), 35),
             "kuif": (Vector((-0.35, -2.7, 2.35)), Vector((0, -1.55, 2.0)), 50),
             "geheel": (Vector((-4.2, 0.3, 1.6)), Vector((0, -0.1, 1.1)), 45)}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, (loc, tgt, lens) in views.items():
        cam.location = loc * s
        cam.rotation_euler = (tgt * s - loc * s).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        sc.render.filepath = str(OUT_DIR / f"paardhaar_{DIER.lower()}_{name}.png")
        bpy.ops.render.render(write_still=True)
        log(f"render {sc.render.filepath}")


def haar_detail(path, size=512, n=9000):
    """Tegelende detail-normal voor de vacht (v11): korte haartjes (hoogteveld van strepen, overwegend langs v), naar
    een normal map (OpenGL, Unreal draait groen om). Voor M_EW_Paard (Tools/Unreal/import_paard.py, 'HaarDetail')."""
    import numpy as np
    r = np.random.default_rng(1535)
    h = np.zeros((size, size), np.float32)
    for _ in range(n):
        x, y = r.uniform(0, size, 2)
        a = math.pi / 2 + r.normal(0, 0.25)                                   # haarrichting ~ v, iets wisselend
        L = r.uniform(6, 16)
        for k in range(int(L)):
            xi, yi = int(x + math.cos(a) * k) % size, int(y + math.sin(a) * k) % size
            v = 1.0 - k / L * 0.6
            h[yi, xi] = max(h[yi, xi], v)
            h[yi, (xi + 1) % size] = max(h[yi, (xi + 1) % size], v * 0.35)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    nz = np.ones_like(h)
    nn = np.sqrt(gx * gx + gy * gy + nz * nz)
    rgba = np.stack([(-gx / nn) * 0.5 + 0.5, (-gy / nn) * 0.5 + 0.5, (nz / nn) * 0.5 + 0.5, np.ones_like(h)], -1)
    img = bpy.data.images.new("T_Paard_HaarDetail", size, size, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(rgba.astype(np.float32).ravel())
    img.filepath_raw = str(path)
    img.file_format = "PNG"
    img.save()
    log(f"detail-normal {path}")


def main():
    if "--detail" in ARGS:
        haar_detail(ROOT / "Art/Textures/Era1500/Animals/Paard/T_Paard_HaarDetail.png")
        return
    bpy.ops.wm.open_mainfile(filepath=str(SRC), load_ui=False)
    body = bpy.data.objects[f"SK_{DIER}"]
    arm = bpy.data.objects["Armature"]
    bvh = body_bvh(body)
    z_ground = min(v.co.z for v in body.data.vertices)
    paard = DIER == "Paard"
    # straal in m: paardenhaar ~0,1-0,15 mm echt; dikker omdat er veel minder haren zijn dan in het echt
    # v14: elk deel direct na het maken exporteren (alles eerst maken en dan exporteren crashte Blender 5.2 met
    # EXCEPTION_ACCESS_VIOLATION zodra de ezel een derde groom kreeg)
    delen = [("Manen", lambda: mane(arm, bvh, paard), 0.00030 if paard else 0.00035),
             ("Staart", lambda: tail(arm, bvh, paard, z_ground), 0.00035 if paard else 0.0003)]
    if not paard:                                                   # v14: kwast als eigen groom (donker materiaal)
        delen.append(("Kwast", lambda: tail(arm, bvh, False, z_ground, kwast=True), 0.00035))
    EXPORT.mkdir(parents=True, exist_ok=True)
    objs = []
    for deel, maak, r0 in delen:
        o = make_curves(f"GR_{DIER}_{deel}", maak(), r0, 0.00005)
        export_abc(o, EXPORT / f"{o.name}.abc")
        log(f"{o.name}: {len(o.data.curves)} haren")
        o.parent = arm
        objs.append(o)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)
    if RENDER:
        render(body, objs)
    log("klaar")


main()
