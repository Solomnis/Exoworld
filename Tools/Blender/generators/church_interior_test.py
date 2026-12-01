"""PROEF (2026-12-01): eenvoudige binnenkant van de Sint-Andreaskerk, om de ruimte en de looproutes te testen.

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/church_interior_test.py -- --out map
Maakt <out>/kerk_binnen_proef.blend en vier beelden. Verandert niets aan Hattem_Kerk.blend of het spel.
Met --asset <pad.blend> (bv. Art/Blender/Shared/Debug/KerkProef.blend) ook SM_KerkProef: een mesh met per vorm een
UCX, voor de testkaart L_Test_Kerk (Tools/Unreal/setup_church_test_map.py). In Unreal: X = u * 100, Y = -v * 100.

Buitenmaten en assen komen uit hattem_church.py (zelfde lokale assen: X = oost, Y = noord, 0 = middelpunt BAG-rechthoek).
Aannames (❓, zie docs/research/KERK_INTERIEUR_1535.md): muurdikte, pijlers, doorgangen en vloerhoogte. Nog geen gewelven,
ramen of inrichting. Elke vorm is convex, zodat dezelfde vormen later als botsing (UCX) kunnen dienen.

Looptest (2D, raster GRID): een NPC met straal R loopt van buiten de zuiddeur naar elk doel. Daarna nog eens met de
deur dicht: dan mag geen enkel doel bereikbaar zijn (anders zit er een gat in de muren of werkt de test niet).
De test zegt niets over hoogtes, drempels of de echte navmesh; die moeten in Unreal getest worden.
"""
import math
import sys
from collections import deque
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hattem_church as hc  # noqa: E402

N, C, NC, SC = hc.NAVE, hc.CHOIR, hc.N_CHAPEL, hc.S_CHAPEL
WALL = 0.9                 # ❓ dikker dan de diepste vensternis (0,55 m)
PILLAR = 0.55              # ❓ straal van de achthoekige pijlers
FLOOR = 0.12               # bovenkant van de drempel van de deuren in hattem_church.py
DOOR_W, DOOR_H = 2.0, 3.2  # zuidportaal: breedte en begin van de boog
R, GRID = 0.35, 0.1        # straal van de NPC-capsule en rasterstap (m)
BAY = (N["u1"] - N["u0"]) / hc.BAYS
DOOR_U = N["u0"] + BAY * 2.5
shapes = []                # (naam, convexe plattegrond, z0, z1)


def add(name, plan, z0, z1):
    shapes.append((name, [tuple(p) for p in plan], z0, z1))


def rect(name, u0, u1, v0, v1, z0, z1):
    add(name, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], z0, z1)


def wall(name, u0, u1, v0, v1, top, gaps=()):
    """Rechte muur met doorgangen (van, tot, hoogte) langs de langste kant."""
    along_u = (u1 - u0) > (v1 - v0)
    a, end = (u0, u1) if along_u else (v0, v1)

    def piece(s, e, z0, z1):
        if e - s > 1e-6:
            rect(name, *((s, e, v0, v1) if along_u else (u0, u1, s, e)), z0, z1)
    for s, e, h in sorted(gaps):
        piece(a, s, hc.PLINTH, top)
        piece(s, e, h, top)
        a = e
    piece(a, end, hc.PLINTH, top)


def ring(name, outer, inner, top, edges):
    """Muren tussen twee veelhoeken (zelfde volgorde van hoekpunten), alleen voor de gegeven randen."""
    for i in edges:
        j = (i + 1) % len(outer)
        add(name, [outer[i], outer[j], inner[j], inner[i]], hc.PLINTH, top)


def build_shapes():
    u0, u1, vs, vn = N["u0"], N["u1"], N["vs"], N["vn"]
    low = N["aisle_eave"]
    door = (DOOR_U - DOOR_W / 2, DOOR_U + DOOR_W / 2, DOOR_H)
    wall("zuidmuur", u0, u1, vs, vs + WALL, low, [door])
    wall("noordmuur", u0, u1, vn - WALL, vn, low)
    wall("westmuur", u0, u0 + WALL, vs + WALL, vn - WALL, low)
    # oostmuur van het schip: triomfboog naar het koor en een doorgang naar elke kapel
    c0, c1 = C["vc"] - C["r"] + WALL, C["vc"] + C["r"] - WALL            # binnenkant koor
    s1 = SC["vc"] + SC["r"] - WALL                                       # noordkant van de binnenruimte zuidkapel
    n0 = NC["v0"] + WALL                                                 # zuidkant van de binnenruimte noordkapel
    wall("oostmuur", u1 - WALL, u1, vs + WALL, vn - WALL, low,
         [(vs + WALL, s1, 3.0), (c0 + 0.7, c1 - 0.7, 7.0), (n0 + 0.6, vn - WALL - 0.4, 4.0)])
    # lichtbeukmuren boven de arcaden, met pijlers eronder (tussen de traveeën)
    for name, v0, v1 in (("arcade zuid", N["cs"], N["cs"] + WALL), ("arcade noord", N["cn"] - WALL, N["cn"])):
        rect(name, u0 + WALL, u1 - WALL, v0, v1, 6.2, N["eave"])
        for i in range(1, hc.BAYS):
            u, v, k = u0 + BAY * i, (v0 + v1) / 2, PILLAR / math.cos(math.pi / 8)
            add("pijler", [(u + k * math.cos(math.pi / 8 + a * math.pi / 4), v + k * math.sin(math.pi / 8 + a * math.pi / 4))
                           for a in range(8)], hc.PLINTH, 6.2)
    # koor en zuidkapel (3/8-sluiting): rand 5 is de westkant, die is de oostmuur van het schip
    co, ci = (hc.apse_plan(C["u0"], C["uc"], C["vc"], r) for r in (C["r"], C["r"] - WALL))
    so, si = (hc.apse_plan(SC["u0"], SC["uc"], SC["vc"], r) for r in (SC["r"], SC["r"] - WALL))
    ring("koor", co, ci, C["eave"], (1, 2, 3))
    wall("koor noord", C["u0"], co[4][0], c1, C["vc"] + C["r"], C["eave"])
    wall("koor zuid", C["u0"], co[1][0], C["vc"] - C["r"], c0, C["eave"], [(8.0, 10.6, 3.6)])    # boog naar de zuidkapel
    ring("zuidkapel", so, si, SC["eave"], (0, 1, 2, 3))
    wall("zuidkapel noord", SC["u0"], so[4][0], s1, SC["vc"] + SC["r"], SC["eave"], [(8.0, 10.6, 3.6)])
    wall("noordkapel noord", NC["u0"], NC["u1"], NC["v1"] - WALL, NC["v1"], NC["eave"])
    wall("noordkapel oost", NC["u1"] - WALL, NC["u1"], NC["v0"], NC["v1"] - WALL, NC["eave"])
    wall("noordkapel zuid", NC["u0"], NC["u1"] - WALL, NC["v0"], n0, NC["eave"])
    # de kapellen steken verder uit dan het schip: dat stuk westmuur ontbrak (gevonden door de test met de deur dicht)
    rect("zuidkapel west", SC["u0"], SC["u0"] + WALL, SC["vc"] - SC["r"], vs + WALL, hc.PLINTH, SC["eave"])
    rect("noordkapel west", NC["u0"], NC["u0"] + WALL, vn - WALL, NC["v1"], hc.PLINTH, NC["eave"])
    # vloeren
    rect("vloer", u0, u1, vs, vn, -0.3, FLOOR)
    add("vloer", co, -0.3, FLOOR)
    add("vloer", so, -0.3, FLOOR)
    rect("vloer", NC["u0"], NC["u1"], NC["v0"], NC["v1"], -0.3, FLOOR)


# --- looptest ------------------------------------------------------------------------------------------
def distance(p, plan):
    """Afstand van punt p tot een convexe veelhoek (0 = erin)."""
    best, side = 1e9, []
    for (ax, ay), (bx, by) in zip(plan, plan[1:] + plan[:1]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.dist(p, (ax + t * dx, ay + t * dy)))
        side.append(dx * (p[1] - ay) - dy * (p[0] - ax))
    return 0.0 if all(s >= 0 for s in side) or all(s <= 0 for s in side) else best


TARGETS = {
    "schip west": (-19.5, 1.2), "schip oost": (1.5, 1.2), "noordbeuk west": (-19.5, 7.6), "noordbeuk oost": (1.5, 7.6),
    "zuidbeuk west": (-19.5, -5.2), "zuidbeuk oost": (1.5, -5.2), "koor midden": (12.0, -0.1), "koor oost": (23.5, -0.1),
    "noordkapel": (11.0, 7.8), "zuidkapel": (13.0, -8.5),
}
BOUNDS = (-31.0, 31.0, -16.0, 15.0)


def clearance_grid(extra=()):
    solid = [pl for n, pl, z0, z1 in shapes if n != "vloer" and z0 < FLOOR + 1.8 and z1 > FLOOR + 0.3] + list(extra)
    boxes = [(min(x for x, _ in pl), max(x for x, _ in pl), min(y for _, y in pl), max(y for _, y in pl), pl) for pl in solid]
    nx, ny = round((BOUNDS[1] - BOUNDS[0]) / GRID), round((BOUNDS[3] - BOUNDS[2]) / GRID)
    far = 1.5                                                # verder weg hoeven we niet te meten
    grid = []
    for i in range(nx + 1):
        for j in range(ny + 1):
            p = (BOUNDS[0] + i * GRID, BOUNDS[2] + j * GRID)
            d = far
            for x0, x1, y0, y1, pl in boxes:
                if x0 - d < p[0] < x1 + d and y0 - d < p[1] < y1 + d:
                    d = min(d, distance(p, pl))
            grid.append(d)
    return grid, nx, ny


def reachable(data, radius):
    grid, nx, ny = data

    def cell(p):
        return round((p[0] - BOUNDS[0]) / GRID), round((p[1] - BOUNDS[2]) / GRID)
    start = cell((DOOR_U, N["vs"] - 2.0))
    seen, todo = {start}, deque([start])
    while todo:
        i, j = todo.popleft()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a <= nx and 0 <= b <= ny and (a, b) not in seen and grid[a * (ny + 1) + b] >= radius:
                seen.add((a, b))
                todo.append((a, b))
    return {name: cell(p) in seen for name, p in TARGETS.items()}


def walk_test():
    data = clearance_grid()
    ok = reachable(data, R)
    print(f"[EW] kerkproef: open deur, straal {R} m: {sum(ok.values())} van {len(ok)} doelen bereikbaar; niet: "
          f"{[n for n, v in ok.items() if not v]}")
    widest = {}
    for k in range(int(R * 100), 150, 5):
        for n, v in reachable(data, k / 100).items():
            if v:
                widest[n] = k / 100
    print("[EW] kerkproef: smalste doorgang onderweg (ongeveer, m): " +
          ", ".join(f"{n} {'>= ' if w >= 1.45 else ''}{2 * w:.1f}" for n, w in widest.items()))
    plug = [(DOOR_U - DOOR_W / 2, N["vs"]), (DOOR_U + DOOR_W / 2, N["vs"]),
            (DOOR_U + DOOR_W / 2, N["vs"] + WALL), (DOOR_U - DOOR_W / 2, N["vs"] + WALL)]
    shut = reachable(clearance_grid([plug]), 0.05)            # bijna een punt: vindt ook kleine gaten
    print(f"[EW] kerkproef: deur dicht, straal 0,05 m: bereikbaar {[n for n, v in shut.items() if v]} (moet leeg zijn)")
    return all(ok.values()) and not any(shut.values())


# --- model en beelden ----------------------------------------------------------------------------------
COLORS = {"vloer": (0.30, 0.26, 0.22, 1), "pijler": (0.75, 0.68, 0.52, 1)}


def make_meshes(cap=None):
    """Alle vormen als mesh; met cap alleen het deel onder die hoogte (voor de plattegrond)."""
    for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
        bpy.data.objects.remove(ob, do_unlink=True)
    for i, (name, plan, z0, z1) in enumerate(shapes):
        if cap is not None:
            if z0 >= cap:
                continue
            z1 = min(z1, cap)
        bm = bmesh.new()
        lo = [bm.verts.new((x, y, z0)) for x, y in plan]
        hi = [bm.verts.new((x, y, z1)) for x, y in plan]
        bm.faces.new(lo[::-1])
        bm.faces.new(hi)
        for k in range(len(plan)):
            m = (k + 1) % len(plan)
            bm.faces.new((lo[k], lo[m], hi[m], hi[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(f"{i:02d}_{name}")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(me.name, me)
        ob.color = COLORS.get(name, (0.72, 0.66, 0.60, 1))
        bpy.context.scene.collection.objects.link(ob)


def make_asset(path):
    """SM_KerkProef voor Unreal: alle vormen in een mesh en elke vorm ook als UCX (allemaal convex)."""
    name = "SM_KerkProef"
    hc.reset_scene()
    mat = hc.material("M_Debug_Neutral", (0.5, 0.5, 0.5))
    coll = hc.hw.new_asset(name, Vector((0.0, 0.0, 0.0)))
    whole = bmesh.new()
    for i, (_, plan, z0, z1) in enumerate(shapes):
        part = bmesh.new()
        for bm in (whole, part):
            lo = [bm.verts.new((x, y, z0)) for x, y in plan]
            hi = [bm.verts.new((x, y, z1)) for x, y in plan]
            bm.faces.new(lo[::-1])
            bm.faces.new(hi)
            for k in range(len(plan)):
                m = (k + 1) % len(plan)
                bm.faces.new((lo[k], lo[m], hi[m], hi[k]))
        bmesh.ops.recalc_face_normals(part, faces=part.faces)
        me = bpy.data.meshes.new(f"UCX_{name}_{i:02d}")
        part.to_mesh(me)
        part.free()
        coll.objects.link(bpy.data.objects.new(me.name, me))
    bmesh.ops.recalc_face_normals(whole, faces=whole.faces)
    whole.normal_update()
    hc.box_uv(whole)
    me = bpy.data.meshes.new(name)
    whole.to_mesh(me)
    whole.free()
    me.materials.append(mat)
    coll.objects.link(bpy.data.objects.new(name, me))
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    print(f"[EW] kerkproef: {name} met {len(shapes)} UCX -> {path}")


def render(out, name, loc, target, lens=18.0, ortho=None):
    cam = bpy.data.cameras.new(name)
    ob = bpy.data.objects.new(name, cam)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.lens, cam.clip_end = lens, 200.0
    if ortho:
        cam.type, cam.ortho_scale = "ORTHO", ortho
    sc = bpy.context.scene
    sc.camera = ob
    sc.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--out" not in argv:
        raise SystemExit("geef --out <map>")
    out = Path(argv[argv.index("--out") + 1])
    out.mkdir(parents=True, exist_ok=True)
    hc.reset_scene()
    build_shapes()
    good = walk_test()
    make_meshes(cap=2.0)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "OBJECT"
    sc.display.shading.show_cavity = True
    sc.display.shading.show_shadows = True
    sc.render.resolution_x, sc.render.resolution_y = 1280, 800
    eye = FLOOR + 1.65
    render(out, "plattegrond", (0.0, -0.8, 60.0), (0.0, -0.8, 0.0), ortho=62.0)
    make_meshes()
    render(out, "schip_naar_koor", (-20.5, 1.2, eye), (10.0, 0.0, 4.5))
    render(out, "bij_zuiddeur", (DOOR_U, N["vs"] + 1.2, eye), (-3.0, 5.0, 3.5))
    render(out, "koor_naar_schip", (21.0, -0.1, eye), (-10.0, 1.0, 4.0))
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "kerk_binnen_proef.blend"), compress=True)
    print(f"[EW] kerkproef: {len(shapes)} vormen, looptest {'goed' if good else 'NIET GOED'}, klaar")
    if "--asset" in argv and good:
        make_asset(Path(argv[argv.index("--asset") + 1]))


if __name__ == "__main__":
    main()
