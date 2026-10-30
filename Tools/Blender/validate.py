"""Valideert alle SM_-assets in een .blend.

Gebruik:  blender -b <bestand.blend> -P Tools/Blender/validate.py [-- --strict]
Exitcode 1 bij fouten (met --strict ook bij waarschuwingen).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ew_pipeline as ew  # noqa: E402


def main():
    args = ew.script_args()
    blend = ew.blend_path()
    era, category = ew.era_and_category(blend)
    print(f"Valideren: {blend}  (tijdperk={era}, categorie={category})")

    issues = []
    if era is None:
        issues.append(ew.Issue("ERROR", blend.name,
                               f"staat niet in Art/Blender/<{'|'.join(ew.ERAS)}>/<Categorie>/"))
    assets = ew.find_assets()
    if not assets:
        issues.append(ew.Issue("ERROR", blend.name, "geen collecties met SM_-voorvoegsel gevonden"))
    for a in assets:
        issues += ew.validate_asset(a)
        if a.stats:
            print(f"  {a.name}: {a.stats['triangles']} tris, {a.stats['dimensions_cm']} cm")

    errors, warns = ew.print_issues(issues)
    sys.exit(1 if errors or ("--strict" in args and warns) else 0)


main()
