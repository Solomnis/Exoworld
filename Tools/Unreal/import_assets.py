"""Importeert geexporteerde Blender-assets (Art/Export/**/<Asset>.json + .fbx) in Unreal.

Gebruik in de editor (Output Log, Python):
    py "C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Tools/Unreal/import_assets.py"              # alles wat gewijzigd is
    py "C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Tools/Unreal/import_assets.py" --all        # alles opnieuw
    py "C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Tools/Unreal/import_assets.py" --filter Door
Of headless:
    UnrealEditor-Cmd.exe <Exoworld.uproject> -run=pythonscript -script="<dit script> --all"

Per asset: import naar manifest["unreal_path"], Nanite volgens het manifest, UCX_-collision en
SOCKET_-empties via de FBX-importer, en materiaalslots gekoppeld aan bestaande M_/MI_-assets met
dezelfde naam (ergens onder /Game/Exoworld). De SHA-1 van de FBX wordt als metadata op de asset
gezet, zodat ongewijzigde assets worden overgeslagen.
"""

import json
import sys
from pathlib import Path

import unreal

SHA_TAG = "EW.SourceSha1"
BLEND_TAG = "EW.SourceBlend"


def repo_root() -> Path:
    project_dir = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
    return Path(project_dir).resolve()   # het .uproject staat in de repo-root


def find_manifests(root: Path, name_filter):
    for path in sorted((root / "Art" / "Export").rglob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("type") != "StaticMesh":
            continue
        if name_filter and name_filter.lower() not in data["asset"].lower():
            continue
        yield path, data


def is_up_to_date(data) -> bool:
    asset_path = data["unreal_path"]
    if not unreal.EditorAssetLibrary.does_asset_exist(asset_path):
        return False
    asset = unreal.EditorAssetLibrary.load_asset(asset_path)
    return unreal.EditorAssetLibrary.get_metadata_tag(asset, SHA_TAG) == data["fbx_sha1"]


def build_options():
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", False)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("import_animations", False)
    ui.set_editor_property("automated_import_should_detect_type", False)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    sm = ui.static_mesh_import_data
    sm.set_editor_property("combine_meshes", True)
    # Interchange (UE 5.8) koppelt dit aan 'Import Collisions': False zet ook UCX_ uit.
    # True importeert onze UCX_; alleen zonder UCX_ wordt een 18DOP gegenereerd.
    sm.set_editor_property("auto_generate_collision", True)
    sm.set_editor_property("generate_lightmap_u_vs", False)    # Lumen, geen lightmaps
    sm.set_editor_property("remove_degenerates", True)
    sm.set_editor_property("convert_scene", True)
    sm.set_editor_property("convert_scene_unit", False)        # Blender schrijft al cm-schaal
    sm.set_editor_property("import_uniform_scale", 1.0)
    return ui


def import_fbx(fbx: Path, data):
    dest_dir, name = data["unreal_path"].rsplit("/", 1)
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", str(fbx))
    task.set_editor_property("destination_path", dest_dir)
    task.set_editor_property("destination_name", name)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", False)
    task.set_editor_property("options", build_options())
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    return unreal.EditorAssetLibrary.load_asset(data["unreal_path"])


def find_material(name, cache={}):
    if name in cache:
        return cache[name]
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    result = None
    for ad in registry.get_assets_by_path("/Game/Exoworld", recursive=True):
        if str(ad.asset_name) == name:
            result = ad.get_asset()
            break
    cache[name] = result
    return result


def apply_settings(mesh, data, report):
    # Nanite
    settings = mesh.get_editor_property("nanite_settings")
    if settings.get_editor_property("enabled") != data["nanite"]:
        settings.set_editor_property("enabled", data["nanite"])
        mesh.set_editor_property("nanite_settings", settings)

    # Materialen op slotnaam
    # Let op: elementen van static_materials zijn kopieen; aanpassen daarvan doet niets.
    for index, slot in enumerate(mesh.get_editor_property("static_materials")):
        slot_name = str(slot.get_editor_property("material_slot_name"))
        mat = find_material(slot_name)
        if mat is None:
            report.append(f"  materiaal '{slot_name}' bestaat nog niet in /Game/Exoworld")
            continue
        if mesh.get_material(index) != mat:
            mesh.set_material(index, mat)
        if mesh.get_material(index) != mat:
            report.append(f"  materiaal '{slot_name}' kon niet aan slot {index} gekoppeld worden")

    # Controles tegen het manifest
    body = mesh.get_editor_property("body_setup")
    hulls = len(body.get_editor_property("agg_geom").get_editor_property("convex_elems")) if body else 0
    if hulls != data["collision_hulls"]:
        report.append(f"  collision: {hulls} hulls in Unreal, {data['collision_hulls']} verwacht")
    # 'sockets' is protected in Python; find_socket is wel publiek
    missing = {name for name in data["sockets"] if mesh.find_socket(name) is None}
    if missing:
        report.append(f"  sockets ontbreken: {sorted(missing)}")
    bounds = mesh.get_bounding_box()
    size = [round(bounds.max.x - bounds.min.x, 1), round(bounds.max.y - bounds.min.y, 1),
            round(bounds.max.z - bounds.min.z, 1)]
    expected = data["dimensions_cm"]
    if any(abs(a - b) > 0.5 for a, b in zip(sorted(size), sorted(expected))):
        report.append(f"  afmetingen {size} cm wijken af van {expected} cm (schaal/assen?)")

    unreal.EditorAssetLibrary.set_metadata_tag(mesh, SHA_TAG, data["fbx_sha1"])
    unreal.EditorAssetLibrary.set_metadata_tag(mesh, BLEND_TAG, data["source_blend"])
    unreal.EditorAssetLibrary.save_loaded_asset(mesh, only_if_is_dirty=False)


def main(argv):
    force = "--all" in argv
    name_filter = argv[argv.index("--filter") + 1] if "--filter" in argv else None
    # --max N: stop na N imports (grote reeksen in delen, elk deel een eigen editorrun; tegen geheugengebrek, 2026-11-07)
    max_imports = int(argv[argv.index("--max") + 1]) if "--max" in argv else None
    root = repo_root()
    imported = skipped = failed = 0

    for manifest, data in find_manifests(root, name_filter):
        if max_imports is not None and imported + failed >= max_imports:
            unreal.log("[EW] --max bereikt; draai opnieuw voor de rest")
            break
        fbx = manifest.with_name(data["fbx"])
        if not force and is_up_to_date(data):
            skipped += 1
            continue
        mesh = import_fbx(fbx, data)
        if mesh is None:
            unreal.log_error(f"[EW] import mislukt: {fbx}")
            failed += 1
            continue
        report = []
        apply_settings(mesh, data, report)
        for line in report:
            unreal.log_warning(f"[EW] {data['asset']}:{line}")
        unreal.log(f"[EW] geimporteerd: {data['unreal_path']} ({data['triangles']} tris)")
        imported += 1

    unreal.log(f"[EW] klaar: {imported} geimporteerd, {skipped} ongewijzigd, {failed} mislukt")


main(sys.argv[1:])
