"""Valideert en exporteert alle SM_-assets in een .blend naar Art/Export/<Era>/<Categorie>/.

Gebruik:  blender -b <bestand.blend> -P Tools/Blender/export.py [-- --asset SM_Naam] [--force]
Per asset ontstaan <Asset>.fbx en <Asset>.json (manifest voor Tools/Unreal/import_assets.py).
Assets met validatiefouten worden overgeslagen, tenzij --force.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ew_pipeline as ew  # noqa: E402


def main():
    args = ew.script_args()
    only = args[args.index("--asset") + 1] if "--asset" in args else None
    force = "--force" in args

    blend = ew.blend_path()
    root = ew.repo_root()
    era, category = ew.era_and_category(blend)
    if era is None:
        print(f"[ERROR] {blend} staat niet in Art/Blender/<{'|'.join(ew.ERAS)}>/<Categorie>/")
        sys.exit(1)

    out_dir = ew.export_dir(root, era, category)
    failed = exported = 0
    for a in ew.find_assets():
        if only and a.name != only:
            continue
        issues = ew.validate_asset(a)
        errors, _ = ew.print_issues(issues)
        if errors and not force:
            print(f"OVERGESLAGEN: {a.name}")
            failed += 1
            continue
        fbx = out_dir / f"{a.name}.fbx"
        ew.export_asset(a, fbx)
        manifest = ew.write_manifest(a, blend, era, category, fbx, root)
        print(f"GEEXPORTEERD: {fbx.relative_to(root)}  (+ {manifest.name})")
        exported += 1

    print(f"Klaar: {exported} geexporteerd, {failed} overgeslagen")
    sys.exit(1 if failed or not exported else 0)


main()
