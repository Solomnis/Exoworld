"""Exoworld Blender-pipeline: assets vinden, valideren en exporteren naar FBX voor Unreal.

Conventies (zie Tools/README.md):
  * Een asset is een collectie waarvan de naam begint met ``SM_``.
  * Daarin: render-meshes, collision-meshes ``UCX_*`` (convex) en sockets als empties ``SOCKET_<naam>``.
  * Het draaipunt van de asset is ``collection.instance_offset``.
  * Tijdperk en categorie volgen uit het pad: ``Art/Blender/<Era>/<Categorie>/<bestand>.blend``.
  * Blender werkt in meters; de FBX-export zet dat om naar centimeters (1 UU = 1 cm).
"""

import hashlib
import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

PIPELINE_VERSION = 1
ERAS = ("Era1500", "Era2026", "Shared")
ASSET_NAME_RE = re.compile(r"^SM_[A-Z][A-Za-z0-9]*(_[A-Za-z0-9]+)*$")
MATERIAL_NAME_RE = re.compile(r"^MI?_[A-Za-z0-9_]+$")
TEXTURE_RES_ASSUMED = 2048          # voor texeldichtheid-rapportage
TEXEL_DENSITY_MIN = 256             # px/m, daaronder is het zichtbaar wazig van dichtbij
TEXEL_DENSITY_MAX = 8192
MAX_DIMENSION_M = 200.0
MIN_DIMENSION_M = 0.005
CONVEX_TOLERANCE_M = 0.001


# --------------------------------------------------------------------------- rapportage

@dataclass
class Issue:
    level: str      # "ERROR" | "WARN" | "INFO"
    asset: str
    message: str

    def __str__(self):
        return f"[{self.level:5}] {self.asset}: {self.message}"


@dataclass
class Asset:
    collection: bpy.types.Collection
    render_objects: list = field(default_factory=list)
    collision_objects: list = field(default_factory=list)
    socket_objects: list = field(default_factory=list)
    stats: dict = field(default_factory=dict)

    @property
    def name(self):
        return self.collection.name

    @property
    def pivot(self) -> Matrix:
        return Matrix.Translation(-Vector(self.collection.instance_offset))

    @property
    def nanite(self) -> bool:
        return bool(self.collection.get("ew_nanite", True))


# --------------------------------------------------------------------------- paden

def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def era_and_category(blend_path: Path):
    """Leidt tijdperk en categorie af uit Art/Blender/<Era>/<Categorie>/..."""
    parts = blend_path.resolve().parts
    try:
        i = [p.lower() for p in parts].index("blender")
        era, category = parts[i + 1], parts[i + 2]
    except (ValueError, IndexError):
        return None, None
    if era not in ERAS or category.endswith(".blend"):
        return None, None
    return era, category


# --------------------------------------------------------------------------- assets vinden

def _all_objects(coll):
    seen = set()
    for ob in coll.all_objects:
        if ob.name not in seen:
            seen.add(ob.name)
            yield ob


def find_assets():
    bpy.context.view_layer.update()   # matrix_world actueel na wijzigingen door scripts
    assets = []
    for coll in bpy.data.collections:
        if not coll.name.startswith("SM_"):
            continue
        a = Asset(coll)
        for ob in _all_objects(coll):
            if ob.name.startswith("UCX_"):
                a.collision_objects.append(ob)
            elif ob.name.startswith("SOCKET_"):
                a.socket_objects.append(ob)
            elif ob.type == "MESH" and not ob.hide_render:
                a.render_objects.append(ob)
        assets.append(a)
    return sorted(assets, key=lambda a: a.name)


# --------------------------------------------------------------------------- geometrie-hulpjes

def _evaluated_mesh(ob, matrix):
    """Mesh met modifiers toegepast en getransformeerd naar asset-ruimte (meters)."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(depsgraph),
                                         preserve_all_data_layers=True, depsgraph=depsgraph)
    m = matrix @ ob.matrix_world
    me.transform(m)
    if m.determinant() < 0:
        me.flip_normals()
    return me


def _is_convex(me) -> bool:
    bm = bmesh.new()
    bm.from_mesh(me)
    try:
        for f in bm.faces:
            n, p = f.normal, f.verts[0].co
            if n.length < 0.5:
                continue
            for v in bm.verts:
                if (v.co - p).dot(n) > CONVEX_TOLERANCE_M:
                    return False
        return True
    finally:
        bm.free()


def _texel_density(me):
    """px/m bij TEXTURE_RES_ASSUMED, of None zonder UV's."""
    if not me.uv_layers:
        return None
    uv = me.uv_layers[0].data
    world_area = uv_area = 0.0
    for poly in me.polygons:
        world_area += poly.area
        pts = [uv[i].uv for i in poly.loop_indices]
        a = 0.0
        for j in range(len(pts)):
            x1, y1 = pts[j]
            x2, y2 = pts[(j + 1) % len(pts)]
            a += x1 * y2 - x2 * y1
        uv_area += abs(a) * 0.5
    if world_area <= 0 or uv_area <= 0:
        return 0.0
    return math.sqrt(uv_area / world_area) * TEXTURE_RES_ASSUMED


# --------------------------------------------------------------------------- validatie

def validate_asset(a: Asset):
    issues = []

    def add(level, msg):
        issues.append(Issue(level, a.name, msg))

    if not ASSET_NAME_RE.match(a.name):
        add("ERROR", "naam volgt niet SM_<Naam>[_<Variant>] (PascalCase, geen spaties)")
    if not a.render_objects:
        add("ERROR", "geen render-mesh in de collectie")
        return issues

    tris = ngons = 0
    mins = Vector((math.inf,) * 3)
    maxs = Vector((-math.inf,) * 3)
    materials = set()
    densities = []

    for ob in a.render_objects:
        sc = ob.matrix_world.to_scale()
        if min(sc) < 0:
            add("WARN", f"{ob.name}: negatieve schaal (wordt bij export rechtgezet)")
        if any(abs(s - 1.0) > 1e-4 for s in sc) or ob.rotation_euler[:] != (0.0, 0.0, 0.0):
            add("INFO", f"{ob.name}: transform niet toegepast (wordt bij export ingebakken)")
        for slot in ob.material_slots:
            if slot.material is None:
                add("ERROR", f"{ob.name}: leeg materiaalslot")
            else:
                materials.add(slot.material.name)
        if not ob.material_slots:
            add("WARN", f"{ob.name}: geen materiaal; Unreal geeft WorldGridMaterial")

        me = _evaluated_mesh(ob, a.pivot)
        try:
            if not me.uv_layers:
                add("ERROR", f"{ob.name}: geen UV-map")
            for poly in me.polygons:
                n = poly.loop_total
                tris += n - 2
                if n > 4:
                    ngons += 1
            for v in me.vertices:
                for k in range(3):
                    mins[k] = min(mins[k], v.co[k])
                    maxs[k] = max(maxs[k], v.co[k])
            degenerate = sum(1 for p in me.polygons if p.area < 1e-8)
            if degenerate:
                add("WARN", f"{ob.name}: {degenerate} vlakken met (bijna) nul oppervlak")
            td = _texel_density(me)
            if td is not None:
                densities.append(td)
        finally:
            bpy.data.meshes.remove(me)

    for m in sorted(materials):
        if not MATERIAL_NAME_RE.match(m):
            add("WARN", f"materiaal '{m}' heeft geen M_/MI_-voorvoegsel (Unreal zoekt op deze naam)")
    if ngons:
        add("INFO", f"{ngons} n-gons (worden bij export getrianguleerd; check de shading)")

    dims = maxs - mins
    if max(dims) > MAX_DIMENSION_M:
        add("ERROR", f"afmeting {max(dims):.1f} m is groter dan {MAX_DIMENSION_M} m; schaal fout?")
    if max(dims) < MIN_DIMENSION_M:
        add("ERROR", f"afmeting {max(dims) * 100:.2f} cm is kleiner dan {MIN_DIMENSION_M * 100} cm; schaal fout?")
    if abs(mins.z) > 0.01:
        add("INFO", f"draaipunt ligt {mins.z * 100:+.1f} cm van de onderkant (bewust?)")

    for td in densities:
        if td < TEXEL_DENSITY_MIN or td > TEXEL_DENSITY_MAX:
            add("WARN", f"texeldichtheid {td:.0f} px/m buiten {TEXEL_DENSITY_MIN}-{TEXEL_DENSITY_MAX} "
                        f"(bij {TEXTURE_RES_ASSUMED}px)")
            break

    for ob in a.collision_objects:
        if ob.type != "MESH":
            add("ERROR", f"{ob.name}: collision moet een mesh zijn")
            continue
        me = _evaluated_mesh(ob, a.pivot)
        try:
            if not _is_convex(me):
                add("WARN", f"{ob.name}: niet convex; Unreal maakt er een convex hull van")
        finally:
            bpy.data.meshes.remove(me)
    if not a.collision_objects:
        add("INFO", "geen UCX_-collision; Unreal gebruikt dan geen of automatische collision")

    for ob in a.socket_objects:
        if ob.type != "EMPTY":
            add("ERROR", f"{ob.name}: socket moet een empty zijn")

    a.stats = {
        "triangles": tris,
        "dimensions_cm": [round(d * 100, 2) for d in dims],
        "materials": sorted(materials),
        "texel_density_px_per_m": round(min(densities), 1) if densities else None,
        "collision_hulls": len(a.collision_objects),
        "sockets": [ob.name[len("SOCKET_"):] for ob in a.socket_objects],
    }
    return issues


# --------------------------------------------------------------------------- export

def _join_meshes(meshes, name):
    """Voegt meshes samen tot één; materiaalindexen worden hergenummerd."""
    out = bpy.data.meshes.new(name)
    combined = []
    bm = bmesh.new()
    for me in meshes:
        remap = []
        for mat in me.materials:
            if mat not in combined:
                combined.append(mat)
            remap.append(combined.index(mat))
        if remap:
            for poly in me.polygons:
                poly.material_index = remap[poly.material_index] if poly.material_index < len(remap) else 0
        bm.from_mesh(me)
    # N-gons trianguleren: FBX kan anders geen tangents meegeven en Unreal kiest zelf de diagonalen.
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons, quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(out)
    bm.free()
    for mat in combined:
        out.materials.append(mat)
    # Kleurattribuut na het samenvoegen weer actief zetten (bmesh -> mesh laat dat leeg). 'Verwering' (huizen,
    # 2026-11-07) gaat voor; de FBX-export schrijft vertexkleur als sRGB (standaard, wilde flora rekent daarop).
    attrs = out.color_attributes
    if len(attrs):
        name = "Verwering" if "Verwering" in attrs else attrs[0].name
        attrs.active_color = attrs[name]
        attrs.render_color_index = attrs.find(name)
    return out


def export_asset(a: Asset, out_fbx: Path):
    """Bouwt tijdelijke export-objecten in asset-ruimte en schrijft één FBX."""
    scene = bpy.context.scene
    collisions = sorted(a.collision_objects, key=lambda o: o.name)
    # Bronobjecten met dezelfde naam als een export-object tijdelijk opzij zetten,
    # anders maakt Blender er "UCX_..._00.001" van en herkent Unreal de collision niet.
    planned = {a.name, *(f"UCX_{a.name}_{i:02d}" for i in range(len(collisions))),
               *(ob.name for ob in a.socket_objects)}
    sockets = [(ob.name, ob.matrix_world.copy()) for ob in a.socket_objects]
    renamed = []
    for name in planned:
        ob = bpy.data.objects.get(name)
        if ob is not None:
            ob.name = f"__ew_src_{len(renamed)}"
            renamed.append((ob, name))

    tmp = bpy.data.collections.new("__ew_export")
    scene.collection.children.link(tmp)
    created = []
    try:
        parts = [_evaluated_mesh(ob, a.pivot) for ob in a.render_objects]
        joined = _join_meshes(parts, a.name)
        for me in parts:
            bpy.data.meshes.remove(me)
        render = bpy.data.objects.new(a.name, joined)
        tmp.objects.link(render)
        created.append(render)

        for i, ob in enumerate(collisions):
            me = _evaluated_mesh(ob, a.pivot)
            me.materials.clear()
            col = bpy.data.objects.new(f"UCX_{a.name}_{i:02d}", me)
            tmp.objects.link(col)
            created.append(col)

        # Sockets onder de render-mesh hangen: met UCX erbij telt Interchange meerdere meshes
        # en neemt het alleen sockets mee die een mesh als ouder hebben.
        for name, matrix in sockets:
            s = bpy.data.objects.new(name, None)
            s.parent = render               # render staat op de oorsprong (identiteit)
            s.matrix_world = a.pivot @ matrix
            tmp.objects.link(s)
            created.append(s)

        out_fbx.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.object.select_all(action="DESELECT")
        for ob in created:
            ob.select_set(True)
        bpy.ops.export_scene.fbx(
            filepath=str(out_fbx),
            use_selection=True,
            object_types={"MESH", "EMPTY"},
            apply_unit_scale=True,          # meters -> centimeters in Unreal
            apply_scale_options="FBX_SCALE_NONE",
            axis_forward="-Z", axis_up="Y",   # Blender +X == Unreal +X
            bake_space_transform=False,
            use_mesh_modifiers=False,      # al toegepast in _evaluated_mesh
            mesh_smooth_type="FACE",
            colors_type="SRGB",            # standaard; M_EW_Surface/M_EW_FoliageVC rekenen met gamma 2,2
            prioritize_active_color=True,  # actieve kleurattribuut (bv. 'Verwering') als eerste FBX-laag
            use_tspace=True,
            use_triangles=False,
            use_custom_props=False,
            add_leaf_bones=False,
            bake_anim=False,
            path_mode="STRIP",
            embed_textures=False,
        )
    finally:
        for ob in created:
            data = ob.data
            bpy.data.objects.remove(ob)
            if data is not None and data.users == 0:
                bpy.data.meshes.remove(data)
        bpy.data.collections.remove(tmp)
        for ob, name in renamed:
            ob.name = name


def file_sha1(path: Path) -> str:
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_manifest(a: Asset, blend: Path, era: str, category: str, fbx: Path, root: Path):
    data = {
        "pipeline_version": PIPELINE_VERSION,
        "asset": a.name,
        "type": "StaticMesh",
        "era": era,
        "category": category,
        "source_blend": blend.resolve().relative_to(root).as_posix(),
        "fbx": fbx.name,
        "fbx_sha1": file_sha1(fbx),
        "nanite": a.nanite,
        "unreal_path": f"/Game/Exoworld/{era}/{category}/{a.name}",
        **a.stats,
    }
    path = fbx.with_suffix(".json")
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return path


def export_dir(root: Path, era: str, category: str) -> Path:
    return root / "Art" / "Export" / era / category


def print_issues(issues):
    for i in issues:
        print(str(i))
    errors = sum(1 for i in issues if i.level == "ERROR")
    warns = sum(1 for i in issues if i.level == "WARN")
    print(f"--> {errors} fout(en), {warns} waarschuwing(en)")
    return errors, warns


def script_args(argv=None):
    import sys
    argv = sys.argv if argv is None else argv
    return argv[argv.index("--") + 1:] if "--" in argv else []


def blend_path() -> Path:
    if not bpy.data.filepath:
        raise SystemExit("Geen .blend geopend. Gebruik: blender -b <bestand.blend> -P <script>")
    return Path(bpy.data.filepath)
