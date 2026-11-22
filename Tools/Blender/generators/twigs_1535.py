"""Genereert Art/Blender/Era1500/Vegetation/Twijgen_1535.blend: bladtakjes voor de PVE-bomen en -hagen.

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/twigs_1535.py
Vooraf:   python Tools/Vegetation/make_leaves.py   (bladtexturen + omtrek per blad, T_Blad_<Soort>_omtrek.json)

Zoals de takjes van Epic (Leaf_Twig_*): steel vanaf de oorsprong langs +Z, bladeren als echte geometrie langs de
omtrek van het blad (geen alfa-masker: sneller met Nanite), UV's op de bladatlas (2x2). Per soort 3 varianten:
  SM_Twijg_<Soort>_01..03
Materiaalslots: MI_Blad_<Soort> (bladeren) en MI_Twijg_<Soort> (steel).

Soortkenmerken (bladstand en -maat):
  Eik       bladeren in toefjes aan het eind van het scheutje (spiraal), blad ~11 cm, korte steel
  Beuk      tweerijig (afwisselend links/rechts in een vlak), blad ~8 cm, zigzag-twijg
  Berk      dunne hangende twijg, tweerijig, blad ~5,5 cm, lange bladsteel
  Hazelaar  tweerijig, groot rond blad ~10 cm
  Meidoorn  kort, veel kleine bladeren (~4,5 cm) in groepjes, met doorns
  Wilg      lange rechte scheut, smalle bladeren (~9 cm) in een spiraal (knotwilg)
  Vlier     geveerd blad: bladspil met 2 paar deelblaadjes (~8,5 cm) en een eindblaadje
"""
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scale_refs import reset_scene, material  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Vegetation/Twijgen_1535.blend"
BLAD = ROOT / "Art/Textures/Shared/Blad"

# lengte twijg (m), bladlengte (m), aantal bladeren, stand, hoek blad-twijg (graden), hang (doorbuiging twijgtop, m)
SPECIES = {
    "Eik": dict(step=2, twig=0.30, leaf=0.11, n=13, mode="toef", angle=50, droop=0.0, radius=0.0045, color=(0.33, 0.27, 0.20)),
    "Beuk": dict(twig=0.34, leaf=0.085, n=12, mode="tweerijig", angle=60, droop=0.02, radius=0.0035, color=(0.38, 0.30, 0.22)),
    "Berk": dict(twig=0.36, leaf=0.055, n=15, mode="tweerijig", angle=55, droop=0.12, radius=0.0022, color=(0.30, 0.20, 0.14)),
    "Hazelaar": dict(twig=0.38, leaf=0.10, n=9, mode="tweerijig", angle=58, droop=0.03, radius=0.004, color=(0.40, 0.30, 0.22)),
    "Meidoorn": dict(step=2, twig=0.26, leaf=0.045, n=20, mode="groepjes", angle=50, droop=0.0, radius=0.003, color=(0.30, 0.24, 0.20)),
    # Appel: bladeren in groepjes op de kortloten (spoorhoutjes), grijsbruin twijgje
    "Appel": dict(step=2, twig=0.28, leaf=0.075, n=14, mode="groepjes", angle=48, droop=0.03, radius=0.0035, color=(0.36, 0.28, 0.24)),
    # Wilg (knotwilg, 2026-11-21): lange rechte scheut, smalle bladeren verspreid in een spiraal, schuin omhoog; olijfgele twijg
    "Wilg": dict(twig=0.42, leaf=0.09, n=18, mode="spiraal", angle=32, droop=0.0, radius=0.003, color=(0.44, 0.38, 0.20)),
    # Vlier (2026-11-21): elk takje is een geveerd blad (bladspil met 2 paar tegenoverstaande deelblaadjes + eindblaadje)
    "Vlier": dict(twig=0.24, leaf=0.085, n=5, mode="geveerd", angle=62, droop=0.02, radius=0.0022, color=(0.28, 0.32, 0.16)),
}


def stem_curve(spec, rng, n=12):
    """Punten van de twijg (lokaal, +Z omhoog) met lichte kronkel en doorbuiging."""
    L = spec["twig"]
    pts = []
    kx, ky = rng.uniform(-0.03, 0.03), rng.uniform(-0.02, 0.02)
    for i in range(n + 1):
        t = i / n
        z = L * t
        x = kx * math.sin(math.pi * t) + spec["droop"] * t * t * 0.6
        y = ky * math.sin(math.pi * t * 1.5)
        if spec["mode"] == "tweerijig" and spec is not SPECIES["Berk"]:
            x += 0.003 * math.sin(t * math.pi * spec["n"])          # zigzag tussen de knopen
        z -= spec["droop"] * t ** 3
        pts.append(Vector((x, y, z)))
    return pts


def point_on(pts, t):
    f = t * (len(pts) - 1)
    i = min(int(f), len(pts) - 2)
    a = f - i
    p = pts[i].lerp(pts[i + 1], a)
    d = (pts[i + 1] - pts[i]).normalized()
    return p, d


def add_tube(bm, pts, r0, r1, uvl, sides=6):
    """Taps toelopende buis langs pts. UV: u rond, v langs (in meters/0,1)."""
    rings = []
    length = 0.0
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = d.orthogonal().normalized()
        up = d.cross(side).normalized()
        r = r0 + (r1 - r0) * i / (len(pts) - 1)
        if i:
            length += (pts[i] - pts[i - 1]).length
        ring = []
        for k in range(sides + 1):
            a = 2 * math.pi * k / sides
            ring.append((bm.verts.new(p + (side * math.cos(a) + up * math.sin(a)) * r), (k / sides, length / 0.1)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(sides):
            vs = [rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]]
            f = bm.faces.new([v for v, _ in vs])
            f.material_index = 1
            for loop, (_, uv) in zip(f.loops, vs):
                loop[uvl].uv = uv


def add_leaf(bm, uvl, cell, margin, base, axis, normal, length, rng, step=2, cols=3):
    """Blad als raster langs de omtrek; base = aanhechting, axis = richting voet->top, normal = bovenkant."""
    rows = cell["rows"]
    rows = rows[:4:2] + rows[4:-1:step] + rows[-1:]       # steel: 2 rijen; blad: elke step-de rij + de top
    cx, cy = cell["cell"]
    side = axis.cross(normal).normalized()
    normal = side.cross(axis).normalized()
    cup = rng.uniform(0.04, 0.10) * length
    arch = rng.uniform(0.05, 0.14) * length
    twist = rng.uniform(-0.15, 0.15)
    grid = []
    for v, xl, xr in rows:
        row = []
        for k in range(cols + 1):
            x = xl + (xr - xl) * k / cols
            u = (x - 0.5) * length / (1 - 2 * margin)   # 1 celeenheid = bladlengte / (1 - 2 marge)
            along = v * length
            rel = (x - (xl + xr) / 2) / max((xr - xl) / 2, 1e-6)
            h = -cup * rel * rel - arch * math.sin(math.pi * v) * 0.6 + arch * v * v * -0.4
            p = base + axis * along + side * u + normal * (h + twist * u * v)
            ycel = margin + (1 - v) * (1 - 2 * margin)
            uv = ((cx + x) / 2, 1 - (cy + ycel) / 2)
            row.append((bm.verts.new(p), uv))
        grid.append(row)
    for i in range(len(grid) - 1):
        for k in range(cols):
            vs = [grid[i][k], grid[i][k + 1], grid[i + 1][k + 1], grid[i + 1][k]]
            try:
                f = bm.faces.new([v for v, _ in vs])
            except ValueError:
                continue
            f.material_index = 0
            for loop, (_, uv) in zip(f.loops, vs):
                loop[uvl].uv = uv


def leaf_positions(spec, rng):
    """(t langs twijg, rotatie rond twijg in graden) per blad."""
    n, mode = spec["n"], spec["mode"]
    out = []
    if mode == "toef":
        # eik: een paar losse bladeren onderaan, de meeste in een toef aan het eind
        for i in range(n):
            if i < 3:
                t = 0.35 + 0.15 * i + rng.uniform(-0.03, 0.03)
            else:
                t = 0.80 + 0.2 * (i - 3) / (n - 3) + rng.uniform(-0.02, 0.02)
            out.append((min(t, 0.99), i * 144 + rng.uniform(-20, 20)))
    elif mode == "groepjes":
        groups = 6
        for g in range(groups):
            t = 0.2 + 0.78 * g / (groups - 1)
            for j in range(n // groups + (1 if g < n % groups else 0)):
                out.append((min(t + rng.uniform(-0.02, 0.02), 0.99), g * 137 + j * 110 + rng.uniform(-25, 25)))
    elif mode == "spiraal":
        # wilg: afwisselend in een spiraal (2/5-stand), over bijna de hele scheut
        for i in range(n):
            t = 0.08 + 0.9 * (i + 0.5) / n + rng.uniform(-0.015, 0.015)
            out.append((min(t, 0.99), i * 144 + rng.uniform(-15, 15)))
    elif mode == "geveerd":
        # vlier: paren tegenoverstaande deelblaadjes langs de bladspil, eindblaadje in het verlengde (hoek ~5 graden)
        for k, t in enumerate((0.38, 0.70)):
            for side in (0, 180):
                out.append((t + rng.uniform(-0.02, 0.02), side + rng.uniform(-8, 8)))
        out.append((0.99, rng.uniform(-10, 10), 5.0))
    else:
        for i in range(n):
            t = 0.15 + 0.85 * (i + 0.5) / n + rng.uniform(-0.02, 0.02)
            out.append((min(t, 0.99), (0 if i % 2 else 180) + rng.uniform(-25, 25)))
    return out


def build_twig(name, soort, spec, outline, variant):
    rng = random.Random(sum(map(ord, soort)) * 10 + variant)   # reproduceerbaar (hash() is dat niet)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    pts = stem_curve(spec, rng)
    add_tube(bm, pts, spec["radius"], spec["radius"] * 0.35, uvl)
    nleaves = 0
    scale_var = 1.0 + 0.1 * (variant - 2)
    for pos in leaf_positions(spec, rng):
        t, rot = pos[0], pos[1]
        angle = pos[2] if len(pos) > 2 else spec["angle"]
        p, d = point_on(pts, t)
        rr = math.radians(rot)
        # richting: rond de twijg gedraaid, onder 'angle' van de twijg af; bladeren in een vlak naar het licht (+Y)
        out_dir = Vector((math.cos(rr), math.sin(rr) * 0.35, 0)).normalized()
        a = math.radians(angle + rng.uniform(-10, 10) * (angle > 10))
        axis = (d * math.cos(a) + out_dir * math.sin(a)).normalized()
        if spec["droop"] > 0.05:
            axis = (axis + Vector((0, 0, -0.4 * t))).normalized()
        normal = Vector((0, 1, 0.3)).normalized()
        normal = (normal - axis * normal.dot(axis)).normalized()
        if normal.length < 0.1:
            normal = axis.orthogonal().normalized()
        cell = outline["cells"][rng.randrange(4)]
        size = spec["leaf"] * scale_var * rng.uniform(0.75, 1.1) * (0.8 + 0.25 * t)
        add_leaf(bm, uvl, cell, outline["margin"], p, axis, normal, size, rng, step=spec.get("step", 3))
        nleaves += 1
    if soort == "Meidoorn":   # doorns: kleine kegeltjes
        for i in range(5):
            p, d = point_on(pts, 0.15 + 0.15 * i)
            sd = d.orthogonal().normalized()
            add_tube(bm, [p, p + sd * 0.012 + d * 0.004], 0.0012, 0.0001, uvl, sides=4)

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    coll.instance_offset = (0, 0, 0)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    me.materials.append(bpy.data.materials[f"MI_Blad_{soort}"])
    me.materials.append(bpy.data.materials[f"MI_Twijg_{soort}"])
    for poly in me.polygons:
        poly.use_smooth = True
    return nleaves, len(me.polygons)


def build():
    reset_scene()
    for soort, spec in SPECIES.items():
        material(f"MI_Blad_{soort}", (0.2, 0.35, 0.1))
        material(f"MI_Twijg_{soort}", spec["color"])
        outline = json.loads((BLAD / f"T_Blad_{soort}_omtrek.json").read_text(encoding="utf-8"))
        for v in (1, 2, 3):
            name = f"SM_Twijg_{soort}_{v:02d}"
            nl, nf = build_twig(name, soort, spec, outline, v)
            print(f"[EW] {name}: {nl} bladeren, {nf} vlakken")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    print(f"[EW] twijgen -> {OUT}")


if __name__ == "__main__":
    build()
