"""Lookdev-scène voor de huizen van Hattem (roadmap fase 2, "Alle modellen v3", werkwijze stap 1).

Rendert gekozen huizen uit een huizen-.blend met vaste belichting en vaste camerahoeken, met de echte texturen
(Art/Textures/Era1500 + Art/Textures/Shared/Bouw) en een benadering van de verwering uit M_EW_Surface (vertexkleur
'Verwering': R vuil, G mos, B roet, A ouderdom). Zo kan elke wijziging aan de generator vóór/na vergeleken worden,
en naast de referentiefoto's in Art/Reference/Huizen_1535/ gelegd.

Gebruik:
  blender -b <huizen.blend> --factory-startup -P Tools/Blender/lookdev_houses.py -- --houses 005835,005824
          --out <map> [--tag v2] [--views driekwart,front,detail,dakvoet,achter] [--samples 48] [--res 1280x860] [--cpu]
          [--kit Art/Blender/Era1500/Architecture/Kit/Kit_Huizen_1535.blend]   (bouwset-onderdelen erbij, huizen_kit.json)
Uitvoer: <map>/<tag>_<huis>_<view>.png en per huis een contactvel <map>/<tag>_<huis>_vel.jpg (ImageMagick `magick montage`).
Vergelijken (voor/na naast elkaar):  python Tools/Scripts/lookdev_compare.py <map> v2 v3

Het huis staat lokaal met de straatgevel op +X. De zon staat vast (40 graden hoog, schuin van links voor), de hemel
is een egale blauwe koepel: geen HDRI nodig, altijd hetzelfde licht. Naast het huis staat een figuur van 1,70 m.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
GEN = ROOT / "Art/Textures/Era1500"
BOUW = ROOT / "Art/Textures/Shared/Bouw"
VC = "Verwering"

# materiaalslot -> ("gen", map) | ("scan", rol) | ("vlak", kleur, ruwheid, metaal)
SOURCES = {
    "MI_Baksteen_Klein": ("gen", "Baksteen_Klein"), "MI_Baksteen_Groot": ("gen", "Baksteen_Groot"),
    "MI_Eiken": ("scan", "Eiken"), "MI_Leem": ("scan", "Leem"), "MI_Riet": ("scan", "Riet"),
    "MI_Pannen": ("scan", "Pannen"), "MI_Zandsteen": ("scan", "Zandsteen"), "MI_IJzer": ("gen", "IJzer"), "MI_Lood": ("gen", "Lood"),
    "MI_GlasInLood": ("vlak", (0.02, 0.03, 0.03), 0.12, 0.0), "MI_Vlechtwerk": ("vlak", (0.16, 0.11, 0.07), 0.9, 0.0),
    "MI_Kalk": ("scan", "Kalk"), "MI_Eikenbalk": ("scan", "Eikenbalk"),
    "MI_Tufsteen": ("gen", "Tufsteen"), "MI_Leien": ("scan", "Leien"),
}
TINT = {"MI_Eiken": (0.78, 0.72, 0.66), "MI_Eikenbalk": (0.86, 0.84, 0.80)}          # zelfde idee als de tint in setup_building_materials.py


def arg(name, default=None):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return argv[argv.index(name) + 1] if name in argv else default


def flag(name):
    return "--" in sys.argv and name in sys.argv[sys.argv.index("--") + 1:]


def tex_paths(kind, key):
    if kind == "gen":
        d = GEN / key
        size = json.loads((d / "tile.json").read_text(encoding="utf-8"))["size_m"]
        size = size[0] if isinstance(size, list) else size
        return d / f"T_{key}_D.png", d / f"T_{key}_N.png", d / f"T_{key}_ARM.png", float(size)
    src = json.loads((BOUW / "sources.json").read_text(encoding="utf-8")).get(key)
    if not src:
        return None
    d = BOUW / src["id"]
    return (d / f"{src['id']}_diff_2k.jpg", d / f"{src['id']}_nor_dx_2k.jpg", d / f"{src['id']}_arm_2k.jpg",
            float(src.get("size_m", 2.0)))


def build_material(mat):
    """Bouwt de nodes van één MI_*-materiaal: texturen op wereldmaat + verwering uit de vertexkleur."""
    src = SOURCES.get(mat.name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out = N("ShaderNodeOutputMaterial")
    bsdf = N("ShaderNodeBsdfPrincipled")
    L(bsdf.outputs["BSDF"], out.inputs["Surface"])
    if src is None or src[0] == "vlak":
        col, rough, metal = (src[1], src[2], src[3]) if src else (tuple(mat.diffuse_color[:3]), 0.8, 0.0)
        bsdf.inputs["Base Color"].default_value = (*col, 1)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        return
    paths = tex_paths(src[0], src[1])
    if paths is None or not paths[0].exists():
        print(f"[EW] lookdev: geen texture voor {mat.name}")
        bsdf.inputs["Base Color"].default_value = (*mat.diffuse_color[:3], 1)
        return
    d_path, n_path, arm_path, size = paths
    uv = N("ShaderNodeUVMap")
    mp = N("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0 / size, 1.0 / size, 1.0)
    L(uv.outputs["UV"], mp.inputs["Vector"])

    def img(path, non_color):
        n = N("ShaderNodeTexImage")
        n.image = bpy.data.images.load(str(path), check_existing=True)
        if non_color:
            n.image.colorspace_settings.name = "Non-Color"
        L(mp.outputs["Vector"], n.inputs["Vector"])
        return n
    d, nrm, arm = img(d_path, False), img(n_path, True), img(arm_path, True)
    sep = N("ShaderNodeSeparateColor")
    L(arm.outputs["Color"], sep.inputs["Color"])
    # normal: DirectX-groen omdraaien voor Blender (OpenGL)
    ns = N("ShaderNodeSeparateColor"); L(nrm.outputs["Color"], ns.inputs["Color"])
    inv = N("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    L(ns.outputs["Green"], inv.inputs[1])
    nc = N("ShaderNodeCombineColor")
    L(ns.outputs["Red"], nc.inputs["Red"]); L(inv.outputs[0], nc.inputs["Green"]); L(ns.outputs["Blue"], nc.inputs["Blue"])
    nm = N("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.0
    L(nc.outputs["Color"], nm.inputs["Color"])
    L(nm.outputs["Normal"], bsdf.inputs["Normal"])

    def mix(a, b, fac, mode="MIX"):
        m = N("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = mode
        if isinstance(fac, float):
            m.inputs["Factor"].default_value = fac
        else:
            L(fac, m.inputs["Factor"])
        for sock, v in ((m.inputs["A"], a), (m.inputs["B"], b)):
            if isinstance(v, tuple):
                sock.default_value = (*v, 1)
            else:
                L(v, sock)
        return m.outputs["Result"]

    def mul(a, b):
        m = N("ShaderNodeMath"); m.operation = "MULTIPLY"; m.use_clamp = True
        for i, v in enumerate((a, b)):
            if isinstance(v, float):
                m.inputs[i].default_value = v
            else:
                L(v, m.inputs[i])
        return m.outputs[0]
    col = d.outputs["Color"]
    if mat.name in TINT:
        col = mix(col, TINT[mat.name], 1.0, "MULTIPLY")
    col = mix(col, sep.outputs["Red"], 0.6, "MULTIPLY")                     # AO in de kleur (zoals ARM in Unreal)
    # verwering
    vc = N("ShaderNodeVertexColor"); vc.layer_name = VC
    vs = N("ShaderNodeSeparateColor"); L(vc.outputs["Color"], vs.inputs["Color"])
    noise = N("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 1.3; noise.inputs["Detail"].default_value = 6.0
    geo = N("ShaderNodeNewGeometry"); L(geo.outputs["Position"], noise.inputs["Vector"])
    nr = N("ShaderNodeMapRange"); nr.inputs[1].default_value = 0.3; nr.inputs[2].default_value = 0.75
    L(noise.outputs["Fac"], nr.inputs[0])
    age = vc.outputs["Alpha"]
    grey = N("ShaderNodeRGBToBW"); L(col, grey.inputs["Color"])
    col = mix(col, grey.outputs["Val"], mul(mul(age, nr.outputs[0]), 0.45))                # ouderdom: ontkleuring in vlekken
    col = mix(col, (0.09, 0.07, 0.05), mul(vs.outputs["Red"], 0.75))                       # vuil
    cav = N("ShaderNodeMath"); cav.operation = "SUBTRACT"; cav.inputs[0].default_value = 1.25
    L(sep.outputs["Red"], cav.inputs[1])
    col = mix(col, (0.07, 0.10, 0.03), mul(mul(vs.outputs["Green"], cav.outputs[0]), 0.9))  # mos, eerst in de holtes
    col = mix(col, (0.01, 0.01, 0.01), mul(vs.outputs["Blue"], 0.9))                        # roet
    L(col, bsdf.inputs["Base Color"])
    rough = N("ShaderNodeMath"); rough.operation = "MAXIMUM"
    L(sep.outputs["Green"], rough.inputs[0]); L(mul(vs.outputs["Red"], 0.95), rough.inputs[1])
    L(rough.outputs[0], bsdf.inputs["Roughness"])
    L(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    if flag("--disp"):                                                                      # hoogte als bump (indicatie)
        h_path = d_path.with_name(d_path.name.replace("_D.png", "_H.png").replace("_diff_", "_disp_"))
        if h_path.exists():
            h = img(h_path, True)
            bump = N("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6; bump.inputs["Distance"].default_value = 0.02
            L(h.outputs["Color"], bump.inputs["Height"]); L(nm.outputs["Normal"], bump.inputs["Normal"])
            L(bump.outputs["Normal"], bsdf.inputs["Normal"])


def setup_scene(samples, res, cpu):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False
    if not cpu:
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            for dev_type in ("OPTIX", "CUDA"):
                try:
                    prefs.compute_device_type = dev_type
                    prefs.get_devices()
                    devs = [d for d in prefs.devices if d.type == dev_type]
                    if devs:
                        for d in prefs.devices:
                            d.use = d.type == dev_type
                        sc.cycles.device = "GPU"
                        print(f"[EW] lookdev: Cycles op {dev_type} ({devs[0].name})")
                        break
                except Exception:
                    continue
        except Exception as e:
            print(f"[EW] lookdev: geen GPU ({e}), CPU")
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    w = bpy.data.worlds.new("Lookdev")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.45, 0.62, 1.0, 1.0)
    bg.inputs["Strength"].default_value = 1.1
    sun = bpy.data.objects.new("Zon", bpy.data.lights.new("Zon", "SUN"))
    sun.data.energy = 4.2
    sun.data.angle = math.radians(1.5)
    sun.data.color = (1.0, 0.95, 0.86)
    # zon schuin van links voor (straat = +X): richting waar het licht vandaan komt
    src = Vector((0.75, -0.55, 0.0)).normalized() * math.cos(math.radians(40)) + Vector((0, 0, math.sin(math.radians(40))))
    sun.rotation_euler = (-src).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(sun)
    # grond: aangestampte aarde
    me = bpy.data.meshes.new("Grond")
    me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new("Grond", me)
    gm = bpy.data.materials.new("Grond"); gm.use_nodes = True
    b = gm.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    nz = gm.node_tree.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 8.0
    cr = gm.node_tree.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.10, 0.075, 0.05, 1); cr.color_ramp.elements[1].color = (0.24, 0.19, 0.13, 1)
    gm.node_tree.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); gm.node_tree.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    me.materials.append(gm)
    sc.collection.objects.link(g)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.sensor_width = 36.0
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam


def person(sc, x, y):
    """Figuur van 1,70 m als schaalreferentie."""
    me = bpy.data.meshes.new("Persoon")
    v, f = [], []
    for (x0, x1, y0, y1, z0, z1) in ((-0.1, 0.1, -0.2, 0.2, 0.0, 1.45), (-0.09, 0.09, -0.09, 0.09, 1.47, 1.70)):
        i = len(v)
        v += [(x + a, y + b, c) for a in (x0, x1) for b in (y0, y1) for c in (z0, z1)]
        f += [(i, i + 1, i + 3, i + 2), (i + 4, i + 6, i + 7, i + 5), (i, i + 4, i + 5, i + 1),
              (i + 2, i + 3, i + 7, i + 6), (i, i + 2, i + 6, i + 4), (i + 1, i + 5, i + 7, i + 3)]
    me.from_pydata(v, [], f)
    ob = bpy.data.objects.new("Persoon", me)
    m = bpy.data.materials.new("Persoon"); m.diffuse_color = (0.5, 0.5, 0.5, 1)
    me.materials.append(m)
    sc.collection.objects.link(ob)
    return ob


def look(cam, pos, target, lens):
    cam.location = Vector(pos)
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens


def views_for(mn, mx):
    """Vaste camerahoeken t.o.v. de omvang van het huis (straatgevel = +X)."""
    xf, w, h = mx.x, mx.y - mn.y, mx.z
    cy = (mn.y + mx.y) / 2
    d = max(w, h) * 1.25 + 4.0
    cx = (mn.x + mx.x) / 2
    dw = max(mx.x - mn.x, h) * 1.15 + 4.0
    return {
        "driekwart": ((xf + d * 0.8, cy - d * 0.62, 1.65), (xf - 1.0, cy + 0.3, h * 0.43), 30),
        "front": ((xf + d * 1.05, cy, 1.65), (xf, cy, h * 0.45), 32),
        "detail": ((xf + 3.4, cy - 1.6, 1.6), (xf, cy + 0.2, 1.75), 28),
        "dakvoet": ((xf + 3.2, mn.y - 2.6, 1.6), (xf - 2.0, mn.y + 0.6, h * 0.62), 35),
        "achter": ((mn.x - d * 0.75, cy + d * 0.6, 1.65), (mn.x + 1.0, cy, h * 0.42), 30),
        "boven": ((xf + d * 0.7, cy - d * 0.7, h + 7.0), (0.0, cy, h * 0.5), 35),
        # muren en torens (veldzijde = +Y, stad = -Y); cx = midden van het stuk
        "veld": ((cx + dw * 0.55, mx.y + dw * 0.95, 1.65), (cx, cy, h * 0.42), 30),
        "stad": ((cx - dw * 0.5, mn.y - dw * 0.9, 1.65), (cx, cy, h * 0.42), 30),
        "kantelen": ((cx + 3.5, mx.y + 5.0, h * 0.7), (cx - 0.5, cy, h * 0.8), 40),
        "voet": ((cx + 2.5, mx.y + 4.0, 1.6), (cx - 0.5, mx.y - 0.4, 1.0), 30),
        "hoog": ((cx + dw * 0.5, mx.y + dw * 0.8, h + 5.0), (cx, cy, h * 0.55), 32),
    }


def load_kit(kit_blend):
    """--kit <Kit_Huizen_1535.blend>: haalt de bouwset-onderdelen erbij (materialen naar die van dit bestand) en geeft de
    plaatsingen per huis uit Art/Terrain/Hattem_1535/huizen_kit.json terug."""
    import json
    place = json.loads((ROOT / "Art/Terrain/Hattem_1535/huizen_kit.json").read_text(encoding="utf-8"))
    place.pop("_uitleg", None)
    need = sorted({pc["m"] for v in place.values() for pc in v})
    with bpy.data.libraries.load(str(Path(kit_blend).resolve()), link=False) as (src, dst):
        dst.collections = [n for n in src.collections if n in need]
    for c in dst.collections:
        for o in c.all_objects:
            for slot in o.material_slots:
                base = slot.material.name.split(".")[0] if slot.material else None
                if base and base != slot.material.name and base in bpy.data.materials:
                    slot.material = bpy.data.materials[base]
    print(f"[EW] lookdev: bouwset {len(dst.collections)} onderdelen geladen")
    return place


def main():
    houses = arg("--houses", "").split(",")
    out = Path(arg("--out", str(ROOT / "Saved/Lookdev"))).resolve()
    tag = arg("--tag", "v2")
    views = arg("--views", "driekwart,front,detail,dakvoet,achter").split(",")
    res = tuple(int(v) for v in arg("--res", "1280x860").split("x"))
    out.mkdir(parents=True, exist_ok=True)
    sc, cam = setup_scene(int(arg("--samples", "48")), res, flag("--cpu"))
    kit_place = load_kit(arg("--kit")) if arg("--kit") else {}
    for m in bpy.data.materials:
        if m.name.startswith("MI_"):
            build_material(m)
    prefix = arg("--prefix", "SM_Huis_")                 # muren/torens: --prefix SM_ --houses Muur_Recht_10,Toren_Rond
    colls = {c.name: c for c in bpy.data.collections if c.name.startswith(prefix)}
    for c in colls.values():
        for o in c.objects:
            o.hide_render = True
    for hid in houses:
        coll = colls.get(f"{prefix}{hid}")
        if coll is None:
            print(f"[EW] lookdev: huis {hid} niet in dit bestand")
            continue
        parts = [o for o in coll.objects if o.type == "MESH" and not o.name.startswith("UCX")]
        for o in parts:
            o.hide_render = False
        kit_objs = []
        for pc in kit_place.get(coll.name, []):                  # bouwset-onderdelen als collectie-instanties
            e = bpy.data.objects.new("kit", None)
            e.instance_type = "COLLECTION"
            e.instance_collection = bpy.data.collections[pc["m"]]
            X, Z = Vector(pc["x"]), Vector(pc["z"])
            scl = pc.get("s", (1.0, 1.0))
            sx, sy, sz = scl if len(scl) == 3 else (1.0, *scl)
            M = Matrix((X * sx, Z.cross(X) * sy, Z * sz)).transposed().to_4x4()
            M.translation = Vector(pc["t"])
            e.matrix_world = M
            sc.collection.objects.link(e)
            kit_objs.append(e)
        dg = bpy.context.evaluated_depsgraph_get()
        tris = 0
        bb = []
        for o in parts:
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            me.calc_loop_triangles()
            tris += len(me.loop_triangles)
            ev.to_mesh_clear()
            bb += [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = Vector([min(v[i] for v in bb) for i in range(3)])
        mx = Vector([max(v[i] for v in bb) for i in range(3)])
        fig = person(sc, mx.x + 0.9, mn.y + 0.6) if prefix == "SM_Huis_" else person(sc, (mn.x + mx.x) / 2 + 1.0, mx.y + 0.8)
        vw = views_for(mn, mx)
        files = []
        for name in views:
            pos, tgt, lens = vw[name]
            look(cam, pos, tgt, lens)
            sc.render.filepath = str(out / f"{tag}_{hid}_{name}.png")
            bpy.ops.render.render(write_still=True)
            files.append(sc.render.filepath)
        print(f"[EW] lookdev: {hid} {tag}: {tris} driehoeken (na modifiers), {coll.get('ew_plan')}")
        bpy.data.objects.remove(fig)
        for e in kit_objs:
            bpy.data.objects.remove(e)
        for o in parts:
            o.hide_render = True
        try:
            subprocess.run(["magick", "montage", *files, "-tile", "3x", "-geometry", "640x430+4+4", "-background", "#202020",
                            str(out / f"{tag}_{hid}_vel.jpg")], check=True)
        except Exception as e:
            print(f"[EW] lookdev: contactvel mislukt ({e})")


if __name__ == "__main__":
    main()
