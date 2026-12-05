"""Halster v15 (2026-12-05, oordeel v14 P8: "ezelhalster loopt over het oog"). Vervangt de halster van paard_spel.py
(v05: twee ringen loodrecht op de hoofdas + rechte wangriemen die door de wang staken en bij de ezel over het oog
liepen) door riemen die over de huid lopen:

  - kopstuk: van achter de oren over de nek naar de keel (vlak schuin achter de oorbasis);
  - neusband: rond de snuit, ~70 % van oog naar neusgat (bij de ezel net boven de mondhoeken);
  - wangriemen: van het kopstuk (op wanghoogte) naar de neusband, ruim onder en achter het oog langs;
  - keelriem kort onder de kaak.
Elke riem = punten op de huid (BVH, dichtstbijzijnde punt), 0,5 cm erboven, 2,0 cm breed, 0,6 cm dik (v16); gewichten van
de huid eronder. Materiaalvak MI_K_Leer (in Unreal M_EW_PaardHalster, import_paard.py).

Los op een bestaand .blend (vervangt de halster, slaat op en exporteert de FBX):
  blender -b Art/Blender/Era1500/Animals/Ezel_spel.blend  -P Tools/Blender/animals/halster.py -- --fbx Art/Export/Era1500/Animals/SK_Ezel.fbx
  blender -b Art/Blender/Era1500/Animals/Paard_spel.blend -P Tools/Blender/animals/halster.py -- --fbx Art/Export/Era1500/Animals/SK_Paard.fbx
ezel_spel.py roept maak_halster() zelf aan na het vervormen.
"""
import math
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

# v16 (oordeel v15: "platte lichte linten die iets boven de huid zweven"): smaller, dikker, dichter op de huid, en de
# gewichten van de dichtstbijzijnde huidpunt i.p.v. alles op DEF-head (het kopstuk zweefde als de hals boog)
BREED, DIK, OP = 0.02, 0.006, 0.005


def log(m):
    print(f"[EW] halster: {m}")


def _bvh(body, skin):
    me = body.data
    bm = bmesh.new()
    bm.from_mesh(me)
    weg = [f for f in bm.faces if f.material_index not in skin]
    bmesh.ops.delete(bm, geom=weg, context="FACES")
    bm.normal_update()
    return BVHTree.FromBMesh(bm), bm


def _op_huid(bvh, p):
    loc, nrm, _, _ = bvh.find_nearest(p)
    return loc, nrm


def _ring(bvh, c, n, u, steps=36):
    """Ring op de huid in het vlak door c met normaal n (u = eerste richting in het vlak): stralen van binnen naar buiten."""
    v = n.cross(u).normalized()
    pts = []
    for k in range(steps):
        a = 2 * math.pi * k / steps
        d = u * math.cos(a) + v * math.sin(a)
        hit = bvh.ray_cast(c, d, 0.35)
        if hit[0] is None:
            continue
        pts.append((hit[0], hit[1] if hit[1].dot(d) > 0 else -hit[1]))
    return pts


def _lijn(bvh, a, b, n=14):
    pts = []
    for k in range(n + 1):
        p = a.lerp(b, k / n)
        pts.append(_op_huid(bvh, p))
    return pts


def _riem(bm, pts, gesloten=False):
    """Band langs (punt, normaal)-paren: breedte loodrecht op de looprichting, in het huidvlak."""
    m = len(pts)
    rows = []
    for k, (p, nrm) in enumerate(pts):
        if gesloten:
            a, b = pts[(k - 1) % m][0], pts[(k + 1) % m][0]
        else:
            a, b = pts[max(k - 1, 0)][0], pts[min(k + 1, m - 1)][0]
        d = (b - a).normalized()
        w = nrm.cross(d).normalized() * BREED / 2
        q = p + nrm * OP
        rows.append((bm.verts.new(q - w), bm.verts.new(q + w)))
    for k in range(m if gesloten else m - 1):
        r1, r2 = rows[k], rows[(k + 1) % m]
        bm.faces.new((r1[0], r1[1], r2[1], r2[0]))
    return [p for p, _ in pts]


def maak_halster(arm, body):
    me = body.data
    leer = [i for i, m in enumerate(me.materials) if m and m.name == "MI_K_Leer"]
    skin = {i for i, m in enumerate(me.materials) if m and m.name == "horse material"}
    mat = me.materials[leer[0]] if leer else (bpy.data.materials.get("MI_K_Leer") or bpy.data.materials.new("MI_K_Leer"))
    if leer:                                                    # oude halster weg
        bm = bmesh.new()
        bm.from_mesh(me)
        weg = [f for f in bm.faces if f.material_index in leer]
        bmesh.ops.delete(bm, geom=weg, context="FACES")
        los = [v for v in bm.verts if not v.link_faces]
        bmesh.ops.delete(bm, geom=los, context="VERTS")
        bm.to_mesh(me)
        bm.free()
        log(f"oude halster weg ({len(weg)} vlakken)")
    bvh, sbm = _bvh(body, skin)
    mw = arm.matrix_world
    B = arm.data.bones
    oor = (mw @ B["DEF-ear.L"].head_local + mw @ B["DEF-ear.R"].head_local) / 2
    oog = mw @ B["DEF-eye.L"].head_local
    oogR = mw @ B["DEF-eye.R"].head_local
    neus = (mw @ B["DEF-nose.L"].tail_local + mw @ B["DEF-nose.R"].tail_local) / 2
    kaak = mw @ B["DEF-jaw"].head_local                      # keel/kaakhoek (midden)
    X = Vector((1, 0, 0))
    out = bmesh.new()
    # kopstuk: vlak door een punt 5 cm achter de oorbasis, gekanteld zodat het naar de keel achter de kaak loopt
    c_kop = oor + Vector((0, 0.05, -0.02))
    keel = kaak + Vector((0, 0.06, -0.02))
    langs = (keel - c_kop).normalized()
    nk = X.cross(langs).normalized()                         # vlaknormaal (ongeveer langs de hals)
    mid = (c_kop + keel) / 2
    kop = _ring(bvh, mid, nk, X)
    # neusband: vlak loodrecht op de lijn oog -> neus, op 70 %, door het midden van de snuit
    ax = (neus - (oog + oogR) / 2).normalized()
    c_neus = ((oog + oogR) / 2).lerp(neus, 0.72 if "Ezel" in body.name else 0.62)   # paard: neusband hoger
    c_neus.x = 0.0
    nb = _ring(bvh, c_neus, ax, X)
    if len(kop) < 20 or len(nb) < 20:
        log(f"FOUT: te weinig punten (kop {len(kop)}, neus {len(nb)})")
        return False
    _riem(out, kop, gesloten=True)
    _riem(out, nb, gesloten=True)
    # wangriemen: van het kopstuk (op de hoogte van de kaakhoek) naar de zijkant van de neusband, onder het oog langs
    for z in (1, -1):
        # punt van het kopstuk aan deze kant, 9 cm onder het oog (achter het jukbeen), niet bij de keel
        zij = [pn for pn in kop if z * pn[0].x > 0.02]
        a = min(zij, key=lambda pn: abs(pn[0].z - (oog.z - 0.09)))[0]
        b = max(nb, key=lambda pn: z * pn[0].x)[0]
        lijn = _lijn(bvh, a, b)
        ogen = oog if z > 0 else oogR
        dmin = min((p - ogen).length for p, _ in lijn)
        _riem(out, lijn)
        log(f"wangriem {'L' if z > 0 else 'R'}: {len(lijn)} punten, kleinste afstand tot het oog {dmin * 100:.1f} cm")
    sbm.free()
    for f in out.faces:
        f.smooth = True
    bmesh.ops.solidify(out, geom=list(out.faces), thickness=DIK)
    hme = bpy.data.meshes.new("Halster")
    out.to_mesh(hme)
    out.free()
    ob = bpy.data.objects.new("Halster", hme)
    bpy.context.scene.collection.objects.link(ob)
    hme.materials.append(mat)
    from mathutils.kdtree import KDTree
    huidpunten = sorted({v for p in me.polygons if p.material_index in skin for v in p.vertices})
    kd = KDTree(len(huidpunten))
    for i in huidpunten:
        kd.insert(me.vertices[i].co, i)
    kd.balance()
    namen = {g.index: g.name for g in body.vertex_groups}
    for v in hme.vertices:
        _, j, _ = kd.find(v.co)
        gs = [(namen[x.group], x.weight) for x in me.vertices[j].groups if x.group in namen and x.weight > 0.001]
        if not gs:
            gs = [("DEF-head", 1.0)]
        for naam, w in gs:
            g = ob.vertex_groups.get(naam) or ob.vertex_groups.new(name=naam)
            g.add([v.index], w, "REPLACE")
    ob.matrix_world = body.matrix_world.copy()
    if body.parent:
        ob.matrix_world = body.matrix_world.copy()
    bpy.ops.object.mode_set(mode="OBJECT") if bpy.context.object and bpy.context.object.mode != "OBJECT" else None
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    log(f"nieuw: kopstuk {len(kop)} + neusband {len(nb)} punten, {len(hme.vertices)} punten totaal")
    return True


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    arm = bpy.data.objects["Armature"]
    body = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("SK_")][0]
    if not maak_halster(arm, body):
        return
    bpy.ops.wm.save_mainfile(compress=True)
    if "--fbx" in a:
        from pathlib import Path
        root = Path(__file__).resolve().parents[3]
        fbx = root / a[a.index("--fbx") + 1]
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.export_scene.fbx(filepath=str(fbx), use_selection=True, object_types={"ARMATURE", "MESH"},
                                 add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", apply_unit_scale=True,
                                 apply_scale_options="FBX_SCALE_ALL", armature_nodetype="NULL", colors_type="LINEAR",
                                 primary_bone_axis="Y", secondary_bone_axis="X")
        log(f"klaar: {fbx}")


if __name__ == "__main__":
    main()
