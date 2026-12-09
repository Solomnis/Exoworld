"""Genereert Art/Blender/Era1500/Props/Market_1535.blend: kramen, waren en vaste stukken voor de Markt van Hattem (1535).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/market_1535.py [-- --render <map>]
          --render <map>  maakt na het opslaan ook overzichtsrenders (markt_overzicht.png, markt_waren.png)
Export:   Tools/Scripts/Export-BlenderAssets.ps1 -Path Art/Blender/Era1500/Props/Market_1535.blend
Onderzoek en maten: docs/research/MARKT_1535.md (Aertsen/Beuckelaer/Bruegel; geen waag vóór 1621, geen stenen pomp
vóór de 18e eeuw: daarom een waterput met windas en een waagbalk in de open lucht).

Assets (draaipunt midden onderaan op maaiveld; kramen: klantkant = -Y, verkoper staat aan +Y):
  SM_Markt_Kraam_A          schragentafel 2,6 m, vier palen, schuine linnen luifel met gevouwen valletje voor
  SM_Markt_Kraam_B          schragentafel 3,0 m, nokpaal met okergeel zeildoek (zadelvorm), achterkleed
  SM_Markt_Kraam_C          schragentafel 2,0 m, uitkragende luifel op twee achterpalen met schoren (open voorkant)
  SM_Markt_Kraam_Open       kraam zonder luifel: tafel + trapvormig rek erachter (aardewerk, waren)
  SM_Markt_Schragentafel    losse tafel: twee schragen (bokken) met een blad van drie planken, 2,0 m
  SM_Markt_Waterput         gemetselde put (Ø 1,7 m) met hardstenen rand, windas, zwengel, emmer en plankendak
  SM_Markt_Waagbalk         eiken galg met ijzeren balans en twee koperen schalen, blok met gewichten
  SM_Markt_Mand_Leeg / _Groente / _Brood   wilgentenen mand met hengsel (leeg, kool/rapen/uien, broden)
  SM_Markt_Haringvat        open haringvat met pekel en haring (krans, op hun zij, half in de pekel)
  SM_Markt_Visplank         natte plank met haring en twee grotere vissen plat op hun zij (vistafel)
  SM_Markt_Kist_Laken       open eiken kist (deksel open) met rollen laken (rood, blauw, ongeverfd)
  SM_Markt_Aardewerk_Stapel plank met gestapelde kommen, borden, kruiken en een grape
  SM_Markt_Kaas_Stapel      plank op blokken met stapels kaaswielen
Materiaalslots (Unreal koppelt op naam; nieuwe instanties maakt Tools/Unreal/setup_hattem_market.py):
  bestaand: MI_Eiken, MI_IJzer, MI_Aardewerk, MI_Linnen, MI_Baksteen_Groot, MI_Zandsteen
  nieuw:    MI_HoutGrijs, MI_Zeildoek, MI_Vlechtwerk, MI_Kaas, MI_Brood, MI_Kool, MI_Raap, MI_Ui, MI_Vis, MI_VisRug,
            MI_Pekel, MI_Laken_Rood, MI_Laken_Blauw, MI_Koper, MI_Glazuur
v3 (2026-11-16, rekwisieten "organischer"; bouwstenen in organic_1535.py): gehakte schragen en tafelbladen van ongelijke
planken met kieren en spijkers, kromme ronde palen en latten, luifels die onregelmatig bollen; de put met een licht
scheve, bollende bakstenen schacht, een rand van losse zandstenen blokken, gehakte stijlen, een windas met opgewonden
touw, een duigen-emmer en een dak van ongelijke planken met latten over de kieren; manden met echt vlechtwerk (rijen om
en om voor/achter de staken, licht ovaal en scheef, getwijnde rand en hengsel); haringvat uit losse duigen.
Hout met nerf: MI_Eikenbalk (en MI_EikenbalkGrijs, verweerd; setup_hattem_market.py maakt die instantie).
Realisme: harde delen krijgen een Bevel (2 segmenten, alleen randen > 40 graden) + Weighted Normal; doek een Solidify;
eten en vlechtwerk zijn zacht gearceerd. UV's op wereldmaat (1 UV = 1 m). Collision (UCX_) alleen waar je ertegen loopt.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scale_refs import reset_scene, box_uv  # noqa: E402
import organic_1535 as og  # noqa: E402
from hattem_church import bm_hull, bm_box as _bm_box  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Props/Market_1535.blend"
MATS = {}
TAU = 2 * math.pi


# --- geometrie-hulpjes ---------------------------------------------------------------------------
def bm_box(x0, x1, y0, y1, z0, z1):
    return _bm_box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))


def xf(bm, loc=(0, 0, 0), rz=0.0, ry=0.0, rx=0.0):
    """Draaien (radialen, eerst X, dan Y, dan Z) en verplaatsen."""
    m = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")
    bmesh.ops.transform(bm, verts=bm.verts, matrix=m)
    return bm


def rod(p0, p1, r, sides=4):
    """Staaf/paal tussen twee punten (convex, 'sides' zijden)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()
    a = d.orthogonal().normalized()
    b = d.cross(a)
    pts = [p + (a * math.cos(t) + b * math.sin(t)) * r for p in (p0, p1)
           for t in [TAU * k / sides + math.pi / sides for k in range(sides)]]
    return bm_hull(pts)


def tube(pts, r, sides=6):
    """Buis langs een polylijn (hengsels, oren): ringen met meegedraaid assenstelsel, dichte uiteinden."""
    pts = [Vector(p) for p in pts]
    bm = bmesh.new()
    rings, a = [], None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.orthogonal().normalized() if a is None else (a - d * a.dot(d)).normalized()
        b = d.cross(a)
        rings.append([bm.verts.new(p + (a * math.cos(t) + b * math.sin(t)) * r) for t in [TAU * k / sides for k in range(sides)]])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new((r0[k], r0[(k + 1) % sides], r1[(k + 1) % sides], r1[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def revolve(profile, seg=20, cap_bottom=True, cap_top=False, radial=None, center=(0, 0, 0)):
    """Draaivorm uit [(r, z), ...] (onder naar boven). radial(theta, k) -> extra straal (m) voor vlechtwerk e.d.
    UV: u = omtrek in m, v = hoogte langs het profiel in m."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    rings = []
    for k, (r, z) in enumerate(profile):
        ring = []
        for i in range(seg):
            t = TAU * i / seg
            rr = r + (radial(t, k) if radial else 0.0)
            ring.append(bm.verts.new((center[0] + rr * math.cos(t), center[1] + rr * math.sin(t), center[2] + z)))
        rings.append(ring)
    vacc = [0.0]
    for k in range(1, len(profile)):
        vacc.append(vacc[-1] + math.dist(profile[k], profile[k - 1]))
    for k in range(len(rings) - 1):
        r0 = max(profile[k][0], profile[k + 1][0], 0.01)
        for i in range(seg):
            j = (i + 1) % seg
            f = bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
            for loop, (ii, kk) in zip(f.loops, ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))):
                loop[uv].uv = (TAU * r0 * ii / seg, vacc[kk])
    for cap, ring in ((cap_bottom, list(reversed(rings[0]))), (cap_top, rings[-1])):
        if cap:
            f = bm.faces.new(ring)
            for loop in f.loops:
                loop[uv].uv = (loop.vert.co.x, loop.vert.co.y)
    # Geen recalc_face_normals: bij open schillen (kom, binnenwand put, kruikhals) raadt Blender de richting per stuk en
    # draaide hij hele banden om -> doorkijk (feedback 7/8-11-2026). De richting volgt uit de opbouw: de normaal staat links
    # van de profielrichting, dus een profiel omhoog = naar buiten, omlaag/naar binnen = naar de as/omhoog; bodem omlaag,
    # deksel omhoog.
    return bm


def blob(c, rx, ry, rz, seg=10, rings=6, amp=0.0, seed=0.0, flat=None, top_pull=0.0, bottom_pull=0.0):
    """Organische bol (eten): ruis op de straal, platte onderkant, punt boven/onder (ui, raap)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        f = 1.0 + amp * noise.noise(Vector((x * 1.7 + seed, y * 1.7 - seed, z * 1.7 + 0.5 * seed)))
        if z > 0 and top_pull:       # puntje (ui)
            z = z + top_pull * z ** 3
            x *= 1.0 - 0.5 * top_pull * z ** 2
            y *= 1.0 - 0.5 * top_pull * z ** 2
        if z < 0 and bottom_pull:
            z = z - bottom_pull * (-z) ** 3
            x *= 1.0 - 0.5 * bottom_pull * (-z) ** 2
            y *= 1.0 - 0.5 * bottom_pull * (-z) ** 2
        p = Vector((c[0] + x * rx * f, c[1] + y * ry * f, c[2] + z * rz * f))
        if flat is not None and p.z < flat:
            p.z = flat
        v.co = p
    return bm


def sheet(grid):
    """Doek als vlak raster grid[i][j] = (x, y, z). UV: u = x, v = afstand langs j (m). Dikte via Solidify."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    # tweede UV-kanaal "Wapper" (2026-11-25, wind op doek): 0 aan de randen van het raster (vast aan palen/lijn), 1 in het
    # midden; M_EW_Surface leest UV1.x als gewicht voor het wapperen (alleen bij de _W-materialen)
    wuv = bm.loops.layers.uv.new("Wapper")
    ni, nj = len(grid), len(grid[0])
    wgt = lambda i, j: math.sin(math.pi * i / max(ni - 1, 1)) * math.sin(math.pi * j / max(nj - 1, 1))
    vs = [[bm.verts.new(p) for p in row] for row in grid]
    vacc = []
    for row in grid:
        acc = [0.0]
        for j in range(1, len(row)):
            acc.append(acc[-1] + math.dist(row[j], row[j - 1]))
        vacc.append(acc)
    for i in range(len(grid) - 1):
        for j in range(len(grid[0]) - 1):
            f = bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
            for loop, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uv].uv = (grid[ii][jj][0], vacc[ii][jj])
                loop[wuv].uv = (wgt(ii, jj), 0.0)
    return bm


# --- asset ---------------------------------------------------------------------------------------
class Asset:
    """Verzamelt stukken per (materiaal, soort). Soort: 'hard' = Bevel + Weighted Normal, 'zacht' = glad gearceerd,
    'doek' = Solidify + glad. Bij done() ontstaat per combinatie één object met de modifiers (niet toegepast)."""

    def __init__(self, name):
        self.name = name
        self.coll = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(self.coll)
        self.coll.instance_offset = (0, 0, 0)
        self.parts = {}
        self.n_ucx = 0
        self.rng = og.rng_for(name)

    def add(self, mat, bm, kind="hard", uv="box", wapper=True):
        # wapperend doek: eigen materiaal met Wapperen aan (setup_wapper_materials.py); alleen met het UV-kanaal "Wapper"
        # uit sheet() (anders leest het materiaal een willekeurige UV1), en niet voor doek dat plat ligt (wapper=False)
        if kind == "doek" and wapper and mat in WAPPER and "Wapper" in bm.loops.layers.uv:
            mat = mat + "_W"
        if kind == "hard" and bm.verts:          # dunne staafjes/banden: geen bevel (die klapt dan in elkaar)
            lo = [min(v.co[i] for v in bm.verts) for i in range(3)]
            hi = [max(v.co[i] for v in bm.verts) for i in range(3)]
            if min(h - l for h, l in zip(hi, lo)) < 0.025:
                kind = "zacht"
        if uv == "box":
            box_uv(bm)
        me = bpy.data.meshes.new("tmp")
        bm.to_mesh(me)
        bm.free()
        self.parts.setdefault((mat, kind), bmesh.new()).from_mesh(me)
        bpy.data.meshes.remove(me)

    def ucx(self, bm):
        me = bpy.data.meshes.new(f"UCX_{self.name}_{self.n_ucx:02d}")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(me.name, me)
        self.coll.objects.link(ob)
        ob.display_type = "WIRE"
        ob.hide_render = True
        self.n_ucx += 1

    def ucx_box(self, x0, x1, y0, y1, z0, z1):
        self.ucx(bm_box(x0, x1, y0, y1, z0, z1))

    def done(self):
        for (mat, kind), bm in self.parts.items():
            me = bpy.data.meshes.new(f"{self.name}_{mat}_{kind}")
            bm.to_mesh(me)
            bm.free()
            if mat not in MATS and mat.endswith("_W"):   # _W = zelfde Blender-materiaal, eigen slotnaam voor Unreal
                MATS[mat] = MATS[mat[:-2]].copy()
                MATS[mat].name = mat
            me.materials.append(MATS[mat])
            for p in me.polygons:
                p.use_smooth = kind != "plat"          # plat: duigen, hoepels, planken (geen kussentjes)
            ob = bpy.data.objects.new(me.name, me)
            self.coll.objects.link(ob)
            if kind == "hard":
                bev = ob.modifiers.new("Bevel", "BEVEL")
                bev.width = 0.006
                bev.segments = 2
                bev.limit_method = "ANGLE"
                bev.angle_limit = math.radians(40)
                bev.use_clamp_overlap = True
                bev.harden_normals = False
                wn = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
                wn.keep_sharp = True
                wn.weight = 50
            elif kind == "doek":
                so = ob.modifiers.new("Solidify", "SOLIDIFY")
                so.thickness = 0.006
                so.offset = 0.0
                so.use_even_offset = True


# doek dat wappert (kind "doek" met deze materialen -> slot <naam>_W); MI_Kleed ligt op de grond en wappert niet
WAPPER = {"MI_Zeildoek", "MI_Laken_Blauw", "MI_Laken_Rood", "MI_Linnen"}


# --- materialen (Blender: PBR met ruis-variatie; Unreal gebruikt de slotnaam) ------------------------
MAT_DEFS = {
    # naam: (kleur 1, kleur 2, ruwheid min-max, metaal, ruisschaal, bobbel)
    "MI_Eiken": ((0.36, 0.26, 0.17), (0.50, 0.38, 0.26), (0.55, 0.85), 0.0, 9.0, 0.25),
    "MI_HoutGrijs": ((0.36, 0.33, 0.29), (0.50, 0.46, 0.40), (0.7, 0.95), 0.0, 9.0, 0.3),
    "MI_Eikenbalk": ((0.36, 0.30, 0.23), (0.46, 0.39, 0.30), (0.6, 0.9), 0.0, 9.0, 0.25),
    "MI_EikenbalkGrijs": ((0.38, 0.35, 0.31), (0.50, 0.47, 0.42), (0.7, 0.95), 0.0, 9.0, 0.3),
    "MI_IJzer": ((0.20, 0.20, 0.21), (0.36, 0.32, 0.28), (0.45, 0.8), 0.9, 14.0, 0.15),
    "MI_Koper": ((0.78, 0.58, 0.32), (0.60, 0.42, 0.25), (0.3, 0.6), 1.0, 10.0, 0.1),
    "MI_Aardewerk": ((0.66, 0.36, 0.22), (0.76, 0.46, 0.30), (0.6, 0.85), 0.0, 12.0, 0.15),
    "MI_Glazuur": ((0.62, 0.45, 0.14), (0.50, 0.50, 0.20), (0.12, 0.3), 0.0, 6.0, 0.05),
    "MI_Kleed": ((0.45, 0.40, 0.34), (0.38, 0.33, 0.28), (0.85, 0.95), 0.0, 6.0, 0.15),
    "MI_Linnen": ((0.70, 0.66, 0.57), (0.58, 0.54, 0.46), (0.8, 0.95), 0.0, 6.0, 0.15),
    "MI_Hennep": ((0.30, 0.24, 0.15), (0.42, 0.34, 0.22), (0.8, 0.95), 0.0, 6.0, 0.2),
    "MI_Zeildoek": ((0.76, 0.62, 0.40), (0.68, 0.54, 0.34), (0.8, 0.95), 0.0, 5.0, 0.15),
    "MI_Laken_Rood": ((0.62, 0.20, 0.15), (0.52, 0.15, 0.12), (0.8, 0.95), 0.0, 8.0, 0.1),
    "MI_Laken_Blauw": ((0.25, 0.35, 0.55), (0.20, 0.30, 0.48), (0.8, 0.95), 0.0, 8.0, 0.1),
    "MI_Vlechtwerk": ((0.62, 0.50, 0.32), (0.48, 0.37, 0.22), (0.7, 0.9), 0.0, 25.0, 0.4),
    "MI_Kaas": ((0.86, 0.66, 0.30), (0.78, 0.55, 0.22), (0.5, 0.7), 0.0, 10.0, 0.15),
    "MI_Brood": ((0.66, 0.45, 0.24), (0.78, 0.60, 0.36), (0.7, 0.9), 0.0, 14.0, 0.3),
    "MI_Kool": ((0.50, 0.62, 0.38), (0.66, 0.76, 0.50), (0.45, 0.7), 0.0, 18.0, 0.3),
    "MI_Raap": ((0.82, 0.78, 0.70), (0.45, 0.20, 0.38), (0.4, 0.6), 0.0, 6.0, 0.1),
    "MI_Ui": ((0.72, 0.50, 0.25), (0.82, 0.66, 0.40), (0.35, 0.55), 0.0, 10.0, 0.1),
    "MI_Vis": ((0.70, 0.72, 0.74), (0.55, 0.58, 0.62), (0.25, 0.4), 0.0, 12.0, 0.1),      # zilveren flank/buik
    "MI_VisRug": ((0.20, 0.27, 0.30), (0.12, 0.17, 0.20), (0.25, 0.4), 0.0, 12.0, 0.1),  # donkere rug, vinnen
    "MI_Pekel": ((0.20, 0.19, 0.15), (0.28, 0.26, 0.20), (0.05, 0.15), 0.0, 4.0, 0.0),
    "MI_Baksteen_Groot": ((0.62, 0.32, 0.22), (0.72, 0.42, 0.30), (0.75, 0.95), 0.0, 6.0, 0.3),
    "MI_Zandsteen": ((0.60, 0.60, 0.57), (0.70, 0.69, 0.65), (0.6, 0.85), 0.0, 8.0, 0.25),
    # Markt diverser (stap 7a2, 2026-11-20)
    "MI_Appel": ((0.62, 0.20, 0.10), (0.62, 0.55, 0.20), (0.3, 0.5), 0.0, 8.0, 0.05),
    "MI_AppelGeel": ((0.66, 0.62, 0.22), (0.55, 0.60, 0.20), (0.3, 0.5), 0.0, 8.0, 0.05),
    "MI_Ei": ((0.86, 0.78, 0.64), (0.80, 0.70, 0.55), (0.4, 0.6), 0.0, 10.0, 0.05),
    "MI_Kip": ((0.62, 0.42, 0.22), (0.80, 0.74, 0.62), (0.8, 0.95), 0.0, 20.0, 0.3),
    "MI_Stro": ((0.78, 0.66, 0.40), (0.62, 0.50, 0.28), (0.8, 0.95), 0.0, 30.0, 0.3),
    "MI_Kruid": ((0.38, 0.40, 0.24), (0.50, 0.46, 0.30), (0.8, 0.95), 0.0, 25.0, 0.3),
    "MI_Wilg": ((0.80, 0.70, 0.52), (0.70, 0.60, 0.44), (0.6, 0.85), 0.0, 9.0, 0.15),
}


def pbr(name, c1, c2, rough, metal, scale, bump):
    """Kleuren in MAT_DEFS zijn sRGB (zoals op een foto geprikt); Blender rekent lineair."""
    c1, c2 = tuple(c ** 2.2 for c in c1), tuple(c ** 2.2 for c in c2)
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*c1, 1.0)
    if m.node_tree is None:          # Blender 5: materialen hebben altijd nodes
        m.use_nodes = True
    nt = m.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None) or nodes.new("ShaderNodeBsdfPrincipled")
    out = next((n for n in nodes if n.type == "OUTPUT_MATERIAL"), None) or nodes.new("ShaderNodeOutputMaterial")
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nodes.new("ShaderNodeTexCoord")
    nz = nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 8.0
    links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[0].color = (*c1, 1)
    ramp.color_ramp.elements[1].color = (*c2, 1)
    links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    mr = nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough
    links.new(nz.outputs["Fac"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = metal
    if bump:
        bp = nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.01
        nz2 = nodes.new("ShaderNodeTexNoise")
        nz2.inputs["Scale"].default_value = scale * 6
        links.new(tc.outputs["Object"], nz2.inputs["Vector"])
        links.new(nz2.outputs["Fac"], bp.inputs["Height"])
        links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


# --- bouwstenen ----------------------------------------------------------------------------------
WOOD = {"MI_Eiken": og.BEAM, "MI_HoutGrijs": "MI_EikenbalkGrijs"}      # vlak eiken -> gehakt eiken met nerf


def balk(a, p0, p1, w, d, mat="MI_Eiken", sag=0.0, wob=1.0, up=None):
    a.add(WOOD.get(mat, mat), og.hewn(a.rng, p0, p1, w, d, sag=sag, wob=wob, up=up), uv="keep")


def stok(a, p0, p1, r, sides=8, mat="MI_Eiken"):
    """Ronde lat/paal: licht krom en ongelijk (vervangt rod() voor hout in v3)."""
    a.add(WOOD.get(mat, mat), og.pole(a.rng, p0, p1, r, segs=max(sides, 6), taper=0.05, cut=0.015, bow=0.012), uv="keep")


def schraag(a, x, D, H, mat="MI_Eiken"):
    """Bok onder een tafelblad: gehakte dwarsbalk langs Y en vier gespreide, ongelijke poten."""
    rng = a.rng
    top = H - 0.035
    balk(a, (x, -D / 2 + 0.06, top - 0.035), (x, D / 2 - 0.06, top - 0.035), 0.08, 0.07, mat, wob=0.6, up=(0, 0, 1))
    for sy in (-1, 1):
        y = sy * (D / 2 - 0.14)
        for sx in (-1, 1):
            foot = (x + sx * rng.uniform(0.11, 0.15), y + sy * rng.uniform(0.08, 0.12), 0.0)
            balk(a, (x + sx * 0.01, y, top - 0.04), foot, 0.045, 0.045, mat, wob=1.2)
    balk(a, (x, -D / 2 + 0.2, 0.32), (x, D / 2 - 0.2, 0.32 + rng.uniform(-0.02, 0.02)), 0.03, 0.03, mat, wob=1.5)


def tafelblad(a, L, D, H, mat="MI_Eiken", rng=None, n=3, nails_x=()):
    """Blad van n ongelijke, licht kromme planken met kieren; spijkers boven de schragen. Bovenkant blijft op H (+-4 mm),
    zodat waren uit setup_hattem_market.py (TABLE_H) blijven staan."""
    rng = rng or a.rng
    ws = [rng.uniform(0.8, 1.2) for _ in range(n)]
    gaps = [rng.uniform(0.003, 0.008) for _ in range(n)]
    k_ = (D - sum(gaps)) / sum(ws)
    y = -D / 2
    t = 0.035
    for k in range(n):
        w = ws[k] * k_
        yc = y + gaps[k] / 2 + w / 2
        y += w + gaps[k]
        x0, x1 = -L / 2 + rng.uniform(-0.04, 0.03), L / 2 + rng.uniform(-0.03, 0.04)
        dz = rng.uniform(-0.002, 0.002)
        balk(a, (x0, yc, H - t / 2 + dz), (x1, yc + rng.uniform(-0.006, 0.006), H - t / 2 + dz), w, t, mat, wob=0.5,
             up=(0, 0, 1))
        for xn in nails_x:
            for dy in (-w / 4, w / 4):
                a.add("MI_IJzer", og.nail(rng, (xn + rng.uniform(-0.02, 0.02), yc + dy, H + dz + 0.002)), "zacht", uv="keep")


def tafel(a, L, D, H, mat="MI_Eiken", seed=1, collide=True):
    xs = (-L / 2 + 0.3, L / 2 - 0.3)
    for x in xs:
        schraag(a, x, D, H, mat)
    tafelblad(a, L, D, H, mat, random.Random(seed), nails_x=xs)
    if collide:
        a.ucx_box(-L / 2, L / 2, -D / 2, D / 2, 0.0, H)


def paal(a, x, y, h, r=0.045, foot=True):
    rng = a.rng
    top = (x + rng.uniform(-0.015, 0.015), y + rng.uniform(-0.015, 0.015), h + rng.uniform(-0.02, 0.01))
    stok(a, (x, y, 0.0), top, r, 10)
    if foot:   # paalvoet: kruis van twee korte gehakte balkjes, zodat de paal los kan staan
        balk(a, (x - 0.22, y, 0.035), (x + 0.22, y, 0.035), 0.09, 0.07, "MI_HoutGrijs", wob=0.8, up=(0, 0, 1))
        balk(a, (x, y - 0.22, 0.035), (x, y + 0.22, 0.036), 0.09, 0.07, "MI_HoutGrijs", wob=0.8, up=(0, 0, 1))
    a.ucx(rod((x, y, 0.0), (x, y, min(h, 2.0)), r + 0.01, 4))


def touwknoop(a, x, y, z, r=0.055):
    """Sjorring van touw rond een paal."""
    a.add("MI_Linnen", revolve([(r, z - 0.035), (r + 0.012, z - 0.02), (r + 0.012, z + 0.02), (r, z + 0.035)],
                               seg=10, cap_bottom=False, center=(x, y, 0)), "zacht", uv="keep")


def luifel_grid(xs, profile, sag_fn, fold_fn=None):
    """Raster voor een luifel: xs = x-waarden, profile = [(y, z), ...] dwars, sag_fn(s, j) -> doorhang (m)
    (s = 0..1 langs x, j = rij in het profiel), fold_fn(x, j) -> (dy, dz) plooien."""
    grid = []
    nx, nj = len(xs), len(profile)
    for i, x in enumerate(xs):
        row = []
        for j, (y, z) in enumerate(profile):
            s = i / (nx - 1)
            sg = sag_fn(s, j)
            dz = -sg * (1.0 + 0.5 * noise.noise(Vector((x * 1.3, y * 1.3, 5.1))))        # v3: bolt ongelijk
            dy = 0.0
            if fold_fn:
                fy, fz = fold_fn(x, j)
                dy += fy
                dz += fz
            dz += 0.01 * noise.noise(Vector((x * 2.3, y * 2.3, 7.7))) + 0.004 * noise.noise(Vector((x * 9.0, y * 9.0, 2.2)))  # kreukels
            row.append((x, y + dy, z + dz))
        grid.append(row)
    return grid


# --- kramen --------------------------------------------------------------------------------------
def kraam_a():
    a = Asset("SM_Markt_Kraam_A")
    L, D, H = 2.6, 0.95, 0.88
    tafel(a, L, D, H, seed=11)
    a.add("MI_HoutGrijs", bm_box(-L / 2 + 0.25, L / 2 - 0.25, -D / 2 + 0.15, D / 2 - 0.1, 0.30, 0.325))     # onderplank
    a.add("MI_Eiken", bm_box(-L / 2, L / 2, D / 2 + 0.01, D / 2 + 0.035, H - 0.05, H + 0.28))                # achterbord
    xp, yf, yb, hf, hb = L / 2 + 0.06, -(D / 2 + 0.32), D / 2 + 0.14, 2.10, 2.45
    for x in (-xp, xp):
        paal(a, x, yf, hf + 0.04)
        paal(a, x, yb, hb + 0.04)
        stok(a, (x, yf, hf), (x, yb, hb), 0.03, 6)                                          # zijlat schuin
        touwknoop(a, x, yf, hf - 0.05)
        touwknoop(a, x, yb, hb - 0.05)
    for y, h in ((yf, hf), (yb, hb)):
        stok(a, (-xp - 0.08, y, h), (xp + 0.08, y, h), 0.03, 6)                             # dwarslatten
    # luifel: van achter (iets over de lat) naar voor, dan een valletje van 0,24 m met plooien
    xs = [-xp - 0.18 + (2 * xp + 0.36) * k / 16 for k in range(17)]
    prof = []
    for k in range(9):                                            # dak: achter -> voor (over de voorlat heen)
        t = k / 8
        y = (yb + 0.12) + (yf - 0.06 - yb - 0.12) * t
        prof.append((y, hb + 0.06 + (hf + 0.035 - hb - 0.06) * t))
    for k in range(1, 4):                                         # valletje
        prof.append((yf - 0.07 - 0.01 * k, hf + 0.035 - 0.08 * k))
    sag = lambda s, j: 0.07 * math.sin(math.pi * s) * math.sin(math.pi * j / 8) if j <= 8 else 0.0
    folds = lambda x, j: (-0.025 * (0.5 + 0.5 * math.sin(x * 21.0)) * max(0, j - 8) / 3, 0.0)
    a.add("MI_Linnen", sheet(luifel_grid(xs, prof, sag, folds)), "doek", uv="keep")
    a.done()


def kraam_b():
    a = Asset("SM_Markt_Kraam_B")
    L, D, H = 3.0, 1.0, 0.86
    tafel(a, L, D, H, seed=23)
    a.add("MI_HoutGrijs", bm_box(-L / 2 + 0.25, L / 2 - 0.25, -D / 2 + 0.12, D / 2 - 0.12, 0.28, 0.305))
    xp, yc, hc = L / 2 + 0.07, D / 2 + 0.28, 2.02
    ridge = 2.72
    for x in (-xp, xp):
        for y in (-yc, yc):
            paal(a, x, y, hc + 0.03)
            touwknoop(a, x, y, hc - 0.05)
        paal(a, x, 0.0, ridge + 0.03, r=0.05)
        touwknoop(a, x, 0.0, ridge - 0.06)
        for y in (-yc, yc):
            stok(a, (x, y, hc), (x, 0.0, ridge), 0.028, 6)                                    # spant
    stok(a, (-xp - 0.1, 0.0, ridge), (xp + 0.1, 0.0, ridge), 0.04, 8)                         # nokpaal
    for y in (-yc, yc):
        stok(a, (-xp - 0.08, y, hc), (xp + 0.08, y, hc), 0.028, 6)
    # zeildoek in zadelvorm, 0,22 m over de voor- en achterlat
    xs = [-xp - 0.2 + (2 * xp + 0.4) * k / 18 for k in range(19)]
    prof = []
    ys = [-(yc + 0.22) + 2 * (yc + 0.22) * k / 14 for k in range(15)]
    for y in ys:
        f = abs(y) / yc
        z = ridge + 0.045 - (ridge - hc) * f if f <= 1 else hc + 0.03 - (abs(y) - yc) * 1.3
        prof.append((y, z))
    sag = lambda s, j: 0.06 * math.sin(math.pi * s) * math.sin(math.pi * min(abs(ys[j]) / yc, 1.0))
    a.add("MI_Zeildoek", sheet(luifel_grid(xs, prof, sag)), "doek", uv="keep")
    # achterkleed tussen de achterpalen, met plooien
    xs2 = [-xp + 0.06 + (2 * xp - 0.12) * k / 24 for k in range(25)]
    prof2 = [(yc + 0.05, hc - 0.02 - 0.95 * k / 5) for k in range(6)]
    folds = lambda x, j: (0.03 * math.sin(x * 17.0) * (0.3 + 0.7 * j / 5), 0.0)
    a.add("MI_Linnen", sheet(luifel_grid(xs2, prof2, lambda s, j: 0.0, folds)), "doek", uv="keep")
    a.done()


def kraam_c():
    a = Asset("SM_Markt_Kraam_C")
    L, D, H = 2.0, 0.85, 0.87
    tafel(a, L, D, H, seed=37)
    a.add("MI_Eiken", bm_box(-L / 2, L / 2, D / 2 + 0.01, D / 2 + 0.035, H - 0.05, H + 0.2))
    xp, yb, hb = L / 2 + 0.05, D / 2 + 0.16, 2.38
    yf, hf = -(D / 2 + 0.38), 2.16
    for x in (-xp, xp):
        paal(a, x, yb, hb + 0.04, r=0.055)
        stok(a, (x, yb + 0.05, hb - 0.02), (x, yf, hf), 0.032, 6)                             # arm
        stok(a, (x, yb, 1.62), (x, yb - 0.75, hb - 0.02 - (hb - hf) * 0.75 / (yb - yf + 0.05)), 0.026, 6)   # schoor
        touwknoop(a, x, yb, 1.62, 0.062)
        a.add("MI_IJzer", bm_box(x - 0.04, x + 0.04, yf - 0.02, yf + 0.04, hf - 0.06, hf + 0.03))           # beslag kop
    stok(a, (-xp - 0.06, yf, hf), (xp + 0.06, yf, hf), 0.03, 6)
    stok(a, (-xp - 0.06, yb, hb), (xp + 0.06, yb, hb), 0.03, 6)
    xs = [-xp - 0.12 + (2 * xp + 0.24) * k / 14 for k in range(15)]
    prof = [(yb + 0.06 + (yf - 0.04 - yb - 0.06) * k / 8, hb + 0.05 + (hf + 0.035 - hb - 0.05) * k / 8) for k in range(9)]
    prof += [(yf - 0.06, hf - 0.06), (yf - 0.065, hf - 0.16)]
    sag = lambda s, j: 0.08 * math.sin(math.pi * s) * math.sin(math.pi * j / 8) if j <= 8 else 0.0
    # valletje met tongen: om de 0,25 m een inkeping (laagste rij omhoog)
    tong = lambda x, j: (0.0, 0.07 * (0.5 + 0.5 * math.cos(x * TAU / 0.25)) if j == 10 else 0.0)
    a.add("MI_Linnen", sheet(luifel_grid(xs, prof, sag, tong)), "doek", uv="keep")
    # verstelde lap (zeildoek) op de luifel
    px0, py0 = 0.25, (yb + yf) / 2 + 0.1
    lap = []
    for i in range(4):
        row = []
        for j in range(4):
            x = px0 + 0.4 * i / 3
            y = py0 - 0.35 * j / 3
            t = (yb + 0.06 - y) / (yb + 0.06 - yf + 0.04)
            s = (x + xp + 0.12) / (2 * xp + 0.24)
            z = hb + 0.05 + (hf + 0.035 - hb - 0.05) * t - 0.08 * math.sin(math.pi * s) * math.sin(math.pi * t) + 0.008
            row.append((x, y, z))
        lap.append(row)
    a.add("MI_Zeildoek", sheet(lap), "doek", uv="keep")
    a.done()


def kraam_open():
    a = Asset("SM_Markt_Kraam_Open")
    L, D, H = 2.2, 0.9, 0.86
    tafel(a, L, D, H, seed=41)
    # trapvormig rek achter de tafel (drie treden), op twee zijborden
    steps = [(D / 2 + 0.12, 0.95), (D / 2 + 0.36, 1.18), (D / 2 + 0.60, 1.41)]
    for x in (-L / 2 + 0.05, L / 2 - 0.05):
        pts = [(x + dx, D / 2 + 0.02, 0.0) for dx in (-0.015, 0.015)] + [(x + dx, D / 2 + 0.84, 0.0) for dx in (-0.015, 0.015)]
        pts += [(x + dx, D / 2 + 0.84, 1.41) for dx in (-0.015, 0.015)] + [(x + dx, D / 2 + 0.02, 0.92) for dx in (-0.015, 0.015)]
        a.add("MI_HoutGrijs", bm_hull(pts))
    for y, z in steps:
        a.add("MI_Eiken", bm_box(-L / 2 + 0.03, L / 2 - 0.03, y - 0.11, y + 0.13, z - 0.03, z))
        a.add("MI_Eiken", bm_box(-L / 2 + 0.03, L / 2 - 0.03, y - 0.12, y - 0.10, z - 0.03, z + 0.04))   # opstaande rand
    a.add("MI_HoutGrijs", bm_box(-L / 2 + 0.07, L / 2 - 0.07, D / 2 + 0.82, D / 2 + 0.845, 0.1, 1.38))   # achterwand
    a.ucx_box(-L / 2 + 0.03, L / 2 - 0.03, D / 2 + 0.01, D / 2 + 0.85, 0.0, 1.41)
    # kleed over de tafel, aan de voorkant overhangend
    xs = [-L / 2 + 0.15 + (L - 0.3) * k / 14 for k in range(15)]
    # v3: 14 mm boven het blad, boven de spijkers en kromme planken
    prof = [(0.35 - 0.8 * k / 5, H + 0.014) for k in range(6)] + [(-D / 2 - 0.012, H - 0.05), (-D / 2 - 0.015, H - 0.22)]
    folds = lambda x, j: (-0.012 * (1 + math.sin(x * 13.0)) if j >= 6 else 0.0, 0.0)
    a.add("MI_Laken_Blauw", sheet(luifel_grid(xs, prof, lambda s, j: 0.0, folds)), "doek", uv="keep")
    a.done()


def schragentafel():
    a = Asset("SM_Markt_Schragentafel")
    tafel(a, 2.0, 0.8, 0.85, mat="MI_HoutGrijs", seed=53)
    a.done()


# --- vaste stukken -------------------------------------------------------------------------------
def emmer(a, x, y, z, h=0.28, r=0.13):
    """Houten emmer (v3: 12 duigen, planken bodem, twee scheve ijzeren banden) met hengsel; (x, y, z) = onderkant."""
    rng = a.rng
    rad = lambda zz: r * 0.88 + (r - r * 0.88) * zz / h
    c = (x, y, z)
    a.add(og.BEAM, og.staves(rng, rad, h, 12, t=0.012, top_jit=0.003, rows=3, center=c), "plat", uv="keep")
    a.add(og.BEAM, og.board_disc(rng, rad(0.03) - 0.01, 0.03, 0.016, n=3, center=c), "plat", uv="keep")
    for zz in (0.05, h - 0.05):
        a.add("MI_IJzer", og.hoop(rng, rad, zz, 0.028, th=0.003, tilt=rng.uniform(0.002, 0.006), seg=20, center=c), "plat", uv="keep")
    for sx in (-1, 1):                                                               # oren voor het hengsel
        a.add(og.BEAM, og.hewn(rng, (x + sx * (r + 0.004), y, z + h - 0.07), (x + sx * (r + 0.006), y, z + h + 0.025), 0.035, 0.014,
                               wob=0.3), "zacht", uv="keep")
    a.add("MI_IJzer", tube([(x + (r + 0.016) * math.cos(t), y, z + h + 0.005 + 0.19 * math.sin(t)) for t in [math.pi * k / 10 for k in range(11)]],
                           0.005, 5), "zacht")


def waterput():
    """v3: bakstenen schacht licht scheef en bollend (bovenrand niet waterpas), rand van acht losse zandstenen blokken,
    gehakte stijlen/korbelen/regels, ronde windas met opgewonden touw, duigen-emmer, dak van ongelijke planken met
    latten over de kieren en spijkers. Maten en collision gelijk aan v2."""
    a = Asset("SM_Markt_Waterput")
    rng = a.rng
    ro, ri, h = 0.85, 0.62, 0.78
    lx, ly = 0.006, -0.004                                        # schacht hangt iets over (m per m)
    seed = rng.uniform(0, 50)

    def bulge(t, z):
        return (0.010 * noise.noise(Vector((math.cos(t) * 1.4, math.sin(t) * 1.4, z * 1.1 + seed)))
                + 0.006 * math.sin(3 * t + 1.0) * z / h)

    def ztop(t):
        return h + 0.008 * math.sin(2 * t + 0.7) + 0.004 * math.sin(5 * t)

    seg, nz = 72, 10

    def wall(rbase, z0, inner):
        def fn(i, j):
            t = TAU * i / seg
            z1 = ztop(t)
            zz = z0 + (z1 - z0) * j / nz
            flare = 0.025 * max(0.0, 1.0 - (zz + 0.05) / 0.3) if not inner else 0.0
            rr = rbase + bulge(t, zz) + flare
            return (rr * math.cos(t) + lx * zz, rr * math.sin(t) + ly * zz, zz)
        circ = TAU * rbase
        return og.grid_surface(fn, seg, nz, closed_u=True, flip=inner,
                               uv=lambda i, j: (circ * i / seg, z0 + (h - z0) * j / nz))
    a.add("MI_Baksteen_Groot", wall(ro, -0.05, False), "zacht", uv="keep")
    a.add("MI_Baksteen_Groot", wall(ri, 0.2, True), "zacht", uv="keep")
    a.add("MI_Pekel", revolve([(ri + 0.02, 0.28), (0.0001, 0.28)], seg=28, cap_bottom=False, center=(lx * 0.28, ly * 0.28, 0)), "zacht", uv="keep")
    # rand: acht losse zandstenen blokken met voegen, elk iets verzakt/gekanteld en afgesleten
    prof = [(ri - 0.012, -0.03), (ro + 0.03, -0.03), (ro + 0.045, 0.03), (ro + 0.035, 0.075), (ro + 0.01, 0.1),
            (ri + 0.01, 0.1), (ri - 0.012, 0.08)]
    n_blk = 8
    edges = [TAU * (k + rng.uniform(-0.12, 0.12)) / n_blk for k in range(n_blk)]
    for k in range(n_blk):
        a0 = edges[k] + 0.006
        a1 = edges[(k + 1) % n_blk] + (TAU if k == n_blk - 1 else 0.0) - 0.006
        am = (a0 + a1) / 2
        zc = ztop(am)
        a.add("MI_Zandsteen", og.sweep_block(rng, prof, a0, a1, steps=6, center=(lx * zc, ly * zc, zc), wear=0.004,
                                             dz=rng.uniform(-0.006, 0.004), dr=rng.uniform(-0.006, 0.006)))
    # twee gehakte stijlen op de rand (licht uit het lood), voetplaten, korbelen, bovenregel
    for s_ in (-1, 1):
        x = s_ * (ro - 0.06)
        zb = h + 0.1
        top = (x + rng.uniform(-0.02, 0.02), rng.uniform(-0.015, 0.015), 2.32)
        balk(a, (x, 0.0, zb), top, 0.12, 0.14, wob=0.7)
        balk(a, (x, -0.11, zb + 0.03), (x, 0.11, zb + 0.03), 0.17, 0.06, wob=0.5, up=(0, 0, 1))
        balk(a, (x - s_ * 0.05, 0.0, 1.88), (x - s_ * 0.42, 0.0, 2.26), 0.06, 0.06, wob=1.0)
        for zn in (1.9, 2.2):                                                       # toognagels
            a.add("MI_Eiken", og.pole(rng, (x - s_ * 0.03, -0.065, zn), (x - s_ * 0.03, -0.085, zn), 0.012, segs=6), "zacht", uv="keep")
    balk(a, (-ro - 0.05, 0.0, 2.30), (ro + 0.05, 0.0, 2.30), 0.16, 0.12, sag=0.008, wob=0.6, up=(0, 0, 1))
    zw = 1.32
    # windas: ronde, licht kromme stam; daarop een laag opgewonden touw
    a.add("MI_EikenbalkGrijs", og.pole(rng, (-ro + 0.02, 0.0, zw), (ro - 0.02, 0.0, zw), 0.075, segs=9, taper=0.03, cut=0.0, bow=0.008),
          uv="keep")
    coil = []
    turns, x0c, x1c = 22, -0.21, 0.25                         # spoed 2,1 cm = touw tegen touw
    for k in range(turns * 14 + 1):
        ph = TAU * k / 14
        xx = x0c + (x1c - x0c) * k / (turns * 14)
        coil.append((xx, 0.087 * math.cos(ph), zw + 0.087 * math.sin(ph)))
    a.add("MI_Linnen", og.rope(coil, 0.011, strands=3, twist=210.0, sides=6), "zacht", uv="keep")
    hang = [(x1c, -0.087, zw), (x1c - 0.03, -0.1, 1.24), (0.05, -0.12, 1.12)]
    a.add("MI_Linnen", og.rope(hang, 0.009, strands=3, twist=200.0, sides=6), "zacht", uv="keep")
    emmer(a, 0.05, -0.12, 0.66, h=0.28)                                                                          # emmer hangt in de put
    # zwengel (ijzer) aan de +X-kant met houten greep
    a.add("MI_IJzer", rod((ro, 0, zw), (ro + 0.16, 0, zw), 0.016, 6))
    a.add("MI_IJzer", rod((ro + 0.14, 0, zw), (ro + 0.14, 0, zw + 0.32), 0.016, 6))
    stok(a, (ro + 0.14, 0, zw + 0.3), (ro + 0.30, 0, zw + 0.3), 0.022, 8)
    # dak: ongelijke planken van nok naar goot, kieren gedekt met latten, spijkers op de gordingen; nok op ~2,86 m
    eave_y, eave_z, ridge_z = 0.72, 2.32, 2.86
    span = 2 * ro + 0.4
    for s_ in (-1, 1):
        gy = s_ * 0.38
        gz = eave_z + (ridge_z - eave_z) * (1 - 0.38 / eave_y) - 0.03
        balk(a, (-ro - 0.1, gy, gz), (ro + 0.1, gy, gz), 0.08, 0.07, wob=0.8, up=(0, 0, 1))         # gording
        ws = [rng.uniform(0.75, 1.25) for _ in range(7)]
        k_ = (span - 6 * 0.012) / sum(ws)
        x = -ro - 0.2
        seams = []
        for i, w_ in enumerate(ws):
            w = w_ * k_
            xc = x + w / 2
            dy = rng.uniform(-0.03, 0.03)
            pa = (xc + rng.uniform(-0.01, 0.01), s_ * rng.uniform(0.0, 0.02), ridge_z + 0.012)
            pb = (xc + rng.uniform(-0.015, 0.015), s_ * (eave_y + dy), eave_z + 0.012 - (0.54 / 0.72) * dy)
            balk(a, pa, pb, w - 0.004, 0.024, "MI_HoutGrijs", wob=0.6, up=(0, 0, 1))
            f = 0.38 / eave_y                                                                         # spijkers op de gording
            pz = ridge_z + 0.026 + (eave_z - ridge_z) * f
            for dx in (-w / 4, w / 4):
                a.add("MI_IJzer", og.nail(rng, (xc + dx, s_ * eave_y * f, pz), (0, s_ * 0.6, 1)), "zacht", uv="keep")
            x += w + 0.012
            if i < 6:
                seams.append(x - 0.006)
        for xs_ in seams:                                                                          # latten over de kieren
            yb = s_ * (eave_y + rng.uniform(-0.02, 0.0))
            balk(a, (xs_, s_ * 0.02, ridge_z + 0.05), (xs_ + rng.uniform(-0.01, 0.01), yb, eave_z + 0.05), 0.05, 0.016,
                 "MI_HoutGrijs", wob=0.8, up=(0, 0, 1))
    balk(a, (-ro - 0.24, 0.0, ridge_z + 0.03), (ro + 0.24, 0.0, ridge_z + 0.035), 0.1, 0.08, wob=0.6, up=(0, 0, 1))  # nokplank
    # collision: achthoek rond de put + stijlen
    a.ucx(bm_hull([((ro + 0.04) * math.cos(t), (ro + 0.04) * math.sin(t), z) for t in [TAU * k / 8 for k in range(8)]
                   for z in (0.0, h + 0.1)]))
    for s_ in (-1, 1):
        a.ucx_box(s_ * (ro - 0.06) - 0.06, s_ * (ro - 0.06) + 0.06, -0.07, 0.07, h + 0.1, 2.32)
    a.done()


def gewicht(a, x, y, z, s):
    a.add("MI_IJzer", revolve([(0.05 * s, 0.0), (0.055 * s, 0.01 * s), (0.045 * s, 0.05 * s), (0.03 * s, 0.07 * s),
                               (0.014 * s, 0.075 * s), (0.014 * s, 0.1 * s)], seg=12, cap_top=True, center=(x, y, z)), "zacht", uv="keep")


def schaal(a, cx, z, r=0.22):
    a.add("MI_Koper", revolve([(r * 0.55, 0.0), (r * 0.85, 0.02), (r, 0.06), (r - 0.006, 0.065), (r * 0.82, 0.026),
                               (r * 0.5, 0.008)], seg=20, cap_bottom=True, cap_top=True, center=(cx, 0, z)), "zacht", uv="keep")
    top = (cx, 0, z + 0.62)
    for k in range(3):
        t = TAU * k / 3 + 0.3
        a.add("MI_IJzer", rod((cx + (r - 0.01) * math.cos(t), (r - 0.01) * math.sin(t), z + 0.06), top, 0.003, 4), "zacht")
    return top


def waagbalk():
    a = Asset("SM_Markt_Waagbalk")
    H, W = 2.65, 1.25
    for s in (-1, 1):
        x = s * W
        a.add("MI_Eiken", bm_box(x - 0.08, x + 0.08, -0.08, 0.08, 0.0, H))
        a.add("MI_Eiken", bm_box(x - 0.1, x + 0.1, -0.35, 0.35, 0.0, 0.12))                                     # voetbalk
        for sy in (-1, 1):
            a.add("MI_Eiken", rod((x, sy * 0.3, 0.1), (x, sy * 0.04, 0.75), 0.03, 4))                           # schoor in de voet
        a.add("MI_Eiken", rod((x - s * 0.06, 0, H - 0.6), (x - s * 0.55, 0, H - 0.1), 0.035, 4))                # korbeel
        a.ucx_box(x - 0.1, x + 0.1, -0.35, 0.35, 0.0, H)
    a.add("MI_Eiken", bm_box(-W - 0.2, W + 0.2, -0.09, 0.09, H - 0.12, H + 0.06))                                # bovenbalk
    # ophanging: haak + juk, balans 1,2 m op 1,95 m
    zb = 1.95
    a.add("MI_IJzer", rod((0, 0, H - 0.12), (0, 0, zb + 0.18), 0.01, 6))
    a.add("MI_IJzer", bm_hull([(dx, dy, z) for dx, dy, z in
                               [(-0.04, -0.012, zb - 0.04), (0.04, -0.012, zb - 0.04), (-0.04, 0.012, zb - 0.04), (0.04, 0.012, zb - 0.04),
                                (-0.012, -0.012, zb + 0.2), (0.012, -0.012, zb + 0.2), (-0.012, 0.012, zb + 0.2), (0.012, 0.012, zb + 0.2)]]))
    a.add("MI_IJzer", bm_hull([(x, y, z) for x in (-0.6, 0.6) for y in (-0.013, 0.013) for z in (zb - 0.012, zb + 0.012)] +
                              [(x, y, z) for x in (-0.08, 0.08) for y in (-0.016, 0.016) for z in (zb - 0.03, zb + 0.03)]))
    a.add("MI_IJzer", bm_hull([(x, y, z) for x, z in ((-0.01, zb), (0.01, zb), (0.0, zb + 0.24)) for y in (-0.005, 0.005)]))   # tong
    for cx in (-0.58, 0.58):
        schaal(a, cx, zb - 0.62)                                  # kettinkjes komen samen aan het einde van de balk
    # op de linkerschaal een kaas, op de rechter gewichten
    a.add("MI_Kaas", revolve([(0.11, 0.0), (0.125, 0.01), (0.13, 0.035), (0.125, 0.065), (0.11, 0.075)], seg=18,
                             cap_top=True, center=(-0.58, 0, zb - 0.62 + 0.012)), "zacht", uv="keep")
    gewicht(a, 0.55, 0.03, zb - 0.62 + 0.01, 0.8)
    gewicht(a, 0.64, -0.04, zb - 0.62 + 0.01, 0.55)
    # blok met gewichten ernaast
    bx, by = W + 0.6, 0.35
    a.add("MI_Eiken", revolve([(0.26, 0.0), (0.25, 0.48)], seg=14, cap_top=True, center=(bx, by, 0)), uv="keep")
    for (dx, dy), s in (((-0.1, -0.06), 1.0), ((0.09, -0.05), 0.8), ((0.0, 0.1), 0.6), ((0.12, 0.1), 0.45), ((-0.12, 0.1), 0.35)):
        gewicht(a, bx + dx, by + dy, 0.48, s)
    a.ucx(bm_hull([(bx + 0.26 * math.cos(t), by + 0.26 * math.sin(t), z) for t in [TAU * k / 8 for k in range(8)] for z in (0, 0.48)]))
    a.done()


# --- manden, vaten, kisten, waren ----------------------------------------------------------------
def mand(a, x=0.0, y=0.0, r0=0.19, r1=0.25, h=0.28, seed=0, handle=True):
    """Wilgentenen mand (v3): rijen teen om en om voor/achter 16 staken, licht ovaal en scheef, getwijnde rand en
    hengsel van drie tenen (organic_1535.wicker_wall/rope). Geeft de randhoogte terug."""
    rng = og.rng_for(a.name, seed)
    out, inn, rim_r, pos = og.wicker_wall(rng, r0, r1, h, center=(x, y, 0))
    a.add("MI_Vlechtwerk", out, "zacht", uv="keep")
    a.add("MI_Vlechtwerk", inn, "zacht", uv="keep")
    rim = [Vector(pos(TAU * k / 48, h + 0.004, rim_r(TAU * k / 48) - 0.007)) for k in range(48)]
    a.add("MI_Vlechtwerk", og.rope(rim, 0.016, strands=3, twist=70.0, sides=8, closed=True), "zacht", uv="keep")
    if handle:
        ph = rng.uniform(-0.15, 0.15)
        ends = [Vector(pos(t, h, rim_r(t) - 0.008)) for t in (ph, ph + math.pi)]
        mid = (ends[0] + ends[1]) / 2
        half = (ends[1] - ends[0]) / 2
        pts = [mid + half * -math.cos(math.pi * k / 16) + Vector((0, 0, -0.045 + 0.30 * math.sin(math.pi * k / 16)))
               for k in range(17)]
        a.add("MI_Vlechtwerk", og.rope(pts, 0.013, strands=3, twist=60.0, sides=7), "zacht", uv="keep")
    return h


def kool(a, c, r, seed):
    a.add("MI_Kool", blob(c, r, r, r * 0.9, seg=12, rings=8, amp=0.12, seed=seed), "zacht")
    for k in range(3):                                            # losse buitenbladeren
        t = TAU * k / 3 + seed
        leaf = blob((0, 0, 0), r * 0.75, r * 0.6, 0.012, seg=8, rings=4, amp=0.1, seed=seed + k)
        xf(leaf, (c[0] + r * 0.6 * math.cos(t), c[1] + r * 0.6 * math.sin(t), c[2] - r * 0.15), rz=t, ry=-0.9)
        a.add("MI_Kool", leaf, "zacht")


def ui(a, c, r, seed):
    a.add("MI_Ui", blob(c, r, r, r, seg=10, rings=7, amp=0.06, seed=seed, top_pull=0.6), "zacht")


def raap(a, c, r, seed):
    a.add("MI_Raap", blob(c, r, r, r * 0.95, seg=10, rings=7, amp=0.05, seed=seed, bottom_pull=0.8), "zacht")
    a.add("MI_Kool", rod((c[0], c[1], c[2] + r * 0.8), (c[0] + 0.03, c[1], c[2] + r + 0.09), 0.01, 4), "zacht")


def brood_rond(a, c, r, seed):
    a.add("MI_Brood", blob(c, r, r * 0.95, r * 0.55, seg=14, rings=8, amp=0.05, seed=seed, flat=c[2] - r * 0.25), "zacht")


def brood_lang(a, c, L, rz_ang, seed):
    b = blob((0, 0, 0), L / 2, 0.065, 0.055, seg=14, rings=8, amp=0.06, seed=seed, flat=-0.02)
    xf(b, c, rz=rz_ang)
    a.add("MI_Brood", b, "zacht")


def mand_leeg():
    a = Asset("SM_Markt_Mand_Leeg")
    mand(a, seed=1)
    a.ucx(bm_hull([(0.25 * math.cos(t), 0.25 * math.sin(t), z) for t in [TAU * k / 8 for k in range(8)] for z in (0, 0.29)]))
    a.done()


def mand_groente():
    a = Asset("SM_Markt_Mand_Groente")
    h = mand(a, r0=0.2, r1=0.27, h=0.3, seed=2)
    rng = random.Random(5)
    kool(a, (-0.07, 0.04, h - 0.02), 0.1, 1.3)
    kool(a, (0.1, -0.05, h - 0.04), 0.09, 4.1)
    for k in range(5):
        t = TAU * k / 5 + 0.4
        raap(a, (0.15 * math.cos(t) + 0.02, 0.15 * math.sin(t), h + 0.0 + rng.uniform(-0.02, 0.01)), 0.045, k * 1.7)
    for k in range(6):
        t = TAU * k / 6 + 0.1
        ui(a, (0.08 * math.cos(t) - 0.05, 0.08 * math.sin(t) - 0.12, h + 0.02 + rng.uniform(-0.01, 0.01)), 0.035, k * 2.3)
    a.add("MI_Vlechtwerk", revolve([(0.26, h - 0.06), (0.0001, h - 0.06)], seg=24, cap_bottom=False), "zacht", uv="keep")   # vulling
    a.ucx(bm_hull([(0.27 * math.cos(t), 0.27 * math.sin(t), z) for t in [TAU * k / 8 for k in range(8)] for z in (0, 0.38)]))
    a.done()


def mand_brood():
    a = Asset("SM_Markt_Mand_Brood")
    h = mand(a, r0=0.22, r1=0.27, h=0.22, seed=3, handle=False)
    def doek_z(x, y):     # vierkante doek, 45 graden gedraaid: plat in de mand, de punten hangen over de rand
        d = math.hypot(x, y)
        z = h - 0.02 + 0.008 * math.sin(x * 31 + y * 19)
        if d > 0.25:            # over de rand en langs de buitenkant naar beneden
            k = 0.29 / d
            return x * k, y * k, h + 0.02 - (d - 0.25) * 1.1
        return x, y, z
    grid = []
    for i in range(13):
        row = []
        for j in range(13):
            u, v = -0.3 + 0.6 * i / 12, -0.3 + 0.6 * j / 12
            x, y = (u - v) * 0.7071, (u + v) * 0.7071
            row.append(doek_z(x, y))
        grid.append(row)
    a.add("MI_Linnen", sheet(grid), "doek", uv="keep")
    brood_rond(a, (-0.08, 0.06, h + 0.02), 0.1, 1.1)
    brood_rond(a, (0.11, 0.07, h + 0.02), 0.09, 2.2)
    brood_lang(a, (0.0, -0.1, h + 0.05), 0.4, 0.25, 3.3)
    brood_rond(a, (0.02, 0.0, h + 0.09), 0.085, 4.4)
    a.ucx(bm_hull([(0.27 * math.cos(t), 0.27 * math.sin(t), z) for t in [TAU * k / 8 for k in range(8)] for z in (0, 0.33)]))
    a.done()


HARING_DIK = 0.012      # halve dikte (m) bij s = 1: een haring is plat (zijkant ~5,5 cm hoog, ~2,5 cm dik)


def haring(a, c, ang, s=1.0, roll=0.0, bend=0.0):
    """Haring die OP ZIJN ZIJ ligt (v2, 2026-11-07; gebruiker: 'de vis ligt niet natuurlijk' -- de oude stond rechtop op
    de buik en vormde met de staarten een ster boven de pekel). Kop aan +X, rug (+Y) en buik (-Y) in het vlak, dikte
    omhoog (Z); smalle staartwortel en een gevorkte, platte staartvin. Rug donker blauwgroen (MI_VisRug), flank en buik
    zilver (MI_Vis). c = midden van de vis; roll = kanteling om de lengteas (rad); bend = kromming in het vlak (de uiteinden
    schuiven bend * L * t^2 naar +Y; voor een vis langs een cirkel met straal R is bend = L / (2R))."""
    L = 0.11 * s
    # bol met de polen op de lengteas (X): de meridianen lopen dan van kop naar staart, zodat de grens rug/flank recht is
    body = blob((0, 0, 0), HARING_DIK * s, 0.028 * s, L, seg=16, rings=12, amp=0.0)
    for v in body.verts:
        v.co = Vector((v.co.z, v.co.y, -v.co.x))         # 90 graden om Y: lengte langs X, dikte langs Z
    def taper(t):                                        # t: -1 staart .. +1 kop
        return (1.0 - 0.82 * max(0.0, -t) ** 1.4) * (1.0 - 0.25 * max(0.0, t - 0.6) / 0.4)   # staartwortel, snuit
    for v in body.verts:
        t = v.co.x / L
        f = taper(t)
        v.co.y *= f * (1.12 if v.co.y > 0 else 1.0)      # rug iets boller dan de buik
        v.co.z *= f
        v.co.y += bend * L * t * t
    back = body.copy()                                   # rug apart (eigen materiaal), flank/buik blijft
    def is_rug(f):                                       # bovenste ~30% van de flank, relatief t.o.v. de plaatselijke hoogte
        q = f.calc_center_median()
        t = max(-1.0, min(1.0, q.x / L))
        return (q.y - bend * L * t * t) / (0.028 * s * 1.12 * max(taper(t), 0.05)) > 0.42
    bmesh.ops.delete(back, geom=[f for f in back.faces if not is_rug(f)], context="FACES")
    bmesh.ops.delete(body, geom=[f for f in body.faces if is_rug(f)], context="FACES")
    lobes = []
    for sgn in (1, -1):                                  # gevorkte staart: twee platte lobben
        lobes.append(bm_hull([(-0.098 * s, 0.0, -0.0015 * s), (-0.098 * s, 0.0, 0.0015 * s), (-0.104 * s, 0.009 * s * sgn, 0.0),
                              (-0.16 * s, 0.036 * s * sgn, 0.0), (-0.15 * s, 0.013 * s * sgn, 0.0),
                              (-0.134 * s, 0.002 * s * sgn, 0.0008 * s)]))
    for lb in lobes:
        for v in lb.verts:
            v.co.y += bend * L
    for mat, part in [("MI_Vis", body), ("MI_VisRug", back)] + [("MI_VisRug", lb) for lb in lobes]:
        a.add(mat, xf(part, c, rz=ang, rx=roll), "zacht")


def haringvat():
    """Open haringvat: pekel tot ~7 cm onder de rand. Haring wordt in de rondte gelegd: twee kransen vissen LANGS de duig
    (kop aan staart, met de ronding mee gebogen), op hun zij en iets gekanteld, half in de pekel; een paar losse vissen in
    het midden. Geen ster van staarten meer, niets steekt boven de rand uit."""
    a = Asset("SM_Markt_Haringvat")
    rng = random.Random(1535)
    h, re, rm = 0.6, 0.19, 0.225
    prof = [(re + (rm - re) * math.sin(math.pi * i / 8), h * i / 8) for i in range(9)]
    rad = lambda z: re + (rm - re) * math.sin(math.pi * z / h)
    rv = og.rng_for(a.name, "duigen")
    a.add(og.BEAM, og.staves(rv, rad, h, 20, t=0.015, top_jit=0.003, rows=8), "plat", uv="keep")     # v3: losse duigen
    pz = h - 0.07                                      # pekelspiegel
    a.add("MI_Pekel", revolve([(rad(pz) - 0.013, pz), (0.0001, pz)], seg=24, cap_bottom=False), "zacht", uv="keep")
    for z in (0.05, 0.14, h - 0.14, h - 0.05):        # houten hoepels (wilgen) en ijzer
        wil = z in (0.14, h - 0.14)
        a.add("MI_Vlechtwerk" if wil else "MI_IJzer", og.hoop(rv, rad, z, 0.04 if wil else 0.03, th=0.006 if wil else 0.004,
                                                              tilt=rv.uniform(0.003, 0.01), seg=24), "plat", uv="keep")
    # kransen (straal van het midden van de vis, aantal, schaal); vis + staart ~0,21 m bij s = 0,8
    for R, n, s, z0 in ((0.135, 5, 0.76, 0.006), (0.075, 3, 0.6, 0.003)):
        off = rng.uniform(0, TAU)
        for k in range(n):
            t = off + TAU * k / n + rng.uniform(-0.08, 0.08)
            ss = s * rng.uniform(0.95, 1.05)
            rr = R + rng.uniform(-0.006, 0.004)
            haring(a, (rr * math.cos(t), rr * math.sin(t), pz + z0 + rng.uniform(-0.002, 0.002)), t + math.pi / 2, ss,
                   roll=0.35 + rng.uniform(-0.1, 0.1), bend=0.8 * 0.11 * ss / (2 * rr))   # iets stijver dan de cirkel
    for k in range(1):                                 # een losse vis in het midden, plat, half onder de pekel
        t = rng.uniform(0, TAU)
        haring(a, (0.02 * math.cos(t), 0.02 * math.sin(t), pz + 0.001), t, 0.62,
               roll=rng.uniform(-0.15, 0.15), bend=rng.uniform(-0.05, 0.05))
    a.ucx(bm_hull([(rm * math.cos(t), rm * math.sin(t), z) for t in [TAU * k / 8 for k in range(8)] for z in (0, h)]))
    a.done()


def visplank():
    """Natte snijplank met haring en een paar grotere vissen (schol/kabeljauw-achtig) plat op hun zij, voor op de
    vistafel (v2, 2026-11-07). Vissen liggen op het hout (onderkant = bovenkant plank), deels over elkaar."""
    a = Asset("SM_Markt_Visplank")
    rng = random.Random(77)
    L, D, T, F = 0.66, 0.34, 0.03, 0.02             # plank lang/diep/dik, klosjes eronder
    a.add("MI_HoutGrijs", bm_box(-L / 2, L / 2, -D / 2, D / 2, F, F + T))
    for x in (-L / 2 + 0.06, L / 2 - 0.06):
        a.add("MI_HoutGrijs", bm_box(x - 0.025, x + 0.025, -D / 2 + 0.02, D / 2 - 0.02, 0.0, F))
    top = F + T
    xs = [-0.27, -0.18, -0.09, 0.0]
    for i, x in enumerate(xs):                         # rij haring dwars op de plank, kop om en om
        s = rng.uniform(0.85, 1.0)
        ang = (math.pi / 2 if i % 2 else -math.pi / 2) + rng.uniform(-0.12, 0.12)
        haring(a, (x + rng.uniform(-0.01, 0.01), rng.uniform(-0.02, 0.02), top + HARING_DIK * s * 0.9), ang, s,
               bend=rng.uniform(-0.05, 0.05))
    # een haring schuin over de rij heen (ligt op twee andere: één dikte hoger, licht gekanteld)
    haring(a, (-0.13, 0.02, top + HARING_DIK * 2.6), 0.35, 0.9, roll=0.12, bend=0.03)
    # twee grotere vissen (kabeljauw/schelvis) aan het eind van de plank
    # (s = 1,2: lijf + staart ~31 cm, past precies over de diepte van de plank; kop om en om)
    for j, (x, y, ang) in enumerate(((0.125, 0.024, math.pi / 2 + 0.04), (0.235, -0.024, -math.pi / 2 - 0.05))):
        haring(a, (x, y, top + HARING_DIK * 1.2 * 0.9), ang, 1.2, bend=0.02 * (1 - 2 * j))
    a.ucx_box(-L / 2, L / 2, -D / 2, D / 2, 0.0, top + 0.03)
    a.done()


def kist_laken():
    a = Asset("SM_Markt_Kist_Laken")
    L, D, H = 0.95, 0.52, 0.48
    w = 0.025
    # bodem + vier wanden van planken (twee planken hoog)
    a.add("MI_Eiken", bm_box(-L / 2, L / 2, -D / 2, D / 2, 0.05, 0.05 + w))
    for k in range(2):
        z0, z1 = 0.05 + k * (H - 0.05) / 2 + 0.002, 0.05 + (k + 1) * (H - 0.05) / 2
        a.add("MI_Eiken", bm_box(-L / 2, L / 2, -D / 2, -D / 2 + w, z0, z1))
        a.add("MI_Eiken", bm_box(-L / 2, L / 2, D / 2 - w, D / 2, z0, z1))
        a.add("MI_Eiken", bm_box(-L / 2, -L / 2 + w, -D / 2 + w, D / 2 - w, z0, z1))
        a.add("MI_Eiken", bm_box(L / 2 - w, L / 2, -D / 2 + w, D / 2 - w, z0, z1))
    for x in (-L / 2 + 0.06, L / 2 - 0.06):          # sledevoeten
        a.add("MI_Eiken", bm_box(x - 0.04, x + 0.04, -D / 2, D / 2, 0.0, 0.05))
    for x in (-L / 2 + 0.15, L / 2 - 0.15):          # ijzeren banden rondom
        for y0, y1 in ((-D / 2 - 0.004, -D / 2), (D / 2, D / 2 + 0.004)):
            a.add("MI_IJzer", bm_box(x - 0.025, x + 0.025, y0, y1, 0.05, H))
    # deksel open, rust achterover (ca. 105 graden)
    lid = bm_box(-L / 2 - 0.01, L / 2 + 0.01, 0.0, D + 0.02, 0.0, 0.03)
    for x in (-L / 2 + 0.15, L / 2 - 0.15):
        band = bm_box(x - 0.025, x + 0.025, 0.0, D + 0.02, 0.03, 0.034)
        xf(band, (0, D / 2, H), rx=math.radians(105))
        a.add("MI_IJzer", band, "zacht")
    xf(lid, (0, D / 2, H), rx=math.radians(105))
    a.add("MI_Eiken", lid)
    # rollen laken (liggend langs X), in twee lagen
    rolls = [(-0.0, -0.13, 0.17, "MI_Laken_Rood"), (0.0, 0.03, 0.17, "MI_Laken_Blauw"), (0.0, 0.17, 0.17, "MI_Linnen"),
             (0.0, -0.06, 0.33, "MI_Linnen"), (0.0, 0.1, 0.34, "MI_Laken_Rood")]
    for i, (x, y, z, m) in enumerate(rolls):
        r = 0.075 if i < 3 else 0.07
        Lr = L - 0.12 if i < 3 else L - 0.3
        roll = revolve([(0.0001, -Lr / 2), (r, -Lr / 2 + 0.002), (r + 0.003, 0.0), (r, Lr / 2 - 0.002), (0.0001, Lr / 2)],
                       seg=16, cap_bottom=False)
        xf(roll, (x + (0.08 if i == 4 else 0.0), y, z), rz=0.1 if i == 4 else 0.0, ry=math.pi / 2)
        a.add(m, roll, "zacht", uv="keep")
    # één rol hangt half uitgerold over de rand (klant bekijkt het laken)
    drape = []
    for i in range(9):
        x = -0.32 + 0.64 * i / 8
        drape.append([(x, y, z) for y, z in ((0.1, 0.41), (-0.1, 0.43), (-D / 2 - 0.01, H + 0.02), (-D / 2 - 0.03, H - 0.12), (-D / 2 - 0.035, H - 0.3))])
    a.add("MI_Laken_Blauw", sheet(drape), "doek", uv="keep")
    a.ucx_box(-L / 2, L / 2, -D / 2, D / 2, 0.0, H)
    a.done()


def kom(a, c, r, h, glazed=True, rng=None):
    """v2 (rekwisieten v2 d, 2026-11-25): og.pot (ovaal, ribbels, ongelijke rand, schilfers, glazuur met druppels)."""
    prof = [(r * 0.45, 0.0), (r * 0.62, 0.012), (r * 0.9, h * 0.6), (r, h)]
    pt = og.pot(rng or a.rng, prof, center=c, seg=28, wall=0.006, glaze_out=0.35 if glazed else 0.0)
    a.add("MI_Aardewerk", pt["buiten"], "zacht", uv="keep")
    a.add("MI_Glazuur" if glazed else "MI_Aardewerk", pt["binnen"], "zacht", uv="keep")
    if pt["glazuur"].faces:
        a.add("MI_Glazuur", pt["glazuur"], "zacht", uv="keep")


def kruik(a, c, s=1.0):
    prof = [(0.05 * s, 0.0), (0.09 * s, 0.05 * s), (0.12 * s, 0.16 * s), (0.11 * s, 0.26 * s), (0.05 * s, 0.33 * s), (0.04 * s, 0.38 * s), (0.05 * s, 0.4 * s)]
    pt = og.pot(a.rng, prof, center=c, seg=28, wall=0.006, glaze_out=0.3)          # v2 (2026-11-25)
    a.add("MI_Aardewerk", pt["buiten"], "zacht", uv="keep")
    a.add("MI_Glazuur", pt["binnen"], "zacht", uv="keep")
    a.add("MI_Glazuur", pt["glazuur"], "zacht", uv="keep")
    pts = [(c[0] + 0.095 * s + 0.05 * s * math.cos(t), c[1], c[2] + 0.27 * s + 0.075 * s * math.sin(t)) for t in [-math.pi / 2 + math.pi * k / 8 for k in range(9)]]
    a.add("MI_Aardewerk", tube(pts, 0.011 * s, 6), "zacht")


def aardewerk_stapel():
    a = Asset("SM_Markt_Aardewerk_Stapel")
    # lage pallet van planken op twee latten, met stro
    a.add("MI_HoutGrijs", bm_box(-0.5, 0.5, -0.32, 0.32, 0.04, 0.065))
    for y in (-0.25, 0.25):
        a.add("MI_HoutGrijs", bm_box(-0.5, 0.5, y - 0.03, y + 0.03, 0.0, 0.04))
    straw = sheet([[(x, y, 0.07 + 0.012 * (1 + math.sin(x * 37 + y * 23)) + 0.008 * math.sin(y * 51)) for y in [-0.3 + 0.6 * j / 8 for j in range(9)]]
                   for x in [-0.48 + 0.96 * i / 10 for i in range(11)]])
    a.add("MI_Zeildoek", straw, "doek", uv="keep", wapper=False)   # stromat op de pallet: ligt plat
    z0 = 0.085
    for k in range(5):                                 # gestapelde kommen (genest), v2: niet precies op elkaar
        kom(a, (-0.26 + a.rng.uniform(-0.008, 0.008), -0.12 + a.rng.uniform(-0.008, 0.008), z0 + k * 0.035), 0.15, 0.09)
    for k in range(7):                                 # stapel borden
        prof = [(0.07, 0.0), (0.09, 0.006), (0.15, 0.02), (0.155, 0.025)]
        a.add("MI_Aardewerk", revolve(prof, seg=20, center=(0.04, -0.12, z0 + k * 0.016)), uv="keep")
        a.add("MI_Glazuur", revolve([(0.15, 0.025), (0.09, 0.012), (0.0001, 0.012)], seg=20, cap_bottom=False,
                                    center=(0.04, -0.12, z0 + k * 0.016 + 0.001)), "zacht", uv="keep")
    kruik(a, (0.3, 0.1, z0), 1.0)
    kruik(a, (0.06, 0.16, z0), 0.8)
    # omgevallen kom (v2, 2026-11-25: rommelige plaatsing): op zijn kant, opening naar voren (-Y), rand rust op het stro
    from mathutils import Matrix
    r_k, h_k = 0.12, 0.08
    pt = og.pot(a.rng, [(r_k * 0.45, 0.0), (r_k * 0.62, 0.012), (r_k * 0.9, h_k * 0.6), (r_k, h_k)], seg=28, wall=0.006,
                glaze_out=0.35)
    # verfijnronde 5: op 78 graden las hij van boven als een bol met een gat -> 35 graden gekanteld (opening naar boven en
    # voren zichtbaar), laagste punt precies op het stro
    M = Matrix.Translation((0.33, -0.17, 0.0)) @ Matrix.Rotation(math.radians(-35), 4, "X") @         Matrix.Rotation(math.radians(25), 4, "Z")
    for key in pt:
        bmesh.ops.transform(pt[key], matrix=M, verts=pt[key].verts)
    dz = z0 - min(v.co.z for v in pt["buiten"].verts)
    for key, mat in (("buiten", "MI_Aardewerk"), ("binnen", "MI_Glazuur"), ("glazuur", "MI_Glazuur")):
        bmesh.ops.translate(pt[key], vec=(0, 0, dz), verts=pt[key].verts)
        a.add(mat, pt[key], "zacht", uv="keep")
    # grape (driepoot) achteraan links
    gx, gy = -0.3, 0.19
    gprof = [(0.06, 0.08), (0.12, 0.12), (0.14, 0.2), (0.13, 0.28), (0.11, 0.3), (0.12, 0.32)]
    pt = og.pot(a.rng, gprof, center=(gx, gy, z0), seg=28, wall=0.008, glaze_out=0.0)   # v2 (2026-11-25), binnen geglazuurd
    a.add("MI_Aardewerk", pt["buiten"], "zacht", uv="keep")
    a.add("MI_Glazuur", pt["binnen"], "zacht", uv="keep")
    for k in range(3):
        t = TAU * k / 3
        a.add("MI_Aardewerk", rod((gx + 0.09 * math.cos(t), gy + 0.09 * math.sin(t), z0 + 0.12), (gx + 0.1 * math.cos(t), gy + 0.1 * math.sin(t), z0), 0.014, 6), "zacht")
    a.ucx_box(-0.5, 0.5, -0.32, 0.32, 0.0, 0.32)
    a.done()


def kaaswiel(a, c, r, h, rot=0.0):
    prof = [(0.0001, 0.0), (r * 0.85, 0.0), (r * 0.97, h * 0.12), (r, h * 0.35), (r, h * 0.65), (r * 0.97, h * 0.88), (r * 0.85, h), (0.0001, h)]
    a.add("MI_Kaas", revolve(prof, seg=24, cap_bottom=False, center=c), "zacht", uv="keep")


def kaas_stapel():
    a = Asset("SM_Markt_Kaas_Stapel")
    L, D, Hb = 1.1, 0.5, 0.3
    for x in (-L / 2 + 0.12, L / 2 - 0.12):
        a.add("MI_HoutGrijs", bm_box(x - 0.08, x + 0.08, -D / 2 + 0.04, D / 2 - 0.04, 0.0, Hb - 0.04))
    a.add("MI_Eiken", bm_box(-L / 2, L / 2, -D / 2, D / 2, Hb - 0.04, Hb))
    rng = random.Random(7)
    for cx, n, r in ((-0.3, 5, 0.17), (0.08, 4, 0.16), (0.38, 2, 0.13)):
        z = Hb
        for k in range(n):
            h = rng.uniform(0.085, 0.105)
            kaaswiel(a, (cx + rng.uniform(-0.012, 0.012), rng.uniform(-0.015, 0.015), z), r, h)
            z += h
    a.ucx_box(-L / 2, L / 2, -D / 2, D / 2, 0.0, 0.8)
    a.done()


# --- render (controle) ---------------------------------------------------------------------------
LAYOUT = [  # (asset, x, y, draaiing graden)
    ("SM_Markt_Kraam_A", -6.2, 0.0, 0), ("SM_Markt_Kraam_B", -2.4, 0.0, 0), ("SM_Markt_Kraam_C", 1.3, 0.0, 0),
    ("SM_Markt_Kraam_Open", 4.4, 0.0, 0), ("SM_Markt_Waterput", -5.4, -4.2, 0), ("SM_Markt_Waagbalk", -1.6, -4.0, 0),
    ("SM_Markt_Schragentafel", 2.4, -3.8, 0), ("SM_Markt_Kist_Laken", 5.0, -3.6, 0),
    ("SM_Markt_Mand_Leeg", 0.6, -6.1, 0), ("SM_Markt_Mand_Groente", 1.3, -6.2, 0), ("SM_Markt_Mand_Brood", 2.0, -6.1, 0),
    ("SM_Markt_Haringvat", 2.8, -6.1, 0), ("SM_Markt_Aardewerk_Stapel", 3.9, -6.2, 0), ("SM_Markt_Kaas_Stapel", 5.3, -6.2, 0),
    ("SM_Markt_Visplank", 3.2, -5.4, 0),          # voor de controlerender op de grond, naast het haringvat
]


def render(out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.name.startswith("SM_"):
            lc.exclude = True
    for name, x, y, rz in LAYOUT:
        e = bpy.data.objects.new(f"inst_{name}", None)
        e.instance_type = "COLLECTION"
        e.instance_collection = bpy.data.collections[name]
        e.location = (x, y, 0)
        e.rotation_euler = (0, 0, math.radians(rz))
        scene.collection.objects.link(e)
    # vloer: zandgrond met keien-achtige ruis
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, -3, 0))
    floor = bpy.context.active_object
    floor.data.materials.append(pbr("Vloer", (0.30, 0.26, 0.20), (0.42, 0.37, 0.29), (0.8, 1.0), 0.0, 3.0, 0.4))
    sun = bpy.data.lights.new("Zon", "SUN")
    sun.energy = 4.0
    sun.angle = math.radians(1.5)
    so = bpy.data.objects.new("Zon", sun)
    so.rotation_euler = (math.radians(50), 0, math.radians(-35))
    scene.collection.objects.link(so)
    world = bpy.data.worlds.new("Lucht")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.55, 0.65, 0.85, 1)
    bg.inputs["Strength"].default_value = 0.9
    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.cycles.device = "CPU"
    scene.render.resolution_x, scene.render.resolution_y = 1600, 900
    scene.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    print(f"[EW] render-engines: {engines}")
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    for fname, loc, target, lens in (("markt_overzicht.png", (2.0, -15.5, 6.0), (-0.5, -2.6, 0.9), 30),
                                     ("markt_waren.png", (3.3, -9.2, 1.55), (3.1, -6.1, 0.25), 40),
                                     ("markt_kramen.png", (-4.3, -2.6, 1.7), (-3.4, 0.6, 1.4), 26)):
        cam.location = loc
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        scene.render.filepath = str(out_dir / fname)
        bpy.ops.render.render(write_still=True)
        print(f"[EW] render -> {out_dir / fname}")


def kleed_grid(L, D, seed):
    """Kleed op de grond (L x D m, midden op 0): rimpels, randen liggen plat, één hoek omgeslagen."""
    rng = random.Random(seed)
    nx, ny = 17, 13
    ph = [rng.uniform(0, TAU) for _ in range(4)]
    corner = rng.choice([(1, 1), (1, -1), (-1, 1), (-1, -1)])
    grid = []
    for i in range(nx):
        row = []
        for j in range(ny):
            x, y = (i / (nx - 1) - 0.5) * L, (j / (ny - 1) - 0.5) * D
            edge = min(L / 2 - abs(x), D / 2 - abs(y))
            z = 0.012 + (0.01 * math.sin(x * 7 + ph[0]) * math.sin(y * 5 + ph[1]) + 0.006 * math.sin(x * 13 + y * 9 + ph[2]))                 * min(1.0, edge / 0.15)
            # omgeslagen hoek: een driehoekje dat iets omhoog ligt (rimpel naar binnen)
            cx, cy = corner[0] * L / 2, corner[1] * D / 2
            dc = abs(x - cx) + abs(y - cy)
            if dc < 0.28:
                z += 0.02 * (1 - dc / 0.28)
            row.append((x, y, max(0.004, z)))
        grid.append(row)
    return grid


def kleed(name, goods, seed):
    """Verkoop op de grond (Aertsen/Bruegel): een kleed van ongebleekt linnen met waren in hoopjes."""
    a = Asset(name)
    L, D = 1.7, 1.2
    a.add("MI_Kleed", sheet(kleed_grid(L, D, seed)), "doek", uv="keep")
    rng = random.Random(seed + 7)
    if goods == "groente":
        for k, (cx, cy) in enumerate(((-0.45, 0.15), (0.0, -0.2), (0.4, 0.2))):
            kind = k % 3
            for m in range(7 if kind else 5):
                t, rr = rng.uniform(0, TAU), rng.uniform(0, 0.16)
                px, py = cx + rr * math.cos(t), cy + rr * math.sin(t)
                lift = 0.012 + (0.05 if rr < 0.07 and m > 2 else 0.0)
                if kind == 0:
                    kool(a, (px, py, lift + 0.08), rng.uniform(0.08, 0.1), rng.uniform(0, 9))
                elif kind == 1:
                    raap(a, (px, py, lift + 0.04), rng.uniform(0.04, 0.05), rng.uniform(0, 9))
                else:
                    ui(a, (px, py, lift + 0.03), rng.uniform(0.03, 0.04), rng.uniform(0, 9))
    a.ucx(bm_box(-L / 2, L / 2, -D / 2, D / 2, 0.0, 0.05))
    a.done()


def kleed_groente():
    kleed("SM_Markt_Kleed_Groente", "groente", 31)


def kleed_leeg():
    kleed("SM_Markt_Kleed", None, 32)


# --- Markt diverser (stap 7a2, 2026-11-20, gebruiker: "mag wel diverser met verschillende soorten kraampjes en
# dingen om te verkopen"): kraam met haken (kruiden, uienstrengen, koperen pannen), handkar met appels, manden met
# appels en eieren, kippenkooi, klompen, touw, mandenstapel. Beeldbron: Aertsen/Beuckelaer/Bruegel (MARKT_1535.md).
def appel(a, c, r, seed):
    """Appel: rood of geelgroen (eerste versie was overal rood -> leek op tomaten), met een steeltje."""
    mat = "MI_Appel" if int(seed * 10) % 3 else "MI_AppelGeel"
    a.add(mat, blob(c, r, r, r * 0.88, seg=10, rings=7, amp=0.07, seed=seed), "zacht")
    a.add("MI_Eiken", rod((c[0], c[1], c[2] + r * 0.75), (c[0] + 0.004, c[1], c[2] + r * 0.75 + 0.014), 0.0025, 3), "zacht")


def mand_appels():
    a = Asset("SM_Markt_Mand_Appels")
    h = mand(a, r0=0.2, r1=0.26, h=0.26, seed=7)
    rng = random.Random(11)
    for k in range(16):
        t, rr = rng.uniform(0, TAU), 0.2 * math.sqrt(rng.random())
        appel(a, (rr * math.cos(t), rr * math.sin(t), h - 0.02 + 0.06 * (1 - rr / 0.2) + rng.uniform(-0.01, 0.01)),
              rng.uniform(0.035, 0.045), k * 1.9)
    a.add("MI_Vlechtwerk", revolve([(0.25, h - 0.06), (0.0001, h - 0.06)], seg=24, cap_bottom=False), "zacht", uv="keep")
    a.ucx(bm_hull([(0.26 * math.cos(t), 0.26 * math.sin(t), z) for t in [TAU * k / 8 for k in range(8)] for z in (0, 0.34)]))
    a.done()


def mand_eieren():
    a = Asset("SM_Markt_Mand_Eieren")
    h = mand(a, r0=0.2, r1=0.25, h=0.16, seed=8, handle=True)
    rng = random.Random(12)
    a.add("MI_Stro", blob((0, 0, h - 0.03), 0.23, 0.23, 0.035, seg=16, rings=6, amp=0.25, seed=3.0), "zacht")   # stro
    for k in range(13):
        t, rr = rng.uniform(0, TAU), 0.17 * math.sqrt(rng.random())
        e = blob((0, 0, 0), 0.022, 0.022, 0.03, seg=10, rings=7, amp=0.02, seed=k, top_pull=0.15)
        xf(e, (rr * math.cos(t), rr * math.sin(t), h + rng.uniform(0, 0.012)), rz=t, ry=rng.uniform(0.6, 1.4))
        a.add("MI_Ei", e, "zacht")
    a.ucx(bm_hull([(0.25 * math.cos(t), 0.25 * math.sin(t), z) for t in [TAU * k / 8 for k in range(8)] for z in (0, 0.2)]))
    a.done()


def kip(a, c, ang, seed):
    """Zittende kip: lijf, hals en kop als bollen, staart als wig, rode kam (MI_Appel)."""
    ca, sa = math.cos(ang), math.sin(ang)

    def P(x, y, z):
        return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, c[2] + z)
    body = blob((0, 0, 0), 0.15, 0.10, 0.10, seg=12, rings=8, amp=0.08, seed=seed)
    xf(body, P(0, 0, 0.1), rz=ang)
    a.add("MI_Kip", body, "zacht")
    a.add("MI_Kip", blob(P(0.12, 0, 0.2), 0.045, 0.04, 0.06, seg=8, rings=6, seed=seed + 1), "zacht")     # hals/kop
    a.add("MI_Appel", blob(P(0.135, 0, 0.27), 0.02, 0.008, 0.02, seg=6, rings=4), "zacht")                # kam
    a.add("MI_Kaas", bm_hull([P(0.165, dy, 0.215) for dy in (-0.008, 0.008)] + [P(0.2, 0, 0.21)]), "zacht")  # snavel
    a.add("MI_Kip", bm_hull([P(-0.12, dy, 0.12) for dy in (-0.05, 0.05)] + [P(-0.2, 0, 0.26), P(-0.16, 0, 0.1)]), "zacht")


def kippenkooi():
    """Ronde kooi van wilgentenen (open vlechtwerk: losse staken + drie ringen) met twee kippen."""
    a = Asset("SM_Markt_Kippenkooi")
    r, h = 0.4, 0.5
    for k in range(18):                                            # staken, boven naar het midden gebogen
        t = TAU * k / 18
        pts = [(r * math.cos(t) * (1 - 0.65 * (z / h) ** 3), r * math.sin(t) * (1 - 0.65 * (z / h) ** 3), z)
               for z in [h * i / 8 for i in range(9)]]
        a.add("MI_Vlechtwerk", og.rope([Vector(q) for q in pts], 0.008, strands=2, twist=30.0, sides=5), "zacht", uv="keep")
    for z in (0.03, h * 0.5, h * 0.85):
        rr = r * (1 - 0.65 * (z / h) ** 3)
        ring = [Vector((rr * math.cos(TAU * k / 36), rr * math.sin(TAU * k / 36), z)) for k in range(36)]
        a.add("MI_Vlechtwerk", og.rope(ring, 0.013, strands=3, twist=60.0, sides=6, closed=True), "zacht", uv="keep")
    a.add("MI_Stro", blob((0, 0, 0.02), r * 0.95, r * 0.95, 0.03, seg=16, rings=5, amp=0.3, seed=5.0), "zacht")
    kip(a, (-0.12, 0.08, 0.02), 0.4, 1.0)
    kip(a, (0.12, -0.08, 0.02), 3.3, 4.0)
    a.ucx(bm_hull([(r * math.cos(t), r * math.sin(t), z) for t in [TAU * k / 8 for k in range(8)] for z in (0, h)]))
    a.done()


def klomp(a, c, ang, s=1.0):
    """Klomp (wilg/populier, licht hout): spitse, opgewipte neus (+X), ronde hoge hiel, platte zool en een grote donkere
    opening achter het midden (wand eromheen). v3 (2026-11-20): v1/v2 lazen als brood/aardappel."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        X = 0.15 * x * (1.0 + 0.25 * max(0.0, x))                 # neus langer
        Y = y * (0.052 - 0.034 * max(0.0, x) ** 1.5)             # neus spits
        Z = z * (0.05 - 0.02 * max(0.0, x))
        Z = max(Z, -0.035)                                       # platte zool
        if x > 0.35:                                             # opgewipte neus
            Z += 0.1 * (x - 0.35) ** 2
        if x < -0.15 and z > 0:                                  # hiel hoger en rond
            Z += 0.035 * (-x - 0.15)
        v.co = Vector((X * s, Y * s, (Z + 0.035) * s))
    xf(bm, c, rz=ang)
    a.add("MI_Wilg", bm, "zacht")
    # opening: donkere, iets verzonken ellips met een lichte rand
    ca, sa = math.cos(ang), math.sin(ang)
    hx = -0.04 * s
    hole = blob((0, 0, 0), 0.075 * s, 0.034 * s, 0.012, seg=16, rings=5)
    xf(hole, (c[0] + hx * ca, c[1] + hx * sa, c[2] + 0.082 * s), rz=ang)
    a.add("MI_Pekel", hole, "zacht")


def klompen():
    """Plank met zes paar klompen: twee paar per rij, drie rijen, neuzen naar de klant (+X)."""
    a = Asset("SM_Markt_Klompen")
    rng = random.Random(21)
    k = 0
    for row, y in enumerate((-0.24, 0.0, 0.24)):
        for x in (-0.2, 0.2):
            for side in (-1, 1):
                klomp(a, (x + rng.uniform(-0.02, 0.02), y + side * 0.058, 0.04), rng.uniform(-0.06, 0.06), 0.88 + 0.04 * (k % 3))
                k += 1
    a.add("MI_HoutGrijs", bm_box(-0.42, 0.42, -0.36, 0.36, 0.0, 0.04))
    a.ucx_box(-0.42, 0.42, -0.36, 0.36, 0.0, 0.16)
    a.done()


def touw_rollen():
    a = Asset("SM_Markt_Touw")
    rng = random.Random(23)
    for cx, cy, cz in ((-0.25, 0.0, 0.0), (0.22, 0.05, 0.0), (0.0, 0.02, 0.09)):
        r = rng.uniform(0.16, 0.2)
        pts = [Vector((cx + (r - 0.012 * (k // 30)) * math.cos(TAU * k / 30), cy + (r - 0.012 * (k // 30)) * math.sin(TAU * k / 30),
                       cz + 0.02 + 0.022 * (k / 30))) for k in range(30 * 4)]
        a.add("MI_Linnen", og.rope(pts, 0.012, strands=3, twist=120.0, sides=6), "zacht", uv="keep")
    a.ucx_box(-0.45, 0.42, -0.22, 0.25, 0.0, 0.18)
    a.done()


def manden_stapel():
    """Mandenmaker: drie manden in elkaar en een losse ernaast."""
    a = Asset("SM_Markt_Manden_Stapel")
    for i, (x, y, z, s) in enumerate(((0.0, 0.0, 0.0, 1.0), (0.0, 0.0, 0.1, 0.92), (0.0, 0.0, 0.2, 0.84), (0.55, 0.05, 0.0, 0.8))):
        rng = og.rng_for(a.name, i)
        out, inn, rim_r, pos = og.wicker_wall(rng, 0.19 * s, 0.25 * s, 0.28 * s, center=(x, y, z))
        a.add("MI_Vlechtwerk", out, "zacht", uv="keep")
        a.add("MI_Vlechtwerk", inn, "zacht", uv="keep")
        rim = [Vector(pos(TAU * k / 40, 0.28 * s + 0.004, rim_r(TAU * k / 40) - 0.007)) for k in range(40)]
        a.add("MI_Vlechtwerk", og.rope(rim, 0.015, strands=3, twist=70.0, sides=7, closed=True), "zacht", uv="keep")
    a.ucx_box(-0.26, 0.8, -0.26, 0.26, 0.0, 0.5)
    a.done()


def kraam_haken():
    """Kraam met een lat op twee palen boven de tafel: bossen gedroogde kruiden, uienstrengen en koperen pannen."""
    a = Asset("SM_Markt_Kraam_Haken")
    rng = random.Random(61)
    L, D, H = 2.0, 0.8, 0.85
    tafel(a, L, D, H, mat="MI_HoutGrijs", seed=62)
    for x in (-L / 2 + 0.05, L / 2 - 0.05):
        paal(a, x, D / 2 + 0.08, 2.05, foot=True)
    stok(a, (-L / 2 - 0.05, D / 2 + 0.08, 1.95), (L / 2 + 0.05, D / 2 + 0.06, 1.96), 0.03)
    x = -L / 2 + 0.25
    k = 0
    while x < L / 2 - 0.2:
        kind = k % 3
        if kind == 0:                                              # bos gedroogde kruiden, kop omlaag, uitwaaierend
            y0 = D / 2 + 0.07
            a.add("MI_Linnen", rod((x, y0, 1.95), (x, y0, 1.8), 0.006, 4), "zacht")
            for j in range(9):                                     # stengels vanaf de knoop naar beneden en opzij
                t = TAU * j / 9 + k
                spread = rng.uniform(0.04, 0.09)
                end = (x + spread * math.cos(t), y0 + spread * math.sin(t), 1.8 - rng.uniform(0.2, 0.32))
                a.add("MI_Kruid", rod((x, y0, 1.8), end, 0.004, 3), "zacht")
                leaf = blob((0, 0, 0), 0.022, 0.018, 0.06, seg=6, rings=4, amp=0.4, seed=k * 3.1 + j)
                xf(leaf, (end[0] * 0.6 + x * 0.4, end[1] * 0.6 + y0 * 0.4, end[2] + 0.06))
                a.add("MI_Kruid", leaf, "zacht")
        elif kind == 1:                                            # uienstreng
            for j in range(7):
                ui(a, (x + 0.03 * math.sin(j * 2.1), D / 2 + 0.07 + 0.03 * math.cos(j * 1.7), 1.85 - j * 0.065), 0.035, k + j)
            a.add("MI_Stro", rod((x, D / 2 + 0.07, 1.95), (x, D / 2 + 0.07, 1.42), 0.012, 5), "zacht")
        else:                                                      # koperen pan aan een haak
            r = rng.uniform(0.11, 0.15)
            pan = revolve([(r * 0.8, 0.0), (r, 0.03), (r * 1.05, 0.11)], seg=18, cap_bottom=True)
            xf(pan, (x, D / 2 + 0.09, 1.55), rx=math.pi / 2)
            a.add("MI_Koper", pan, "hard", uv="keep")
            a.add("MI_IJzer", rod((x, D / 2 + 0.08, 1.95), (x, D / 2 + 0.08, 1.67), 0.005, 4), "zacht")
        x += rng.uniform(0.22, 0.3)
        k += 1
    a.done()


def handkar():
    """Handkar met twee wielen en een bak vol appels (verkoop vanaf de kar). Lengte langs X, handvatten naar -X."""
    a = Asset("SM_Markt_Handkar")
    rng = random.Random(71)
    R = 0.45
    for sy in (-1, 1):                                             # wielen: velg, naaf, spaken
        y = sy * 0.52
        rim = revolve([(R - 0.04, -0.03), (R, -0.03), (R, 0.03), (R - 0.04, 0.03)], seg=24, cap_bottom=False)
        xf(rim, (0.0, y, R), rx=math.pi / 2)
        a.add("MI_Eiken", rim, "hard", uv="keep")
        hub = revolve([(0.06, -0.06), (0.07, 0.0), (0.06, 0.06)], seg=10, cap_bottom=True, cap_top=True)
        xf(hub, (0.0, y, R), rx=math.pi / 2)
        a.add("MI_Eiken", hub, "hard", uv="keep")
        for k in range(8):
            t = TAU * k / 8
            stok(a, (0.0, y, R), ((R - 0.03) * math.cos(t), y, R + (R - 0.03) * math.sin(t)), 0.018, 6)
    a.add("MI_IJzer", rod((0.0, -0.58, R), (0.0, 0.58, R), 0.02, 6), "zacht")          # as
    for sy in (-1, 1):                                             # bomen/handvatten
        balk(a, (0.75, sy * 0.38, R + 0.08), (-1.25, sy * 0.36, 0.75), 0.06, 0.07, "MI_HoutGrijs", up=(0, 0, 1))
    balk(a, (-0.6, -0.42, 0.62), (-0.6, 0.42, 0.62), 0.05, 0.05, "MI_HoutGrijs", up=(0, 0, 1))
    zb = R + 0.12
    a.add("MI_HoutGrijs", bm_box(-0.55, 0.7, -0.42, 0.42, zb, zb + 0.04))                # bodem
    for sy in (-1, 1):
        a.add("MI_HoutGrijs", bm_box(-0.55, 0.7, sy * 0.42 - 0.02, sy * 0.42 + 0.02, zb, zb + 0.3))
    for x in (-0.55, 0.7):
        a.add("MI_HoutGrijs", bm_box(x - 0.02, x + 0.02, -0.42, 0.42, zb, zb + 0.28))
    for sx in (-1, 1):                                             # steunpoten vooraan
        stok(a, (0.62, sx * 0.3, zb), (0.66, sx * 0.3, 0.0), 0.025, 6)
    for k in range(70):                                            # appels als een bolle hoop
        x, y = rng.uniform(-0.5, 0.65), rng.uniform(-0.37, 0.37)
        top = zb + 0.3 * (1 - (abs(x - 0.07) / 0.65) ** 2) * (1 - (abs(y) / 0.42) ** 2) + 0.05
        appel(a, (x, y, top + rng.uniform(-0.06, 0.0)), rng.uniform(0.035, 0.045), k * 0.7)
    a.ucx_box(-0.6, 0.75, -0.6, 0.6, 0.0, zb + 0.35)
    a.done()


def kraam_touw():
    """Kraam van de touwslager (order 002 HQ01 S3, REGISSEUR v0.9: "herkenbare rol touw op de kraam"): zelfde kraam als
    kraam_haken, maar aan de lat strengen hennep touw aan ijzeren haken (opgeschoten lussen, in het midden omwonden),
    afgewisseld met een opgerold eind. Op de tafel komen rollen (SM_Prop_TouwRol, market_layout TOUWSLAGER)."""
    a = Asset("SM_Markt_Kraam_Touw")
    rng = random.Random(71)
    L, D, H = 2.0, 0.8, 0.85
    tafel(a, L, D, H, mat="MI_HoutGrijs", seed=72)
    for x in (-L / 2 + 0.05, L / 2 - 0.05):
        paal(a, x, D / 2 + 0.08, 2.05, foot=True)
    stok(a, (-L / 2 - 0.05, D / 2 + 0.08, 1.95), (L / 2 + 0.05, D / 2 + 0.06, 1.96), 0.03)
    y0 = D / 2 + 0.07
    x = -L / 2 + 0.22
    k = 0
    while x < L / 2 - 0.15:
        a.add("MI_IJzer", rod((x, y0, 1.97), (x, y0, 1.86), 0.006, 4), "zacht")            # haak
        drop = rng.uniform(0.5, 0.65)
        for n in range(9):                                         # streng: 9 lussen dicht op elkaar = een bos touw
            w = 0.028 + 0.004 * (n % 3) + rng.uniform(-0.004, 0.004)
            dy = 0.011 * (n - 4)
            pts = [Vector((x + w * math.sin(TAU * i / 40) + 0.006 * math.sin(n * 1.7),
                           y0 + dy + 0.006 * math.sin(2 * TAU * i / 40 + n),
                           1.86 - drop / 2 + drop / 2 * math.cos(TAU * i / 40))) for i in range(40)]
            a.add("MI_Hennep", og.rope(pts, 0.011, strands=3, twist=110.0, sides=6, closed=True), "zacht", uv="keep")
        for wz in (1.86 - drop * 0.3, 1.86 - drop * 0.72):          # twee keer omwonden: bundel dicht
            pts = [Vector((x + 0.05 * math.sin(TAU * i / 20), y0 + 0.062 * math.cos(TAU * i / 20), wz - 0.045 * i / 60))
                   for i in range(61)]
            a.add("MI_Hennep", og.rope(pts, 0.008, strands=3, twist=120.0, sides=6), "zacht", uv="keep")
        x += rng.uniform(0.3, 0.38)
        k += 1
    a.done()


def build():
    reset_scene()
    for name, d in MAT_DEFS.items():
        MATS[name] = pbr(name, *d)
    for fn in (kraam_a, kraam_b, kraam_c, kraam_open, schragentafel, waterput, waagbalk, mand_leeg, mand_groente,
               mand_brood, haringvat, visplank, kist_laken, aardewerk_stapel, kaas_stapel, kleed_groente, kleed_leeg,
               mand_appels, mand_eieren, kippenkooi, klompen, touw_rollen, manden_stapel, kraam_haken, kraam_touw, handkar):
        fn()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    print(f"[EW] markt -> {OUT} ({len([c for c in bpy.data.collections if c.name.startswith('SM_')])} assets)")


if __name__ == "__main__":
    build()
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in args:
        render(args[args.index("--render") + 1])
