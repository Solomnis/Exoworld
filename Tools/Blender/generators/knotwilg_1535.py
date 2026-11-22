"""Genereert Art/Blender/Era1500/Vegetation/Knotwilg_1535.blend: knotwilgen (geknotte schietwilg, Salix alba).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/knotwilg_1535.py
Vooraf:   python Tools/Vegetation/make_leaves.py   (T_Blad_Wilg_omtrek.json)
Daarna:   Tools/Scripts/Export-BlenderAssets.ps1 -Path Art/Blender/Era1500/Vegetation/Knotwilg_1535.blend
          editor: py @Tools/Unreal/import_assets.py --filter SM_Knotwilg_

Waarom een eigen generator (roadmap "Biodiversiteit", 2026-11-21): de PVE-groeier maakt vrij groeiende bomen; een knotwilg
is juist het tegendeel: een korte dikke stam die elke 3-5 jaar op ~2 m wordt afgezet (knotten, voor geriefhout: tenen
voor manden en vlechtwerk, staken). Daardoor:
  - stam 1,6-2,3 m, 26-36 cm dik, vaak scheef, diep gegroefde schors, uitlopende voet;
  - kop: breder dan de stam, knoestig, met oude zaagstompen;
  - scheuten: recht, uit de kop omhoog en licht uitwaaierend, 1-3 m (afhankelijk van hoe lang geleden geknot);
  - smalle bladeren verspreid langs de scheut (zelfde blad als SM_Twijg_Wilg).
Varianten: A gewoon (2-3 jaar), B pas geknot (korte scheuten), C lang niet geknot (lange, zwaardere scheuten).
Materialen: MI_Schors (eikenschors, M_EW_Surface; wilgenschors is even diep gegroefd), MI_Twijg_Wilg en MI_Blad_Wilg
(setup_trees_pve.py, soort Wilg). Statisch (geen wind), Nanite. Botsing: een doos om de stam.
"""
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scale_refs import reset_scene, material  # noqa: E402
import twigs_1535 as tw  # noqa: E402  (add_tube, add_leaf, point_on)

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Vegetation/Knotwilg_1535.blend"
BLAD = ROOT / "Art/Textures/Shared/Blad"

# hoogte stam (m), straal (m), scheefstand (graden), aantal scheuten, lengte scheuten (m), zaadje
VARIANTS = {
    "A": dict(seed=1535, h=1.95, r=0.30, lean=8, rods=55, rodlen=(1.3, 2.5)),
    "B": dict(seed=1404, h=2.25, r=0.36, lean=13, rods=45, rodlen=(0.7, 1.5)),
    "C": dict(seed=2026, h=1.65, r=0.27, lean=5, rods=62, rodlen=(1.8, 3.2)),
}
SIDES = 22          # hoekpunten rond de stam
MAT_LEAF, MAT_TWIG, MAT_BARK = 0, 1, 2
HEAD_SWELL = 0.85   # m onder de kop waarover de stam uitloopt
HEAD_F = 1.32       # breedte van de kop t.o.v. de stam
HEAD_TOP = 0.26     # hoogte van het afgeronde bovenvlak (m)


def noise1(x, seeds):
    """Zachte 1D-ruis uit een paar sinussen (reproduceerbaar)."""
    return sum(a * math.sin(x * f + p) for a, f, p in seeds)


def trunk_profile(z, v, rng_seeds):
    """Straalfactor op hoogte z (m): uitlopende voet, dikke stam die naar boven geleidelijk uitloopt in een brede,
    vrij platte kop (2026-11-22: eerste versie had een smalle hals onder een bol van 1,6x = paddenstoel)."""
    h, r = v["h"], v["r"]
    if z < 0.45:
        f = 1.0 + 0.35 * (1 - z / 0.45) ** 2                     # voet loopt uit (wortelaanzet)
    elif z < h - HEAD_SWELL:
        f = 1.0 - 0.03 * (z - 0.45) / max(h - 1.0, 0.1)          # nauwelijks taps
    elif z < h + 0.05:
        k = (z - (h - HEAD_SWELL)) / (HEAD_SWELL + 0.05)
        f = 0.97 + (HEAD_F - 0.97) * k ** 1.6                    # loopt geleidelijk uit, breedst bovenaan
    else:
        k = min((z - (h + 0.05)) / HEAD_TOP, 1.0)
        f = HEAD_F * max(1 - k ** 3, 0.0) ** 0.5 + 0.04          # platte, afgeronde bovenkant
    return r * f


def build_trunk(bm, uvl, v, rng):
    """Stam + kop als ringen met groeven en knobbels; ondereind 15 cm in de grond, bovenaan dicht."""
    h = v["h"]
    lean = math.radians(v["lean"])
    lean_dir = rng.uniform(0, 2 * math.pi)
    ld = Vector((math.cos(lean_dir), math.sin(lean_dir), 0))
    seeds_r = [(rng.uniform(0.6, 1.0), rng.uniform(1.5, 3.0), rng.uniform(0, 6)) for _ in range(3)]
    furrows = rng.randint(9, 14)
    burls = [(rng.uniform(0, 2 * math.pi), rng.uniform(h - 0.45, h + 0.12), rng.uniform(0.03, 0.08), rng.uniform(0.25, 0.5))
             for _ in range(rng.randint(8, 12))]
    # ook op de stam een paar zwellingen (oude wonden, overgroeide takaanzetten)
    burls += [(rng.uniform(0, 2 * math.pi), rng.uniform(0.4, h - 0.4), rng.uniform(0.03, 0.07), rng.uniform(0.3, 0.6))
              for _ in range(rng.randint(2, 4))]
    zs = [-0.15, 0.0, 0.1, 0.2, 0.32, 0.45]
    z = 0.45
    while z < h - HEAD_SWELL:
        z += 0.18
        zs.append(min(z, h - HEAD_SWELL))
    zs += [h - 0.7, h - 0.55, h - 0.4, h - 0.27, h - 0.15, h - 0.05,
           h + 0.05, h + 0.12, h + 0.18, h + 0.22, h + 0.25, h + 0.27, h + 0.05 + HEAD_TOP]
    rings = []
    centers = []
    for zi in zs:
        bend = math.sin(lean) * zi * (0.6 + 0.4 * min(zi / h, 1.2))               # scheef, iets krom
        c = ld * bend + Vector((0, 0, zi)) + Vector((noise1(zi, seeds_r) * 0.02, noise1(zi + 5, seeds_r) * 0.02, 0))
        base = trunk_profile(zi, v, seeds_r)
        ring = []
        for k in range(SIDES):
            a = 2 * math.pi * k / SIDES
            f = 1.0 + 0.055 * math.sin(a * furrows + noise1(zi * 2, seeds_r)) \
                + 0.05 * noise1(a * 2 + zi * 3, seeds_r) / 1.8
            for ba, bz, bh, bw in burls:                                           # knobbels op de kop
                da = math.atan2(math.sin(a - ba), math.cos(a - ba))
                f += bh * math.exp(-(da / bw) ** 2 - ((zi - bz) / 0.12) ** 2) / max(v["r"], 0.1)
            p = c + Vector((math.cos(a), math.sin(a), 0)) * base * f
            ring.append(bm.verts.new(p))
        rings.append(ring)
        centers.append(c)
    circ = 2 * math.pi * v["r"]
    for i in range(len(rings) - 1):
        for k in range(SIDES):
            k2 = (k + 1) % SIDES
            f = bm.faces.new([rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]])
            f.material_index = MAT_BARK
            for loop, (kk, ii) in zip(f.loops, [(k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1)]):
                loop[uvl].uv = (kk / SIDES * circ, zs[ii])                     # schors ~1 m per UV-eenheid
    top = bm.verts.new(centers[-1] + Vector((0, 0, 0.02)))
    for k in range(SIDES):
        k2 = (k + 1) % SIDES
        f = bm.faces.new([rings[-1][k], rings[-1][k2], top])
        f.material_index = MAT_BARK
        for loop, uv in zip(f.loops, [(k / SIDES * circ, zs[-1]), ((k + 1) / SIDES * circ, zs[-1]), (0.5, zs[-1] + 0.3)]):
            loop[uvl].uv = uv
    return centers, ld


def head_point(v, centers, ang, rng):
    """Punt op het bovenvlak van de kop (waar de scheuten uitlopen) en de buitenwaartse richting daar."""
    h = v["h"]
    c = centers[-6]                                     # ring rond h + 0,12
    frac = math.sqrt(rng.uniform(0.05, 1.0))            # gelijkmatig over het bovenvlak
    rr = trunk_profile(h + 0.05, v, None) * 0.9 * frac
    out = Vector((math.cos(ang), math.sin(ang), 0))
    z = h + 0.05 + HEAD_TOP * max(1 - (0.9 * frac) ** 3, 0.0) ** 0.5 - 0.03   # op het bovenvlak
    return Vector((c.x, c.y, z)) + out * rr, out, frac


def build_rods(bm, uvl, v, centers, outline, rng):
    n_leaves = 0
    for i in range(v["rods"]):
        ang = rng.uniform(0, 2 * math.pi)
        p0, out, frac = head_point(v, centers, ang, rng)
        L = rng.uniform(*v["rodlen"]) * (1.0 - 0.25 * frac)            # randscheuten iets korter
        tilt = math.radians(5 + 45 * frac ** 1.3 + rng.uniform(-5, 5))  # randscheuten veel schuiner: fontein
        d0 = (Vector((0, 0, 1)) * math.cos(tilt) + out * math.sin(tilt)).normalized()
        spread = rng.uniform(0.05, 0.25) * (0.5 + frac)               # doorbuigen naar buiten met de lengte
        wob = (rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03))
        pts = []
        for j in range(13):
            s = L * j / 12
            p = p0 + d0 * s + out * spread * s * s / max(L, 0.1) + Vector((wob[0], wob[1], 0)) * math.sin(s * 2.1)
            pts.append(p)
        r0 = 0.007 + 0.006 * L / 3.0
        start = len(bm.faces)
        tw.add_tube(bm, pts, r0, 0.0025, uvl, sides=6)
        for f in list(bm.faces)[start:]:
            f.material_index = MAT_TWIG
        branches = [(pts, 0.2)]
        # zijscheutjes op langere (oudere) scheuten: 1-3 stuks, schuin omhoog naar buiten
        if L > 1.4:
            for _ in range(rng.randint(1, 3)):
                tb = rng.uniform(0.35, 0.75)
                pb, db = tw.point_on(pts, tb)
                sa = rng.uniform(0, 2 * math.pi)
                sd = (db.orthogonal() * math.cos(sa) + db.cross(db.orthogonal()) * math.sin(sa)).normalized()
                dir_b = (db * math.cos(math.radians(32)) + sd * math.sin(math.radians(32))).normalized()
                Lb = rng.uniform(0.3, 0.7) * L / 2.5
                bpts = [pb + dir_b * Lb * j / 6 + Vector((0, 0, 0.04 * Lb * (j / 6) ** 2)) for j in range(7)]
                start = len(bm.faces)
                tw.add_tube(bm, bpts, 0.004, 0.0018, uvl, sides=5)
                for f in list(bm.faces)[start:]:
                    f.material_index = MAT_TWIG
                branches.append((bpts, 0.1))
        for bpts, t0 in branches:
          blen = sum((bpts[j + 1] - bpts[j]).length for j in range(len(bpts) - 1))
          n = int(blen / 0.026)
          for k in range(n):
            t = t0 + (0.99 - t0) * (k + 0.5) / n + rng.uniform(-0.01, 0.01)
            p, d = tw.point_on(bpts, min(t, 0.99))
            rot = math.radians(k * 144 + rng.uniform(-15, 15))
            side = d.orthogonal().normalized()
            side2 = d.cross(side).normalized()
            radial = (side * math.cos(rot) + side2 * math.sin(rot)).normalized()
            a = math.radians(rng.uniform(25, 45))
            axis = (d * math.cos(a) + radial * math.sin(a)).normalized()
            normal = Vector((0, 0, 1)) - axis * axis.z
            if normal.length < 0.1:
                normal = radial
            normal.normalize()
            size = 0.10 * rng.uniform(0.75, 1.1) * (0.75 + 0.3 * t)
            cell = outline["cells"][rng.randrange(4)]
            start = len(bm.faces)
            tw.add_leaf(bm, uvl, cell, outline["margin"], p, axis, normal, size, rng, step=3, cols=2)
            for f in list(bm.faces)[start:]:
                f.material_index = MAT_LEAF
            n_leaves += 1
    return n_leaves


def build_stubs(bm, uvl, v, centers, rng):
    """Oude zaagstompen op de kop: korte dikke stompjes met een vlakke snede."""
    for _ in range(rng.randint(4, 8)):
        ang = rng.uniform(0, 2 * math.pi)
        p0, out, _ = head_point(v, centers, ang, rng)
        d = (Vector((0, 0, 1)) + out * rng.uniform(0.2, 0.8)).normalized()
        L = rng.uniform(0.04, 0.12)
        start = len(bm.faces)
        tw.add_tube(bm, [p0 - d * 0.03, p0 + d * L * 0.5, p0 + d * L], rng.uniform(0.025, 0.05), rng.uniform(0.02, 0.04), uvl, sides=8)
        for f in list(bm.faces)[start:]:
            f.material_index = MAT_BARK


def build_variant(name, v, outline, mats):
    rng = random.Random(v["seed"])
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    centers, _ = build_trunk(bm, uvl, v, rng)
    build_stubs(bm, uvl, v, centers, rng)
    n_leaves = build_rods(bm, uvl, v, centers, outline, rng)
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    for poly in me.polygons:
        poly.use_smooth = True
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    coll.instance_offset = (0, 0, 0)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    # botsing: doos om de stam (tot onder de kop), convex
    r = v["r"] * 1.05
    top = centers[-8]
    lo = Vector((min(0.0, top.x) - r, min(0.0, top.y) - r, 0.0))
    hi = Vector((max(0.0, top.x) + r, max(0.0, top.y) + r, v["h"]))
    cbm = bmesh.new()
    bmesh.ops.create_cube(cbm, size=1.0)
    for vert in cbm.verts:
        vert.co = Vector((lo.x if vert.co.x < 0 else hi.x, lo.y if vert.co.y < 0 else hi.y, lo.z if vert.co.z < 0 else hi.z))
    cme = bpy.data.meshes.new(f"UCX_{name}_00")
    cbm.to_mesh(cme)
    cbm.free()
    cob = bpy.data.objects.new(f"UCX_{name}_00", cme)
    cob.display_type = "WIRE"
    cob.hide_render = True
    coll.objects.link(cob)
    return n_leaves, len(me.polygons)


def build():
    reset_scene()
    mats = [material("MI_Blad_Wilg", (0.30, 0.36, 0.22)), material("MI_Twijg_Wilg", (0.44, 0.38, 0.20)),
            material("MI_Schors", (0.30, 0.27, 0.23))]
    outline = json.loads((BLAD / "T_Blad_Wilg_omtrek.json").read_text(encoding="utf-8"))
    for key, v in VARIANTS.items():
        name = f"SM_Knotwilg_{key}"
        nl, nf = build_variant(name, v, outline, mats)
        print(f"[EW] {name}: stam {v['h']:.2f} m, {v['rods']} scheuten, {nl} bladeren, {nf} vlakken")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    print(f"[EW] knotwilgen -> {OUT}")


if __name__ == "__main__":
    build()
