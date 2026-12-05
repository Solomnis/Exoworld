"""Paard voor het spel (roadmap 2.8, 2026-12-03). Bron: het paardmodel van de gebruiker (`export horse.blend`, Rigify,
buiten git; bron/licentie: vraag V15). Dit script bouwt er een spelversie van:

  - alleen de 63 vervormende botten (DEF-*) in een nieuw skelet, met een 'root' op de grond; botten zonder DEF-ouder
    krijgen de dichtstbijzijnde DEF-voorouder (via de ORG-keten) of anders het dichtstbijzijnde romp-/hoofdbot;
  - het lijf op het basisniveau (multires-detail volgt later als normal map), ogen erbij (gewicht 1 op DEF-eye.L/R);
  - deeltjeshaar weg (manen/staart volgen als haarkaarten);
  - geschaald naar echte maat: schofthoogte SCHOFT m (paard van 1535 ~1,45-1,55 m ❓);
  - opgeslagen als Art/Blender/Era1500/Animals/Paard_spel.blend en geëxporteerd als Art/Export/Era1500/Animals/SK_Paard.fbx.

Gebruik:  blender -b "<pad>/export horse.blend" -P Tools/Blender/animals/paard_spel.py
"""
import math
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
OUT_BLEND = ROOT / "Art/Blender/Era1500/Animals/Paard_spel.blend"
OUT_FBX = ROOT / "Art/Export/Era1500/Animals/SK_Paard.fbx"
SCHOFT = 1.50


def log(m):
    print(f"[EW] paard: {m}")


TEX_DIR = ROOT / "Art/Textures/Era1500/Animals/Paard"


def save_textures():
    """Ingepakte beelden (huid, ruwheid, oog) als PNG naast de export, voor Tools/Unreal/import_paard.py."""
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    names = {"horse albedo": "T_Paard_Huid", "roughness": "T_Paard_Ruwheid", "eye.jpg": "T_Paard_Oog"}
    for img in bpy.data.images:
        if img.name in names:
            img.filepath_raw = str(TEX_DIR / f"{names[img.name]}.png")
            img.file_format = "PNG"
            img.save()
    log(f"textures in {TEX_DIR}")


# haarkaarten (2026-12-03): (deeltjessysteem, kinderen per haar, breedte m in bron, kruis) -> stroken met T_Paard_Haar
CARDS = {"mane": (14, 0.08, False), "tail": (60, 0.06, True), "head": (4, 0.06, False)}   # v09: staart smaller en meer


def hair_texture():
    """Haarkaart-textuur (v02, 2026-12-03): 900 fijne strengen (1-2 px) met eigen helderheid en dekking, dicht bij de
    wortel, dun uitlopend naar de punt; 256 x 1024, v = lengte (wortel onder)."""
    import random
    rnd = random.Random(7)
    w, h = 256, 1024
    img = bpy.data.images.new("T_Paard_Haar", w, h, alpha=True)
    px = [0.0] * (w * h * 4)
    for _ in range(1400):                                                   # v09: meer, rustiger
        x0 = rnd.uniform(1, w - 2)
        drift = rnd.uniform(-14, 14)
        length = rnd.uniform(0.55, 1.0)
        shade = rnd.uniform(0.8, 1.0)                                       # v09: minder harde lichte strepen
        dek = rnd.uniform(0.6, 1.0)
        dik = 1 if rnd.random() < 0.6 else 2
        for y in range(int(h * length)):
            t = y / h
            x = x0 + drift * t * t
            a = dek * (1.0 - max(0.0, (t - length + 0.35) / 0.35))
            for dx in range(-dik, dik + 1):
                xi = int(x) + dx
                if not 0 <= xi < w:
                    continue
                f = 1.0 if dx == 0 else 0.45
                i = (y * w + xi) * 4
                if a * f > px[i + 3]:
                    px[i:i + 3] = [shade] * 3
                    px[i + 3] = a * f
    img.pixels = px
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    img.filepath_raw = str(TEX_DIR / "T_Paard_Haar.png")
    img.file_format = "PNG"
    img.save()


def hair_cards(body):
    """Deeltjeshaar -> stroken (kaarten) met UV (u over de breedte, v langs het haar) en gewichten van het dichtstbijzijnde
    lijfpunt bij de wortel. Gebeurt in bronmaat, vóór het schalen; materiaalvak 'horse hair'."""
    import bmesh
    from mathutils import kdtree
    kd = kdtree.KDTree(len(body.data.vertices))
    for v in body.data.vertices:
        kd.insert(v.co, v.index)
    kd.balance()
    groups = {g.index: g.name for g in body.vertex_groups}
    hair_slot = [i for i, m in enumerate(body.data.materials) if m and m.name == "horse hair"]
    bm = bmesh.new()
    # zelfde naam als de UV-laag van het lijf, anders zet join de haar-UV's in een tweede laag en staan ze in de eerste
    # op (0, 0) = doorzichtig (2026-12-03: manen/staart onzichtbaar in Unreal)
    uv = bm.loops.layers.uv.new(body.data.uv_layers.active.name)
    weights = []                                                           # per bm-vert: {groep: gewicht}
    for name, (kids, width, cross) in CARDS.items():
        mod = body.modifiers.get(name)
        if not mod:
            continue
        st = mod.particle_system.settings
        st.child_percent = kids
        st.display_step = 3
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.select_all(action="DESELECT")
        body.select_set(True)
        before = set(bpy.data.objects)
        bpy.ops.object.modifier_convert(modifier=name)
        conv = [o for o in bpy.data.objects if o not in before][0]
        me = conv.data
        adj = {i: [] for i in range(len(me.vertices))}
        for e in me.edges:
            a, b = e.vertices
            adj[a].append(b)
            adj[b].append(a)
        seen, strands = set(), []
        for i in adj:
            if i in seen or len(adj[i]) != 1:
                continue
            chain, prev, cur = [i], None, i
            seen.add(i)
            while True:
                nxt = [n for n in adj[cur] if n != prev and n not in seen]
                if not nxt:
                    break
                prev, cur = cur, nxt[0]
                chain.append(cur)
                seen.add(cur)
            pts = [conv.matrix_world @ me.vertices[k].co for k in chain]
            pts = [body.matrix_world.inverted() @ p for p in pts]
            # wortel = punt het dichtst bij het lijf
            if kd.find(pts[-1])[2] < kd.find(pts[0])[2]:
                pts.reverse()
            strands.append(pts)
        bpy.data.objects.remove(conv, do_unlink=True)
        for pts in strands:
            _, root_idx, _ = kd.find(pts[0])
            wmap = {groups[g.group]: g.weight for g in body.data.vertices[root_idx].groups if g.group in groups}
            # v08: staart rond in plaats van platte linten: 3 kaarten op 60 graden, per streng willekeurig gedraaid
            if cross:
                import math
                import random
                rr = random.Random(hash(tuple(round(c, 3) for c in pts[0])) & 0xffff)
                a0 = rr.uniform(0, math.pi)
                # v09: strengen niet meer van één lijn: kleine vaste verschuiving per streng (tot ~6 cm in bronmaat)
                off = Vector((rr.uniform(-0.16, 0.16), rr.uniform(-0.1, 0.1), 0.0))
                pts = [q + off * (0.4 + 0.6 * k / max(1, len(pts) - 1)) for k, q in enumerate(pts)]
                sides = [Vector((math.cos(a0 + k * math.pi / 3), math.sin(a0 + k * math.pi / 3), 0)) for k in range(3)]
            else:
                sides = [Vector((1, 0, 0))]
            for axis in sides:
                rows = []
                n = len(pts)
                for k, p in enumerate(pts):
                    d = (pts[min(k + 1, n - 1)] - pts[max(k - 1, 0)]).normalized()
                    side = d.cross(axis)
                    if side.length < 1e-4:
                        side = d.cross(Vector((0, 0, 1)))
                    side = side.normalized() * width * 0.5 * (1.0 - 0.5 * k / max(1, n - 1))
                    rows.append((bm.verts.new(p - side), bm.verts.new(p + side)))
                    weights += [wmap, wmap]
                for k in range(n - 1):
                    f = bm.faces.new((rows[k][0], rows[k][1], rows[k + 1][1], rows[k + 1][0]))
                    if hair_slot:
                        f.material_index = hair_slot[0]
                    for loop, (u, v) in zip(f.loops, ((0, k / (n - 1)), (1, k / (n - 1)), (1, (k + 1) / (n - 1)), (0, (k + 1) / (n - 1)))):
                        loop[uv].uv = (u, v)
        log(f"haarkaarten {name}: {len(strands)} strengen")
    me = bpy.data.meshes.new("Paard_Haarkaarten")
    bm.to_mesh(me)
    bm.free()
    cards = bpy.data.objects.new("Paard_Haarkaarten", me)
    bpy.context.scene.collection.objects.link(cards)
    cards.matrix_world = body.matrix_world.copy()
    for m in body.data.materials:
        me.materials.append(m)
    for i, wmap in enumerate(weights):
        for g, w in wmap.items():
            vg = cards.vertex_groups.get(g) or cards.vertex_groups.new(name=g)
            vg.add([i], w, "REPLACE")
    return cards


def halster(arm, body):
    """Leren halster (tien versies, v05, 2026-12-03): band achter de oren, neusband en wangriemen, gemeten op de vorm van
    het hoofd (ring van punten in een vlak loodrecht op de hoofdas), 1 cm van de huid, gewicht 1 op DEF-head.
    Materiaalvak MI_K_Leer."""
    import bmesh
    import math
    mw = arm.matrix_world
    b = arm.data.bones
    poll = mw @ b["DEF-head"].head_local
    tip = (mw @ b["DEF-nose.L"].tail_local + mw @ b["DEF-nose.R"].tail_local) / 2
    ax = (tip - poll)
    L = ax.length
    ax.normalize()
    haar = {i for i, m in enumerate(body.data.materials) if m and m.name == "horse hair"}
    vh = {v for p in body.data.polygons if p.material_index not in haar for v in p.vertices}
    pts = [body.data.vertices[i].co.copy() for i in vh]
    side = Vector((1, 0, 0))
    up = ax.cross(side).normalized()
    side = up.cross(ax).normalized()
    bm = bmesh.new()

    def ring(t, breed):
        c0 = poll + ax * (t * L)
        def loodrecht(p):
            d = p - c0
            return (d - ax * d.dot(ax)).length
        # alleen punten van het hoofd zelf (het vlak snijdt anders ook door hals en lijf)
        sl = [p for p in pts if abs((p - c0).dot(ax)) < 0.012 and loodrecht(p) < 0.22]
        if len(sl) < 12:
            return None
        cen = sum(sl, Vector()) / len(sl)
        n = 28
        rad = [0.0] * n
        for p in sl:
            d = p - cen
            d -= ax * d.dot(ax)
            a = math.atan2(d.dot(up), d.dot(side))
            k = int((a + math.pi) / (2 * math.pi) * n) % n
            rad[k] = max(rad[k], d.length)
        for k in range(n):                                          # lege vakjes: buren
            if rad[k] == 0.0:
                rad[k] = max(rad[(k - 1) % n], rad[(k + 1) % n])
        rows = []
        for k in range(n):
            a = -math.pi + (k + 0.5) * 2 * math.pi / n
            dirv = side * math.cos(a) + up * math.sin(a)
            r = rad[k] + 0.01
            pc = cen + dirv * r
            rows.append((bm.verts.new(pc - ax * breed / 2), bm.verts.new(pc + ax * breed / 2), pc))
        for k in range(n):
            a1, b1, _ = rows[k]
            a2, b2, _ = rows[(k + 1) % n]
            bm.faces.new((a1, a2, b2, b1))
        return rows

    kop = ring(0.03, 0.03)                                            # achter de oren
    neus = ring(0.62, 0.028)
    if kop and neus:
        for zijde in (1, -1):                                       # wangriemen tussen de ringen, aan de buitenkant
            p1 = max(kop, key=lambda r: zijde * (r[2] - poll).dot(side))[2]
            p2 = max(neus, key=lambda r: zijde * (r[2] - poll).dot(side))[2]
            d = (p2 - p1).normalized()
            w = d.cross(side).normalized() * 0.012
            v = [bm.verts.new(p1 - w), bm.verts.new(p1 + w), bm.verts.new(p2 + w), bm.verts.new(p2 - w)]
            bm.faces.new(v)
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.004)
    me = bpy.data.meshes.new("Halster")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("Halster", me)
    bpy.context.scene.collection.objects.link(ob)
    mat = bpy.data.materials.get("MI_K_Leer") or bpy.data.materials.new("MI_K_Leer")
    mat.diffuse_color = (0.18, 0.1, 0.05, 1)
    me.materials.append(mat)
    g = ob.vertex_groups.new(name="DEF-head")
    g.add(range(len(me.vertices)), 1.0, "REPLACE")
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    log(f"halster: {len(me.vertices)} punten (kop {bool(kop)}, neus {bool(neus)})")


def staartbotten(arm, body, n=4):
    """Staart met botten (tien versies, v07, 2026-12-03): keten DEF-tail.001..00n langs de staartkaarten (van de
    staartinzet naar de punt), ouder DEF-spine.001; elke staartkaart-vertex hangt aan het bot op zijn hoogte, zodat de
    staart kan zwaaien."""
    me = body.data
    haar = {i for i, m in enumerate(me.materials) if m and m.name == "horse hair"}
    mw = arm.matrix_world
    staart_y = (mw @ arm.data.bones["DEF-thigh.L"].head_local).y + 0.05
    vs = sorted({v for p in me.polygons if p.material_index in haar for v in p.vertices
                 if me.vertices[v].co.y > staart_y}, key=lambda i: -me.vertices[i].co.z)
    if len(vs) < 20:
        log("staartbotten: geen staartkaarten gevonden")
        return
    co = [me.vertices[i].co for i in vs]
    top = sum(co[: max(5, len(co) // 20)], Vector()) / max(5, len(co) // 20)
    bot = sum(co[-max(5, len(co) // 20):], Vector()) / max(5, len(co) // 20)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    prev = eb["DEF-spine.001"]
    names = []
    for k in range(n):
        b = eb.new(f"DEF-tail.{k + 1:03d}")
        b.head = top.lerp(bot, k / n)
        b.tail = top.lerp(bot, (k + 1) / n)
        b.parent = prev
        b.use_connect = k > 0
        prev = b
        names.append(b.name)
    bpy.ops.object.mode_set(mode="OBJECT")
    groups = [body.vertex_groups.get(nm) or body.vertex_groups.new(name=nm) for nm in names]
    axis = bot - top
    L2 = axis.length_squared
    for i in vs:
        v = me.vertices[i]
        for g in list(v.groups):
            body.vertex_groups[g.group].remove([i])
        t = max(0.0, min(0.999, (v.co - top).dot(axis) / L2))
        groups[int(t * n)].add([i], 1.0, "REPLACE")
    log(f"staartbotten: {n} botten, {len(vs)} punten van de staart")


def main():
    save_textures()
    hair_texture()
    cards = hair_cards(bpy.data.objects["horse M"])
    src_rig = bpy.data.objects["rig.001"]
    body = bpy.data.objects["horse M"]
    eyes = [bpy.data.objects["eye L"], bpy.data.objects["eye.R"]]

    # --- hoogte van de schoft (bovenkant van DEF-spine.005/006) in bronmaat -> schaal
    mw = src_rig.matrix_world
    bones = src_rig.data.bones
    withers = max((mw @ bones[n].head_local).z for n in ("DEF-spine.005", "DEF-spine.006"))
    ground = min((mw @ v.co).z for v in body.data.vertices)
    s = SCHOFT / (withers - ground)
    log(f"schoft in bron {withers - ground:.2f}, schaal {s:.3f}")

    # --- nieuw skelet met alleen DEF-botten
    defs = [b for b in bones if b.use_deform]
    def_names = {b.name for b in defs}

    def def_parent(b):
        # (DEF-spine.001 wordt apart aan root gehangen)
        p = b.parent
        while p:
            if p.name in def_names:
                return p.name
            base = p.name.split("-", 1)[-1]
            if f"DEF-{base}" in def_names and f"DEF-{base}" != b.name:
                return f"DEF-{base}"
            p = p.parent
        # dichtstbijzijnde romp-/hoofdbot
        cands = [n for n in def_names if n.startswith(("DEF-spine", "DEF-neck", "DEF-head")) and n != b.name
                 and n != "DEF-spine.001" or n == "DEF-spine.001" and b.name.startswith(("DEF-pelvis", "DEF-thigh"))]
        return min(cands, key=lambda n: (bones[n].head_local - b.head_local).length)

    arm_data = bpy.data.armatures.new("SK_Paard_skelet")
    arm = bpy.data.objects.new("Armature", arm_data)          # 'Armature' = Unreal maakt er geen extra bot van
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones
    root = eb.new("root")
    root.head, root.tail = Vector((0, 0, 0)), Vector((0, 0.3 / s, 0))
    src_mat = mw
    for b in defs:
        e = eb.new(b.name)
        e.head = src_mat @ b.head_local
        e.tail = src_mat @ b.tail_local
        e.roll = 0.0
        e.align_roll((src_mat.to_3x3() @ b.z_axis).normalized())
    parents = {}
    # DEF-spine.001 = heup, hangt aan root. Eerst zetten: anders koos def_parent spine.002 als dichtstbijzijnde en ontstond
    # een kring (spine.001 <-> spine.002) die Blender brak -> twee wortels -> Unreal hield maar 2 botten (2026-12-03)
    for b in defs:
        if b.name == "DEF-spine.001":
            parents[b.name] = None
            continue
        pn = def_parent(b) if b.parent is None or b.parent.name not in def_names else b.parent.name
        parents[b.name] = pn
        eb[b.name].parent = eb[pn] if pn else root
        if eb[b.name].parent and (eb[b.name].parent.tail - eb[b.name].head).length < 1e-4:
            eb[b.name].use_connect = True
    eb["DEF-spine.001"].parent = root
    bpy.ops.object.mode_set(mode="OBJECT")
    wortels = [b.name for b in arm_data.bones if b.parent is None]
    assert wortels == ["root"], f"meer dan één wortel: {wortels}"
    orphans = [n for n, p in parents.items() if p is None]
    log(f"{len(defs)} DEF-botten + root; zonder ouder (aan root): {orphans}")

    # --- lijf: haar weg, basisniveau, op het nieuwe skelet
    for m in list(body.modifiers):
        if m.type in ("PARTICLE_SYSTEM", "MULTIRES"):
            body.modifiers.remove(m)
    for o in eyes + [cards]:
        mat = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mat
        if o is cards:
            continue
        grp = o.vertex_groups.new(name="DEF-eye.L" if "L" in o.name.split()[-1] or o.name.endswith(".L") else "DEF-eye.R")
        grp.add(range(len(o.data.vertices)), 1.0, "REPLACE")
    bpy.ops.object.select_all(action="DESELECT")
    body.parent = None
    for o in eyes + [body, cards]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    # vormsleutels blokkeren join niet, maar wel transform_apply op een mesh met sleutels: eerst schalen via data
    bpy.ops.object.join()
    body.name = "SK_Paard"
    for v in body.data.vertices:
        v.co = body.matrix_world @ v.co
    if body.data.shape_keys:
        for kb in body.data.shape_keys.key_blocks:
            for i, p in enumerate(kb.data):
                p.co = body.matrix_world @ p.co
    body.matrix_world = body.matrix_world.Identity(4)
    for m in list(body.modifiers):
        if m.type == "ARMATURE":
            body.modifiers.remove(m)
    mod = body.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    body.parent = arm
    for g in list(body.vertex_groups):
        if not g.name.startswith("DEF-"):
            body.vertex_groups.remove(g)

    # --- bron weg, schalen naar echte maat
    for o in list(bpy.data.objects):
        if o not in (arm, body):
            bpy.data.objects.remove(o, do_unlink=True)
    arm.scale = (s, s, s)
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for v in body.data.vertices:
        v.co *= s
    if body.data.shape_keys:
        for kb in body.data.shape_keys.key_blocks:
            for p in kb.data:
                p.co *= s
    # transform_apply op het skelet gaf het kind (lijf) ook schaal s mee; de punten zijn al geschaald -> lijf op identiteit
    body.matrix_parent_inverse.identity()
    body.matrix_basis.identity()
    bpy.context.view_layer.update()
    halster(arm, body)
    # v15: halster over de huid (kopstuk, neusband, wangriemen onder het oog langs) i.p.v. de v05-ringen; halster.py
    import sys as _sys
    _sys.path.insert(0, str(Path(__file__).resolve().parent))
    import halster as _halster
    _halster.maak_halster(arm, body)
    staartbotten(arm, body)
    dims = body.dimensions
    log(f"maat na schalen: {dims.x:.2f} x {dims.y:.2f} x {dims.z:.2f} m, {len(body.data.vertices)} punten")

    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    OUT_FBX.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.fbx(filepath=str(OUT_FBX), use_selection=True, object_types={"ARMATURE", "MESH"},
                             add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL",   # botten in cm met schaal 1 (anders root x100 in de mesh, x1 in de animatie)
                             armature_nodetype="NULL", primary_bone_axis="Y", secondary_bone_axis="X")
    log(f"klaar: {OUT_FBX}")


main()
