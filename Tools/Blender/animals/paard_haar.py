"""Echt haar (groom) voor paard en ezel (speeltest D 2026-12-03, v11, 2026-12-05). Maakt haarcurves (Blender Curves)
op het spelmodel en exporteert ze als Alembic-groom voor Unreal (Tools/Unreal/setup_paard_groom.py).

  paard: manen (vallen naar één kant, plukken, dunne punten) + kuif, staart (korte haren aan de wortel, lange losse
         haren die uitwaaieren, rafelige punt)
  ezel:  korte rechtopstaande manen, staart als dun touw van korte haren met een kwast aan het eind

Leest Art/Blender/Era1500/Animals/{Paard,Ezel}_spel.blend (paard_spel.py / ezel_spel.py), schrijft
  Art/Export/Era1500/Animals/GR_{Paard,Ezel}_Manen.abc en GR_{Paard,Ezel}_Staart.abc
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


def tail(arm, bvh, paard, z_ground):
    """Staart langs DEF-tail.001-004. Paard: korte ruwe haren op de wortel + lange losse haren die uitwaaieren, rafelige
    punt. Ezel: dun touw van korte haren langs de staart + kwast aan het eind."""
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

    if paard:
        # lange haren: plukken met wortels langs de bovenste 55 % van de staart
        for c in range(110):
            t = rnd.random() ** 1.6 * 0.55
            groot, rad, d = radial_root(t, 0.035 * (1 - 0.5 * t))
            z_end = pts[-1].z - span * rnd.triangular(-0.05, 0.35, 0.05)   # rafelig: punten op verschillende hoogte
            z_end = max(z_end, z_ground + 0.12)
            L = (groot.z - z_end) * 1.08
            out = Vector((rad.x, max(rad.y, 0.3), 0)).normalized()            # alleen naar achter en opzij, niet naar de benen
            fan = rnd.uniform(0.08, 0.2)
            guide = grow(bvh, groot, out * (0.9 - t) + d, L, 18, grav=2.2, side=Vector((rad.x * fan, abs(rad.y) * fan * 0.5, 0)), off=0.01)
            for _ in range(42):
                root, _, _ = radial_root(min(0.6, max(0, t + rnd.gauss(0, 0.04))), 0.035 * (1 - 0.5 * t) * rnd.uniform(0.4, 1.0))
                curves.append(hairs_from_guide(bvh, guide, root, groot, 0.55, rnd.uniform(0.6, 1.0), 0.02, 18))
        # korte ruwe haren op de wortel
        for _ in range(900):
            t = rnd.uniform(0, 0.2)
            root, rad, d = radial_root(t, 0.04)
            curves.append(grow(bvh, root, rad + d * 0.8, rnd.uniform(0.05, 0.14), 6, grav=1.0, off=0.004))
    else:
        # touw: korte haren langs de staart, plat naar beneden
        for _ in range(2600):
            t = rnd.uniform(0, 0.8)
            root, rad, d = radial_root(t, 0.012)
            curves.append(grow(bvh, root, d * 0.9 + rad * 0.25, rnd.uniform(0.015, 0.035) * (1 + t), 5, grav=0.3, off=0.002))
        # kwast
        for c in range(30):
            t = rnd.uniform(0.62, 0.85)
            groot, rad, d = radial_root(t, 0.015)
            L = rnd.uniform(0.15, 0.26)
            guide = grow(bvh, groot, d + rad * 0.5, L, 12, grav=1.5, side=rad * 0.12, off=0.004)
            for _ in range(40):
                root, _, _ = radial_root(min(0.9, max(0.55, t + rnd.gauss(0, 0.04))), 0.015)
                curves.append(hairs_from_guide(bvh, guide, root, groot, 0.6, rnd.uniform(0.6, 1.0), 0.012, 12))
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
    ct = c.attributes.get("curve_type") or c.attributes.new("curve_type", "INT8", "CURVE")
    ct.data.foreach_set("value", [1] * len(curves))                    # POLY: rechte stukken, zoals Unreal leest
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
    m = mane(arm, bvh, paard)
    t = tail(arm, bvh, paard, z_ground)
    # straal in m: paardenhaar ~0,1-0,15 mm echt; dikker omdat er veel minder haren zijn dan in het echt
    om = make_curves(f"GR_{DIER}_Manen", m, 0.00030 if paard else 0.00035, 0.00005)
    ot = make_curves(f"GR_{DIER}_Staart", t, 0.00035 if paard else 0.0003, 0.00005)
    for o in (om, ot):
        o.parent = arm
    EXPORT.mkdir(parents=True, exist_ok=True)
    export_abc(om, EXPORT / f"GR_{DIER}_Manen.abc")
    export_abc(ot, EXPORT / f"GR_{DIER}_Staart.abc")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)
    if RENDER:
        render(body, (om, ot))
    log("klaar")


main()
